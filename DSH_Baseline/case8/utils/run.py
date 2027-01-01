"""OntologyBench adapter runner (case8).

    python case8/utils/run.py --dataset fdabench --unit superstore --qid fdabench_bird141 --run-id pilot
    python case8/utils/run.py --stage t1 --dataset fdabench --unit superstore --run-id t1_smoke
"""
from __future__ import annotations

import argparse
import json
import os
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
from bench_core.runtime import run_oneshot  # noqa: E402
from ontology_adapter import OntologyAdapter  # noqa: E402

DEFAULT_IMAGE = "dsh-bench-sandbox-ontologybench:0.3.0-rc.2"
BASE_IMAGE = "dsh-bench-sandbox:0.3.0-rc.2"
DOCKERFILE = HERE / "sandbox.Dockerfile"


def _image_exists(image: str) -> bool:
    p = subprocess.run(["docker", "image", "inspect", image],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.returncode == 0


def ensure_sandbox_image(no_build: bool = False) -> str:
    """Return case8's derived sandbox image (shared base + T2 science/geo deps)."""
    image = os.environ.get("ONTOLOGYBENCH_SANDBOX_IMAGE") or DEFAULT_IMAGE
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
    print(f"[case8] building sandbox image {image} ...", flush=True)
    proc = subprocess.run(["docker", "build", "-t", image, "-f", str(DOCKERFILE), str(HERE)],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        raise RuntimeError("docker build failed:\n" + (proc.stderr or proc.stdout)[-3000:])
    return image


def apply_image_override(image: str) -> None:
    """Point the shared bench_core kernel at case8's derived sandbox image (process-local)."""
    import bench_core.container as container_mod
    import bench_core.runtime as runtime_mod

    container_mod.IMAGE = image
    runtime_mod.CONTAINER_IMAGE = image


def run_one(adapter: OntologyAdapter, dataset: str, unit: str, qids: list[str], ontology: str, run_root: Path, args) -> dict:
    questions = adapter.unit_questions(dataset, unit, qids)
    if not questions:
        raise KeyError(f"no questions for {dataset}/{unit} {qids}")
    rdir = run_root / f"{dataset}-{unit}"
    rdir.mkdir(parents=True, exist_ok=True)
    work = rdir / "work"
    t0 = time.time()
    meta = adapter.prepare(dataset, unit, questions, work, ontology_spec=ontology)
    spec = adapter.spec(dataset, unit, questions, work, timeout_s=args.timeout)
    out = run_oneshot(spec, rdir)
    adapter._last_ontology_spec = ontology
    adapter._last_ontology_status = meta["ontology_status"]
    adapter._last_wall = out.duration_s
    adapter._last_audit = out.extra.get("audit")
    # DSH usage is authoritative and stored once (result.json). The official T2
    # evaluator reads run.json usage_norm, derived at collect() time from the same
    # out.usage (no second cached usage copy). model_calls counts assistant
    # messages with usage in the durable conversation.
    model_calls = int(out.extra.get("model_calls", out.steps))
    adapter.collect(questions, work, rdir, model=args.model_label, usage=out.usage, steps=model_calls)
    grade = adapter.grade(rdir)
    rec = {"dataset": dataset, "unit": unit, "qids": [q["qid"] for q in questions], "ontology": ontology,
           "ontology_status": meta["ontology_status"], "run_dir": str(rdir), "session_id": out.session_id,
           "exit_code": out.exit_code, "run_error": out.error, "steps": out.steps, "model_calls": model_calls,
           "usage": out.usage, "sandbox": out.extra.get("sandbox"),
           "duration_s": out.duration_s, "wall_s": round(time.time() - t0, 1), "final_text": out.final_text[-2000:],
           "grade": {k: v for k, v in grade.items() if k != "rows"}, "rows": grade.get("rows", []),
           "model": args.model_label, "timeout_s": args.timeout, "timeout_source": args.timeout_source,
            "environment": args.environment, "image_offload": out.extra.get("image_offload"),
           "evidence": out.extra.get("evidence"), "audit": out.extra.get("audit")}
    (rdir / "result.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    row_by_qid = {str(r.get("qid")): r for r in grade.get("rows", []) if r.get("qid") is not None}
    for q in questions:
        qid = str(q["qid"])
        uid = f"{dataset}/{unit}/{qid}"
        row = row_by_qid.get(qid, {})
        score = row.get("score")
        if out.timed_out:
            status, err, ekind, score = "timeout", out.error or "timed out", "timeout", None
        elif out.error and not row.get("answered"):
            status = "infra_error" if any(x in out.error for x in ("artifact_capture_failed", "docker", "SDK start")) else "model_error"
            err, ekind, score = out.error, "agent_error", None
        elif isinstance(score, (int, float)) and not isinstance(score, bool):
            status, err, ekind, score = "ok", None, None, float(score)
        else:
            status, err, ekind, score = "infra_error", str(out.error or row.get("detail") or "no score"), "missing_score", None
        scoring.upsert_record(run_root, scoring.make_record(
            uid, status=status, score=score, error=err, error_kind=ekind,
            duration_s=out.duration_s, timeout_s=args.timeout, timeout_source=args.timeout_source,
            model=args.model_label, environment=args.environment, sandbox=out.extra.get("sandbox"),
            passed=row.get("passed"), detail=row.get("detail"),
            groups={"dataset": dataset, "unit": f"{dataset}/{unit}"},
        ))
    return rec


def run_one_t1(adapter: OntologyAdapter, dataset: str, unit: str, run_root: Path, args) -> dict:
    """Run one T1 (from-scratch ontology construction) unit and grade it."""
    if (dataset, unit) not in adapter.t1_units():
        raise KeyError(f"no T1 unit for {dataset}/{unit}")
    rdir = run_root / f"{dataset}-{unit}"
    rdir.mkdir(parents=True, exist_ok=True)
    work = rdir / "work"
    t0 = time.time()
    meta = adapter.prepare_t1(dataset, unit, work)
    spec = adapter.t1_spec(dataset, unit, work, timeout_s=args.timeout)
    out = run_oneshot(spec, rdir)
    validation = adapter.collect_t1(dataset, unit, work, rdir)
    grade = adapter.grade_t1(dataset, unit, rdir / "eob", rdir)
    rec = {
        "tier": "t1", "dataset": dataset, "unit": unit, "run_dir": str(rdir),
        "session_id": out.session_id, "exit_code": out.exit_code, "run_error": out.error,
        "steps": out.steps, "model_calls": int(out.extra.get("model_calls", out.steps)),
        "usage": out.usage, "sandbox": out.extra.get("sandbox"), "duration_s": out.duration_s,
        "wall_s": round(time.time() - t0, 1), "final_text": out.final_text[-2000:],
        "grade": grade, "validation": validation, "model": args.model_label,
        "timeout_s": args.timeout, "timeout_source": args.timeout_source,
        "environment": args.environment, "image_offload": out.extra.get("image_offload"),
        "evidence": out.extra.get("evidence"), "audit": out.extra.get("audit"), "work": meta,
    }
    (rdir / "result.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")

    score = grade.get("score")
    if out.timed_out:
        status, err, ekind = "timeout", out.error or "timed out", "timeout"
    elif isinstance(score, (int, float)) and not isinstance(score, bool):
        status, err, ekind = "ok", None, None
    elif grade.get("status") == "no_output":
        status, err, ekind = "model_error", grade.get("detail") or "missing T1 output", "agent_error"
    elif out.error:
        status = "infra_error" if any(x in out.error for x in ("artifact_capture_failed", "docker", "SDK start")) else "model_error"
        err, ekind = out.error, "agent_error"
    else:
        status, err, ekind = "infra_error", grade.get("detail") or "no T1 objective score", "missing_grade"
    extra = {"tier": "t1", "t1_valid": validation.get("valid"),
             "t1_check_eob": validation.get("check_eob"), "t1_ossie": validation.get("ossie"),
             "t1_objective": grade.get("objective"), "t1_layers": grade.get("layers")}
    if grade.get("metrics") is not None:
        extra["t1_metrics"] = grade["metrics"]
    scoring.upsert_record(run_root, scoring.make_record(
        f"t1/{dataset}/{unit}", status=status, score=score if status == "ok" else None,
        error=err, error_kind=ekind, duration_s=out.duration_s, timeout_s=args.timeout,
        timeout_source=args.timeout_source, model=args.model_label, environment=args.environment,
        detail=grade.get("detail"), groups={"dataset": dataset, "unit": f"{dataset}/{unit}", "stage": "t1"},
        **extra))
    return rec


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="OntologyBench adapter runner (case8: T1 ontology construction / T2 downstream QA)")
    ap.add_argument("--stage", choices=("t2", "t1"), default="t2",
                    help="t2 = downstream QA (default); t1 = from-scratch ontology construction")
    ap.add_argument("--dataset", default="fdabench")
    ap.add_argument("--unit", default="superstore")
    ap.add_argument("--qid", action="append", default=None)
    ap.add_argument("--ontology", default="none", help="T2 only: none | gold | path:<dir>")
    ap.add_argument("--run-id", default="pilot")
    ap.add_argument("--timeout", type=float, default=None, help=budgets.help_text("case8"))
    ap.add_argument("--model-label", default=None,
                    help="model label recorded in run.json/result.json (default: DEFAULT_PROVIDER.model)")
    ap.add_argument("--no-build-image", action="store_true",
                    help="fail instead of building the case8 sandbox image when it is missing")
    ap.add_argument("--list-t1-units", action="store_true", help="list T1 dataset/unit pairs and exit")
    args = ap.parse_args(argv)
    if args.list_t1_units:
        for dataset, unit in OntologyAdapter().t1_units():
            print(f"{dataset}/{unit}")
        return 0
    if args.stage == "t1":
        if args.qid:
            ap.error("--qid is only valid with --stage t2")
        if args.ontology != "none":
            ap.error("--ontology is only valid with --stage t2")
    try:
        args.environment = preflight.check("case8")
    except preflight.PreflightError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    budget = budgets.resolve_timeout("case8", args.timeout)
    args.timeout, args.timeout_source = budget.seconds, budget.source
    if not args.model_label:
        from bench_core.patches import DEFAULT_PROVIDER
        args.model_label = DEFAULT_PROVIDER.model
    image = ensure_sandbox_image(no_build=args.no_build_image)
    apply_image_override(image)
    print(f"[case8] stage: {args.stage}  sandbox image: {image}  model_label: {args.model_label}", flush=True)
    adapter = OntologyAdapter()
    run_root = HERE / "runs" / args.run_id
    try:
        if args.stage == "t1":
            rec = run_one_t1(adapter, args.dataset, args.unit, run_root, args)
        else:
            rec = run_one(adapter, args.dataset, args.unit, args.qid or [], args.ontology, run_root, args)
    except Exception as exc:
        if args.stage == "t1":
            rec = {"tier": "t1", "dataset": args.dataset, "unit": args.unit, "run_dir": str(run_root),
                   "run_error": f"{type(exc).__name__}: {exc}",
                   "grade": {"score": None, "status": "error"}}
            scoring.upsert_record(run_root, scoring.make_record(
                f"t1/{args.dataset}/{args.unit}", status="infra_error", error=rec["run_error"],
                error_kind="runner_exception", timeout_s=args.timeout, timeout_source=args.timeout_source,
                model=args.model_label, environment=args.environment,
                groups={"dataset": args.dataset, "unit": f"{args.dataset}/{args.unit}", "stage": "t1"}))
        else:
            rec = {"dataset": args.dataset, "unit": args.unit, "qids": args.qid or [], "run_dir": str(run_root),
                   "run_error": f"{type(exc).__name__}: {exc}",
                   "grade": {"score": None, "passed": 0, "n": 0, "status": "error"}}
            scoring.upsert_record(run_root, scoring.make_record(
                f"{args.dataset}/{args.unit}", status="infra_error", error=rec["run_error"],
                error_kind="runner_exception", timeout_s=args.timeout, timeout_source=args.timeout_source,
                model=args.model_label, environment=args.environment,
                groups={"dataset": args.dataset, "unit": f"{args.dataset}/{args.unit}"}))
    g = rec["grade"]
    if args.stage == "t1":
        print(f"  [t1 {args.dataset}/{args.unit}] status={g.get('status')} objective={g.get('score')} "
              f"valid={rec.get('validation', {}).get('valid')} steps={rec.get('steps')} "
              f"secs={rec.get('duration_s')} err={rec.get('run_error')}")
    else:
        print(f"  [{args.dataset}/{args.unit}] pass={g['passed']}/{g['n']} mean_score={g['score']} steps={rec['steps']} "
              f"secs={rec['duration_s']} err={rec['run_error']}")
        for row in rec["rows"]:
            print("   ", row.get("qid"), row.get("passed"), round(float(row.get("score") or 0), 3), str(row.get("reason") or "")[:90])
    summary = scoring.rebuild_summary(
        run_root, scope=(f"case8 OntologyBench T1 {args.dataset}/{args.unit}" if args.stage == "t1"
                         else f"case8 OntologyBench T2 {args.dataset}/{args.unit}"),
        expected_total=(1 if args.stage == "t1" else max(1, len(rec.get("qids") or []))),
        extra={"bench": "case8", "environment": args.environment, "tier": args.stage})
    print("summary:", {k: v for k, v in summary.items() if k != "records"})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
