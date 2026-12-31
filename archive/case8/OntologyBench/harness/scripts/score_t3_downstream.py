#!/usr/bin/env python3
"""Score T3 v2 downstream runs with the official T2 evaluator + split-level breakdown.

Differences vs plain `python -m eob_t2.evaluate`:
  1. Guards against ragged predicted tables (rows shorter than header), counting them as non-matching and logging them.
  2. When `--splits` is provided (default: <EOB_DATA_DIR>/splits/splits.json), prints the official T3 v2 split breakdown:
     Train (118), Same-unit (86), Cross-unit (107), and Held-out (193).

Usage:
  python scripts/score_t3_downstream.py --runs-dir <t3_t2_runs_dir> --out-dir <out_dir> \
      [--questions <questions.jsonl>] [--splits <splits.json>]
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = ROOT.parent
sys.path.insert(0, str(ROOT))

from eob_t2 import evaluate as ev  # noqa: E402

DEFAULT_DATA = Path(os.environ.get("EOB_DATA_DIR", str(REPO_ROOT.parent / "data")))
RAGGED: list[dict] = []
_orig_rows_eq = ev.rows_eq
_orig_score_question = ev.score_question


def _rows_eq_safe(res, gt):
    try:
        return _orig_rows_eq(res, gt)
    except IndexError:
        RAGGED.append({"n_rows": len(res), "row_lens": sorted({len(r) for r in res}), "gt_cols": len(gt[0]) if gt else 0})
        return False


def _score_question_logged(ans_obj, ans_dir, q):
    n = len(RAGGED)
    r = _orig_score_question(ans_obj, ans_dir, q)
    if len(RAGGED) > n:
        RAGGED[-1].update({"uid": q["uid"], "answers_dir": str(ans_dir)})
    return r


def main() -> int:
    ap = argparse.ArgumentParser(description="Score T3 downstream runs and report split-level accuracy")
    ap.add_argument("--runs-dir", required=True, help="Directory of T2 runs evaluated on T3-refined ontologies")
    ap.add_argument("--out-dir", required=True, help="Output directory for eval.jsonl, summary.md, and split report")
    ap.add_argument("--questions", default=str(ev.T2_DATA / "questions.jsonl"))
    ap.add_argument("--splits", default=str(DEFAULT_DATA / "splits" / "splits.json"))
    args = ap.parse_args()

    ev.rows_eq = _rows_eq_safe
    ev.score_question = _score_question_logged

    runs_dir = Path(args.runs_dir).resolve()
    out_dir = Path(args.out_dir).resolve()
    qpath = Path(args.questions).resolve()
    splits_path = Path(args.splits).resolve()

    res = ev.evaluate_runs(runs_dir, qpath)
    out_dir.mkdir(parents=True, exist_ok=True)
    for name in ("eval.jsonl", "summary.md"):
        src = runs_dir / name
        if src.exists():
            shutil.move(str(src), str(out_dir / name))
    (out_dir / "ragged_tables.json").write_text(json.dumps(RAGGED, ensure_ascii=False, indent=1), encoding="utf-8")
    print(res["summary_md"])
    print(f"eval_rows={res['eval_rows']} runs={res['runs']} ragged={len(RAGGED)}")

    if splits_path.exists():
        sp = json.loads(splits_path.read_text(encoding="utf-8"))
        split_of = {q["uid"]: q["split"] for q in sp["questions"]}
        by_cfg: dict[tuple[str, str], dict[str, list[float]]] = defaultdict(lambda: defaultdict(list))
        for line in (out_dir / "eval.jsonl").read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            s = split_of.get(r["uid"])
            if not s:
                continue
            sc = float(r["score"]) if r["dataset"] == "kramabench" else (1.0 if r["passed"] else 0.0)
            key = (f"{r['method']}-{r['model']}", r["ontology_spec"])
            by_cfg[key][s].append(sc)
            if s in ("eval_same_unit_covered", "eval_same_unit_uncovered"):
                by_cfg[key]["same_unit"].append(sc)
                by_cfg[key]["held_out"].append(sc)
            elif s == "eval_cross_unit":
                by_cfg[key]["held_out"].append(sc)

        print("\n## T3 v2 Split-Level Breakdown (Official-Aligned 0-100)")
        print("| Solver | Ontology | Train (118) | Same-unit (86) | Cross-unit (107) | Held-out (193) |")
        print("|---|---|---:|---:|---:|---:|")
        for (solver, spec), buckets in sorted(by_cfg.items()):
            def _m(k):
                vals = buckets.get(k) or []
                return f"{sum(vals)/len(vals)*100:.1f}" if vals else "-"
            print(f"| {solver} | {spec} | {_m('train_feedback')} | {_m('same_unit')} | {_m('eval_cross_unit')} | {_m('held_out')} |")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
