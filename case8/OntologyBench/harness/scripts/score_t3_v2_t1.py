#!/usr/bin/env python3
"""Score T3 v2 refined ontologies with the official 11-metric T1 objective scorer vs base T1.

Only modified (config, unit) pairs are re-scored; unchanged units reuse base T1 scores.

Usage:
  python scripts/score_t3_v2_t1.py \
      --plan <bundle/t3_v2_plan.json> \
      --splits <data/splits/splits.json> \
      --t3-runs <t1-results-t3-v2/runs> \
      --base-runs <t1_runs_dir> \
      --base-scores <t1_scores_11metrics/runs.jsonl> \
      --gold-dir <data/gold-ontology> \
      --lake-dir <eob-lake> \
      --meta-dir <data/evaluation> \
      --out-dir <out_dir>
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
HARNESS_DIR = SCRIPT_DIR.parent
sys.path.insert(0, str(HARNESS_DIR))
sys.path.insert(0, str(SCRIPT_DIR))

import score_t1  # noqa: E402
from score_report_11metrics import LAYERS_11, extract_metrics, mean  # noqa: E402


def _unit_scores(rec: dict | None):
    if not rec or not rec.get("score"):
        return None, None, None, None
    m = extract_metrics(rec["score"])
    l_s = mean([m.get(k) for k in LAYERS_11["S"]])
    l_m = mean([m.get(k) for k in LAYERS_11["M"]])
    l_o = mean([m.get(k) for k in LAYERS_11["O"]])
    obj = mean([l_s, l_m, l_o])
    return obj, l_s, l_m, l_o


def main() -> int:
    ap = argparse.ArgumentParser(description="Score T3 v2 refined ontologies with 11-metric objective scorer")
    ap.add_argument("--plan", required=True)
    ap.add_argument("--splits", required=True)
    ap.add_argument("--t3-runs", required=True, help="Directory holding t3v2-<label>/<ds>-<unit>/eob/")
    ap.add_argument("--base-runs", required=True, help="Directory holding <base_cfg>/<ds>-<unit>/eob/")
    ap.add_argument("--base-scores", required=True, help="Base T1 scores-11metrics/runs.jsonl")
    ap.add_argument("--gold-dir", required=True)
    ap.add_argument("--lake-dir", required=True)
    ap.add_argument("--meta-dir", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--jobs", type=int, default=8)
    args = ap.parse_args()

    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    t3_runs = Path(args.t3_runs).resolve()
    base_runs = Path(args.base_runs).resolve()
    gold_dir = Path(args.gold_dir).resolve()
    lake_dir = Path(args.lake_dir).resolve()
    meta_dir = Path(args.meta_dir).resolve()

    plan = json.loads(Path(args.plan).read_text(encoding="utf-8"))
    splits = json.loads(Path(args.splits).read_text(encoding="utf-8"))
    units = [(u["dataset"], u["unit"]) for u in splits["units"]]

    base_rec = {}
    for line in Path(args.base_scores).read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            base_rec[(r["config"], r["dataset"], r["unit"])] = r

    by_unit: dict[str, list[dict]] = {}
    unchanged_recs: dict[tuple[str, str, str], dict] = {}
    mod_flags: set[tuple[str, str, str]] = set()

    for cfg in plan["configs"]:
        lbl = cfg["label"]
        bcfg = cfg["base_config"]
        for ds, u in units:
            a_dir = t3_runs / f"t3v2-{lbl}" / f"{ds}-{u}" / "eob"
            b_dir = base_runs / bcfg / f"{ds}-{u}" / "eob"
            if not a_dir.is_dir() or not any(a_dir.glob("*.yaml")):
                continue
            changed = not b_dir.is_dir()
            if not changed:
                for kind in ("semantic_model", "ontology", "mapping"):
                    bf = b_dir / f"{u}.{kind}.yaml"
                    af = a_dir / f"{u}.{kind}.yaml"
                    if bf.exists() != af.exists() or (bf.exists() and bf.read_text(errors="replace") != af.read_text(errors="replace")):
                        changed = True
                        break
            if changed:
                mod_flags.add((lbl, ds, u))
                by_unit.setdefault(f"{ds}/{u}", []).append({
                    "config": f"t3v2-{lbl}", "method": "t3v2", "model": lbl,
                    "status": "ok", "path": str(a_dir),
                })
            elif (bcfg, ds, u) in base_rec:
                unchanged_recs[(lbl, ds, u)] = base_rec[(bcfg, ds, u)]

    total_mod = sum(len(v) for v in by_unit.values())
    print(f"Scoring {total_mod} modified pairs across {len(by_unit)} units (reusing {len(unchanged_recs)} unchanged)...", flush=True)

    scored = dict(unchanged_recs)
    gold_cache = out_dir / "parse_gold_cache"
    with cf.ProcessPoolExecutor(
        args.jobs,
        initializer=score_t1._init_worker,
        initargs=({}, str(lake_dir), str(meta_dir), str(gold_dir)),
    ) as pool:
        futs = {
            pool.submit(score_t1.score_unit, unit, rows, False, out_dir, gold_cache, False): unit
            for unit, rows in by_unit.items()
        }
        for i, fut in enumerate(cf.as_completed(futs), 1):
            for rec in fut.result():
                scored[(rec["model"], rec["dataset"], rec["unit"])] = rec
            if i % 15 == 0 or i == len(futs):
                print(f"  done {i}/{len(futs)} units", flush=True)

    out_jsonl = out_dir / "t1_11metrics_runs.jsonl"
    with open(out_jsonl, "w", encoding="utf-8") as f:
        for (lbl, ds, u), rec in sorted(scored.items()):
            f.write(json.dumps({"label": lbl, "dataset": ds, "unit": u, "modified": (lbl, ds, u) in mod_flags, "score": rec.get("score")}, default=str) + "\n")

    print("\n| Config | All 94 Before | All 94 After | Delta | Mod Units | Mod Before | Mod After | Mod Delta |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|")
    for cfg in plan["configs"]:
        lbl, bcfg = cfg["label"], cfg["base_config"]
        b_all, a_all, b_mod, a_mod = [], [], [], []
        for ds, u in units:
            bo = _unit_scores(base_rec.get((bcfg, ds, u)))[0]
            ao = _unit_scores(scored.get((lbl, ds, u)))[0]
            b_all.append(bo if bo is not None else 0.0)
            a_all.append(ao if ao is not None else 0.0)
            if (lbl, ds, u) in mod_flags:
                b_mod.append(bo if bo is not None else 0.0)
                a_mod.append(ao if ao is not None else 0.0)
        mb, ma = mean(b_all) or 0.0, mean(a_all) or 0.0
        mmb, mma = (mean(b_mod) or 0.0), (mean(a_mod) or 0.0)
        print(f"| {lbl} | {mb:.3f} | {ma:.3f} | {ma-mb:+.3f} | {len(b_mod)} | {mmb:.3f} | {mma:.3f} | {mma-mmb:+.3f} |")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
