"""Run the offline hard subset of DataClawBench through DSH headless.

Per task: fresh tmp workspace with only the task's workspace_files, one
`dsh --profile headless --json` call, then grade the final answer:
deterministic comparison first, LLM judge only for the ambiguous rest.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import traceback
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import requests

CASE = Path(__file__).resolve().parents[2]          # ...\case7
BENCH = CASE / "bench"
MANIFEST = BENCH / "tasks" / "manifest.json"
CLI = r"C:\JRTAT\Application\DSH\deepseek-harness\apps\cli\lib\bin.js"
PATCH = BENCH / "patch" / "qwen.patch.yml"
JUDGE_URL = "https://token-plan.maas.qianwenaiapi.com/compatible-mode/v1/chat/completions"
JUDGE_MODEL = "glm-5.3"
JUDGE_KEY_ENV = "QWEN_TOKENPLAN_API_KEY"

NUM_RE = re.compile(r"[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?")


def load_manifest() -> dict:
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def gold_of(task_id: str) -> dict:
    return json.loads((BENCH / "gold" / f"{task_id}.json").read_text(encoding="utf-8"))


def prepare_workspace(task: dict, db_root: Path) -> Path:
    tmp = CASE / "tmp" / task["id"]
    if tmp.exists():
        shutil.rmtree(tmp, ignore_errors=True)
    (tmp / "database").mkdir(parents=True)
    for rel in task["workspace_files"]:
        p = Path(rel)
        if p.parts and p.parts[0] == "database":
            src = db_root / Path(*p.parts[1:])
        else:
            src = db_root / p
        dst = tmp / p
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
    # The sandbox must be able to grant write on this very directory; without
    # WRITE_OWNER every shell call dies with SetNamedSecurityInfoW (Win32 5).
    user = f"{os.environ.get('USERDOMAIN', 'JRTAT')}\\{os.environ.get('USERNAME', 'jrtat')}"
    try:
        subprocess.run(["icacls", str(tmp), "/grant", f"{user}:(OI)(CI)F"],
                       capture_output=True, timeout=120)
    except Exception:  # noqa: BLE001
        pass
    return tmp


def norm_text(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip().casefold()


def decimals_of(x) -> int:
    s = repr(float(x))
    if "e" in s or "E" in s:
        return 6
    return len(s.split(".")[1]) if "." in s else 0


def cmp_num(gold, actual) -> bool:
    d = max(decimals_of(gold), 0)
    tol = 0.5 * (10 ** (-d)) + 1e-9 if d else 0.5 + 1e-9
    return abs(float(actual) - float(gold)) <= tol


def cmp_value(gold, actual) -> bool | None:
    if isinstance(gold, bool):
        return isinstance(actual, bool) and gold == actual
    if isinstance(gold, (int, float)):
        try:
            return cmp_num(gold, actual)
        except (TypeError, ValueError):
            return None
    if isinstance(gold, list):
        if not isinstance(actual, list) or len(actual) != len(gold):
            return None
        results = [cmp_value(g, a) for g, a in zip(gold, actual)]
        if any(r is False for r in results):
            return False
        return True if all(r is True for r in results) else None
    if isinstance(gold, str):
        return norm_text(str(actual)) == norm_text(gold)
    return None


def strip_wrapping(text: str) -> str:
    t = text.strip()
    m = re.match(r"^```[\w-]*\s*\n(.*?)\n```$", t, re.S)
    if m:
        t = m.group(1).strip()
    if t.startswith("`") and t.endswith("`") and len(t) > 2:
        t = t.strip("`").strip()
    return t


def deterministic_grade(gold_ans, out_text: str):
    t = strip_wrapping(out_text)
    if not t:
        return None, "empty"
    try:
        return cmp_value(gold_ans, json.loads(t)), "json"
    except (json.JSONDecodeError, TypeError):
        pass
    if isinstance(gold_ans, list):
        m = re.search(r"\[[^\[\]]*\]", t)
        if m:
            try:
                return cmp_value(gold_ans, json.loads(m.group(0))), "array-regex"
            except json.JSONDecodeError:
                pass
    if isinstance(gold_ans, (int, float)) and not isinstance(gold_ans, bool):
        nums = NUM_RE.findall(t)
        if len(nums) == 1:
            return cmp_num(gold_ans, float(nums[0])), "single-number"
        if len(nums) > 1:
            return None, "multi-number"
    if isinstance(gold_ans, str) and norm_text(t) == norm_text(gold_ans):
        return True, "exact-text"
    return None, "need-judge"


def judge(task: dict, gold: dict, answer: str, timeout: int = 120) -> dict | None:
    key = os.environ.get(JUDGE_KEY_ENV, "")
    if not key:
        return None
    prompt = f"""You are a strict grader. Compare the model answer against the gold answer.

Task:
{task['prompt'][:4000]}

Gold answer (JSON): {json.dumps(gold.get('answer'), ensure_ascii=False)}
Golden notes: {json.dumps(gold.get('milestone'), ensure_ascii=False)[:2000]}

Model answer:
{answer[:2000]}

Rules: numeric values must match the gold value within the decimal places the task asks for;
arrays must match element by element in order; text must match the gold answer's meaning.
A wrong unit, a missing element, or an extra element is a mismatch. Output ONLY JSON:
{{"match": 0 or 1, "reason": "<one short sentence>"}}"""
    try:
        r = requests.post(
            JUDGE_URL,
            headers={
                "Authorization": f"Bearer {key}",
                "Content-Type": "application/json",
            },
            json={"model": JUDGE_MODEL, "messages": [{"role": "user", "content": prompt}], "max_tokens": 800},
            timeout=timeout,
        )
        if r.status_code != 200:
            return {"match": None, "reason": f"judge http {r.status_code}: {r.text[:200]}"}
        content = r.json()["choices"][0]["message"].get("content") or ""
        m = re.search(r"\{.*\}", content, re.S)
        if not m:
            # Truncated or chatty answers still carry the verdict; do not throw them away.
            mm = re.search(r'"match"\s*:\s*([01])', content)
            if mm:
                return {"match": int(mm.group(1)), "reason": "loose parse: " + content[:200]}
            return {"match": None, "reason": "judge unparsable: " + content[:200]}
        obj = json.loads(m.group(0))
        return {"match": int(obj.get("match", 0)), "reason": str(obj.get("reason", ""))[:300]}
    except Exception as e:  # noqa: BLE001
        return {"match": None, "reason": f"judge error: {e}"}


def run_one(task: dict, db_root: Path, timeout: int, do_judge: bool, env: dict) -> dict:
    tid = task["id"]
    out_dir = BENCH / "output" / tid
    out_dir.mkdir(parents=True, exist_ok=True)
    log_dir = BENCH / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)

    t0 = time.time()
    record = {"id": tid, "category": task["category"], "started_at": time.strftime("%Y-%m-%d %H:%M:%S")}
    final_text = ""
    timed_out = False
    try:
        tmp = prepare_workspace(task, db_root)
        record["files_copied"] = sum(1 for _ in (tmp / "database").rglob("*") if _.is_file())

        cmd = ["node", CLI, "--profile", "headless", "--patch", str(PATCH), "--json", task["prompt"]]
        events_path = log_dir / f"{tid}.jsonl"
        err_path = log_dir / f"{tid}.stderr.txt"
        lines: list[str] = []
        with open(events_path, "w", encoding="utf-8") as evf, open(err_path, "w", encoding="utf-8") as erf:
            proc = subprocess.Popen(
                cmd, cwd=str(tmp), stdout=subprocess.PIPE, stderr=erf,
                text=True, encoding="utf-8", errors="replace", env=env, bufsize=1,
            )

            def _pump() -> None:
                assert proc.stdout is not None
                for line in proc.stdout:
                    lines.append(line)
                    evf.write(line)
                    evf.flush()

            reader = threading.Thread(target=_pump, daemon=True)
            reader.start()
            try:
                proc.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                timed_out = True
                try:
                    subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], capture_output=True, timeout=90)
                except subprocess.TimeoutExpired:
                    pass
                try:
                    proc.wait(timeout=30)
                except subprocess.TimeoutExpired:
                    proc.kill()
            reader.join(timeout=15)

        record["exit_code"] = proc.returncode
        record["timed_out"] = timed_out
        record["elapsed_s"] = round(time.time() - t0, 1)

        for line in lines:
            try:
                ev = json.loads(line.strip())
            except json.JSONDecodeError:
                continue
            if ev.get("type") == "final":
                final_text = ev.get("text", "") or ""
    except Exception as e:  # noqa: BLE001
        record["error"] = f"{type(e).__name__}: {e}"
        record["traceback"] = traceback.format_exc()[-2000:]
        record["elapsed_s"] = round(time.time() - t0, 1)
        final_text = ""

    (out_dir / "answer.txt").write_text(final_text, encoding="utf-8")
    record["answer"] = final_text[:500]

    gold = gold_of(tid)
    gold_ans = gold.get("answer")
    record["gold"] = gold_ans
    det, how = deterministic_grade(gold_ans, final_text) if final_text else (None, "empty")
    record["deterministic"] = det
    record["grade_route"] = how

    if det is not None:
        record["score"] = 1.0 if det else 0.0
        record["judge"] = None
    elif do_judge and final_text:
        j = judge(task, gold, final_text)
        record["judge"] = j
        if j and j.get("match") in (0, 1):
            record["score"] = float(j["match"])
        else:
            record["score"] = 0.0
            record["score_note"] = "judge unavailable -> counted 0"
    else:
        record["judge"] = None
        record["score"] = 0.0
        record["score_note"] = "unparsable, judge disabled"

    (out_dir / "score.json").write_text(json.dumps(record, ensure_ascii=False, indent=1), encoding="utf-8")
    return record


def describe_patch(path: Path) -> dict:
    """Best-effort: pull provider/model out of a profile patch (no keys involved)."""
    info: dict = {"patch": path.name}
    try:
        import yaml

        doc = yaml.safe_load(path.read_text(encoding="utf-8")) or []
        for item in doc:
            if not isinstance(item, dict):
                continue
            iid = item.get("id")
            cfg = item.get("config") or {}
            if iid == "llm-pi-ai":
                providers = cfg.get("providers") or {}
                if providers:
                    name, pcfg = next(iter(providers.items()))
                    info["provider"] = name
                    info["base_url"] = pcfg.get("baseURL")
                    models = pcfg.get("models") or []
                    if models:
                        info["model"] = models[0].get("id")
            elif iid == "agent-default-model":
                info["provider"] = cfg.get("provider") or info.get("provider")
                info["model"] = cfg.get("model") or info.get("model")
    except Exception as e:  # noqa: BLE001
        info["patch_error"] = f"{type(e).__name__}: {e}"
    return info


def write_run_meta(args, patch_path: Path, use_judge: bool, n_tasks: int) -> None:
    """Append this invocation to state/run-meta.json so RESULTS can describe the run."""
    meta_path = BENCH / "state" / "run-meta.json"
    meta_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.is_file() else {}
    except json.JSONDecodeError:
        meta = {}
    inv = {
        "at": time.strftime("%Y-%m-%d %H:%M:%S"),
        **describe_patch(patch_path),
        "judge": {
            "enabled": use_judge,
            "model": JUDGE_MODEL if use_judge else None,
            "url": JUDGE_URL if use_judge else None,
            "key_env": JUDGE_KEY_ENV if use_judge else None,
        },
        "parallel": args.parallel,
        "timeout": args.timeout,
        "n_tasks": n_tasks,
    }
    meta.setdefault("invocations", []).append(inv)
    meta["cli"] = CLI
    meta["python"] = sys.version.split()[0]
    meta["updated_at"] = inv["at"]
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", action="append", default=None, help="task id(s) or 1-based index")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--parallel", type=int, default=3)
    ap.add_argument("--timeout", type=int, default=1200)
    ap.add_argument("--no-judge", action="store_true")
    ap.add_argument("--resume", action="store_true", help="skip tasks that already have score.json")
    ap.add_argument("--patch", default="qwen.patch.yml", help="patch file under bench/patch (qwen.patch.yml | ark.patch.yml)")
    ap.add_argument("--judge-url", default=None, help="override judge endpoint")
    ap.add_argument("--judge-model", default=None, help="override judge model")
    ap.add_argument("--judge-key-env", default=None, help="env var holding the judge key")
    args = ap.parse_args()

    m = load_manifest()
    tasks = m["tasks"]
    db_root = Path(m["database_dir"])
    if not db_root.is_dir():
        raise SystemExit(f"database dir missing: {db_root}")

    if args.task:
        picked = []
        for want in args.task:
            hit = [t for t in tasks if t["id"] == want]
            if not hit and want.isdigit() and 1 <= int(want) <= len(tasks):
                hit = [tasks[int(want) - 1]]
            if not hit:
                raise SystemExit(f"unknown task: {want}")
            picked.append(hit[0])
        tasks = picked
    if args.limit:
        tasks = tasks[: args.limit]
    if args.resume:
        tasks = [t for t in tasks if not (BENCH / "output" / t["id"] / "score.json").is_file()]

    env = dict(os.environ)
    env["DSH_TELEMETRY_MODE"] = "DISABLED"
    key_envs = ("QWEN_TOKENPLAN_API_KEY", "ARK_PLAN_API_KEY", "OPENCODE_API_KEY")
    if not any(env.get(k) for k in key_envs):
        print(f"no API key in env ({' / '.join(key_envs)})", file=sys.stderr)
        return 2
    global PATCH, JUDGE_URL, JUDGE_MODEL, JUDGE_KEY_ENV
    PATCH = BENCH / "patch" / args.patch
    if args.judge_url:
        JUDGE_URL = args.judge_url
    if args.judge_model:
        JUDGE_MODEL = args.judge_model
    if args.judge_key_env:
        JUDGE_KEY_ENV = args.judge_key_env
    if not PATCH.is_file():
        print(f"patch not found: {PATCH}", file=sys.stderr)
        return 2

    use_judge = (not args.no_judge) and bool(args.judge_model)
    if not use_judge:
        print(
            "WARNING: judge disabled -- tasks the deterministic grader cannot decide are "
            "recorded as score 0 (grade_route=need-judge), not judged wrong.",
            file=sys.stderr,
            flush=True,
        )
    write_run_meta(args, PATCH, use_judge, len(tasks))
    print(f"tasks={len(tasks)} parallel={args.parallel} timeout={args.timeout}s judge={use_judge}", flush=True)
    results = []
    with ThreadPoolExecutor(max_workers=max(1, args.parallel)) as pool:
        futs = {pool.submit(run_one, t, db_root, args.timeout, use_judge, env): t for t in tasks}
        for fut in as_completed(futs):
            t = futs[fut]
            try:
                rec = fut.result()
            except Exception as e:  # noqa: BLE001
                rec = {"id": t["id"], "error": f"unhandled {e}"}
            results.append(rec)
            print(f"[{rec.get('id')}] score={rec.get('score')} route={rec.get('grade_route')} "
                  f"elapsed={rec.get('elapsed_s')}s answer={str(rec.get('answer'))[:60]!r}", flush=True)

    state = BENCH / "state" / "progress.json"
    prev = json.loads(state.read_text(encoding="utf-8")) if state.is_file() else {}
    for r in results:
        if "score" in r:
            prev[r["id"]] = {"score": r["score"], "route": r.get("grade_route"),
                             "answer": str(r.get("answer"))[:200], "elapsed_s": r.get("elapsed_s")}
    state.write_text(json.dumps(prev, ensure_ascii=False, indent=1), encoding="utf-8")

    got = [r for r in results if r.get("score") is not None]
    print(f"done {len(got)}/{len(results)}  acc={sum(r['score'] for r in got)/len(got):.4f}" if got else "no scored tasks")

    # Human-facing artefacts: bench/log/<task>.md and bench/report/<task>.md
    try:
        tr = subprocess.run([sys.executable, str(BENCH / "tools" / "make_transcript.py"), "--all"],
                            capture_output=True, text=True, encoding="utf-8", timeout=900)
        if tr.returncode == 0:
            print("transcripts refreshed (bench/log, bench/report)")
        else:
            print("transcript refresh FAILED:", (tr.stderr or tr.stdout)[:600], file=sys.stderr)
    except Exception as e:  # noqa: BLE001
        print(f"transcript refresh failed: {e}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())