"""Leak-free agent view of an Ossie + EOB ontology directory.

Strips provenance, human review metadata, annotator notes, confidence / llm_confidence, origin tags,
and any gold/GT internal comments so the downstream agent sees only clean structural + semantic knowledge
(identical format whether the source is gold or a T1-constructed ontology).

Also resolves switchable ontology specs:
  - "none"             -> no ontology provided (Setting A)
  - "gold"             -> <EOB_GOLD_DIR>/<dataset>/<unit>/ (Setting C)
  - "pred:<config>"    -> <EOB_T1_DIR>/runs/<config>/<dataset>-<unit>/<eob_dir>/ (Setting B)
  - "path:<dir>"       -> explicit directory containing the three Ossie YAML files
"""
from __future__ import annotations

import csv
import json
import os
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = ROOT.parent
DEFAULT_DATA = Path(os.environ.get("EOB_DATA_DIR", str(REPO_ROOT.parent / "data")))
GOLD = Path(os.environ.get("EOB_GOLD_DIR", str(DEFAULT_DATA / "gold-ontology")))
T1 = Path(os.environ.get("EOB_T1_DIR", str(ROOT / "runs" / "t1")))

# Keys inside EOB custom_extensions JSON that carry annotator/provenance/verification meta (strip for agents)
STRIP_EOB_KEYS = {
    "provenance",
    "human_review",
    "llm_confidence",
    "confidence",
    "note",
    "notes",
    "evidence",
    "origin",
    "gt_id",
    "gt_relationship_id",
    "pbi_relationship_id",
    "annotations",
}

_T1_INDEX: dict[tuple[str, str, str], dict] | None = None


def _t1_index() -> dict[tuple[str, str, str], dict]:
    global _T1_INDEX
    if _T1_INDEX is None:
        idx = {}
        summary = T1 / "summary.csv"
        if summary.exists():
            with summary.open("r", encoding="utf-8") as f:
                for r in csv.DictReader(f):
                    cfg = f"{r['method']}-{r['model']}"
                    idx[(cfg, r["dataset"], r["unit"])] = r
        _T1_INDEX = idx
    return _T1_INDEX


def resolve_ontology_dir(spec: str, dataset: str, unit: str) -> tuple[Path | None, str]:
    """Return (source_dir_or_None, status_tag).

    status_tag is one of: 'none', 'gold', 'pred_ok', 'pred_invalid_used', 'missing_fallback', 'explicit'.
    """
    if spec == "none":
        return None, "none"
    if spec == "gold":
        d = GOLD / dataset / unit
        return (d if d.is_dir() else None), ("gold" if d.is_dir() else "missing_fallback")
    if spec.startswith("path:"):
        d = Path(spec[5:])
        return (d if d.is_dir() else None), ("explicit" if d.is_dir() else "missing_fallback")
    if spec.startswith("pred:"):
        cfg = spec[5:]
        row = _t1_index().get((cfg, dataset, unit))
        if not row or not row.get("eob_dir"):
            return None, "missing_fallback"
        st = row.get("status", "")
        if st not in ("ok", "invalid"):
            return None, "missing_fallback"
        d = T1 / "runs" / cfg / f"{dataset}-{unit}" / row["eob_dir"]
        if not d.is_dir() or not list(d.glob("*.semantic_model.yaml")):
            return None, "missing_fallback"
        return d, ("pred_ok" if st == "ok" else "pred_invalid_used")
    raise ValueError(f"Unknown ontology spec: {spec!r} (expected 'none', 'gold', 'pred:<cfg>', or 'path:<dir>')")


def _clean_eob_dict(d: Any) -> Any:
    if isinstance(d, dict):
        return {k: _clean_eob_dict(v) for k, v in d.items() if k not in STRIP_EOB_KEYS}
    if isinstance(d, list):
        return [_clean_eob_dict(x) for x in d]
    return d


def _clean_doc(node: Any) -> Any:
    if isinstance(node, dict):
        out = {}
        for k, v in node.items():
            if k == "custom_extensions" and isinstance(v, list):
                new_ces = []
                for ce in v:
                    if isinstance(ce, dict) and ce.get("vendor_name") == "EOB":
                        raw = ce.get("data")
                        try:
                            parsed = raw if isinstance(raw, dict) else json.loads(raw or "{}")
                        except Exception:  # noqa: BLE001
                            parsed = {}
                        cleaned = _clean_eob_dict(parsed)
                        if cleaned:
                            ce_copy = dict(ce)
                            ce_copy["data"] = json.dumps(cleaned, ensure_ascii=False)
                            new_ces.append(ce_copy)
                    else:
                        new_ces.append(ce)
                if new_ces:
                    out[k] = new_ces
            else:
                out[k] = _clean_doc(v)
        return out
    if isinstance(node, list):
        return [_clean_doc(x) for x in node]
    return node


def export_agent_view(src_dir: Path, dst_dir: Path, unit: str) -> list[str]:
    """Write cleaned three-layer Ossie YAML files into dst_dir (stripping YAML comments and meta)."""
    dst_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for suffix in ("semantic_model.yaml", "ontology.yaml", "mapping.yaml"):
        matches = sorted(src_dir.glob(f"*.{suffix}"))
        if not matches:
            continue
        doc = yaml.safe_load(matches[0].read_text(encoding="utf-8")) or {}
        cleaned = _clean_doc(doc)
        out_name = f"{unit}.{suffix}"
        (dst_dir / out_name).write_text(
            yaml.safe_dump(cleaned, sort_keys=False, allow_unicode=True, width=120),
            encoding="utf-8",
        )
        written.append(out_name)
    return written
