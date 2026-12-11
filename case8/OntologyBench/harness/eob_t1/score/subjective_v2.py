"""Layered high-information subjective ontology evaluation (v2, S / M / O).

Constructs a deterministic, zero-sampling-variance high-information slice over all 109 frozen gold units:
- S layer: unit overview (109), all datasets (1,157), high-semantics fields (1,857: unit/value_labels/na_values/
  conditional_mappings/nl_only, ai_context.instructions, or description >= 150 chars).
- M layer: mapping paths of the same high-semantics fields + conditional_mappings across all units.
- O layer: all EntityType concepts (1,303; excluding ValueTypes).

Anchors every slice item to physical lake files / columns (or column-anchored Hungarian concept matching for O),
merges `description` + `ai_context.instructions`, and assigns 0 (without calling the LLM) when the candidate omits
an item or leaves its text empty. This eliminates the selection bias of v1 (which only scored matched non-empty pairs).
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import time
import urllib.request
from collections import defaultdict
from pathlib import Path
from typing import Any

import numpy as np
from scipy.optimize import linear_sum_assignment

from .core import LakeIndex, build_model, eob, gold_lake_map, load_yaml, source_column
from .judge import summary as col_summary
from .layers import ao_native_labels

HERE = Path(__file__).resolve().parent
RUBRIC_V2 = (HERE / "rubric" / "subjective_v2.md").read_text(encoding="utf-8")
API_BASE = (os.environ.get("EOB_JUDGE_BASE_URL") or os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")).rstrip("/")
API_KEY_ENV = os.environ.get("EOB_JUDGE_API_KEY_ENV", "OPENAI_API_KEY")
DEFAULT_MODEL = os.environ.get("EOB_JUDGE_MODEL", "deepseek-v4.1-flash")

SO_CRITERIA = ("accuracy", "groundedness", "completeness")
M_CRITERIA = ("role_fidelity", "disambiguation")
HIGH_FIELD_DESC_MIN_CHARS = 150


# ------------------------------------------------------------------ text & anchor helpers
def _combine_text(desc: Any, ai_ctx: Any, extra: str = "") -> str:
    parts = []
    if isinstance(desc, str) and desc.strip():
        parts.append(desc.strip())
    if isinstance(ai_ctx, dict):
        inst = ai_ctx.get("instructions")
        if isinstance(inst, str) and inst.strip():
            parts.append(f"[instructions] {inst.strip()}")
    elif isinstance(ai_ctx, str) and ai_ctx.strip():
        parts.append(f"[instructions] {ai_ctx.strip()}")
    if extra and extra.strip():
        parts.append(extra.strip())
    return "\n".join(parts)


def _truncate(text: str, max_chars: int = 900) -> str:
    text = text.strip()
    if len(text) <= max_chars:
        return text
    return text[: max_chars - 3].rstrip() + "..."


def _load_human_revised_targets(gold_root: Path, ds: str, unit: str) -> dict[str, set[str]]:
    """Parse `<dataset>/_merge_log.jsonl` for human-revised description/semantic items in `unit`."""
    res: dict[str, set[str]] = {"concepts": set(), "datasets": set(), "fields": set(), "raw_paths": set()}
    p = gold_root / ds / "_merge_log.jsonl"
    if not p.exists():
        return res
    for line in p.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            r = json.loads(line)
        except json.JSONDecodeError:
            continue
        if str(r.get("unit")) != str(unit):
            continue
        path = str(r.get("path") or "")
        field = str(r.get("field") or "")
        if "description" not in field and "ai_context" not in field and "annotations" not in path:
            continue
        res["raw_paths"].add(path)
        m = re.search(r"\.ontology\.yaml/ontology/([^/]+)", path)
        if m:
            res["concepts"].add(m.group(1))
        m = re.search(r"\.mapping\.yaml/annotations/([^/]+)", path)
        if m:
            res["concepts"].add(m.group(1))
        m = re.search(r"\.semantic_model\.yaml/datasets/([^/]+)/fields/([^/]+)", path)
        if m:
            res["fields"].add(f"{m.group(1)}.{m.group(2)}")
        else:
            m2 = re.search(r"\.semantic_model\.yaml/datasets/([^/]+)$", path)
            if m2:
                res["datasets"].add(m2.group(1))
    return res


def _match_concepts_strict(gold_labels: dict, pred_labels: dict, min_jaccard: float = 0.5) -> dict[str, str]:
    """Return {gold_concept: pred_concept} using Hungarian matching after zeroing edges < min_jaccard."""
    def cols(labels):
        out: dict[str, set] = {}
        for a, cs in labels.items():
            for c in cs:
                out.setdefault(c, set()).add(a)
        return out

    gc, pc = cols(gold_labels), cols(pred_labels)
    gl, pl = sorted(gc), sorted(pc)
    if not gl or not pl:
        return {}
    m = np.zeros((len(gl), len(pl)))
    for i, g in enumerate(gl):
        for j, q in enumerate(pl):
            inter = len(gc[g] & pc[q])
            if inter:
                jacc = inter / len(gc[g] | pc[q])
                if jacc >= min_jaccard:
                    m[i, j] = jacc
    rows, colsi = linear_sum_assignment(-m)
    return {gl[i]: pl[j] for i, j in zip(rows, colsi) if m[i, j] >= min_jaccard}


def _extract_mapping_paths(unit_dir: Path, model, lake: LakeIndex, is_ao: bool = False) -> dict[tuple[str, str], list[str]]:
    """Extract canonical binding paths per physical anchor (file, source_col):
    e.g., `User.age_group [ValueType: AgeGroupCode]`.
    """
    sm = load_yaml(next(iter(sorted(unit_dir.glob("*.semantic_model.yaml"))), unit_dir / "missing"))
    on = load_yaml(next(iter(sorted(unit_dir.glob("*.ontology.yaml"))), unit_dir / "missing"))
    mp = load_yaml(next(iter(sorted(unit_dir.glob("*.mapping.yaml"))), unit_dir / "missing"))

    cols_of = {
        ds.get("name"): {f.get("name"): source_column(f) for f in ds.get("fields") or [] if isinstance(f, dict)}
        for ds in sm.get("datasets") or [] if isinstance(ds, dict) and ds.get("name")
    }
    names = sorted(cols_of, key=len, reverse=True)

    def anchors_of(expr: str) -> list[tuple[str, str]]:
        if not isinstance(expr, str):
            return []
        expr_clean = expr.strip()
        for n in names:
            if expr_clean.startswith(n + "."):
                fld = expr_clean[len(n) + 1:].strip('"` ')
                key = model.tables.get(n)
                if key:
                    scol = cols_of.get(n, {}).get(fld, fld)
                    return [(f, scol) for f in sorted(key)]
        return []

    vt_info: dict[str, str] = {}
    rel_target: dict[tuple[str, str], str] = {}
    for c in on.get("ontology") or []:
        if not isinstance(c, dict) or not c.get("concept"):
            continue
        cname = c["concept"]
        if c.get("type") == "ValueType":
            ext = c.get("extends") or []
            ext_s = ",".join(ext if isinstance(ext, list) else [str(ext)])
            desc = (c.get("description") or "").strip()
            vt_info[cname] = f"{cname}({ext_s})" + (f": {desc[:120]}" if desc else "")
        for r in c.get("relationships") or []:
            if isinstance(r, dict) and r.get("name"):
                roles = [x.get("concept") for x in r.get("roles") or [] if isinstance(x, dict) and x.get("concept")]
                if roles:
                    rel_target[(cname, r["name"])] = roles[-1]

    out: dict[tuple[str, str], list[str]] = {}

    def add(expr: str, path_str: str):
        for a in anchors_of(expr):
            lst = out.setdefault(a, [])
            if path_str not in lst:
                lst.append(path_str)

    def walk_om(om: Any, entity: str, rel_chain: list[str]):
        if not isinstance(om, dict):
            return
        cur_c = om.get("concept")
        if isinstance(om.get("expression"), str):
            role_part = ".".join(rel_chain) if rel_chain else "self"
            vt_part = ""
            if cur_c and cur_c in vt_info:
                vt_part = f" [ValueType: {vt_info[cur_c]}]"
            elif cur_c and cur_c != entity:
                vt_part = f" [target: {cur_c}]"
            add(om["expression"], f"{entity}.{role_part}{vt_part}")
        for rm in om.get("referent_mappings") or []:
            if not isinstance(rm, dict):
                continue
            rname = rm.get("relationship") or "ref"
            tgt = rm.get("concept") or rel_target.get((cur_c or entity, rname))
            sub_om = dict(rm)
            if tgt and not sub_om.get("concept"):
                sub_om["concept"] = tgt
            walk_om(sub_om, entity, rel_chain + [rname])

    for cm in mp.get("concept_mappings") or []:
        if not isinstance(cm, dict) or not cm.get("concept"):
            continue
        ent = cm["concept"]
        for om in cm.get("object_mappings") or []:
            walk_om(om, ent, [])
        for lm in cm.get("link_mappings") or []:
            if not isinstance(lm, dict):
                continue
            walk_om(lm.get("object_mapping") or {}, ent, [])
            for ch in lm.get("children") or []:
                if not isinstance(ch, dict):
                    continue
                rname = ch.get("relationship") or "attr"
                ch_om = dict(ch.get("object_mapping") or {})
                if not ch_om.get("concept") and (ent, rname) in rel_target:
                    ch_om["concept"] = rel_target[(ent, rname)]
                walk_om(ch_om, ent, [rname])

    # Supplement auto-ontology native semantic_layer terms (Ossie exporter omits tables without PK)
    if is_ao:
        native = load_yaml(unit_dir.parent / "raw" / "auto-ontology-model.yaml")
        def _slug(s: str) -> str:
            return re.sub(r"[^a-z0-9]+", "_", str(s or "").lower()).strip("_")
        def _compact(s: str) -> str:
            return re.sub(r"[^a-z0-9]+", "", str(s or "").lower())
        tables_ci = {str(k).lower(): v for k, v in model.tables.items() if v}
        tables_slug = {_slug(k): v for k, v in model.tables.items() if v}
        lake_by_slug: dict[str, list[str]] = defaultdict(list)
        for lf in lake.files:
            stem = os.path.splitext(os.path.basename(lf))[0]
            lake_by_slug[_slug(stem)].append(lf)

        def _resolve_ao_table(tname):
            if not tname or not isinstance(tname, str):
                return None
            key = model.tables.get(tname) or tables_ci.get(tname.lower())
            if key:
                return key
            sl = _slug(tname)
            if sl in lake_by_slug and len(lake_by_slug[sl]) == 1:
                return frozenset(lake_by_slug[sl])
            if sl in tables_slug:
                return tables_slug[sl]
            return lake.resolve(tname, tname)

        onto_by_compact = {_compact(c): c for c in model.concept_desc}
        cols = {}
        for db in (native.get("data_layer") or {}).get("databases") or []:
            for sc in db.get("schemas") or []:
                for t in sc.get("tables") or []:
                    key = _resolve_ao_table(t.get("name"))
                    for c in t.get("columns") or []:
                        cols[c.get("id")] = (key, c.get("name"))
        for term in (native.get("semantic_layer") or {}).get("terms") or []:
            tname = term.get("name") or ""
            if not tname:
                continue
            cname = onto_by_compact.get(_compact(tname), tname)
            tdesc = (term.get("description") or "").strip()[:120]
            for at in term.get("columns_attributes") or []:
                key, col = cols.get(at.get("column_id"), (None, None))
                for f in sorted(key or []):
                    lst = out.setdefault((f, col), [])
                    if not lst:
                        s = f"{cname} (Term:{tname}" + (f"; {tdesc})" if tdesc else ")")
                        lst.append(s)

    return out


def _extract_conditional_mappings(unit_dir: Path, model) -> list[dict]:
    """Return list of {anchors: [(f, col), ...], text: str} for EOB conditional_mappings in mapping.yaml."""
    sm = load_yaml(next(iter(sorted(unit_dir.glob("*.semantic_model.yaml"))), unit_dir / "missing"))
    mp = load_yaml(next(iter(sorted(unit_dir.glob("*.mapping.yaml"))), unit_dir / "missing"))
    cols_of = {
        ds.get("name"): {f.get("name"): source_column(f) for f in ds.get("fields") or [] if isinstance(f, dict)}
        for ds in sm.get("datasets") or [] if isinstance(ds, dict) and ds.get("name")
    }
    names = sorted(cols_of, key=len, reverse=True)

    def anchors_in_str(s: str) -> set[tuple[str, str]]:
        found = set()
        for n in names:
            for m in re.finditer(rf"(?<![\w]){re.escape(n)}\.([A-Za-z0-9_@\-]+)", s):
                fld = m.group(1)
                key = model.tables.get(n)
                if key:
                    scol = cols_of.get(n, {}).get(fld, fld)
                    for f in key:
                        found.add((f, scol))
        return found

    me = eob(mp)
    cms = me.get("conditional_mappings") or []
    out = []
    for idx, cm in enumerate(cms):
        if not isinstance(cm, dict):
            continue
        blob = json.dumps(cm, ensure_ascii=False)
        ancs = sorted(anchors_in_str(blob))
        summary_obj = {k: cm[k] for k in ("target", "when", "roles", "description") if cm.get(k) is not None}
        out.append({
            "idx": idx,
            "target": str(cm.get("target") or f"cond_{idx}"),
            "anchors": ancs,
            "text": _truncate(json.dumps(summary_obj, ensure_ascii=False), 700),
        })
    return out


# ------------------------------------------------------------------ slice builder (deterministic from frozen gold)
def build_unit_slice(gold_root: Path, lake_root: Path, meta_root: Path, ds: str, unit: str) -> list[dict]:
    """Build deterministic high-information slice items for one gold unit."""
    udir = gold_root / ds / unit
    lake = LakeIndex(lake_root / ds / unit)
    gmap = gold_lake_map(meta_root, ds, unit)
    gmodel = build_model(udir, unit, lake, gmap)

    sm = load_yaml(next(udir.glob("*.semantic_model.yaml")))
    on = load_yaml(next(udir.glob("*.ontology.yaml")))
    revised = _load_human_revised_targets(gold_root, ds, unit)
    g_mp_paths = _extract_mapping_paths(udir, gmodel, lake, is_ao=False)
    g_conds = _extract_conditional_mappings(udir, gmodel)

    items: list[dict] = []

    # 1. S-layer: Unit overview
    u_text = _combine_text(sm.get("description"), sm.get("ai_context"))
    if u_text:
        items.append({
            "item_id": f"{ds}/{unit}::S::unit",
            "dataset": ds,
            "unit": unit,
            "layer": "S",
            "mode": "SO",
            "kind": "unit",
            "name": f"{ds}/{unit}",
            "gold_text": _truncate(u_text, 1000),
            "human_revised": False,
            "anchors": [],
            "files": [],
        })

    # Cache column summaries per unit
    scache: dict[tuple[str, str], dict | None] = {}

    def get_col_data(anchors: list[tuple[str, str]]) -> dict | None:
        if not anchors:
            return None
        f, c = anchors[0]
        if (f, c) not in scache:
            scache[(f, c)] = col_summary(lake_root / ds / unit, f, c)
        return scache[(f, c)]

    # 2. S-layer: All datasets + High-information fields; M-layer: mapping paths of high-info fields
    for d in sm.get("datasets") or []:
        if not isinstance(d, dict) or not d.get("name"):
            continue
        dname = d["name"]
        dfiles = sorted(gmodel.tables.get(dname) or [])
        d_text = _combine_text(d.get("description"), d.get("ai_context"))
        if d_text and dfiles:
            items.append({
                "item_id": f"{ds}/{unit}::S::ds::{dname}",
                "dataset": ds,
                "unit": unit,
                "layer": "S",
                "mode": "SO",
                "kind": "dataset",
                "name": f"{dname} ({dfiles[0]}{' +more' if len(dfiles) > 1 else ''})",
                "gold_text": _truncate(d_text, 900),
                "human_revised": dname in revised["datasets"],
                "anchors": [],
                "files": dfiles,
            })

        for f in d.get("fields") or []:
            if not isinstance(f, dict) or not f.get("name"):
                continue
            fname = f["name"]
            scol = source_column(f)
            fe = eob(f)
            fai = (f.get("ai_context") or {}).get("instructions") if isinstance(f.get("ai_context"), dict) else None
            fdesc = str(f.get("description") or "")
            triggers = []
            if fe.get("unit"):
                triggers.append("unit")
            if fe.get("value_labels"):
                triggers.append("value_labels")
            if fe.get("na_values"):
                triggers.append("na_values")
            if fe.get("conditional_mappings"):
                triggers.append("conditional")
            if fe.get("nl_only"):
                triggers.append("nl_only")
            if fai:
                triggers.append("ai_context")
            if len(fdesc) >= HIGH_FIELD_DESC_MIN_CHARS:
                triggers.append("long_desc")
            if not triggers:
                continue

            anchors = [(fl, scol) for fl in dfiles]
            if not anchors:
                continue
            f_text = _combine_text(fdesc, f.get("ai_context"))
            if not f_text:
                continue
            data_sum = get_col_data(anchors)

            # S-layer field item
            items.append({
                "item_id": f"{ds}/{unit}::S::fld::{dname}.{fname}",
                "dataset": ds,
                "unit": unit,
                "layer": "S",
                "mode": "SO",
                "kind": "field",
                "name": f"{dname}.{fname} (col={scol})",
                "gold_text": _truncate(f_text, 900),
                "human_revised": f"{dname}.{fname}" in revised["fields"],
                "triggers": triggers,
                "anchors": [[fl, col] for fl, col in anchors[:10]],  # cap stored anchors for giant unions
                "all_anchor_count": len(anchors),
                "files": dfiles[:10],
                "data": data_sum,
            })

            # M-layer mapping path item for the same high-info field
            g_paths = []
            for a in anchors[:5]:
                for pth in g_mp_paths.get(a) or []:
                    if pth not in g_paths:
                        g_paths.append(pth)
            if g_paths:
                items.append({
                    "item_id": f"{ds}/{unit}::M::fld::{dname}.{fname}",
                    "dataset": ds,
                    "unit": unit,
                    "layer": "M",
                    "mode": "M",
                    "kind": "mapping_field",
                    "name": f"{dname}.{fname} (col={scol})",
                    "gold_text": _truncate(" | ".join(g_paths), 700),
                    "human_revised": f"{dname}.{fname}" in revised["fields"],
                    "triggers": triggers,
                    "anchors": [[fl, col] for fl, col in anchors[:10]],
                    "files": dfiles[:10],
                    "data": data_sum,
                })

    # 3. M-layer: Conditional mappings
    for cm in g_conds:
        items.append({
            "item_id": f"{ds}/{unit}::M::cond::{cm['idx']}",
            "dataset": ds,
            "unit": unit,
            "layer": "M",
            "mode": "M",
            "kind": "conditional_mapping",
            "name": f"conditional:{cm['target']}",
            "gold_text": cm["text"],
            "human_revised": False,
            "anchors": [[fl, col] for fl, col in cm["anchors"][:10]],
            "files": sorted({fl for fl, _ in cm["anchors"]})[:10],
        })

    # 4. O-layer: All EntityType concepts
    ent_anchors: dict[str, list[tuple[str, str]]] = {}
    for a, cs in gmodel.labels.items():
        for c in cs:
            ent_anchors.setdefault(c, []).append(a)

    for c in on.get("ontology") or []:
        if not isinstance(c, dict) or not c.get("concept"):
            continue
        if c.get("type") == "ValueType":
            continue
        cname = c["concept"]
        extra_parts = []
        if c.get("extends"):
            ext = c["extends"]
            extra_parts.append(f"[extends] {', '.join(ext if isinstance(ext, list) else [str(ext)])}")
        c_text = _combine_text(c.get("description"), c.get("ai_context"), " ".join(extra_parts))
        if not c_text:
            continue
        ancs = sorted(ent_anchors.get(cname) or [])
        items.append({
            "item_id": f"{ds}/{unit}::O::ent::{cname}",
            "dataset": ds,
            "unit": unit,
            "layer": "O",
            "mode": "SO",
            "kind": "entity",
            "name": cname,
            "gold_text": _truncate(c_text, 900),
            "human_revised": cname in revised["concepts"],
            "concept_name": cname,
            "has_anchors": bool(ancs),
            "anchors": [[fl, col] for fl, col in ancs[:10]],
            "files": sorted({fl for fl, _ in ancs})[:10],
        })

    return items


# ------------------------------------------------------------------ candidate text extraction
def extract_candidate_texts(
    unit_slice: list[dict],
    gold_root: Path,
    lake_root: Path,
    meta_root: Path,
    pred_dir: Path,
    ds: str,
    unit: str,
    is_ref: bool = False,
    is_ao: bool = False,
) -> list[dict]:
    """Align each gold slice item to the predicted ontology and attach `candidate_text` & `covered`."""
    lake = LakeIndex(lake_root / ds / unit)
    gmap = gold_lake_map(meta_root, ds, unit)
    gmodel = build_model(gold_root / ds / unit, unit, lake, gmap)
    pmodel = build_model(pred_dir, unit, lake, gmap if is_ref else None)
    if is_ao:
        ao_native_labels(pred_dir.parent, pmodel, lake)

    sm_files = sorted(pred_dir.glob("*.semantic_model.yaml"))
    on_files = sorted(pred_dir.glob("*.ontology.yaml"))
    sm = load_yaml(sm_files[0]) if sm_files else {}
    on = load_yaml(on_files[0]) if on_files else {}

    # Unit overview text
    pred_unit_text = _combine_text(sm.get("description"), sm.get("ai_context"))

    # Dataset texts indexed by file sets
    pred_ds_entries: list[tuple[set[str], str, str]] = []  # (files, name, text)
    # Field texts indexed by physical anchor (file, source_col)
    pred_field_texts: dict[tuple[str, str], list[str]] = {}
    for d in sm.get("datasets") or []:
        if not isinstance(d, dict) or not d.get("name"):
            continue
        dname = d["name"]
        dfiles = set(pmodel.tables.get(dname) or [])
        d_text = _combine_text(d.get("description"), d.get("ai_context"))
        if dfiles:
            pred_ds_entries.append((dfiles, dname, d_text))
        for f in d.get("fields") or []:
            if not isinstance(f, dict) or not f.get("name"):
                continue
            scol = source_column(f)
            f_text = _combine_text(f.get("description"), f.get("ai_context"))
            if not f_text:
                continue
            for fl in dfiles:
                lst = pred_field_texts.setdefault((fl, scol), [])
                if f_text not in lst:
                    lst.append(f_text)

    # M-layer predicted mapping paths & conditional mappings
    pred_mp_paths = _extract_mapping_paths(pred_dir, pmodel, lake, is_ao=is_ao)
    pred_conds = _extract_conditional_mappings(pred_dir, pmodel)

    # O-layer concept alignment (strict column-anchored Hungarian; name fallback ONLY for anchor-less abstract concepts)
    g2p_concept = _match_concepts_strict(gmodel.labels, pmodel.labels, min_jaccard=0.5)
    pred_ent_texts: dict[str, str] = {}
    for c in on.get("ontology") or []:
        if not isinstance(c, dict) or not c.get("concept"):
            continue
        if c.get("type") == "ValueType":
            continue
        cname = c["concept"]
        extra = []
        if c.get("extends"):
            ext = c["extends"]
            extra.append(f"[extends] {', '.join(ext if isinstance(ext, list) else [str(ext)])}")
        txt = _combine_text(c.get("description"), c.get("ai_context"), " ".join(extra))
        if txt:
            pred_ent_texts[cname] = txt
    if is_ao:
        native = load_yaml(pred_dir.parent / "raw" / "auto-ontology-model.yaml")
        onto_by_compact = {re.sub(r"[^a-z0-9]+", "", str(c).lower()): c for c in pmodel.concept_desc}
        for term in (native.get("semantic_layer") or {}).get("terms") or []:
            tname = term.get("name") or ""
            tdesc = (term.get("description") or "").strip()
            if not tname or not tdesc:
                continue
            cname = onto_by_compact.get(re.sub(r"[^a-z0-9]+", "", tname.lower()), tname)
            if cname not in pred_ent_texts:
                pred_ent_texts[cname] = tdesc

    out = []
    for it in unit_slice:
        kind = it["kind"]
        cand = ""
        if kind == "unit":
            cand = pred_unit_text
        elif kind == "dataset":
            gfiles = set(it.get("files") or [])
            # Rank overlapping pred datasets by Jaccard, pick best overlapping non-empty
            overlaps = []
            for pfiles, pname, ptxt in pred_ds_entries:
                inter = len(gfiles & pfiles)
                if inter:
                    jacc = inter / len(gfiles | pfiles)
                    overlaps.append((jacc, inter, ptxt))
            overlaps.sort(reverse=True)
            texts = []
            for _, _, ptxt in overlaps[:2]:
                if ptxt and ptxt not in texts:
                    texts.append(ptxt)
            cand = "\n---\n".join(texts)
        elif kind == "field":
            texts = []
            for fl, col in it.get("anchors") or []:
                for t in pred_field_texts.get((fl, col)) or []:
                    if t not in texts:
                        texts.append(t)
            cand = "\n---\n".join(texts[:2])
        elif kind == "mapping_field":
            paths = []
            for fl, col in it.get("anchors") or []:
                for pth in pred_mp_paths.get((fl, col)) or []:
                    if pth not in paths:
                        paths.append(pth)
            cand = " | ".join(paths[:4])
        elif kind == "conditional_mapping":
            gancs = {(fl, col) for fl, col in it.get("anchors") or []}
            matched_c = []
            for pcm in pred_conds:
                pancs = set(pcm["anchors"])
                if gancs and (gancs & pancs):
                    matched_c.append(pcm["text"])
            if matched_c:
                cand = "\n---\n".join(matched_c[:2])
            elif gancs:
                # Fall back to showing how candidate mapped those columns unconditionally (so judge sees lost condition)
                paths = []
                for a in sorted(gancs):
                    for pth in pred_mp_paths.get(a) or []:
                        if pth not in paths:
                            paths.append(pth)
                if paths:
                    cand = "[no conditional_mapping; unconditional paths] " + " | ".join(paths[:4])
        elif kind == "entity":
            gname = it["concept_name"]
            pname = g2p_concept.get(gname)
            if not pname and not it.get("has_anchors") and gname in pred_ent_texts:
                pname = gname
            if pname:
                cand = pred_ent_texts.get(pname, "")

        cand = _truncate(cand, 900) if cand else ""
        rec = dict(it)
        rec["candidate_text"] = cand
        rec["covered"] = bool(cand)
        out.append(rec)
    return out


# ------------------------------------------------------------------ LLM batch calling & caching
def build_batch_prompt(batch_items: list[dict], mode: str) -> str:
    payload = []
    for idx, it in enumerate(batch_items):
        entry: dict[str, Any] = {
            "id": f"b{idx}",
            "kind": it["kind"],
            "name": it["name"],
            "gold": it["gold_text"],
            "candidate": it["candidate_text"],
        }
        if it.get("data"):
            entry["data"] = it["data"]
        payload.append(entry)
    return (
        f"{RUBRIC_V2}\n\n"
        f"ACTIVE MODE: {mode}\n"
        f"Score EVERY item in the list below and return ONLY valid JSON.\n\n"
        f"ITEMS:\n"
        + json.dumps(payload, ensure_ascii=False, indent=1)
    )


def _extract_json(text: str) -> dict | None:
    m = re.search(r"\{.*\}", text or "", re.S)
    if not m:
        return None
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        return None


def _parse_batch_response(out_raw: dict | None, batch_items: list[dict], criteria: tuple[str, ...]) -> dict[str, dict]:
    by_bid = {}
    for row in (out_raw or {}).get("items") or []:
        if isinstance(row, dict) and row.get("id"):
            by_bid[row["id"]] = row

    mapped: dict[str, dict] = {}
    for idx, it in enumerate(batch_items):
        row = by_bid.get(f"b{idx}")
        if not row:
            continue
        vals = {}
        ok = True
        for c in criteria:
            v = row.get(c)
            if isinstance(v, (int, float)) and 0 <= v <= 3:
                vals[c] = float(v)
            else:
                ok = False
                break
        if ok:
            vals["norm"] = round(sum(vals[c] for c in criteria) / (3.0 * len(criteria)), 4)
            vals["comment"] = str(row.get("comment") or "")[:160]
            mapped[it["item_id"]] = vals
    return mapped


def call_judge_batch(
    batch_items: list[dict],
    mode: str,
    cache_dir: Path,
    model: str = DEFAULT_MODEL,
    timeout: int = 300,
    attempts: int = 4,
    _allow_retry_missing: bool = True,
    api_base: str | None = None,
    api_key_env: str | None = None,
) -> dict[str, dict]:
    """Score one batch (same mode) and return {item_id: scores_dict}. Cached by prompt hash."""
    if not batch_items:
        return {}
    criteria = SO_CRITERIA if mode == "SO" else M_CRITERIA
    prompt = build_batch_prompt(batch_items, mode)
    cache_dir.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(f"v2|{model}|{mode}|{prompt}".encode("utf-8")).hexdigest()[:24]
    hit = cache_dir / f"{mode}-{key}.json"
    out_raw = None
    if hit.exists():
        try:
            out_raw = json.loads(hit.read_text(encoding="utf-8"))
        except Exception:
            out_raw = None

    if out_raw is None:
        base_url = (api_base or os.environ.get("EOB_JUDGE_BASE_URL") or os.environ.get("OPENAI_BASE_URL") or API_BASE).rstrip("/")
        key_env = api_key_env or os.environ.get("EOB_JUDGE_API_KEY_ENV") or API_KEY_ENV
        api_key = os.environ.get(key_env) or os.environ.get("EOB_JUDGE_API_KEY") or os.environ.get("OPENAI_API_KEY", "")
        body = json.dumps({
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "response_format": {"type": "json_object"},
        }).encode("utf-8")
        for i in range(attempts):
            try:
                req = urllib.request.Request(
                    f"{base_url}/chat/completions",
                    body,
                    {"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
                )
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    content = json.loads(r.read())["choices"][0]["message"]["content"] or ""
                parsed = _extract_json(content)
                if parsed and isinstance(parsed.get("items"), list):
                    out_raw = parsed
                    if len(_parse_batch_response(out_raw, batch_items, criteria)) == len(batch_items):
                        hit.write_text(json.dumps(out_raw, ensure_ascii=False, indent=1), encoding="utf-8")
                    break
            except Exception:
                if i == attempts - 1:
                    out_raw = None
                    break
                time.sleep(3 * (2 ** i))

    mapped = _parse_batch_response(out_raw, batch_items, criteria)
    if _allow_retry_missing and len(mapped) < len(batch_items):
        missing = [it for it in batch_items if it["item_id"] not in mapped]
        if missing and len(missing) < len(batch_items):
            mapped.update(call_judge_batch(missing, mode, cache_dir, model, timeout, attempts, _allow_retry_missing=False, api_base=api_base, api_key_env=api_key_env))
        elif missing and len(batch_items) > 1:
            mid = len(batch_items) // 2
            mapped.update(call_judge_batch(batch_items[:mid], mode, cache_dir, model, timeout, attempts, _allow_retry_missing=False, api_base=api_base, api_key_env=api_key_env))
            mapped.update(call_judge_batch(batch_items[mid:], mode, cache_dir, model, timeout, attempts, _allow_retry_missing=False, api_base=api_base, api_key_env=api_key_env))
    return mapped
