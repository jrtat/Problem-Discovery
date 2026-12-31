"""Run the offline hard subset of DataClawBench through DSH headless.

Per task: fresh tmp workspace with only the task's workspace_files, one
`dsh --profile headless --json` call, and the final answer saved next to the
event stream. This script does NOT judge anything: grading is done afterwards
by `grade_official.py`, which reproduces the benchmark's own LLM-judge prompt.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import threading
import time
import traceback
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

CASE = Path(__file__).resolve().parents[2]          # ...\case7
BENCH = CASE / "bench"
MANIFEST = BENCH / "tasks" / "manifest.json"
CLI = r"C:\JRTAT\Application\DSH\deepseek-harness\apps\cli\lib\bin.js"
PATCH = BENCH / "patch" / "qwen.patch.yml"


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


def run_one(task: dict, db_root: Path, timeout: int, env: dict) -> dict:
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
    record["gold"] = gold_of(tid).get("answer")

    # No verdict here: grade_official.py judges the saved answer with the
    # benchmark's own prompt and writes official_score.json.
    (out_dir / "run.json").write_text(json.dumps(record, ensure_ascii=False, indent=1), encoding="utf-8")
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


def write_run_meta(args, patch_path: Path, n_tasks: int) -> None:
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
        # Judging is not part of this script: run grade_official.py afterwards.
        "judge": {"enabled": False, "by": "grade_official.py"},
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
    ap.add_argument("--resume", action="store_true", help="skip tasks that already have run.json")
    ap.add_argument("--patch", default="qwen.patch.yml", help="patch file under bench/patch (qwen.patch.yml | ark.patch.yml)")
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
        tasks = [t for t in tasks if not (BENCH / "output" / t["id"] / "run.json").is_file()]

    env = dict(os.environ)
    env["DSH_TELEMETRY_MODE"] = "DISABLED"
    key_envs = ("QWEN_TOKENPLAN_API_KEY", "ARK_PLAN_API_KEY", "OPENCODE_API_KEY")
    if not any(env.get(k) for k in key_envs):
        print(f"no API key in env ({' / '.join(key_envs)})", file=sys.stderr)
        return 2
    global PATCH
    PATCH = BENCH / "patch" / args.patch
    if not PATCH.is_file():
        print(f"patch not found: {PATCH}", file=sys.stderr)
        return 2

    write_run_meta(args, PATCH, len(tasks))
    print(f"tasks={len(tasks)} parallel={args.parallel} timeout={args.timeout}s "
          f"patch={PATCH.name} (no judging; run grade_official.py afterwards)", flush=True)
    results = []
    with ThreadPoolExecutor(max_workers=max(1, args.parallel)) as pool:
        futs = {pool.submit(run_one, t, db_root, args.timeout, env): t for t in tasks}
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
