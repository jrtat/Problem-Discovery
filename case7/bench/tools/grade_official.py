"""Official DataClawBench grading, host-side.

Reproduces `dataclaw/utils/grading.py` faithfully — the same section parsing
(`TaskLoader._parse_sections`), the same criteria formatting
(`_format_grading_criteria`) and the same judge prompt (`_build_judge_prompt`),
byte for byte — but sends the request over HTTP instead of starting a judge
agent inside the task container.

The agent's final answer is read from `bench/output/<task_id>/answer.txt`
(the same text `_final_assistant_text()` would have pulled from the transcript).

Writes `bench/output/<task_id>/official_score.json`.

    python bench/tools/grade_official.py --model glm-5.3 --parallel 2
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import requests

CASE = Path(__file__).resolve().parents[2]
BENCH = CASE / "bench"
TASKS_DIR = BENCH / "tasks" / "raw"
OUT = BENCH / "output"

MAX_ATTEMPTS = 5          # official MAX_JUDGE_PARSE_ATTEMPTS
TIMEOUT_SECONDS = 180     # official JUDGE_TIMEOUT_SECONDS

ENDPOINTS = {
    "commandcode": ("https://api.commandcode.ai/provider/v1/chat/completions", "COMMANDCODE_API_KEY"),
    "ark": ("https://ark.cn-beijing.volces.com/api/plan/v3/chat/completions", "ARK_PLAN_API_KEY"),
    "qwen": ("https://token-plan.maas.qianwenaiapi.com/compatible-mode/v1/chat/completions", "QWEN_TOKENPLAN_API_KEY"),
    "opencode": ("https://opencode.ai/inference/go/openai/v1/chat/completions", "OPENCODE_API_KEY"),
}


# --- official parsing, copied from dataclaw/lib_tasks.py -----------------------

def parse_sections(body: str) -> dict[str, str]:
    sections: dict[str, str] = {}
    current_section = None
    current_content: list[str] = []
    for line in body.split("\n"):
        header_match = re.match(r"^##\s+(.+)$", line)
        if header_match:
            if current_section:
                sections[current_section] = "\n".join(current_content).strip()
            current_section = header_match.group(1)
            current_content = []
        else:
            if current_section:
                current_content.append(line)
    if current_section:
        sections[current_section] = "\n".join(current_content).strip()
    return sections


def extract_grading_criteria(criteria_text: str) -> list[str]:
    criteria = []
    for line in criteria_text.split("\n"):
        match = re.match(r"^-\s+\[[ x]\]\s+(.+)$", line.strip())
        if match:
            criteria.append(match.group(1))
    return criteria


def load_task(task_id: str) -> dict:
    md = TASKS_DIR / f"{task_id}.md"
    text = md.read_text(encoding="utf-8", errors="replace")
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", text, re.S)
    if not m:
        raise ValueError(f"no frontmatter: {md}")
    body = m.group(2)
    sections = parse_sections(body)
    return {
        "id": task_id,
        "prompt": sections.get("Prompt", "").strip(),
        "expected_behavior": sections.get("Expected Behavior", "").strip(),
        "grading_criteria": extract_grading_criteria(sections.get("Grading Criteria", "")),
        "llm_judge_rubric": sections.get("LLM Judge Rubric", None),
    }


# --- official prompt, copied from dataclaw/utils/grading.py --------------------

def format_grading_criteria(criteria: list[str]) -> str:
    if not criteria:
        return ""
    return "\n".join(f"- {c}" for c in criteria)


def build_judge_prompt(task_prompt: str, expected_behavior: str, agent_final_text: str, rubric: str) -> str:
    return (
        "You are a grading function. Your ONLY job is to output a single JSON object.\n\n"
        "CRITICAL RULES:\n"
        "- Do NOT use any tools (no Read, Write, exec, or any other tool calls)\n"
        "- Do NOT create files or run commands\n"
        "- Do NOT write any prose, explanation, or commentary outside the JSON\n"
        "- Respond with ONLY a JSON object — nothing else\n\n"
        "Be a strict evaluator. Judge the final assistant message against the task and rubric.\n\n"
        "## Task\n"
        f"{task_prompt}\n\n"
        "## Expected Behavior\n"
        f"{expected_behavior}\n\n"
        "## Agent final answer\n"
        f"{agent_final_text}\n\n"
        "## Grading Rubric\n"
        f"{rubric}\n\n"
        "Score each criterion from 0.0 to 1.0.\n\n"
        "Respond with ONLY this JSON structure (no markdown, no code fences, no extra text):\n"
        '{"scores": {"criterion_name": 0.0}, "total": 0.0, "notes": "brief justification"}'
    )


FORMAT_RETRY_SUFFIX = (
    "\n\n---\nYour previous reply was not a valid scoring JSON with a numeric "
    "`total`. Reply with ONLY a single JSON object, no markdown fences, no other "
    "text, exactly this shape:\n"
    '{"scores": {"criterion_name": 0.0}, "total": 0.0, "notes": "brief justification"}\n'
)


def parse_json_from_text(raw: str) -> dict:
    text = (raw or "").strip()
    fence = re.search(r"```(?:json)?\s*(.*?)```", text, re.S)
    if fence:
        text = fence.group(1).strip()
    try:
        obj = json.loads(text)
        return obj if isinstance(obj, dict) else {}
    except json.JSONDecodeError:
        pass
    m = re.search(r"\{.*\}", text, re.S)
    if m:
        try:
            obj = json.loads(m.group(0))
            return obj if isinstance(obj, dict) else {}
        except json.JSONDecodeError:
            return {}
    return {}


def has_total(obj: dict) -> bool:
    total = obj.get("total")
    if isinstance(total, bool):
        return False
    if isinstance(total, (int, float)):
        return True
    if isinstance(total, str):
        try:
            float(total)
            return True
        except ValueError:
            return False
    return False


def call_judge(url: str, key: str, model: str, prompt: str) -> tuple[str, dict]:
    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    r = requests.post(url, headers=headers, timeout=TIMEOUT_SECONDS, json={
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 2000,
        "temperature": 0,
    })
    if r.status_code != 200:
        raise RuntimeError(f"http {r.status_code}: {r.text[:300]}")
    body = r.json()
    msg = body["choices"][0]["message"]
    return (msg.get("content") or ""), (body.get("usage") or {})


def grade_one(task_id: str, url: str, key: str, model: str) -> dict:
    answer_path = OUT / task_id / "answer.txt"
    answer = answer_path.read_text(encoding="utf-8").strip() if answer_path.is_file() else ""
    if not answer:
        return {"id": task_id, "score": None, "error": "empty answer"}

    task = load_task(task_id)
    rubric = task["llm_judge_rubric"] or format_grading_criteria(task["grading_criteria"])
    base_prompt = build_judge_prompt(task["prompt"], task["expected_behavior"], answer, rubric)

    last_err = None
    used_tokens = {"prompt_tokens": 0, "completion_tokens": 0}
    for attempt in range(1, MAX_ATTEMPTS + 1):
        prompt = base_prompt + (FORMAT_RETRY_SUFFIX if attempt > 1 and last_err and last_err.startswith("format") else "")
        try:
            raw, usage = call_judge(url, key, model, prompt)
        except Exception as e:  # noqa: BLE001
            last_err = f"runtime: {e}"
            time.sleep(2 * attempt)
            continue
        used_tokens["prompt_tokens"] += int(usage.get("prompt_tokens") or 0)
        used_tokens["completion_tokens"] += int(usage.get("completion_tokens") or 0)
        obj = parse_json_from_text(raw)
        if has_total(obj):
            total = float(obj["total"])
            return {
                "id": task_id,
                "score": total,
                "scores": obj.get("scores", {}),
                "notes": obj.get("notes", ""),
                "judge_model": model,
                "attempts": attempt,
                "usage": used_tokens,
                "raw": raw[:2000],
            }
        last_err = "format: missing or non-numeric total field"
        time.sleep(1 * attempt)

    return {"id": task_id, "score": None, "error": last_err or "unknown"}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--endpoint", default="commandcode", choices=sorted(ENDPOINTS))
    ap.add_argument("--model", default="deepseek/deepseek-v4.1-flash")
    ap.add_argument("--key-env", default=None)
    ap.add_argument("--task", action="append", default=None)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--parallel", type=int, default=2)
    args = ap.parse_args()

    url, env = ENDPOINTS[args.endpoint]
    key = os.environ.get(args.key_env or env, "")
    if not key:
        print(f"missing key in env {args.key_env or env}", file=sys.stderr)
        return 2

    if args.task:
        ids = args.task
    else:
        ids = sorted(p.parent.name for p in OUT.glob("*/answer.txt"))
    if args.limit:
        ids = ids[: args.limit]

    print(f"grading {len(ids)} tasks | judge={args.model} via {args.endpoint} | parallel={args.parallel}", flush=True)
    results = []
    with ThreadPoolExecutor(max_workers=max(1, args.parallel)) as pool:
        futs = {pool.submit(grade_one, tid, url, key, args.model): tid for tid in ids}
        for fut in as_completed(futs):
            tid = futs[fut]
            try:
                rec = fut.result()
            except Exception as e:  # noqa: BLE001
                rec = {"id": tid, "score": None, "error": f"{type(e).__name__}: {e}"}
            results.append(rec)
            if rec.get("score") is None:
                print(f"[{tid}] FAILED  {rec.get('error')}", flush=True)
            else:
                print(f"[{tid}] official={rec['score']:.2f}  attempts={rec['attempts']}  {(rec.get('notes') or '')[:70]}", flush=True)
            (OUT / tid / "official_score.json").write_text(
                json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")

    scored = [r for r in results if r.get("score") is not None]
    if scored:
        acc = sum(r["score"] for r in scored) / len(scored)
        tin = sum((r.get("usage") or {}).get("prompt_tokens", 0) for r in scored)
        tout = sum((r.get("usage") or {}).get("completion_tokens", 0) for r in scored)
        print(f"\ndone {len(scored)}/{len(results)}  official Acc={acc:.4f}")
        print(f"judge tokens: input {tin:,}  output {tout:,}")
    return 0


if __name__ == "__main__":
    sys.exit(main())