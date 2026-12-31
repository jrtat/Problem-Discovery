"""Summary & comparison tables for the 11-metric audited T1 scores.

  python scripts/score_report_11metrics.py --in-dir <scores_11metrics_dir>

11 core metrics:
  S layer (5): parse, grain_lenient, join_semantic_f1 (cardinality + non-equi weighted F1),
               attr_semantics (equal-weight macro avg of unit/value_labels/na_values), metrics
  M layer (3): column_binding (anchor->aligned entity F1), concept_match, conditional_mapping (non-trivial E07 F1)
  O layer (3): relations, hierarchy, constraints (executable + anti-gaming F1)

Also tracks `pk`, pure `join_f1`, and pure recall `column_mapping` for diagnostic reference (not in layer means),
and produces `scores_11metrics.md`, `scores_11metrics.csv`, and `by_config_11metrics.csv`.
"""
import argparse
import csv
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
T1 = Path(os.environ.get("EOB_T1_DIR", str(ROOT / "runs" / "t1")))
DATASETS = ["bi-bench", "fdabench", "relbench", "kramabench"]
CONFIGS = [
    "claude-claude", "claude-glm", "claude-deepseek",
    "codex-gpt", "codex-glm", "codex-deepseek",
    "ogda-gpt", "ogda-glm", "ogda-deepseek",
    "auto_ontology-gpt", "auto_ontology-glm", "auto_ontology-deepseek",
]
LAYERS_11 = {
    "S": ["parse", "grain_lenient", "join_semantic_f1", "attr_semantics", "metrics"],
    "M": ["column_binding", "concept_match", "conditional_mapping"],
    "O": ["relations", "hierarchy", "constraints"],
}
ALL_11 = [k for ks in LAYERS_11.values() for k in ks]
DIAG_EXTRA = ["pk", "join_f1", "column_mapping", "unit", "value_labels", "na_values"]


def div(a, b):
    return a / b if b else None


def mean(v):
    v = [x for x in v if x is not None]
    return sum(v) / len(v) if v else None


def extract_metrics(s: dict) -> dict:
    L, j, a = s["layers"], s["joins"], s["attributes"]
    p = s.get("parse") or {}
    m = {}
    if "error" in p:
        m["parse"] = 0.0
    elif p.get("applicable"):
        m["parse"] = p.get("rate")
    m["grain_lenient"] = L["grain_lenient"]["rate"]
    m["pk"] = div(s["primary_key"]["exact"], s["primary_key"]["gold_with_pk"])
    if j["gold"]:
        m["join_f1"] = j["f1"]
        m["join_semantic_f1"] = (j.get("semantic") or {}).get("f1")
    for sub in ("unit", "value_labels", "na_values"):
        m[sub] = a[sub]["rate"] if a[sub]["compared"] else None
    sub_rates = [a[k]["rate"] for k in ("unit", "value_labels", "na_values") if a[k]["compared"]]
    m["attr_semantics"] = mean(sub_rates)
    if L["metrics"].get("gold"):
        m["metrics"] = L["metrics"]["f1"]

    # M layer
    m["column_mapping"] = L["column_mapping"]["rate"]
    cb = L.get("column_binding") or {}
    if cb.get("gold"):
        m["column_binding"] = cb["f1"]
    if s["concepts"]["gold"]:
        m["concept_match"] = s["concepts"]["f1"]
    cm = L.get("conditional_mapping") or {}
    if cm.get("gold"):
        m["conditional_mapping"] = cm["f1"]

    # O layer
    r = L["relations"]
    if r["gold"]:
        m["relations"] = r["f1"]
    if L["hierarchy"].get("gold"):
        m["hierarchy"] = L["hierarchy"]["f1"]
    vt = L["value_types"]
    if vt["constraints"].get("gold"):
        m["constraints"] = vt["constraints"]["rate"]

    # Reused legacy subjective
    d = (s.get("descriptions") or {}).get("judges", {}).get("deepseek") or {}
    vals = [d.get(c) for c in ("semantic", "factual", "unsupported", "missing") if d.get(c) is not None]
    m["subjective"] = sum(vals) / len(vals) / 3 if vals else None

    for layer, keys in LAYERS_11.items():
        v = [m[k] for k in keys if m.get(k) is not None]
        m[layer] = sum(v) / len(v) if v else None
    m["objective"] = mean([m["S"], m["M"], m["O"]])
    return m


def agg(recs, key, view):
    per = []
    for ds in DATASETS:
        vals = []
        for r in recs:
            if r["dataset"] != ds:
                continue
            ok = (r["m"] is not None and r["status"] in ("ok", "ref")) or (r["status"] == "invalid" and view != "strict")
            if view == "okonly":
                if r["m"] is not None and r["status"] in ("ok", "invalid", "ref"):
                    vals.append(r["m"].get(key))
            else:
                vals.append(r["m"].get(key) if ok and r["m"] is not None else 0.0)
        if [x for x in vals if x is not None]:
            per.append(mean(vals))
    return mean(per), len(per)


def fmt(v):
    return "" if v is None else f"{v:.3f}"


def fdelta(new_v, old_v):
    if new_v is None or old_v is None:
        return ""
    d = new_v - old_v
    return f"{d:+.3f}"


def load_records(path: Path):
    recs = []
    for line in path.read_text().splitlines():
        r = json.loads(line)
        r["m"] = extract_metrics(r["score"]) if r.get("score") else None
        recs.append(r)
    return recs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in-dir", default=str(T1 / "scores-11metrics"))
    args = ap.parse_args()

    in_dir = Path(args.in_dir)
    recs = load_records(in_dir / "runs.jsonl")
    discovered = sorted({r["config"] for r in recs})
    configs = [c for c in CONFIGS if c in discovered] + [c for c in discovered if c not in CONFIGS]
    by = {c: [r for r in recs if r["config"] == c] for c in configs}

    # 1. Per-run CSV (rename attribute-semantics `unit` -> `attr_unit` to avoid colliding with `unit` ID column)
    csv_keys = ["S", "M", "O", "objective", "subjective"] + ALL_11 + DIAG_EXTRA
    csv_headers = ["attr_unit" if k == "unit" else k for k in csv_keys]
    with open(in_dir / "scores_11metrics.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["config", "dataset", "unit", "status"] + csv_headers)
        for r in sorted(recs, key=lambda x: (x["config"], x["dataset"], x["unit"])):
            w.writerow([r["config"], r["dataset"], r["unit"], r["status"]] +
                       [fmt((r["m"] or {}).get(k)) for k in csv_keys])

    # 2. Main summary markdown + by_config CSV
    lines = [
        "# T1 Objective Evaluation (11-Metric Protocol: S 5 / M 3 / O 3)",
        "",
        "S layer (5): `parse`, `grain_lenient`, `join_semantic_f1`, `attr_semantics`, `metrics`; "
        "M layer (3): `column_binding`, `concept_match`, `conditional_mapping`; "
        "O layer (3): `relations`, `hierarchy`, `constraints`. "
        "Layer score = mean of applicable metrics in [0, 1]; Objective = (S + M + O) / 3, "
        "averaged within each dataset and then equally across datasets.",
        "",
        "## 1. Main Table (S / M / O and Three Views)",
        "",
        "| Config | Rank | Objective | S | M | O | Strict | Ok-Only |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    cfg_stats = {}
    for c in configs:
        rs = by[c]
        if not rs:
            continue
        v = {k: agg(rs, k, "main")[0] for k in ("objective", "S", "M", "O", "subjective")}
        v["strict"] = agg(rs, "objective", "strict")[0]
        v["okonly"] = agg(rs, "objective", "okonly")[0]
        v["subj_ok"] = agg(rs, "subjective", "okonly")[0]
        for k in ALL_11 + DIAG_EXTRA:
            v[f"ok_{k}"] = agg(rs, k, "okonly")[0]
            v[f"main_{k}"] = agg(rs, k, "main")[0]
        cfg_stats[c] = v

    ranked = sorted([c for c in configs if c in cfg_stats],
                    key=lambda c: cfg_stats[c]["objective"] or 0.0, reverse=True)
    rank_map = {c: i + 1 for i, c in enumerate(ranked)}

    for c in ranked:
        v = cfg_stats[c]
        rk = str(rank_map[c])
        lines.append(
            f"| {c} | {rk} | {fmt(v['objective'])} | {fmt(v['S'])} | {fmt(v['M'])} | {fmt(v['O'])} | "
            f"{fmt(v['strict'])} | {fmt(v['okonly'])} |"
        )

    lines += ["", "## 2. By Dataset (Objective, Main View)", "", "| Config | " + " | ".join(DATASETS) + " |", "|---|" + "---:|" * len(DATASETS)]
    for c in ranked:
        rs = by[c]
        cells = [fmt(agg([r for r in rs if r["dataset"] == ds], "objective", "main")[0]) for ds in DATASETS]
        lines.append(f"| {c} | " + " | ".join(cells) + " |")

    detail_cols = [
        "parse", "grain_lenient", "join_semantic_f1", "attr_semantics", "metrics",
        "column_binding", "concept_match", "conditional_mapping",
        "relations", "hierarchy", "constraints",
    ]
    lines += [
        "",
        "## 3. 11 Core Metrics Breakdown (Main View, non-ok = 0, Equal Dataset Weight)",
        "",
        "| Config | " + " | ".join(detail_cols) + " |",
        "|---|" + "---:|" * len(detail_cols),
    ]
    for c in ranked:
        v = cfg_stats[c]
        lines.append(f"| {c} | " + " | ".join(fmt(v[f"main_{k}"]) for k in detail_cols) + " |")

    lines += [
        "",
        "## 4. 11 Core Metrics Breakdown (Ok-Only, with Diagnostic pk / join_f1 / column_mapping)",
        "",
        "| Config | " + " | ".join(detail_cols + ["pk", "join_f1", "column_mapping"]) + " |",
        "|---|" + "---:|" * (len(detail_cols) + 3),
    ]
    for c in ranked:
        v = cfg_stats[c]
        lines.append(f"| {c} | " + " | ".join(fmt(v[f"ok_{k}"]) for k in detail_cols + ["pk", "join_f1", "column_mapping"]) + " |")

    (in_dir / "scores_11metrics.md").write_text("\n".join(lines) + "\n")

    with open(in_dir / "by_config_11metrics.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            ["config", "rank_main", "objective", "S", "M", "O",
             "objective_strict", "objective_okonly"]
            + [f"main_{k}" for k in detail_cols]
            + [f"ok_{k}" for k in detail_cols + DIAG_EXTRA]
        )
        for c in ranked:
            v = cfg_stats[c]
            w.writerow(
                [c, rank_map[c]]
                + [fmt(v[k]) for k in ("objective", "S", "M", "O", "strict", "okonly")]
                + [fmt(v[f"main_{k}"]) for k in detail_cols]
                + [fmt(v[f"ok_{k}"]) for k in detail_cols + DIAG_EXTRA]
            )

    print("\n".join(lines))


if __name__ == "__main__":
    main()
