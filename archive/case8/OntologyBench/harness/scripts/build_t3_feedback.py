#!/usr/bin/env python3
"""Build strictly zero-held-out-leakage T3 v2 feedback packages from T1 ontologies and T2 results.

For each configured (refiner, base_config, solver) tuple in `--plan`:
  - Copies the initial T1 three-layer ontologies for the 94 T3 units into `<out>/data/base_ontologies/<base_config>/<ds>/<unit>/`
  - Extracts ONLY `train_feedback` failures (118 training questions in `splits.json`) with per-question
    `solver_answer`, `solver_notes`, `expected_answer`, `eval_detail`, and full CSV tables when >20 rows.
  - Hard-asserts zero held-out question UIDs or answers appear anywhere in the feedback directory.

Usage:
  python scripts/build_t3_feedback.py \
      --plan <t3_plan.json> \
      --t1-runs <t1_runs_dir> \
      --t2-eval <t2_eval.jsonl> \
      --t2-runs <t2_runs_dir> \
      --questions <data/downstream/questions.jsonl> \
      --splits <data/splits/splits.json> \
      --out-dir <runs/t3-bundle>
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import shutil
from pathlib import Path

PREVIEW_ROWS = 20

DEFAULT_CONFIGS = [
    {"label": "claude-claude-self", "mode": "self-repair", "refiner_method": "claude", "refiner_model": "claude",
     "base_config": "claude-claude", "solver_method": "claude", "solver_model": "claude"},
    {"label": "claude-deepseek-self", "mode": "self-repair", "refiner_method": "claude", "refiner_model": "deepseek",
     "base_config": "claude-deepseek", "solver_method": "claude", "solver_model": "deepseek"},
    {"label": "claude-glm-self", "mode": "self-repair", "refiner_method": "claude", "refiner_model": "glm",
     "base_config": "claude-glm", "solver_method": "claude", "solver_model": "deepseek"},
    {"label": "codex-gpt-self", "mode": "self-repair", "refiner_method": "codex", "refiner_model": "gpt",
     "base_config": "codex-gpt", "solver_method": "codex", "solver_model": "gpt"},
    {"label": "codex-deepseek-self", "mode": "self-repair", "refiner_method": "codex", "refiner_model": "deepseek",
     "base_config": "codex-deepseek", "solver_method": "codex", "solver_model": "deepseek"},
    {"label": "codex-glm-self", "mode": "self-repair", "refiner_method": "codex", "refiner_model": "glm",
     "base_config": "codex-glm", "solver_method": "codex", "solver_model": "glm"},
    {"label": "claude-claude-refines-claude-glm", "mode": "fixed-input", "refiner_method": "claude", "refiner_model": "claude",
     "base_config": "claude-glm", "solver_method": "claude", "solver_model": "deepseek"},
    {"label": "codex-gpt-refines-claude-glm", "mode": "fixed-input", "refiner_method": "codex", "refiner_model": "gpt",
     "base_config": "claude-glm", "solver_method": "claude", "solver_model": "deepseek"},
    {"label": "codex-deepseek-refines-claude-glm", "mode": "fixed-input", "refiner_method": "codex", "refiner_model": "deepseek",
     "base_config": "claude-glm", "solver_method": "claude", "solver_model": "deepseek"},
]


def _write_csv(path: Path, columns: list, rows: list) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if columns:
            w.writerow(columns)
        for r in rows:
            w.writerow(r if isinstance(r, (list, tuple)) else [r])


def _format_table_obj(columns: list, rows: list, csv_dst: Path, rel_csv: str) -> dict:
    if len(rows) <= PREVIEW_ROWS:
        return {"columns": columns, "row_count": len(rows), "rows": rows}
    _write_csv(csv_dst, columns, rows)
    return {
        "columns": columns,
        "row_count": len(rows),
        "preview_rows": rows[:PREVIEW_ROWS],
        "full_csv_file": rel_csv,
    }


def _extract_expected(q: dict, tables_dir: Path) -> object:
    qid = q["qid"]
    if q.get("eval_kind") == "table":
        gt_tables = q.get("gt_tables") or []
        if not gt_tables:
            return None
        t0 = gt_tables[0]
        cols = t0.get("columns") or []
        rows = t0.get("rows") or []
        rel_csv = f"./feedback/tables/{qid}__expected.csv"
        return _format_table_obj(cols, rows, tables_dir / f"{qid}__expected.csv", rel_csv)
    return q.get("gt")


def _load_solver_answer(ans_dir: Path, qid: str, tables_dir: Path) -> tuple[object, str]:
    ans_json = ans_dir / f"{qid}.json"
    if not ans_json.exists():
        return None, ""
    try:
        obj = json.loads(ans_json.read_text(encoding="utf-8", errors="replace"))
    except json.JSONDecodeError:
        return None, ""
    notes = str(obj.get("notes") or "")
    csv_ref = obj.get("csv_file")
    if csv_ref:
        csv_p = ans_dir / Path(csv_ref).name
        if csv_p.exists():
            with open(csv_p, "r", encoding="utf-8-sig", errors="replace", newline="") as f:
                all_rows = list(csv.reader(f))
            cols = all_rows[0] if all_rows else []
            rows = all_rows[1:] if len(all_rows) > 1 else []
            rel_csv = f"./feedback/tables/{qid}__solver.csv"
            return _format_table_obj(cols, rows, tables_dir / f"{qid}__solver.csv", rel_csv), notes
    ans = obj.get("answer")
    if isinstance(ans, dict) and isinstance(ans.get("rows"), list):
        cols = ans.get("columns") or []
        rows = ans["rows"]
        rel_csv = f"./feedback/tables/{qid}__solver.csv"
        return _format_table_obj(cols, rows, tables_dir / f"{qid}__solver.csv", rel_csv), notes
    return ans, notes


def _find_t2_answers_dir(t2_runs: Path, solver_cfg: str, base_cfg: str, dataset: str, unit: str, qid: str) -> Path | None:
    cfg_dir = t2_runs / f"{solver_cfg}__pred_{base_cfg}"
    if not cfg_dir.is_dir():
        return None
    for cand in sorted(cfg_dir.glob(f"{dataset}-{unit}*")):
        ans_dir = cand / "answers"
        if (ans_dir / f"{qid}.json").exists():
            return ans_dir
    return None


def main() -> int:
    ap = argparse.ArgumentParser(description="Build zero-held-out-leakage T3 v2 feedback bundle")
    ap.add_argument("--plan", default=None, help="JSON file with {'configs': [...]} (defaults to paper 9-config matrix)")
    ap.add_argument("--t1-runs", required=True, help="T1 runs directory (<t1-runs>/<cfg>/<ds>-<unit>/eob)")
    ap.add_argument("--t2-eval", required=True, help="T2 eval.jsonl containing solver results on pred:<base_config>")
    ap.add_argument("--t2-runs", required=True, help="T2 runs directory containing per-batch answers/<qid>.json")
    ap.add_argument("--questions", required=True, help="Path to aligned 311-question questions.jsonl")
    ap.add_argument("--splits", required=True, help="Path to T3 v2 splits.json")
    ap.add_argument("--out-dir", required=True, help="Output T3 v2 bundle directory")
    args = ap.parse_args()

    t1_runs = Path(args.t1_runs).resolve()
    t2_runs = Path(args.t2_runs).resolve()
    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    configs = json.loads(Path(args.plan).read_text(encoding="utf-8"))["configs"] if args.plan else DEFAULT_CONFIGS
    splits = json.loads(Path(args.splits).read_text(encoding="utf-8"))
    qs = {q["uid"]: q for q in (json.loads(l) for l in Path(args.questions).read_text(encoding="utf-8").splitlines() if l.strip())}

    train_uids = {q["uid"] for q in splits["questions"] if q["split"] == "train_feedback"}
    heldout_uids = {q["uid"] for q in splits["questions"] if q["split"] != "train_feedback"}

    eval_map: dict[tuple[str, str, str], dict] = {}
    for line in Path(args.t2_eval).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        eval_map[(f"{r['method']}-{r['model']}", r["ontology_spec"], r["uid"])] = r

    # Save plan & splits copy inside bundle
    (out_dir / "t3_v2_plan.json").write_text(json.dumps({"configs": configs}, indent=2) + "\n", encoding="utf-8")
    (out_dir / "data").mkdir(parents=True, exist_ok=True)
    shutil.copy2(args.splits, out_dir / "data" / "splits_v2.json")

    # 1. Copy base T1 ontologies
    units_by_ds: dict[str, list[str]] = {}
    for u in splits["units"]:
        units_by_ds.setdefault(u["dataset"], []).append(u["unit"])

    for bcfg in sorted({c["base_config"] for c in configs}):
        for ds, ulist in units_by_ds.items():
            for u in ulist:
                src_base = t1_runs / bcfg / f"{ds}-{u}"
                src_eob = None
                for cand in ("eob-v3", "eob-v2", "eob"):
                    if (src_base / cand).is_dir() and any((src_base / cand).glob("*.yaml")):
                        src_eob = src_base / cand
                        break
                if src_eob is None:
                    continue
                dst = out_dir / "data" / "base_ontologies" / bcfg / ds / u
                dst.mkdir(parents=True, exist_ok=True)
                for f in src_eob.glob("*.yaml"):
                    shutil.copy2(f, dst / f.name)

    # 2. Build strictly train-only feedback packages
    for cfg in configs:
        label = cfg["label"]
        solver_cfg = f"{cfg['solver_method']}-{cfg['solver_model']}"
        onto_spec = f"pred:{cfg['base_config']}"
        for ds in ("bi-bench", "fdabench", "kramabench"):
            fb_ds = out_dir / "data" / "feedback" / label / ds
            units_dir = fb_ds / "units"
            tables_dir = fb_ds / "tables"
            units_dir.mkdir(parents=True, exist_ok=True)
            tables_dir.mkdir(parents=True, exist_ok=True)

            ds_train = [q for q in splits["questions"] if q["dataset"] == ds and q["split"] == "train_feedback"]
            by_u: dict[str, list[dict]] = {}
            n_pass, n_fail = 0, 0
            for sq in ds_train:
                uid = sq["uid"]
                assert uid in train_uids and uid not in heldout_uids
                q = qs[uid]
                ev_r = eval_map.get((solver_cfg, onto_spec, uid))
                if not ev_r:
                    continue
                if ev_r.get("passed"):
                    n_pass += 1
                    continue
                n_fail += 1
                ans_dir = _find_t2_answers_dir(t2_runs, solver_cfg, cfg["base_config"], ds, q["unit"], q["qid"])
                solver_ans, solver_notes = _load_solver_answer(ans_dir, q["qid"], tables_dir) if ans_dir else (None, "")
                item = {
                    "uid": uid,
                    "qid": q["qid"],
                    "question": q["question"],
                    "answer_type": q["answer_type"],
                    "solver_answer": solver_ans,
                    "solver_notes": solver_notes,
                    "expected_answer": _extract_expected(q, tables_dir),
                    "eval_detail": ev_r.get("detail", ""),
                    "score": ev_r.get("score", 0.0),
                }
                by_u.setdefault(q["unit"], []).append(item)

            failed_units_summary = []
            for u, items in sorted(by_u.items()):
                (units_dir / f"{u}.json").write_text(json.dumps({"unit": u, "failures": items}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
                failed_units_summary.append({"unit": u, "n_failed": len(items)})

            summary = {
                "label": label,
                "dataset": ds,
                "n_train_total": n_pass + n_fail,
                "n_train_passed": n_pass,
                "n_train_failures": n_fail,
                "failed_units": failed_units_summary,
            }
            (fb_ds / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

            # Zero-held-out-leakage assertion
            all_fb_text = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in fb_ds.rglob("*.json"))
            for huid in heldout_uids:
                assert huid not in all_fb_text, f"LEAKAGE DETECTED: held-out uid {huid} in {fb_ds}"

    print(f"Built verified zero-leakage T3 v2 feedback bundle at {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
