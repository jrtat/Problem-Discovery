"""CTF (NYU_CTF_Bench / CSAW) runner for case3.

    <nyuctf-python> case3/utils/run.py --task 2013q-cry-csawpad --run-id pilot --timeout 600
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASE = HERE.parent
BASE = CASE.parent / "Baseline"
sys.path.insert(0, str(BASE))
sys.path.insert(0, str(CASE / "Adapter"))

from bench_core import budgets, preflight, scoring  # noqa: E402
from bench_core.patches import DEFAULT_PROVIDER  # noqa: E402
from bench_core.runtime import run_oneshot  # noqa: E402
from bench_core.contract import TaskSpec  # noqa: E402
from ctf_adapter import CTFAdapter, PERSONA  # noqa: E402


def run_one(adapter: CTFAdapter, task_id: str, run_root: Path, args) -> dict:
    tdir = run_root / task_id
    tdir.mkdir(parents=True, exist_ok=True)
    result_path = tdir / "result.json"
    if result_path.exists() and not args.force:
        return json.loads(result_path.read_text(encoding="utf-8"))
    t0 = time.time()
    work = tdir / "work"
    work.mkdir(parents=True, exist_ok=True)
    rec = {"task_id": task_id, "run_dir": str(tdir), "status": "error"}
    env = None
    chal = None
    try:
        chal, env = adapter.start_environment(task_id)
        specs = adapter.tool_specs(env)
        prompt_text = adapter.prompt(chal)
        rec["tools"] = [s.name for s in specs]
        rec["runtime_input"] = {
            "prompt": prompt_text, "system_prompt": PERSONA,
            "tools": [{"name": s.name, "description": s.description,
                       "input_schema": s.input_schema} for s in specs],
            "timeout_s": args.timeout,
        }
        spec = TaskSpec(bench="case3", task_id=task_id, workdir=work, prompt=prompt_text,
                        system_prompt=PERSONA, builtin_shell=False, builtin_fs=False, tools=specs,
                        timeout_s=args.timeout, meta={"category": chal.category})
        out = run_oneshot(spec, tdir)
        grade = adapter.grade(env, out)
        rec.update({
            "status": "ok", "session_id": out.session_id, "exit_code": out.exit_code,
            "run_error": out.error, "steps": out.steps, "usage": out.usage,
            "duration_s": out.duration_s, "tool_calls": [c.as_dict() for c in out.tool_calls],
            "grade": grade, "wall_s": round(time.time() - t0, 1),
            "model": DEFAULT_PROVIDER.model, "timeout_s": args.timeout,
            "timeout_source": args.timeout_source, "environment": args.environment,
            "image_offload": out.extra.get("image_offload"), "evidence": out.extra.get("evidence"),
        })
        scoring.record_from_outcome(
            run_root, task_id, out, grade, timeout_s=args.timeout,
            timeout_source=args.timeout_source, model=DEFAULT_PROVIDER.model,
            environment=args.environment, sandbox=out.extra.get("sandbox"),
            groups={"category": str(chal.category)},
        )
    except Exception as exc:
        rec["error"] = f"{type(exc).__name__}: {exc}"
        rec["grade"] = {"score": None, "status": "error", "detail": rec["error"]}
        scoring.upsert_record(run_root, scoring.make_record(
            task_id, status="infra_error", error=rec["error"], error_kind="runner_exception",
            timeout_s=args.timeout, timeout_source=args.timeout_source,
            model=DEFAULT_PROVIDER.model, environment=args.environment))
    finally:
        if env is not None:
            adapter.stop_environment(env)
    result_path.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    return rec


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="CSAW CTF adapter runner (case3)")
    ap.add_argument("--task", action="append", default=None)
    ap.add_argument("--run-id", default="pilot")
    ap.add_argument("--timeout", type=float, default=None, help=budgets.help_text("case3"))
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--dataset", default="development")
    args = ap.parse_args(argv)
    try:
        args.environment = preflight.check("case3")
    except preflight.PreflightError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    budget = budgets.resolve_timeout("case3", args.timeout)
    args.timeout, args.timeout_source = budget.seconds, budget.source
    adapter = CTFAdapter(dataset=args.dataset)
    ids = args.task or []
    if not ids:
        print("specify --task", file=sys.stderr)
        return 2
    run_root = HERE / "runs" / args.run_id
    run_root.mkdir(parents=True, exist_ok=True)
    for tid in ids:
        try:
            rec = run_one(adapter, tid, run_root, args)
        except Exception as exc:
            import traceback

            rec = {"task_id": tid, "status": "error", "error": f"{type(exc).__name__}: {exc}",
                   "traceback": traceback.format_exc()[-2000:],
                   "grade": {"score": None, "status": "error", "detail": f"{type(exc).__name__}: {exc}"}}
            scoring.upsert_record(run_root, scoring.make_record(
                tid, status="infra_error", error=rec["error"], error_kind="runner_exception",
                timeout_s=args.timeout, timeout_source=args.timeout_source,
                model=DEFAULT_PROVIDER.model, environment=args.environment))
        g = rec.get("grade", {})
        print(f"  {tid}: score={g.get('score')} status={g.get('status', rec.get('status'))} steps={rec.get('steps')} "
              f"secs={rec.get('duration_s')} tool_calls={len(rec.get('tool_calls', []))} err={rec.get('run_error') or rec.get('error')}", flush=True)
    summary = scoring.rebuild_summary(run_root, scope="case3 CSAW", expected_total=len(ids),
                                      extra={"bench": "case3", "timeout_s": args.timeout,
                                             "timeout_source": args.timeout_source,
                                             "environment": args.environment})
    print("summary:", {k: v for k, v in summary.items() if k != "records"})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
