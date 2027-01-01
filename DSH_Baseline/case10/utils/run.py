"""SMMBench adapter runner (case10).

    python case10/utils/run.py --cluster cluster_1 --qid QA_sample_6c1c0950 --run-id pilot --timeout 300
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
from smmbench_adapter import SMMBenchAdapter  # noqa: E402


def run_one(adapter: SMMBenchAdapter, cluster: str, qid: str, run_root: Path, args) -> dict:
    item = adapter.item(cluster, qid)
    rec = {"cluster": cluster, "qid": qid, "category": item.get("category")}
    t0 = time.time()
    if args.categories and rec["category"] not in args.categories:
        rec.update({"status": "skipped", "reason": "category filter"})
        return rec
    # Item ids collide across clusters; keep the cluster in the path.
    tdir = run_root / cluster / qid
    tdir.mkdir(parents=True, exist_ok=True)
    work = tdir / "work"
    prep = adapter.prepare(cluster, item, work, with_images=not args.no_images, max_images=args.max_images)
    spec = adapter.spec(cluster, item, work, with_images=not args.no_images, timeout_s=args.timeout)
    out = run_oneshot(spec, tdir)
    raw = out.final_text or ""
    (tdir / "artifacts" / "answer.txt").write_text(raw, encoding="utf-8")
    grade = adapter.check(item, raw)
    rec.update({"run_dir": str(tdir), "session_id": out.session_id, "exit_code": out.exit_code, "run_error": out.error,
                "steps": out.steps, "usage": out.usage, "duration_s": out.duration_s, "final_text": raw[:3000],
                "sandbox": out.extra.get("sandbox"),
                "prepared": prep, "grade": grade, "wall_s": round(time.time() - t0, 1),
                "model": DEFAULT_PROVIDER.model, "timeout_s": args.timeout,
                "timeout_source": args.timeout_source, "environment": args.environment,
                "image_offload": out.extra.get("image_offload"), "evidence": out.extra.get("evidence"),
                "audit": out.extra.get("audit")})
    (tdir / "result.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    scoring.record_from_outcome(
        run_root, f"{cluster}/{qid}", out, grade, timeout_s=args.timeout,
        timeout_source=args.timeout_source, model=DEFAULT_PROVIDER.model,
        environment=args.environment, sandbox=out.extra.get("sandbox"),
        image_offload=out.extra.get("image_offload"), evidence=out.extra.get("evidence"),
        groups={"cluster": cluster, "category": str(rec.get("category"))},
    )
    return rec


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="SMMBench adapter runner (case10)")
    ap.add_argument("--cluster", default="cluster_1")
    ap.add_argument("--qid", action="append", default=None)
    ap.add_argument("--categories", nargs="*", default=None)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--no-images", action="store_true")
    ap.add_argument("--max-images", type=int, default=0)
    ap.add_argument("--timeout", type=float, default=None, help=budgets.help_text("case10"))
    ap.add_argument("--run-id", default="pilot")
    args = ap.parse_args(argv)
    try:
        args.environment = preflight.check("case10")
    except preflight.PreflightError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    budget = budgets.resolve_timeout("case10", args.timeout)
    args.timeout, args.timeout_source = budget.seconds, budget.source
    adapter = SMMBenchAdapter()
    items = adapter.qa(args.cluster)
    if args.qid:
        items = [it for it in items if it["id"] in args.qid]
    if args.categories:
        items = [it for it in items if it.get("category") in args.categories]
    if args.limit:
        items = items[: args.limit]
    run_root = HERE / "runs" / args.run_id
    run_root.mkdir(parents=True, exist_ok=True)
    results = []
    for it in items:
        try:
            rec = run_one(adapter, args.cluster, it["id"], run_root, args)
        except Exception as exc:
            rec = {"cluster": args.cluster, "qid": it["id"], "category": it.get("category"),
                   "run_error": f"{type(exc).__name__}: {exc}",
                   "grade": {"score": None, "status": "error"}}
            scoring.upsert_record(run_root, scoring.make_record(
                f"{args.cluster}/{it['id']}", status="infra_error",
                error=rec["run_error"], error_kind="runner_exception", timeout_s=args.timeout,
                timeout_source=args.timeout_source, model=DEFAULT_PROVIDER.model,
                environment=args.environment,
                groups={"cluster": args.cluster, "category": str(it.get("category"))}))
        results.append(rec)
        g = rec.get("grade", {})
        print(f"  [{args.cluster}/{it['id']}] cat={rec.get('category')} passed={g.get('passed')} "
              f"steps={rec.get('steps')} secs={rec.get('duration_s')} err={rec.get('run_error')} "
              f"answer={str(rec.get('final_text',''))[:70]!r}", flush=True)
    summary = scoring.rebuild_summary(run_root, scope="case10 SMMBench", expected_total=len(items),
                                      extra={"bench": "case10", "timeout_s": args.timeout,
                                             "timeout_source": args.timeout_source,
                                             "environment": args.environment})
    print("summary:", {k: v for k, v in summary.items() if k != "records"})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
