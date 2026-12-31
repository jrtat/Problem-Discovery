#!/usr/bin/env python3
"""Normalize, validate, and register T3 v2 refined ontologies into a T2-compatible t1-results directory.

Input:
    <runs_dir>/<label>/<dataset>/ontology/<unit>/<unit>.{semantic_model,ontology,mapping}.yaml

Output:
    <out_dir>/
        runs/t3v2-<label>/<dataset>-<unit>/eob/<unit>.{semantic_model,ontology,mapping}.yaml
        summary.csv
        validation.jsonl
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import shutil
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
HARNESS_DIR = SCRIPT_DIR.parent
sys.path.insert(0, str(HARNESS_DIR))

from eob_t3.refine_v2 import _resolve_python, _validate_unit_dir

QUOTED_COL_RE = re.compile(r'^"([^"]+)"\."([^"]+)"')


def _normalize_yaml_text(text: str, dataset: str, unit: str, kind: str) -> tuple[str, dict]:
    """Fix unit-relative lake path leaks (lake/<dataset>/<unit>/ or lake/<unit>/ -> lake/) and quoted mapping exprs."""
    stats = {"path_fixes": 0, "quote_fixes": 0}
    for prefix in (f"lake/{dataset}/{unit}/", f"lake/{unit}/"):
        cnt = text.count(prefix)
        if cnt:
            text = text.replace(prefix, "lake/")
            stats["path_fixes"] += cnt
    if kind == "mapping" and QUOTED_COL_RE.search(text):
        import yaml
        doc = yaml.safe_load(text)
        changed = 0

        def walk(obj):
            nonlocal changed
            if isinstance(obj, dict):
                for k, v in obj.items():
                    if k == "expression" and isinstance(v, str) and QUOTED_COL_RE.match(v):
                        obj[k] = QUOTED_COL_RE.sub(r"\1.\2", v, count=1)
                        changed += 1
                    else:
                        walk(v)
            elif isinstance(obj, list):
                for it in obj:
                    walk(it)

        walk(doc)
        if changed:
            text = yaml.safe_dump(doc, sort_keys=False, allow_unicode=True)
            stats["quote_fixes"] = changed
    return text, stats


def main() -> int:
    ap = argparse.ArgumentParser(description="Prepare T2-ready t1-results registry from T3 v2 refined outputs")
    ap.add_argument("--runs-dir", required=True, help="Root of T3 v2 runs (<runs>/<label>/<dataset>/ontology/<unit>/)")
    ap.add_argument("--bundle-dir", required=True, help="Path to t3-v2-handoff directory")
    ap.add_argument("--out-dir", required=True, help="Output T2-ready directory (e.g. data/t1-results-t3-v2)")
    ap.add_argument("--python-exe", default=None)
    args = ap.parse_args()

    runs_root = Path(args.runs_dir).resolve()
    bundle_dir = Path(args.bundle_dir).resolve()
    out_root = Path(args.out_dir).resolve()
    python_exe = _resolve_python(args.python_exe)
    guide_dir = HARNESS_DIR / "guide"

    plan = json.loads((bundle_dir / "t3_v2_plan.json").read_text(encoding="utf-8"))
    splits = json.loads((bundle_dir / "data" / "splits_v2.json").read_text(encoding="utf-8"))
    units_by_ds: dict[str, list[str]] = {}
    for u in splits["units"]:
        units_by_ds.setdefault(u["dataset"], []).append(u["unit"])

    out_runs = out_root / "runs"
    out_runs.mkdir(parents=True, exist_ok=True)

    summary_rows = []
    val_records = []

    for cfg in plan["configs"]:
        label = cfg["label"]
        t3_cfg_dir = runs_root / label
        if not t3_cfg_dir.is_dir():
            print(f"[SKIP] Missing config dir: {t3_cfg_dir}")
            continue
        n_present, n_ok, tot_path_fixes, tot_quote_fixes = 0, 0, 0, 0
        for ds in ("bi-bench", "fdabench", "kramabench"):
            onto_ds_dir = t3_cfg_dir / ds / "ontology"
            if not onto_ds_dir.is_dir():
                print(f"  [WARN] Missing {label}/{ds}/ontology")
                continue
            for u in sorted(units_by_ds[ds]):
                src_u = onto_ds_dir / u
                if not src_u.is_dir() or not any(src_u.glob("*.yaml")):
                    continue
                n_present += 1
                slug = f"{ds}-{u}"
                dst_eob = out_runs / f"t3v2-{label}" / slug / "eob"
                if dst_eob.exists():
                    shutil.rmtree(dst_eob)
                dst_eob.mkdir(parents=True)

                u_path_fixes, u_quote_fixes = 0, 0
                for kind in ("semantic_model", "ontology", "mapping"):
                    # Support either <unit>.semantic_model.yaml or <unit>.core_semantic_model.yaml
                    src_f = src_u / f"{u}.{kind}.yaml"
                    if not src_f.exists() and kind == "semantic_model":
                        alt = src_u / f"{u}.core_semantic_model.yaml"
                        if alt.exists():
                            src_f = alt
                    if not src_f.exists():
                        continue
                    txt = src_f.read_text(encoding="utf-8", errors="replace")
                    norm_txt, st = _normalize_yaml_text(txt, ds, u, kind)
                    u_path_fixes += st["path_fixes"]
                    u_quote_fixes += st["quote_fixes"]
                    (dst_eob / f"{u}.{kind}.yaml").write_text(norm_txt, encoding="utf-8")

                tot_path_fixes += u_path_fixes
                tot_quote_fixes += u_quote_fixes
                vres = _validate_unit_dir(python_exe, guide_dir, dst_eob, u)
                if vres["ok"]:
                    n_ok += 1
                status = "ok" if vres["ok"] else "invalid"
                summary_rows.append({
                    "method": "t3v2",
                    "model": label,
                    "dataset": ds,
                    "unit": u,
                    "status": status,
                    "eob_dir": "eob",
                    "check_eob": vres["check_eob"],
                })
                val_records.append({
                    "label": label,
                    "dataset": ds,
                    "unit": u,
                    "status": status,
                    "path_fixes": u_path_fixes,
                    "quote_fixes": u_quote_fixes,
                    **vres,
                })

        print(
            f"[REG] t3v2-{label:36s}: {n_ok:2d}/{n_present:2d} valid | "
            f"path_fixes={tot_path_fixes} quote_fixes={tot_quote_fixes}"
        )

    csv_path = out_root / "summary.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as cf:
        w = csv.DictWriter(cf, fieldnames=["method", "model", "dataset", "unit", "status", "eob_dir", "check_eob"])
        w.writeheader()
        w.writerows(summary_rows)

    val_path = out_root / "validation.jsonl"
    with open(val_path, "w", encoding="utf-8") as vf:
        for r in val_records:
            vf.write(json.dumps(r, ensure_ascii=False) + "\n")

    print(f"\nWrote {len(summary_rows)} rows to {csv_path} and {val_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
