#!/usr/bin/env python3
"""Run one T3 v2 configuration on one or all datasets (or a unit subset for smoke testing).

Examples:
    # Single-unit smoke test with codex + deepseek on fdabench/app_store
    python scripts/run_t3_v2.py --label codex-deepseek-self --dataset fdabench --units app_store --bundle-dir runs/t3-bundle --out-dir runs/t3-smoke

    # Full dataset run (no timeout by default)
    python scripts/run_t3_v2.py --label codex-deepseek-self --dataset fdabench --bundle-dir runs/t3-bundle --out-dir runs/t3

    # All 3 datasets for one config
    python scripts/run_t3_v2.py --label claude-claude-self --dataset all --bundle-dir runs/t3-bundle --out-dir runs/t3
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
HARNESS_DIR = SCRIPT_DIR.parent
sys.path.insert(0, str(HARNESS_DIR))

from eob_t3.refine_v2 import T3V2Spec, run_t3_v2


def _default_bundle_dir() -> Path:
    if os.environ.get("EOB_T3_BUNDLE_DIR"):
        return Path(os.environ["EOB_T3_BUNDLE_DIR"])
    return HARNESS_DIR / "runs" / "t3-bundle"


def main() -> int:
    ap = argparse.ArgumentParser(description="Run T3 v2 per-dataset ontology refinement")
    ap.add_argument("--label", required=True, help="Config label from t3_v2_plan.json (e.g. codex-deepseek-self)")
    ap.add_argument("--dataset", default="all", choices=["bi-bench", "fdabench", "kramabench", "all"])
    ap.add_argument("--units", help="Comma-separated unit names for smoke testing (requires single --dataset)")
    ap.add_argument("--bundle-dir", default=str(_default_bundle_dir()), help="Path to T3 feedback bundle created by build_t3_feedback.py")
    ap.add_argument("--lake-dir", default=os.environ.get("EOB_LAKE_DIR", ""), help="Path to eob-lake root")
    ap.add_argument("--out-dir", default="runs-t3-v2", help="Output root directory")
    ap.add_argument("--effort", default="high", help="Reasoning effort (default: high)")
    ap.add_argument("--timeout", type=int, default=0, help="Wall-clock timeout in seconds (0 = unlimited, default: 0)")
    ap.add_argument("--python-exe", default=None, help="Python executable for validation & agent PATH")
    ap.add_argument("--skip-existing", action="store_true", help="Skip if <out>/<label>/<dataset>/run.json has status=ok")
    ap.add_argument("--keep-work", action="store_true", help="Keep work/ directory after completion")
    args = ap.parse_args()

    bundle_dir = Path(args.bundle_dir).resolve()
    plan_path = bundle_dir / "t3_v2_plan.json"
    if not plan_path.exists():
        raise FileNotFoundError(f"Plan not found: {plan_path}")
    plan = json.loads(plan_path.read_text(encoding="utf-8"))

    cfg = next((c for c in plan["configs"] if c["label"] == args.label), None)
    if not cfg:
        avail = [c["label"] for c in plan["configs"]]
        raise ValueError(f"Unknown --label {args.label!r}. Available: {avail}")

    lake_root = Path(args.lake_dir).resolve() if args.lake_dir else None
    if not lake_root or not lake_root.is_dir():
        # Try default sibling location in manage repo
        cand_lake = bundle_dir.parent / "eob-lake"
        if cand_lake.is_dir():
            lake_root = cand_lake
        else:
            raise FileNotFoundError("Set --lake-dir or EOB_LAKE_DIR to your eob-lake root directory.")

    datasets = ["bi-bench", "fdabench", "kramabench"] if args.dataset == "all" else [args.dataset]
    if args.units and len(datasets) != 1:
        ap.error("--units requires a single --dataset (not 'all')")

    splits = json.loads((bundle_dir / "data" / "splits_v2.json").read_text(encoding="utf-8"))
    out_root = Path(args.out_dir).resolve()

    for ds in datasets:
        ds_units = sorted(u["unit"] for u in splits["units"] if u["dataset"] == ds)
        if args.units:
            req = [x.strip() for x in args.units.split(",") if x.strip()]
            bad = [u for u in req if u not in ds_units]
            if bad:
                raise ValueError(f"Unknown unit(s) for {ds}: {bad}")
            ds_units = req

        run_out = out_root / cfg["label"] / ds
        run_json = run_out / "run.json"
        if args.skip_existing and run_json.exists():
            prev = json.loads(run_json.read_text(encoding="utf-8"))
            if prev.get("status") == "ok":
                print(f"[SKIP] {cfg['label']} / {ds} already ok ({prev.get('wall_seconds')}s)")
                continue

        print(f"\n=== Running T3 v2: {cfg['label']} | {ds} ({len(ds_units)} unit(s)) | timeout={'unlimited' if args.timeout <= 0 else f'{args.timeout}s'} ===")
        spec = T3V2Spec(
            label=cfg["label"],
            method=cfg["refiner_method"],
            model=cfg["refiner_model"],
            dataset=ds,
            base_ontology_ds_dir=bundle_dir / "data" / "base_ontologies" / cfg["base_config"] / ds,
            feedback_ds_dir=bundle_dir / "data" / "feedback" / cfg["label"] / ds,
            lake_ds_dir=lake_root / ds,
            out_dir=run_out,
            units=ds_units,
            effort=args.effort,
            timeout=args.timeout if args.timeout > 0 else None,
            keep_work=args.keep_work,
            guide_dir=HARNESS_DIR / "guide",
            python_exe=args.python_exe,
            extra_meta={
                "mode": cfg["mode"],
                "base_config": cfg["base_config"],
                "solver_method": cfg["solver_method"],
                "solver_model": cfg["solver_model"],
            },
        )
        res = run_t3_v2(spec)
        print(
            f"[DONE] {cfg['label']} / {ds}: status={res['status']} wall={res['wall_seconds']}s "
            f"modified={res['diff']['n_modified_units']}/{res['n_units']} "
            f"valid={res['validation']['n_valid']}/{res['validation']['n_present']} "
            f"audit_clean={res['audit']['clean']}"
        )
        if res["validation"]["invalid_units"]:
            print(f"  WARNING invalid units: {res['validation']['invalid_units']}")
        if res["diff"]["path_leak_units"]:
            print(f"  WARNING path-leak units: {res['diff']['path_leak_units']}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
