"""Runner for the DataClawBench adapter.

Usage::

    python case7/utils/run.py --task task_001_comprehensive_decision_easy_easy001
    python case7/utils/run.py --limit 2 --judge-model subq-savant-1.4-free

Each run lands under ``case7/utils/runs/<run-id>/<task-id>/`` with ``work/``,
``home/``, ``logs/``, ``artifacts/`` and ``result.json`` next to it. Repeat the
same ``--run-id`` to resume (finished tasks are skipped).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASE = HERE.parent
BASE = CASE.parent / "Baseline"
sys.path.insert(0, str(BASE))
sys.path.insert(0, str(CASE / "Adapter"))

from bench_core import budgets, preflight, scoring  # noqa: E402
from bench_core.patches import DEFAULT_PROVIDER  # noqa: E402
from bench_core.runtime import run_oneshot  # noqa: E402
from dataclaw_adapter import DataClawAdapter, judge_data  # noqa: E402


def run_one(adapter: DataClawAdapter, task, run_root: Path, args) -> dict:
    tdir = run_root / task.id
    tdir.mkdir(parents=True, exist_ok=True)
    result_path = tdir / "result.json"
    if result_path.exists() and args.resume:
        try:
            prev = json.loads(result_path.read_text(encoding="utf-8"))
            st = prev.get("grade", {}).get("status")
            if st == "graded" or (args.no_judge and st == "skipped"):
                return prev
        except Exception:
            pass
    t0 = time.time()
    budget = budgets.resolve_timeout("case7", args.timeout, task_timeout_s=getattr(task, "timeout_seconds", None))
    work = adapter.prepare(task, tdir / "work")
    spec = adapter.spec(task, work, timeout_s=budget.seconds)
    out = run_oneshot(spec, tdir)
    answer = out.final_text
    (tdir / "artifacts" / "answer.txt").write_text(answer, encoding="utf-8")
    grade = {"score": None, "status": "skipped", "detail": "no judge requested"}
    if not args.no_judge:
        if out.error and not answer.strip():
            grade = {"score": None, "status": "error", "detail": f"agent run failed: {out.error}"}
        else:
            grade = judge_data(task.id, answer, args.judge_model, endpoint=args.judge_endpoint)
    rec = {
        "task_id": task.id, "name": task.name, "category": task.category, "level": task.level,
        "run_dir": str(tdir), "session_id": out.session_id, "answer_chars": len(answer),
        "steps": out.steps, "tool_calls": len(out.tool_calls), "usage": out.usage,
        "sandbox": out.extra.get("sandbox"),
        "duration_s": out.duration_s, "run_error": out.error, "work_s": round(time.time() - t0, 1),
        "grade": grade, "timeout_s": budget.seconds, "timeout_source": budget.source,
        "model": DEFAULT_PROVIDER.model, "judge_model": None if args.no_judge else args.judge_model,
        "judge_endpoint": None if args.no_judge else args.judge_endpoint,
        "environment": args.environment,
        "image_offload": out.extra.get("image_offload"), "evidence": out.extra.get("evidence"),
        "audit": out.extra.get("audit"),
    }
    result_path.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    scoring.record_from_outcome(
        run_root, task.id, out, grade, no_grade=args.no_judge,
        timeout_s=budget.seconds, timeout_source=budget.source, model=DEFAULT_PROVIDER.model,
        judge_model=None if args.no_judge else args.judge_model,
        environment=args.environment,
        groups={"category": str(task.category), "level": str(task.level)},
    )
    return rec


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="DataClawBench adapter runner (case7)")
    ap.add_argument("--task", action="append", default=None, help="task id (repeatable)")
    ap.add_argument("--limit", type=int, default=0, help="first N hard tasks from the manifest")
    ap.add_argument("--run-id", default="pilot")
    ap.add_argument("--timeout", type=float, default=None, help=budgets.help_text("case7"))
    ap.add_argument("--no-judge", action="store_true")
    ap.add_argument("--judge-model", default=None, help="default: the unified default model")
    # 2026-12-25 learning 轮：默认 DSH 模型已改为 ZenMux 的 dots-studio/dots3-note-prev，
    # host 侧官方 judge 也使用同一网关/模型（此前默认 opencode 是旧默认模型的网关）。
    ap.add_argument("--judge-endpoint", default="zenmux", choices=["ark", "modelscope", "opencode", "zenmux"])
    ap.add_argument("--parallel", type=int, default=1)
    ap.add_argument("--resume", action="store_true", default=True)
    ap.add_argument("--no-resume", dest="resume", action="store_false")
    args = ap.parse_args(argv)
    try:
        args.environment = preflight.check("case7")
    except preflight.PreflightError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    if not args.judge_model:
        args.judge_model = DEFAULT_PROVIDER.model
    adapter = DataClawAdapter()
    tasks = adapter.tasks(args.task, args.limit)
    if not tasks:
        print("no tasks selected", file=sys.stderr)
        return 2
    run_root = HERE / "runs" / args.run_id
    run_root.mkdir(parents=True, exist_ok=True)
    print(f"[case7] {len(tasks)} task(s), judge={args.judge_model if not args.no_judge else 'off'} -> {run_root}", flush=True)
    results: list[dict] = []
    with ThreadPoolExecutor(max_workers=max(1, args.parallel)) as pool:
        futs = {pool.submit(run_one, adapter, t, run_root, args): t for t in tasks}
        for fut in as_completed(futs):
            t = futs[fut]
            try:
                rec = fut.result()
            except Exception as exc:  # keep other tasks running
                rec = {"task_id": t.id, "grade": {"score": None, "status": "error", "detail": f"{type(exc).__name__}: {exc}"}}
                scoring.upsert_record(run_root, scoring.make_record(
                    t.id, status="infra_error", error=f"{type(exc).__name__}: {exc}",
                    error_kind="runner_exception", model=DEFAULT_PROVIDER.model,
                    judge_model=None if args.no_judge else args.judge_model,
                    environment=args.environment, groups={"category": str(t.category)}))
            results.append(rec)
            g = rec.get("grade", {})
            print(f"  {t.id}: score={g.get('score')} status={g.get('status')} steps={rec.get('steps')} "
                  f"secs={rec.get('duration_s')} {str(g.get('detail') or g.get('notes') or '')[:80]}", flush=True)
    summary = scoring.rebuild_summary(run_root, scope="case7 DataClawBench", expected_total=len(tasks),
                                      extra={"bench": "case7", "judge_model": None if args.no_judge else args.judge_model,
                                             "judge_endpoint": None if args.no_judge else args.judge_endpoint,
                                             "environment": args.environment})
    print("summary:", {k: v for k, v in summary.items() if k != "records"})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
