"""AgenticDataBench adapter runner (case12).

Examples::

    # list the public DevSet tasks / counts
    python case12/utils/run.py --list

    # smoke a few tasks from small domains
    python case12/utils/run.py --task agriculture_02 --task energy_01 --run-id smoke --timeout 1200

    # run all public DevSet tasks (resume skips already graded tasks)
    python case12/utils/run.py --run-id full --timeout 3600
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASE = HERE.parent
BASE = CASE.parent / "Baseline"
sys.path.insert(0, str(BASE))
sys.path.insert(0, str(CASE / "Adapter"))

from bench_core import budgets, preflight, scoring  # noqa: E402
from bench_core.patches import DEFAULT_PROVIDER  # noqa: E402
from bench_core.runtime import run_oneshot  # noqa: E402
from agenticdata_adapter import AgenticDataAdapter  # noqa: E402

DEFAULT_IMAGE = "dsh-bench-sandbox-agenticdata:0.3.1-rc.1"
DOCKERFILE = HERE / "sandbox.Dockerfile"


def _image_exists(image: str) -> bool:
    p = subprocess.run(["docker", "image", "inspect", image],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.returncode == 0


def ensure_sandbox_image(no_build: bool = False) -> str:
    image = os.environ.get("AGENTICDATA_SANDBOX_IMAGE") or DEFAULT_IMAGE
    if _image_exists(image):
        return image
    if no_build:
        raise RuntimeError(
            f"Docker image {image} is missing; build it with: "
            f"docker build -t {image} -f {DOCKERFILE} {HERE}"
        )
    print(f"[case12] building sandbox image {image} ...", flush=True)
    proc = subprocess.run(["docker", "build", "-t", image, "-f", str(DOCKERFILE), str(HERE)],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        raise RuntimeError("docker build failed:\n" + (proc.stderr or proc.stdout)[-3000:])
    return image


def apply_image_override(image: str) -> None:
    """Point the shared bench_core kernel at case12's derived sandbox image.

    This is a process-local attribute override in the case12 runner; it does not
    modify the shared baseline files or the other cases' image tag.
    """
    import bench_core.container as container_mod
    import bench_core.runtime as runtime_mod

    container_mod.IMAGE = image
    runtime_mod.CONTAINER_IMAGE = image


def run_one(adapter: AgenticDataAdapter, task_id: str, run_root: Path, args) -> dict:
    item = adapter.task(task_id)
    tdir = run_root / task_id
    tdir.mkdir(parents=True, exist_ok=True)
    result_path = tdir / "result.json"
    if not args.force and result_path.exists():
        try:
            prev = json.loads(result_path.read_text(encoding="utf-8"))
        except Exception:
            prev = None
        if (prev and prev.get("exit_code") == 0 and not prev.get("timed_out")
                and prev.get("grade", {}).get("status") == "graded"):
            return prev
    t0 = time.time()
    work = adapter.prepare(task_id, tdir / "work")
    spec = adapter.spec(task_id, work, timeout_s=args.timeout)
    out = run_oneshot(spec, tdir)
    final_text = out.final_text or ""
    eval_root = tdir / "eval_root"
    eval_dir = eval_root / task_id
    deliver = adapter.collect(task_id, work, final_text, dest_dir=eval_dir)
    adapter.write_result_json(eval_dir, task_id, out, final_text, deliver)
    grade = {"score": None, "status": "not_graded"}
    if not args.no_grade:
        try:
            grade = adapter.grade(task_id, eval_root, tdir / "eval_results")
        except Exception as exc:
            grade = {"score": None, "status": "error",
                     "detail": f"{type(exc).__name__}: {exc}"}
    rec = {
        "task_id": task_id,
        "domain": item.get("domain"),
        "domain_group": adapter.domain_group(item),
        "outputs": adapter.output_names(task_id),
        "run_dir": str(tdir),
        "session_id": out.session_id,
        "exit_code": out.exit_code,
        "run_error": out.error,
        "timed_out": bool(out.timed_out),
        "steps": out.steps,
        "usage": out.usage,
        "duration_s": out.duration_s,
        "tool_calls": len(out.tool_calls),
        "final_text": final_text[:3000],
        "deliverable": deliver,
        "grade": grade,
        "wall_s": round(time.time() - t0, 1),
        "sandbox": out.extra.get("sandbox"),
        "model_calls": out.extra.get("model_calls"),
        "provider": _provider_info(),
        "timeout_s": args.timeout, "timeout_source": args.timeout_source,
        "environment": args.environment,
        "image_offload": out.extra.get("image_offload"), "evidence": out.extra.get("evidence"),
    }
    result_path.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    scoring.record_from_outcome(
        run_root, task_id, out, grade, no_grade=args.no_grade,
        timeout_s=args.timeout, timeout_source=args.timeout_source, model=DEFAULT_PROVIDER.model,
        environment=args.environment, sandbox=out.extra.get("sandbox"),
        groups={"domain_group": adapter.domain_group(item)},
    )
    return rec


def _provider_info() -> dict:
    """Record which model route the runner was launched with (no secrets)."""
    try:
        from bench_core import patches as _patches

        prov = (run_oneshot.__kwdefaults__ or {}).get("provider") or _patches.DEFAULT_PROVIDER
        return {
            "provider": getattr(prov, "provider", None),
            "model": getattr(prov, "model", None),
            "display_name": getattr(prov, "display_name", None),
        }
    except Exception:
        return {}


def build_summary(results: list[dict], run_id: str, args, expected_total: int | None = None) -> dict:
    summary = scoring.rebuild_summary(
        HERE / "runs" / run_id, scope="case12 AgenticDataBench", expected_total=expected_total,
        extra={"bench": "case12", "benchmark": "AgenticDataBench public DevSet (246 tasks)",
               "timeout_s": args.timeout, "timeout_source": args.timeout_source,
               "no_grade": bool(args.no_grade), "environment": args.environment},
    )
    return summary


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="AgenticDataBench adapter runner (case12)")
    ap.add_argument("--task", action="append", default=None, help="task id (repeatable)")
    ap.add_argument("--domain", action="append", default=None,
                    help="domain group or exact domain (repeatable)")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--run-id", default="pilot")
    ap.add_argument("--timeout", type=float, default=None, help=budgets.help_text("case12"))
    ap.add_argument("--no-grade", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--no-build-image", action="store_true")
    ap.add_argument("--list", action="store_true", help="list selected tasks and exit")
    args = ap.parse_args(argv)
    try:
        args.environment = preflight.check("case12")
    except preflight.PreflightError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    budget = budgets.resolve_timeout("case12", args.timeout)
    args.timeout, args.timeout_source = budget.seconds, budget.source

    adapter = AgenticDataAdapter()
    ids = adapter.task_ids()
    if args.task:
        wanted = set(args.task)
        unknown = [t for t in wanted if t not in set(ids)]
        if unknown:
            print("unknown task id(s): " + ", ".join(sorted(unknown)), file=sys.stderr)
            return 2
        ids = [t for t in ids if t in wanted]
    if args.domain:
        ds = set(args.domain)
        ids = [t for t in ids
               if adapter.task(t).get("domain") in ds or adapter.domain_group(adapter.task(t)) in ds]
    if args.limit:
        ids = ids[: args.limit]
    if args.list:
        print(json.dumps([{
            "id": t,
            "domain": adapter.task(t).get("domain"),
            "domain_group": adapter.domain_group(adapter.task(t)),
            "outputs": adapter.output_names(t),
        } for t in ids], ensure_ascii=False, indent=1))
        print(f"{len(ids)} task(s)")
        return 0
    if not ids:
        print("no tasks selected", file=sys.stderr)
        return 2

    image = ensure_sandbox_image(no_build=args.no_build_image)
    apply_image_override(image)
    print(f"[case12] sandbox image: {image}", flush=True)

    run_root = HERE / "runs" / args.run_id
    run_root.mkdir(parents=True, exist_ok=True)
    results = []
    for tid in ids:
        try:
            rec = run_one(adapter, tid, run_root, args)
        except Exception as exc:
            rec = {"task_id": tid, "grade": {"score": None, "status": "error",
                                              "detail": f"{type(exc).__name__}: {exc}"}}
            try:
                _item = adapter.task(tid)
                _group = adapter.domain_group(_item)
            except Exception:
                _group = None
            scoring.upsert_record(run_root, scoring.make_record(
                tid, status="infra_error", error=f"{type(exc).__name__}: {exc}",
                error_kind="runner_exception", timeout_s=args.timeout,
                timeout_source=args.timeout_source, model=DEFAULT_PROVIDER.model,
                environment=args.environment,
                groups=({"domain_group": str(_group)} if _group else {})))
        results.append(rec)
        g = rec.get("grade", {})
        print(
            f"  {tid}: score={g.get('score')} status={g.get('status')} "
            f"steps={rec.get('steps')} secs={rec.get('duration_s')} "
            f"timed_out={rec.get('timed_out')} err={rec.get('run_error')}",
            flush=True,
        )
    summary = build_summary(results, args.run_id, args, expected_total=len(ids))
    compact = {k: v for k, v in summary.items() if k != "records"}
    print("summary:", json.dumps(compact, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
