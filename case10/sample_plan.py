"""Build a stratified sample manifest for SMMBench (no questions are run).

Stratify by `category`; within a category spread questions over as many clusters
as possible (primary sampling units), which keeps the design effect down.

Usage:
  python sample_plan.py --per-category 50 --seed 42
  python sample_plan.py --total 100            # total budget, split across categories
  python sample_plan.py --per-category 50 --repeat 3

Writes runs/sample_<name>.json with one entry per (cluster, question index).
"""
from __future__ import annotations

import argparse
import json
import os
import random
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
SAMPLES = os.path.join(HERE, "SMMBench-main", "Dataset", "Samples")
PAPER_TYPES = ["Single_Hop_QA", "Multi_Hop_QA", "Conflict_Resolution_QA", "Preference_QA", "Function_Call"]
OTHER = "Other"


def load_index() -> dict[str, list[dict]]:
    """category -> list of {cluster, index, id, question}."""
    by_cat: dict[str, list[dict]] = defaultdict(list)
    for cluster in sorted(os.listdir(SAMPLES)):
        qa = os.path.join(SAMPLES, cluster, "QA_sample.json")
        if not os.path.isfile(qa):
            continue
        with open(qa, encoding="utf-8") as f:
            items = json.load(f)
        for i, s in enumerate(items):
            by_cat[s.get("category") or OTHER].append(
                {"cluster": cluster, "index": i, "id": s.get("id"), "category": s.get("category")}
            )
    return by_cat


def spread_over_clusters(pool: list[dict], n: int, rng: random.Random) -> list[dict]:
    """Round-robin over clusters: 1 question per cluster per round, shuffled."""
    by_cluster: dict[str, list[dict]] = defaultdict(list)
    for item in pool:
        by_cluster[item["cluster"]].append(item)
    clusters = sorted(by_cluster)
    rng.shuffle(clusters)
    for c in clusters:
        rng.shuffle(by_cluster[c])
    picked: list[dict] = []
    round_idx = 0
    while len(picked) < n:
        added = False
        for c in clusters:
            pool_c = by_cluster[c]
            if round_idx < len(pool_c):
                picked.append(pool_c[round_idx])
                added = True
                if len(picked) >= n:
                    break
        if not added:
            break
        round_idx += 1
    return picked


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--per-category", type=int, default=0)
    ap.add_argument("--total", type=int, default=0)
    ap.add_argument("--repeat", type=int, default=1, help="how many independent runs per question (paper uses 3)")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--name", default="")
    ap.add_argument("--out-dir", default=os.path.join(HERE, "runs"))
    args = ap.parse_args()

    index = load_index()
    counts = {c: len(v) for c, v in index.items()}
    cats = [c for c in PAPER_TYPES if counts.get(c)] + ([OTHER] if counts.get(OTHER) else [])

    per_cat = {}
    if args.per_category:
        per_cat = {c: min(args.per_category, counts[c]) for c in cats}
    elif args.total:
        share = max(1, round(args.total / len(cats)))
        per_cat = {c: min(share, counts[c]) for c in cats}
    else:
        raise SystemExit("give --per-category N or --total N")

    rng = random.Random(args.seed)
    chosen: list[dict] = []
    for c in cats:
        picked = spread_over_clusters(index[c], per_cat[c], rng)
        chosen.extend(picked)

    per_cat_actual = Counter(x["category"] for x in chosen)
    clusters = sorted({x["cluster"] for x in chosen})
    per_cluster = Counter(x["cluster"] for x in chosen)

    manifest = {
        "seed": args.seed,
        "per_category_requested": per_cat,
        "per_category_actual": dict(per_cat_actual),
        "n_questions": len(chosen),
        "n_clusters": len(clusters),
        "clusters": clusters,
        "per_cluster": dict(per_cluster),
        "repeat": args.repeat,
        "n_runs_total": len(chosen) * args.repeat,
        "items": chosen,
    }
    name = args.name or f"pc{args.per_category or 0}_total{args.total or 0}_s{args.seed}"
    os.makedirs(args.out_dir, exist_ok=True)
    path = os.path.join(args.out_dir, f"sample_{name}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)

    print(json.dumps({k: manifest[k] for k in
                      ("n_questions", "n_clusters", "per_category_actual", "repeat", "n_runs_total")},
                     ensure_ascii=False, indent=1))
    print(f"[out] {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())