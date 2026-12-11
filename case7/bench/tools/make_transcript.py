"""Render a DSH headless event stream into two human-facing files.

  log/<task_id>.md     the full turn-by-turn transcript (what was sent, what ran, what came back)
  report/<task_id>.md  a one-page summary anyone can read: question, data touched, steps, answer vs gold

Usage:
    python bench/tools/make_transcript.py --all
    python bench/tools/make_transcript.py --task task_013_comprehensive_decision_hard_hard007
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

CASE = Path(__file__).resolve().parents[2]
BENCH = CASE / "bench"
MANIFEST = json.loads((BENCH / "tasks" / "manifest.json").read_text(encoding="utf-8"))
TASKS = {t["id"]: t for t in MANIFEST["tasks"]}


def load_events(task_id: str) -> list[dict]:
    p = BENCH / "logs" / f"{task_id}.jsonl"
    if not p.is_file():
        return []
    out = []
    for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return out


def score_of(task_id: str) -> dict | None:
    """Run facts from run.json, verdict from official_score.json (the benchmark's own judge)."""
    d = BENCH / "output" / task_id
    run_p, off_p = d / "run.json", d / "official_score.json"
    if not run_p.is_file() and not off_p.is_file():
        return None
    rec = json.loads(run_p.read_text(encoding="utf-8")) if run_p.is_file() else {}
    if off_p.is_file():
        off = json.loads(off_p.read_text(encoding="utf-8"))
        rec["score"] = off.get("score")
        rec["grade_route"] = "official-judge"
        rec["judge"] = {"match": off.get("score"), "reason": off.get("notes", "")}
    return rec


def clip(text: str, n: int = 1200) -> str:
    text = str(text)
    return text if len(text) <= n else text[:n] + f"\n…（截断，共 {len(text)} 字符）"


def cmd_of(call: dict) -> str:
    inp = call.get("input") or {}
    for k in ("command", "path", "file_path", "pattern", "query", "name"):
        if inp.get(k):
            return str(inp[k])
    return json.dumps(inp, ensure_ascii=False)[:200]


def render_log(task_id: str, events: list[dict]) -> str:
    task = TASKS.get(task_id, {})
    sc = score_of(task_id)
    lines = [
        f"# {task_id}",
        "",
        f"- 类别：{task.get('category', '?')}",
        f"- 开始：{sc.get('started_at', '?') if sc else '?'}　耗时：{sc.get('elapsed_s', '?') if sc else '?'} 秒",
        f"- 判定：{sc.get('score') if sc else '?'}（{sc.get('grade_route', '?') if sc else '?'}）",
        "",
        "## 1. 下发给 agent 的题目",
        "",
        "```text",
        task.get("prompt", "(manifest 里没有这道题)"),
        "```",
        "",
        "## 2. 逐轮过程",
        "",
    ]
    turn = 1
    step_no = 0
    for ev in events:
        et = ev.get("type")
        if et == "thinking":
            lines.append(f"**思考**：\n\n> " + str(ev.get("text", "")).replace("\n", "\n> ") + "\n")
        elif et == "text":
            lines.append(f"**输出**：{ev.get('text', '')}\n")
        elif et == "tool_call":
            step_no += 1
            lines.append(f"**第 {step_no} 步 · 调用 `{ev.get('tool')}`**：\n\n```\n{clip(cmd_of(ev), 400)}\n```\n")
        elif et == "tool_result":
            body = ev.get("result", "")
            status = ev.get("status", "")
            lines.append(f"**结果**（{status}）：\n\n```\n{clip(body, 900)}\n```\n")
        elif et == "final":
            lines.append("## 3. 最终答案\n\n```text\n" + str(ev.get("text", "")) + "\n```\n")
        elif et == "status" and ev.get("phase") == "turn_end":
            turn += 1
    return "\n".join(lines)


def render_report(task_id: str, events: list[dict]) -> str:
    task = TASKS.get(task_id, {})
    sc = score_of(task_id) or {}
    calls = [e for e in events if e.get("type") == "tool_call"]
    results = [e for e in events if e.get("type") == "tool_result"]
    errs = [r for r in results if re.search(r"Error|denied|grantWrite|unavailable", str(r.get("result", "")))]
    files = sorted({m for c in calls for m in re.findall(r"[\w./-]+\.(?:csv|json|xlsx?|md)", cmd_of(c))})
    tools: dict[str, int] = {}
    for c in calls:
        tools[c.get("tool", "?")] = tools.get(c.get("tool", "?"), 0) + 1

    lines = [
        f"# {task_id} 运行报告",
        "",
        "| 项 | 值 |",
        "|---|---|",
        f"| 类别 | {task.get('category', '?')} |",
        f"| 得分 | **{sc.get('score', '?')}**（判定路径：{sc.get('grade_route', '?')}） |",
        f"| 耗时 | {sc.get('elapsed_s', '?')} 秒 |",
        f"| 工具调用 | {len(calls)} 次（{', '.join(f'{k}×{v}' for k, v in sorted(tools.items())) or '无'}） |",
        f"| 触达数据文件 | {len(files)} 个 |",
        f"| 工具报错 | {len(errs)} 次 |",
        "",
        "## 题目",
        "",
        "```text",
        (task.get("prompt") or "").strip()[:1200],
        "```",
        "",
        "## 答案对照",
        "",
        "| 项 | 值 |",
        "|---|---|",
        f"| 模型答案 | `{clip(sc.get('answer', ''), 160)}` |",
        f"| 金标 | `{clip(json.dumps(sc.get('gold'), ensure_ascii=False), 160)}` |",
        "",
    ]
    if sc.get("judge"):
        lines += ["## judge 判词", "", f"- match={sc['judge'].get('match')}", f"- {sc['judge'].get('reason', '')}", ""]
    if errs:
        lines += ["## 环境错误（优先排查）", ""]
        for e in errs[:5]:
            lines.append("- `" + clip(str(e.get("result", "")).replace("\n", " "), 200) + "`")
        lines.append("")
    if files:
        lines += ["## 触及的数据文件", ""] + [f"- `{f}`" for f in files[:20]] + [""]
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", action="append", default=None)
    ap.add_argument("--all", action="store_true")
    args = ap.parse_args()

    log_dir = BENCH / "log"
    report_dir = BENCH / "report"
    log_dir.mkdir(exist_ok=True)
    report_dir.mkdir(exist_ok=True)

    if args.all:
        ids = sorted({p.stem for p in (BENCH / "logs").glob("*.jsonl")})
    elif args.task:
        ids = args.task
    else:
        ids = sorted({p.parent.name for p in (BENCH / "output").glob("*/official_score.json")})

    made = 0
    for tid in ids:
        events = load_events(tid)
        if not events:
            print(f"skip {tid}: no events")
            continue
        (log_dir / f"{tid}.md").write_text(render_log(tid, events), encoding="utf-8")
        (report_dir / f"{tid}.md").write_text(render_report(tid, events), encoding="utf-8")
        made += 1
        print(f"wrote log+report for {tid}")
    print(f"done: {made} tasks -> {log_dir} , {report_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())