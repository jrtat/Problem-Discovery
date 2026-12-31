"""Score one predicted ontology unit against the frozen gold ontology.

Usage:
  python -m eob_t1.score --dataset D --unit U --pred DIR [--gold-root DIR] [--lake DIR] [--meta DIR]
"""
import argparse
import json
import os
import tempfile
from pathlib import Path

from .core import LakeIndex, build_model, gold_lake_map, load_gt_defects, load_unscored, score
from .layers import build_layers, score_layers

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_DATA = Path(os.environ.get("EOB_DATA_DIR", str(REPO_ROOT.parent / "data")))


def main():
    ap = argparse.ArgumentParser(description="Score one predicted ontology unit (11-metric objective)")
    ap.add_argument("--dataset", required=True)
    ap.add_argument("--unit", required=True)
    ap.add_argument("--pred", required=True, help="Directory with <unit>.{semantic_model,ontology,mapping}.yaml")
    ap.add_argument("--gold", default=None, help="Explicit gold unit directory (overrides --gold-root)")
    ap.add_argument("--gold-root", default=os.environ.get("EOB_GOLD_DIR", str(DEFAULT_DATA / "gold-ontology")))
    ap.add_argument("--lake", default=os.environ.get("EOB_LAKE_DIR", str(REPO_ROOT.parent / "eob-lake")))
    ap.add_argument("--meta", default=os.environ.get("EOB_EVAL_META_DIR", str(DEFAULT_DATA / "evaluation")))
    ap.add_argument("--gold-paths", action="store_true", help="Map pred datasets via gold_to_lake.jsonl (e.g., when scoring gold itself)")
    a = ap.parse_args()

    gold_root = Path(a.gold_root)
    gold_dir = Path(a.gold) if a.gold else (gold_root / a.dataset / a.unit)
    unit_lake = Path(a.lake) / a.dataset / a.unit
    lake = LakeIndex(unit_lake)
    gmap = gold_lake_map(Path(a.meta), a.dataset, a.unit)
    gold = build_model(gold_dir, a.unit, lake, gmap)
    load_unscored(gold_root, a.dataset, a.unit, gold)
    load_gt_defects(gold_root, a.dataset, a.unit, gold)
    pred = build_model(Path(a.pred), a.unit, lake, gmap if a.gold_paths else None)
    res = score(gold, pred, lake)
    gl = build_layers(gold_dir, gold)
    pl = build_layers(Path(a.pred), pred)
    cache_root = Path(tempfile.gettempdir()) / "eob-score-cache"
    res["layers"] = score_layers(
        gold, pred, gl, pl, res["concepts"]["pairs"], unit_lake,
        cache_root / "grain", cache_root / "constraints",
    )
    print(json.dumps(res, indent=1, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
