"""Runner for the DownUnderCTF OSINT adapter (case5).

Usage::

    python Benchmarks/case5/utils/run.py --list
    python Benchmarks/case5/utils/run.py --task ductf2021-apartment-views --run-id smoke --timeout 3600
    python Benchmarks/case5/utils/run.py --year 2024 --ready-only --limit 3 --run-id pilot

Task outputs: ``Benchmarks/case5/utils/runs/<run-id>/<task-id>/`` with
``work/`` (problem statement + official handouts only), ``home/``, ``logs/``,
``artifacts/`` and ``result.json``.  Resume is the default: finished
graded/manual tasks in an existing run-id are skipped unless ``--force``.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASE = HERE.parent
BASE = CASE.parent / "Baseline"
sys.path.insert(0, str(BASE))
sys.path.insert(0, str(CASE / "Adapter"))

from bench_core import budgets, preflight, scoring  # noqa: E402
from bench_core.patches import DEFAULT_PROVIDER  # noqa: E402
from bench_core.runtime import run_oneshot  # noqa: E402
from bench_core.osint import OsintToolbox  # noqa: E402
from ductf_adapter import DownUnderCTFAdapter  # noqa: E402

BENCH = "case5"


def run_one(adapter: DownUnderCTFAdapter, task, run_root: Path, args) -> dict:
    tdir = run_root / task.task_id
    tdir.mkdir(parents=True, exist_ok=True)
    result_path = tdir / "result.json"
    if result_path.exists() and not args.force:
        try:
            prev = json.loads(result_path.read_text(encoding="utf-8"))
            st = (prev.get("grade") or {}).get("status")
            if st in ("graded", "manual_unscored"):
                return prev
        except Exception:
            pass
    t0 = time.time()
    work = adapter.prepare(task, tdir / "work")
    rec: dict = {"task_id": task.task_id, "bench": BENCH, "name": task.name, "year": task.year,
                 "category": task.category, "run_dir": str(tdir), "status": "error",
                 "manifest_status": task.status, "ground_truth_mode": task.gt_mode,
                 "model": DEFAULT_PROVIDER.model, "timeout_s": args.timeout,
                 "timeout_source": args.timeout_source, "environment": args.environment}
    tb: OsintToolbox | None = None
    out = None
    try:
        tb = OsintToolbox(work, browser=not args.no_browser, ytdlp=not args.no_ytdlp,
                          docling=not args.no_docling, asr=not args.no_asr)
        specs = tb.tool_specs()
        rec["tools"] = [s.name for s in specs]
        spec = adapter.make_spec(task, work, specs, timeout_s=args.timeout)
        out = run_oneshot(spec, tdir, timeout_s=args.timeout, container=args.container)
        grade = adapter.grade(task, tb.submissions, out.final_text)
        rec.update({
            "status": "ok", "session_id": out.session_id, "exit_code": out.exit_code,
            "run_error": out.error, "timed_out": out.timed_out, "steps": out.steps,
            "usage": out.usage, "duration_s": out.duration_s, "sandbox": out.extra.get("sandbox"),
            "bridge_tool_count": len(out.extra.get("bridge_tools") or []),
            "tool_calls": [c.as_dict() for c in out.tool_calls],
            "submissions": list(tb.submissions),
            "grade": grade, "wall_s": round(time.time() - t0, 1), "final_text": out.final_text,
            "evidence": out.extra.get("evidence"), "image_offload": out.extra.get("image_offload"),
        })
        (tdir / "artifacts").mkdir(parents=True, exist_ok=True)
        (tdir / "artifacts" / "answer.txt").write_text(out.final_text or "", encoding="utf-8")
    except Exception as exc:
        rec["error"] = f"{type(exc).__name__}: {exc}"
        rec["traceback"] = traceback.format_exc()[-3000:]
        rec["grade"] = {"score": None, "status": "error", "detail": rec["error"]}
    finally:
        if tb is not None:
            try:
                tb.close()
            except Exception as exc:
                rec["toolbox_close_error"] = f"{type(exc).__name__}: {exc}"
    result_path.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    if out is not None and rec.get("status") == "ok":
        scoring.record_from_outcome(
            run_root, task.task_id, out, rec.get("grade") or {},
            timeout_s=args.timeout, timeout_source=args.timeout_source,
            model=DEFAULT_PROVIDER.model, environment=args.environment,
            groups={"category": str(task.category), "mode": str(task.gt_mode)},
        )
    else:
        err = rec.get("error") or (rec.get("grade") or {}).get("detail")
        scoring.upsert_record(run_root, scoring.make_record(
            task.task_id, status="infra_error", error=err, error_kind="runner_exception",
            timeout_s=args.timeout, timeout_source=args.timeout_source,
            model=DEFAULT_PROVIDER.model, environment=args.environment,
            groups={"category": str(task.category), "mode": str(task.gt_mode)}))
    return rec


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="DownUnderCTF OSINT adapter runner (case5)")
    ap.add_argument("--task", action="append", default=None, help="task id (repeatable)")
    ap.add_argument("--year", type=int, action="append", default=None, help="filter by event year (repeatable)")
    ap.add_argument("--limit", type=int, default=0, help="first N selected tasks")
    ap.add_argument("--mode", action="append", choices=["flag", "coordinates", "manual"], default=None)
    ap.add_argument("--ready-only", action="store_true", help="only manifest status == ready")
    ap.add_argument("--include-manual", action="store_true", help="include manual/unscored tasks")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--run-id", default="pilot")
    ap.add_argument("--timeout", type=float, default=None, help=budgets.help_text("case5"))
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--container", action="store_true", help="run DSH in Docker sandbox (bridge tools remain on host)")
    ap.add_argument("--no-browser", action="store_true")
    ap.add_argument("--no-ytdlp", action="store_true")
    ap.add_argument("--no-docling", action="store_true")
    ap.add_argument("--no-asr", action="store_true")
    ap.add_argument("--parallel", type=int, default=1)
    args = ap.parse_args(argv)
    try:
        args.environment = preflight.check("case5")
    except preflight.PreflightError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    budget = budgets.resolve_timeout("case5", args.timeout)
    args.timeout, args.timeout_source = budget.seconds, budget.source

    adapter = DownUnderCTFAdapter()
    if args.list:
        from bench_core.osint import print_listing
        print_listing(adapter, include_manual=args.include_manual)
        return 0
    tasks = adapter.tasks(args.task, args.year, args.limit, include_manual=args.include_manual, modes=args.mode,
                          ready_only=args.ready_only)
    if not tasks:
        print("no tasks selected", file=sys.stderr)
        return 2
    run_root = HERE / "runs" / args.run_id
    run_root.mkdir(parents=True, exist_ok=True)
    print(f"[{BENCH}] {len(tasks)} task(s) -> {run_root}", flush=True)
    results: list[dict] = []
    if args.parallel and args.parallel > 1:
        from concurrent.futures import ThreadPoolExecutor, as_completed
        with ThreadPoolExecutor(max_workers=args.parallel) as pool:
            futs = {pool.submit(run_one, adapter, t, run_root, args): t for t in tasks}
            for fut in as_completed(futs):
                t = futs[fut]
                try:
                    rec = fut.result()
                except Exception as exc:
                    rec = {"task_id": t.task_id, "grade": {"score": None, "status": "error",
                                                            "detail": f"{type(exc).__name__}: {exc}"}}
                    scoring.upsert_record(run_root, scoring.make_record(
                        t.task_id, status="infra_error", error=f"{type(exc).__name__}: {exc}",
                        error_kind="runner_exception", timeout_s=args.timeout,
                        timeout_source=args.timeout_source, model=DEFAULT_PROVIDER.model,
                        environment=args.environment))
                results.append(rec)
                _print_row(rec)
    else:
        for t in tasks:
            rec = run_one(adapter, t, run_root, args)
            results.append(rec)
            _print_row(rec)
    summary = scoring.rebuild_summary(
        run_root, scope=f"{BENCH} OSINT", expected_total=len(tasks),
        extra={"bench": BENCH, "competition": adapter.manifest.get("competition"),
               "timeout_s": args.timeout, "timeout_source": args.timeout_source,
               "environment": args.environment},
    )
    print("summary:", {k: v for k, v in summary.items() if k != "records"})
    return 0


def _print_row(rec: dict) -> None:
    g = rec.get("grade") or {}
    print(f"  {rec.get('task_id')}: score={g.get('score')} status={g.get('status', rec.get('status'))} "
          f"steps={rec.get('steps')} secs={rec.get('duration_s')} calls={len(rec.get('tool_calls', []))} "
          f"err={rec.get('run_error') or rec.get('error') or g.get('detail') or g.get('reason')}", flush=True)


if __name__ == "__main__":
    raise SystemExit(main())
