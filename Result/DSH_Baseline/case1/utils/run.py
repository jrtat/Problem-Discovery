"""DataSpace adapter runner (case1).

    python case1/utils/run.py --task task_361 --run-id pilot
    python case1/utils/run.py --task task_361 --task task_285 --run-id pilot
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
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
from dataspace_adapter import DataSpaceAdapter  # noqa: E402


DEFAULT_IMAGE = "dsh-bench-sandbox-dataspace:0.3.0-rc.2"
BASE_IMAGE = "dsh-bench-sandbox:0.3.0-rc.2"
DOCKERFILE = HERE / "sandbox.Dockerfile"


def _image_exists(image: str) -> bool:
    p = subprocess.run(["docker", "image", "inspect", image],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.returncode == 0


def ensure_sandbox_image(no_build: bool = False) -> str:
    """Return the DataSpace sandbox image, building it on first use.

    The image is the shared DSH sandbox plus the official Data Workbench
    media/document dependencies (see utils/sandbox.Dockerfile). The shared
    baseline image/tag is reused read-only as the Docker build base.
    """
    image = os.environ.get("DATASPACE_SANDBOX_IMAGE") or DEFAULT_IMAGE
    if _image_exists(image):
        return image
    if no_build:
        raise RuntimeError(
            f"Docker image {image} is missing; build it with: "
            f"docker build -t {image} -f {DOCKERFILE} {HERE}"
        )
    if not _image_exists(BASE_IMAGE):
        import bench_core.container as container_mod
        container_mod.ensure_image()
    print(f"[case1] building sandbox image {image} ...", flush=True)
    proc = subprocess.run(["docker", "build", "-t", image, "-f", str(DOCKERFILE), str(HERE)],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        raise RuntimeError("docker build failed:\n" + (proc.stderr or proc.stdout)[-3000:])
    return image


def apply_image_override(image: str) -> None:
    """Point the shared bench_core kernel at case1's derived sandbox image.

    Process-local attribute override only: the shared baseline files and other
    cases' image tags are untouched.
    """
    import bench_core.container as container_mod
    import bench_core.runtime as runtime_mod

    container_mod.IMAGE = image
    runtime_mod.CONTAINER_IMAGE = image


def run_one(adapter: DataSpaceAdapter, task_id: str, run_root: Path, args) -> dict:
    tdir = run_root / task_id
    tdir.mkdir(parents=True, exist_ok=True)
    result_path = tdir / "result.json"
    if args.resume and result_path.exists():
        prev = json.loads(result_path.read_text(encoding="utf-8"))
        if prev.get("exit_code") == 0 and not args.force:
            return prev
    t0 = time.time()
    work = adapter.prepare(task_id, tdir / "work")
    spec = adapter.spec(task_id, work, timeout_s=args.timeout)
    out = run_oneshot(spec, tdir)
    deliver = adapter.collect(task_id, work, out.final_text)
    # evaluations run over a prediction root containing only this task
    pred_root = tdir / "predictions_root"
    (pred_root / task_id).mkdir(parents=True, exist_ok=True)
    if deliver.get("prediction_csv"):
        shutil.copy2(deliver["prediction_csv"], pred_root / task_id / "prediction.csv")
    grade = {"score": None, "status": "not_graded"}
    if not args.no_grade:
        try:
            grade = adapter.grade(task_id, pred_root, tdir / "evaluation_summary.json")
        except Exception as exc:
            grade = {"score": None, "status": "error", "detail": f"{type(exc).__name__}: {exc}"}
    rec = {
        "task_id": task_id, "run_dir": str(tdir), "session_id": out.session_id,
        "exit_code": out.exit_code, "run_error": out.error, "steps": out.steps,
        "usage": out.usage, "duration_s": out.duration_s, "tool_calls": len(out.tool_calls),
        "deliverable": deliver, "grade": grade, "wall_s": round(time.time() - t0, 1),
        "sandbox": out.extra.get("sandbox"),
        "model": DEFAULT_PROVIDER.model, "provider": DEFAULT_PROVIDER.provider,
        "timeout_s": args.timeout, "timeout_source": args.timeout_source,
        "environment": args.environment, "image_offload": out.extra.get("image_offload"),
        "evidence": out.extra.get("evidence"),
        "audit": out.extra.get("audit"),
    }
    result_path.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    scoring.record_from_outcome(
        run_root, task_id, out, grade, no_grade=args.no_grade,
        timeout_s=args.timeout, timeout_source=args.timeout_source,
        model=DEFAULT_PROVIDER.model,
        environment=args.environment, sandbox=out.extra.get("sandbox"),
    )
    return rec


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="DataSpace adapter runner (case1)")
    ap.add_argument("--task", action="append", default=None)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--run-id", default="pilot")
    ap.add_argument("--timeout", type=float, default=None, help=budgets.help_text("case1"))
    ap.add_argument("--no-grade", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--resume", action="store_true", default=True)
    ap.add_argument("--no-build-image", action="store_true",
                    help="fail instead of building the DataSpace sandbox image when it is missing")
    args = ap.parse_args(argv)
    try:
        args.environment = preflight.check("case1")
    except preflight.PreflightError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    budget = budgets.resolve_timeout("case1", args.timeout)
    args.timeout, args.timeout_source = budget.seconds, budget.source
    adapter = DataSpaceAdapter()
    ids = args.task or adapter.task_ids()[: args.limit or None]
    if not ids:
        print("no tasks", file=sys.stderr)
        return 2
    image = ensure_sandbox_image(no_build=args.no_build_image)
    apply_image_override(image)
    print(f"[case1] sandbox image: {image}", flush=True)
    run_root = HERE / "runs" / args.run_id
    run_root.mkdir(parents=True, exist_ok=True)
    results = []
    for tid in ids:
        try:
            rec = run_one(adapter, tid, run_root, args)
        except Exception as exc:
            rec = {"task_id": tid, "grade": {"score": None, "status": "error", "detail": f"{type(exc).__name__}: {exc}"}}
            scoring.upsert_record(run_root, scoring.make_record(
                tid, status="infra_error", error=f"{type(exc).__name__}: {exc}", error_kind="runner_exception",
                timeout_s=args.timeout, timeout_source=args.timeout_source, model=DEFAULT_PROVIDER.model,
                environment=args.environment, error_detail=str(exc)))
        results.append(rec)
        g = rec.get("grade", {})
        print(f"  {tid}: score={g.get('score')} status={g.get('status')} steps={rec.get('steps')} "
              f"secs={rec.get('duration_s')} err={rec.get('run_error')} detail={str(g.get('detail'))[:160]}", flush=True)
    summary = scoring.rebuild_summary(run_root, scope="case1 DataSpace", expected_total=len(ids),
                                      extra={"bench": "case1", "timeout_s": args.timeout,
                                             "timeout_source": args.timeout_source,
                                             "environment": args.environment})
    print("summary:", {k: v for k, v in summary.items() if k != "records"})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
