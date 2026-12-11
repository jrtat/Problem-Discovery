"""T1 smoke test driver: claude / codex, effort high, one unit per dataset.

  python scripts/smoke.py --lake <lake dir> [--only claude:deepseek:fdabench/superstore] [--jobs 6]
Each run: python -m eob_t1 run ... --out runs/smoke/<method>-<model>/<dataset>-<unit>
"""
import argparse
import concurrent.futures as cf
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_LAKE = Path(os.environ.get("EOB_LAKE_DIR", str(ROOT.parent.parent / "eob-lake")))
OUT = ROOT / "runs" / "smoke"
UNITS = ["fdabench/superstore", "relbench/rel-f1", "kramabench/legal", "bi-bench/169833271"]
CONFIGS = [("claude", "claude"), ("claude", "glm"), ("claude", "deepseek"),
           ("codex", "gpt"), ("codex", "glm"), ("codex", "deepseek")]


def run(method, model, unit, lake: Path, out_root: Path):
    ds, u = unit.split("/")
    out = out_root / f"{method}-{model}" / f"{ds}-{u}"
    if (out / "run.json").exists() and json.loads((out / "run.json").read_text())["result"]["status"] in ("ok", "format_error", "timeout", "invalid", "no_output"):
        return method, model, unit, "cached"
    out.mkdir(parents=True, exist_ok=True)
    cmd = [sys.executable, "-m", "eob_t1", "run", "--method", method, "--model", model, "--dataset", ds, "--unit", u,
           "--lake", str(lake), "--out", str(out), "--options", json.dumps({"effort": "high", "timeout": 3600})]
    t = time.time()
    with open(out / "driver.log", "w") as log:
        subprocess.run(cmd, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
    status = json.loads((out / "run.json").read_text())["result"]["status"] if (out / "run.json").exists() else "crashed"
    return method, model, unit, f"{status} {round(time.time() - t)}s"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lake", type=Path, default=DEFAULT_LAKE)
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--only")
    ap.add_argument("--jobs", type=int, default=6)
    a = ap.parse_args()
    jobs = [(m, f, u) for m, f in CONFIGS for u in UNITS]
    if a.only:
        m, f, u = a.only.split(":")
        jobs = [(m, f, u)]
    # interleave so concurrent runs hit different models
    jobs.sort(key=lambda j: (UNITS.index(j[2]), CONFIGS.index((j[0], j[1]))))
    with cf.ThreadPoolExecutor(a.jobs) as pool:
        for res in pool.map(lambda j: run(*j, a.lake, a.out), jobs):
            print(time.strftime("%H:%M:%S"), *res, flush=True)
    print("ALL_DONE", flush=True)


if __name__ == "__main__":
    main()
