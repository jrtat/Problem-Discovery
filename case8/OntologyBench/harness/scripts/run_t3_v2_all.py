#!/usr/bin/env python3
"""Batch runner for all T3 v2 configurations (9 configs x 3 datasets = 27 tasks).

Examples:
    # Run everything with 3 parallel workers, no timeout, resumable
    python scripts/run_t3_v2_all.py --lake-dir /data/eob-lake --out-dir runs-t3-v2 --jobs 3 --skip-existing

    # Run only specific configs or datasets
    python scripts/run_t3_v2_all.py --bundle-dir runs/t3-bundle --only-configs codex-deepseek-self,claude-claude-self --only-datasets fdabench,kramabench --jobs 2
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import subprocess
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
HARNESS_DIR = SCRIPT_DIR.parent


def _default_bundle_dir() -> Path:
    if os.environ.get("EOB_T3_BUNDLE_DIR"):
        return Path(os.environ["EOB_T3_BUNDLE_DIR"])
    return HARNESS_DIR / "runs" / "t3-bundle"


def main() -> int:
    ap = argparse.ArgumentParser(description="Batch run all T3 v2 tasks")
    ap.add_argument("--bundle-dir", default=str(_default_bundle_dir()))
    ap.add_argument("--lake-dir", default=os.environ.get("EOB_LAKE_DIR", ""))
    ap.add_argument("--out-dir", default="runs-t3-v2")
    ap.add_argument("--effort", default="high")
    ap.add_argument("--timeout", type=int, default=0, help="0 = unlimited (default)")
    ap.add_argument("--jobs", type=int, default=3, help="Max concurrent tasks")
    ap.add_argument("--only-configs", default="", help="Comma-separated config labels")
    ap.add_argument("--only-datasets", default="", help="Comma-separated datasets (bi-bench,fdabench,kramabench)")
    ap.add_argument("--skip-existing", action="store_true")
    ap.add_argument("--python-exe", default=None)
    args = ap.parse_args()

    bundle_dir = Path(args.bundle_dir).resolve()
    plan = json.loads((bundle_dir / "t3_v2_plan.json").read_text(encoding="utf-8"))
    out_root = Path(args.out_dir).resolve()
    logs_dir = out_root / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)

    cfg_filter = {x.strip() for x in args.only_configs.split(",") if x.strip()}
    ds_filter = {x.strip() for x in args.only_datasets.split(",") if x.strip()}

    tasks = []
    for cfg in plan["configs"]:
        if cfg_filter and cfg["label"] not in cfg_filter:
            continue
        for ds in ("fdabench", "kramabench", "bi-bench"):
            if ds_filter and ds not in ds_filter:
                continue
            tasks.append((cfg["label"], ds))

    print(f"Queued {len(tasks)} T3 v2 task(s), max parallel={args.jobs}, timeout={'unlimited' if args.timeout <= 0 else f'{args.timeout}s'}")

    def run_one(item: tuple[str, str]) -> tuple[str, str, int]:
        label, ds = item
        cmd = [
            sys.executable, "-u", str(SCRIPT_DIR / "run_t3_v2.py"),
            "--label", label,
            "--dataset", ds,
            "--bundle-dir", str(bundle_dir),
            "--out-dir", str(out_root),
            "--effort", args.effort,
            "--timeout", str(args.timeout),
        ]
        if args.lake_dir:
            cmd += ["--lake-dir", args.lake_dir]
        if args.python_exe:
            cmd += ["--python-exe", args.python_exe]
        if args.skip_existing:
            cmd.append("--skip-existing")
        log_file = logs_dir / f"{label}__{ds}.log"
        with open(log_file, "a", encoding="utf-8") as lf:
            proc = subprocess.run(cmd, stdout=lf, stderr=subprocess.STDOUT)
        return label, ds, proc.returncode

    failed = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as ex:
        futs = [ex.submit(run_one, t) for t in tasks]
        for fut in concurrent.futures.as_completed(futs):
            label, ds, rc = fut.result()
            tag = "OK" if rc == 0 else f"ERR({rc})"
            print(f"  [{tag}] {label} / {ds}")
            if rc != 0:
                failed.append((label, ds, rc))

    print(f"\nFinished {len(tasks)} tasks: {len(tasks) - len(failed)} ok, {len(failed)} failed.")
    if failed:
        print("Failed:", failed)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
