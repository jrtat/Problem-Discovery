#!/usr/bin/env python3
"""Score T3 v2 refined ontologies with the layered Subjective v2 judge vs base T1.

Only modified (config, unit) pairs are judged against the frozen 6,360-item slice;
unchanged units reuse base T1 subjective v2 scores and prompt-hash caches.

Usage:
  export OPENAI_BASE_URL=https://api.deepseek.com/v1
  export OPENAI_API_KEY=<your-key>
  python scripts/score_t3_v2_subjv2.py \
      --plan <bundle/t3_v2_plan.json> \
      --splits <data/splits/splits.json> \
      --t3-runs <t1-results-t3-v2/runs> \
      --base-runs <t1_runs_dir> \
      --base-subj <t1_scores_subjective_v2/runs.jsonl> \
      --slice-path <data/evaluation/subjective_v2_slice.jsonl> \
      --gold-dir <data/gold-ontology> \
      --lake-dir <eob-lake> \
      --meta-dir <data/evaluation> \
      --model deepseek-v4.1-flash \
      --out-dir <out_dir>
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import sys
import time
from collections import defaultdict
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
HARNESS_DIR = SCRIPT_DIR.parent
sys.path.insert(0, str(HARNESS_DIR))
sys.path.insert(0, str(SCRIPT_DIR))

import score_subjective_v2 as s2  # noqa: E402
from eob_t1.score.subjective_v2 import DEFAULT_MODEL, call_judge_batch, extract_candidate_texts  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description="Score T3 v2 refined ontologies with layered Subjective v2")
    ap.add_argument("--plan", required=True)
    ap.add_argument("--splits", required=True)
    ap.add_argument("--t3-runs", required=True)
    ap.add_argument("--base-runs", required=True)
    ap.add_argument("--base-subj", required=True, help="Base T1 subjective v2 runs.jsonl")
    ap.add_argument("--slice-path", required=True, help="Frozen subjective_v2_slice.jsonl")
    ap.add_argument("--gold-dir", required=True)
    ap.add_argument("--lake-dir", required=True)
    ap.add_argument("--meta-dir", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--base-url", default=None)
    ap.add_argument("--api-key-env", default=None)
    ap.add_argument("--threads", type=int, default=16)
    ap.add_argument("--batch-size", type=int, default=20)
    ap.add_argument("--prep-jobs", type=int, default=6)
    args = ap.parse_args()

    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    cache_dir = out_dir / "judge_cache"
    runs_path = out_dir / "runs.jsonl"

    t3_runs = Path(args.t3_runs).resolve()
    base_runs = Path(args.base_runs).resolve()
    gold_dir = Path(args.gold_dir).resolve()
    lake_dir = Path(args.lake_dir).resolve()
    meta_dir = Path(args.meta_dir).resolve()

    plan = json.loads(Path(args.plan).read_text(encoding="utf-8"))
    splits = json.loads(Path(args.splits).read_text(encoding="utf-8"))
    units = [(u["dataset"], u["unit"]) for u in splits["units"]]

    slice_by_unit = s2.load_or_build_slice(out_dir, slice_file=Path(args.slice_path).resolve())

    base_recs = {}
    for line in Path(args.base_subj).read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            base_recs[(r["config"], r["dataset"], r["unit"])] = r

    existing = {}
    if runs_path.exists():
        for line in runs_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                existing[(r["config"], r["dataset"], r["unit"])] = r

    pending = []
    reused = 0
    for cfg in plan["configs"]:
        lbl, bcfg = cfg["label"], cfg["base_config"]
        t3_cfg = f"t3v2-{lbl}"
        for ds, u in units:
            rk = (t3_cfg, ds, u)
            if rk in existing:
                continue
            a_dir = t3_runs / t3_cfg / f"{ds}-{u}" / "eob"
            b_dir = base_runs / bcfg / f"{ds}-{u}" / "eob"
            if not a_dir.is_dir() or not any(a_dir.glob("*.yaml")):
                existing[rk] = {
                    "config": t3_cfg, "method": "t3v2", "model": lbl,
                    "dataset": ds, "unit": u, "status": "missing",
                    "subjective_v2": 0.0, "cond_quality": None, "layers": {},
                }
                continue
            changed = not b_dir.is_dir()
            if not changed:
                for kind in ("semantic_model", "ontology", "mapping"):
                    bf = b_dir / f"{u}.{kind}.yaml"
                    af = a_dir / f"{u}.{kind}.yaml"
                    if bf.exists() != af.exists() or (bf.exists() and bf.read_text(errors="replace") != af.read_text(errors="replace")):
                        changed = True
                        break
            if not changed and (bcfg, ds, u) in base_recs:
                rec = dict(base_recs[(bcfg, ds, u)])
                rec.update({"config": t3_cfg, "method": "t3v2", "model": lbl, "reused_from_base": True})
                existing[rk] = rec
                reused += 1
            else:
                pending.append({"config": t3_cfg, "method": "t3v2", "model": lbl, "dataset": ds, "unit": u, "status": "ok", "path": str(a_dir)})

    print(f"Pending modified units: {len(pending)} | Reused unchanged: {reused} | Cached: {len(existing) - reused}", flush=True)

    if pending:
        t0 = time.time()

        def _prep(task):
            items = extract_candidate_texts(
                unit_slice=slice_by_unit[(task["dataset"], task["unit"])],
                gold_root=gold_dir, lake_root=lake_dir, meta_root=meta_dir,
                pred_dir=Path(task["path"]), ds=task["dataset"], unit=task["unit"],
                is_ref=False, is_ao=False,
            )
            return task, items

        with cf.ThreadPoolExecutor(max_workers=args.prep_jobs) as ex:
            prepped = list(ex.map(_prep, pending))

        run_meta = {(t["config"], t["dataset"], t["unit"]): (t, items) for t, items in prepped}
        rem: dict[tuple[str, str, str], int] = defaultdict(int)
        batches = []
        for task, items in prepped:
            rk = (task["config"], task["dataset"], task["unit"])
            for mode in ("SO", "M"):
                cov = [it for it in items if it["covered"] and it["mode"] == mode]
                for i in range(0, len(cov), args.batch_size):
                    batches.append((rk, mode, cov[i : i + args.batch_size]))
                    rem[rk] += 1
        for rk, (task, items) in run_meta.items():
            if rem[rk] == 0:
                existing[rk] = s2._summarize_unit_run(task, slice_by_unit[(task["dataset"], task["unit"])], items, {})

        scored_by_run: dict[tuple[str, str, str], dict[str, dict]] = defaultdict(dict)
        with cf.ThreadPoolExecutor(max_workers=args.threads) as ex:
            futs = {
                ex.submit(call_judge_batch, b_items, mode, cache_dir, args.model, 300, 4, True, args.base_url, args.api_key_env): rk
                for rk, mode, b_items in batches
            }
            for i, fut in enumerate(cf.as_completed(futs), 1):
                rk = futs[fut]
                scored_by_run[rk].update(fut.result())
                rem[rk] -= 1
                if rem[rk] == 0:
                    task, items = run_meta[rk]
                    existing[rk] = s2._summarize_unit_run(task, slice_by_unit[(task["dataset"], task["unit"])], items, scored_by_run.pop(rk, {}))
                if i % 25 == 0 or i == len(batches):
                    print(f"  [judge] {i}/{len(batches)} batches ({time.time() - t0:.0f}s)", flush=True)

    ordered = [existing[k] for k in sorted(existing)]
    runs_path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in ordered), encoding="utf-8")
    print(f"Saved {len(ordered)} records to {runs_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
