"""Column-anchored scoring, v0.

Anchor: a column is identified by (table key, source column), where the table key is the frozenset of lake files
(paths relative to the unit's lake directory) the dataset reads. Gold datasets are mapped to lake files through
evaluation/gold_to_lake.jsonl; built datasets through their EOB raw.path (or `source` when raw is absent).
So no concept or dataset names need to be aligned between the two ontologies.
"""
from __future__ import annotations

import fnmatch
import glob
import itertools
import json
import os
import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

PAIR_SAMPLE = 3000  # pairwise co-membership is quadratic: above this many common columns, a fixed random sample
CARD = {"many_to_one": ("N", "U"), "one_to_many": ("U", "N"), "one_to_one": ("U", "U"), "many_to_many": ("N", "N")}


def eob(obj) -> dict:
    for ce in (obj or {}).get("custom_extensions") or []:
        if ce.get("vendor_name") == "EOB":
            data = ce.get("data")
            if isinstance(data, dict):
                return data
            try:
                return json.loads(data)
            except Exception:  # noqa: BLE001
                return {}
    return {}


def norm_card(value) -> tuple | None:
    if not isinstance(value, str):
        return None
    v = value.lower().replace("-", "_").replace(" ", "_")
    for key, sides in CARD.items():
        if key in v or key.replace("_", "") in v.replace("_", ""):
            return sides
    return None


def _strip_ident_quotes(s: str) -> str:
    s = s.strip()
    if len(s) >= 2 and ((s[0] == '"' and s[-1] == '"') or (s[0] == '`' and s[-1] == '`')):
        return s[1:-1]
    return s


def source_column(f: dict) -> str:
    """The raw column a field reads: a bare (optionally table-qualified / quoted) identifier expression, else field name."""
    def _extract_bare(text: str) -> str | None:
        text = text.strip()
        # Optional table qualifier: e.g. raw."col" or t.col (avoid splitting a quoted name containing dots)
        mq = re.fullmatch(
            r'(?:(?:"[^"]+"|`[^`]+`|[A-Za-z_]\w*)\.)?(?:"([^"]+)"|`([^`]+)`|\[([^\]]+)\]|([A-Za-z_][\w ]*))',
            text,
        )
        if mq:
            return next(g for g in mq.groups() if g is not None)
        return None

    expr = f.get("expression")
    if isinstance(expr, dict):
        for d in expr.get("dialects") or []:
            col = _extract_bare(str(d.get("expression", "")))
            if col:
                return col
    elif isinstance(expr, str):
        col = _extract_bare(expr)
        if col:
            return col
    return str(f.get("name"))


@dataclass
class Model:
    tables: dict = field(default_factory=dict)        # dataset name -> table key (frozenset of files) or None
    pk: dict = field(default_factory=dict)            # lake file -> frozenset(source columns) [compat: first/last]
    pk_sets: dict = field(default_factory=dict)       # lake file -> list[frozenset(source columns)] (all datasets)
    edges: list = field(default_factory=list)         # (from_file, to_file, pairs[(a_from, a_to)], card, origin, name)
    labels: dict = field(default_factory=dict)        # anchor -> set(concepts)
    identity: dict = field(default_factory=dict)      # concept -> set(anchors used to identify it)
    attrs: dict = field(default_factory=dict)         # anchor -> {datatype, unit, value_labels, na_values, description}
    grain: dict = field(default_factory=dict)         # lake file -> frozenset(source columns) [compat]
    grain_sets: dict = field(default_factory=dict)    # lake file -> list[frozenset(source columns)] (all datasets)
    join_meta: dict = field(default_factory=dict)     # edge key -> {join_type, condition, description}
    concept_desc: dict = field(default_factory=dict)  # concept -> description
    vt_concepts: set = field(default_factory=set)     # concepts declared as ValueType in ontology.yaml
    cols_of: dict = field(default_factory=dict)       # dataset name -> {field_name: source_column}
    dataset_of_anchor: dict = field(default_factory=dict)  # anchor -> (dataset name, field name)
    unscored: set = field(default_factory=set)        # anchors whose speculative attributes are not scored
    excluded_rel: set = field(default_factory=set)    # gold relationship names not scored (GT that never connects)
    unmapped_datasets: list = field(default_factory=list)


class LakeIndex:
    def __init__(self, lake_unit: Path):
        self.root = lake_unit
        self.files = sorted(str(p.relative_to(lake_unit)) for p in lake_unit.rglob("*") if p.is_file())
        self.by_base = {}
        for f in self.files:
            self.by_base.setdefault(os.path.basename(f), []).append(f)
            self.by_base.setdefault(os.path.splitext(os.path.basename(f))[0], []).append(f)

    def resolve(self, path: str | None, source: str | None = None) -> frozenset | None:
        cands = []
        for p in [path, source]:
            if not p or not isinstance(p, str):
                continue
            q = p.strip().replace("\\", "/")
            if "/lake/" in q:
                q = q.split("/lake/", 1)[1]
            q = re.sub(r"^(\./)?(lake/)?", "", q)
            parts = q.split("/")
            for i in range(len(parts)):  # strip any leading <dataset>/<unit>/ prefix
                sub = "/".join(parts[i:])
                if any(ch in sub for ch in "*?["):
                    hit = [f for f in self.files if fnmatch.fnmatch(f, sub)]
                else:
                    hit = [f for f in self.files if f == sub]
                if hit:
                    return frozenset(hit)
            cands.append(q)
        for q in cands:  # last resort: basename / table name
            base = os.path.basename(q)
            if base in self.by_base and len(self.by_base[base]) == 1:
                return frozenset(self.by_base[base])
        return None


def load_yaml(path: Path):
    try:
        return yaml.safe_load(path.read_text()) or {}
    except Exception:  # noqa: BLE001
        return {}


def _merge_na(field_na, parse_na):
    """Merge field-level and dataset parse-level na_values without dropping either."""
    out = []
    seen = set()
    for src in (parse_na, field_na):
        if src is None:
            continue
        items = src if isinstance(src, list) else ([src] if not isinstance(src, dict) else [])
        for x in items:
            key = (type(x).__name__, str(x))
            if key not in seen:
                seen.add(key)
                out.append(x)
    return out if out else None


def _col_lookup(cmap: dict, col: str) -> str:
    """Resolve a field name (possibly quoted or differing in case) to its source column."""
    c = _strip_ident_quotes(str(col))
    if c in cmap:
        return cmap[c]
    cl = c.lower()
    for k, v in cmap.items():
        if str(k).lower() == cl:
            return v
    return c


def _as_str_list(v) -> list[str]:
    if isinstance(v, list):
        return [x for x in v if isinstance(x, str)]
    if isinstance(v, str) and v.strip():
        return [v.strip()]
    return []


def build_model(unit_dir: Path, unit: str, lake: LakeIndex, gold_map: dict | None = None) -> Model:
    """gold_map: dataset name -> lake files (gold / Claude draft). None: resolve from raw.path (built ontologies).

    Anchors are per lake file: a dataset that reads N files (e.g. a union of regional tables) contributes each of its
    columns once per file, and its joins are expanded to one edge per file pair, so union-vs-separate modelling
    choices compare on the same footing."""
    model = Model()
    sm = load_yaml(next(iter(sorted(unit_dir.glob("*.semantic_model.yaml"))), unit_dir / "missing"))
    mp = load_yaml(next(iter(sorted(unit_dir.glob("*.mapping.yaml"))), unit_dir / "missing"))
    on = load_yaml(next(iter(sorted(unit_dir.glob("*.ontology.yaml"))), unit_dir / "missing"))
    for c in on.get("ontology") or []:
        if isinstance(c, dict) and c.get("concept"):
            model.concept_desc[c["concept"]] = c.get("description")
            if c.get("type") == "ValueType":
                model.vt_concepts.add(c["concept"])
    cols_of = {}  # dataset -> field -> source column
    for ds in sm.get("datasets") or []:
        name = ds.get("name")
        e = eob(ds)
        if gold_map is not None:
            files = gold_map.get(name)
            key = frozenset(files) if files else None
        else:
            raw = e.get("raw") if isinstance(e.get("raw"), dict) else {}
            paths = raw.get("paths") or raw.get("files") or []
            if isinstance(paths, str):
                paths = [paths]
            elif not isinstance(paths, list):
                paths = []
            if not paths and isinstance(e.get("raw"), list):
                paths = [x.get("path") if isinstance(x, dict) else x for x in e["raw"]]
            key = None
            if paths:
                hits = [lake.resolve(x) for x in paths if isinstance(x, str)]
                key = frozenset().union(*[h for h in hits if h]) or None
            if key is None:
                raw_str = e.get("raw") if isinstance(e.get("raw"), str) else None
                key = lake.resolve(raw.get("path") or raw_str or e.get("path") or raw.get("glob"),
                                   raw.get("table") or ds.get("source"))
        model.tables[name] = key
        if key is None:
            model.unmapped_datasets.append(name)
        cols_of[name] = {f.get("name"): source_column(f) for f in ds.get("fields") or []}
        parse_na_raw = (e.get("parse") or {}).get("na_values") if isinstance(e.get("parse"), dict) else None
        for f in ds.get("fields") or [] if key else []:
            fe = eob(f)
            fname = f.get("name")
            scol = cols_of[name][fname]
            if isinstance(parse_na_raw, dict):
                pna = parse_na_raw.get(fname) or parse_na_raw.get(scol)
            else:
                pna = parse_na_raw
            na = _merge_na(fe.get("na_values"), pna)
            for fl in key:
                a = (fl, scol)
                model.attrs[a] = {"datatype": f.get("datatype"), "unit": fe.get("unit"),
                                  "value_labels": fe.get("value_labels"), "na_values": na,
                                  "description": f.get("description")}
                model.dataset_of_anchor[a] = (name, fname)
        # a single declared unique key stands for the primary key when none is given (auto-ontology writes only
        # unique_keys)
        uk = ds.get("unique_keys") or []
        pk_decl = _as_str_list(ds.get("primary_key")) or (
            _as_str_list(uk[0]) if len(uk) == 1 and isinstance(uk[0], (list, str)) else []
        )
        grain = _as_str_list(e.get("grain")) or pk_decl
        if key and grain and e.get("grain_unique") is not False:
            gset = frozenset(_col_lookup(cols_of[name], c) for c in grain)
            for fl in key:
                model.grain[fl] = gset
                lst = model.grain_sets.setdefault(fl, [])
                if gset not in lst:
                    lst.append(gset)
        if key and pk_decl:
            pk = frozenset(_col_lookup(cols_of[name], c) for c in pk_decl)
            for fl in key:
                model.pk[fl] = pk
                lst = model.pk_sets.setdefault(fl, [])
                if pk not in lst:
                    lst.append(pk)
    model.cols_of = cols_of
    for r in sm.get("relationships") or []:
        fk, tk = model.tables.get(r.get("from")), model.tables.get(r.get("to"))
        if not fk or not tk:
            continue
        fc, tc = r.get("from_columns") or [], r.get("to_columns") or []
        if not fc or len(fc) != len(tc):
            continue
        e = eob(r)
        # an Ossie relationship is many-to-one by definition (from = many side, to = one side) unless EOB says otherwise
        card = norm_card(e.get("cardinality") or r.get("cardinality")) or CARD["many_to_one"]
        rfrom, rto = r["from"], r["to"]
        from_scols = [_col_lookup(cols_of[rfrom], a) for a in fc]
        to_scols = [_col_lookup(cols_of[rto], b) for b in tc]
        for ff in sorted(fk):
            for tf in sorted(tk):
                if ff == tf and [c.lower() for c in from_scols] == [c.lower() for c in to_scols]:
                    continue  # skip degenerate identity self-edge (same file, same columns); keep real self-joins
                pairs = [((ff, a), (tf, b)) for a, b in zip(from_scols, to_scols)]
                model.edges.append((ff, tf, pairs, card, str(e.get("origin", "")), r.get("name")))
                model.join_meta[frozenset(frozenset(p) for p in pairs)] = {
                    "join_type": (e.get("join_type") or "equi"), "condition": e.get("condition"),
                    "description": e.get("description") or r.get("description")}
    names = sorted(cols_of, key=len, reverse=True)
    names_re = re.compile(
        r'(?:"(?P<dq>' + "|".join(re.escape(n) for n in names) + r')"|(?P<bare>'
        + "|".join(re.escape(n) for n in names) + r'))\.(?:"(?P<cq>[^"]+)"|`(?P<cb>[^`]+)`|(?P<cc>[A-Za-z_]\w*))'
    ) if names else None

    def anchors_of(expr: str):
        s = expr.strip()
        # Fast direct match: ds.col, "ds"."col", ds."col", ds.`col` (preserving legitimate col chars like [Net] or (kg))
        for n in names:
            for pref in (n + ".", f'"{n}".', f"`{n}`."):
                if s.startswith(pref):
                    col = _strip_ident_quotes(s[len(pref):])
                    key = model.tables.get(n)
                    return [(f, _col_lookup(cols_of[n], col)) for f in sorted(key)] if key else []
        # Fallback: extract all ds.col references from multi-column SQL expressions (e.g. CONCAT(ds.a, ds.b))
        if names_re is not None:
            out_a = []
            seen_a = set()
            for m in names_re.finditer(s):
                n = m.group("dq") or m.group("bare")
                col = m.group("cq") or m.group("cb") or m.group("cc")
                key = model.tables.get(n)
                if key:
                    scol = _col_lookup(cols_of[n], col)
                    for f in sorted(key):
                        a = (f, scol)
                        if a not in seen_a:
                            seen_a.add(a)
                            out_a.append(a)
            return out_a
        return []

    def walk(node, out):
        if isinstance(node, dict):
            for k, v in node.items():
                if k == "expression":
                    if isinstance(v, str):
                        out.append(v)
                    elif isinstance(v, dict):
                        for d in v.get("dialects") or []:
                            if isinstance(d, dict) and isinstance(d.get("expression"), str):
                                out.append(d["expression"])
                                break
                elif k != "custom_extensions":
                    walk(v, out)
        elif isinstance(node, list):
            for v in node:
                walk(v, out)

    for cm in mp.get("concept_mappings") or []:
        exprs: list = []
        walk(cm, exprs)
        for x in exprs:
            for a in anchors_of(x):
                model.labels.setdefault(a, set()).add(cm.get("concept"))
        ids: list = []
        walk(cm.get("object_mappings") or [], ids)
        for lm in cm.get("link_mappings") or []:
            walk(lm.get("object_mapping") or {}, ids)
        model.identity.setdefault(cm.get("concept"), set()).update(a for x in ids for a in anchors_of(x))
    return model


def edge_key(edge):
    return frozenset(frozenset((x[0], str(x[1]).lower()) for x in p) for p in edge[2])


def prf(tp, n_pred, n_gold):
    p = tp / n_pred if n_pred else 0.0
    r = tp / n_gold if n_gold else 0.0
    return {"p": round(p, 3), "r": round(r, 3), "f1": round(2 * p * r / (p + r), 3) if p + r else 0.0,
            "tp": tp, "pred": n_pred, "gold": n_gold}


DT = [("bool", r"bool"), ("date", r"^date$"), ("datetime", r"time|stamp"), ("int", r"int|long|bigint"),
      ("number", r"float|double|decimal|numeric|real|number"), ("string", r"str|text|char|varchar")]


def dt_class(v):
    if not isinstance(v, str):
        return None
    v = v.lower()
    for name, pat in DT:
        if re.search(pat, v):
            return "number" if name == "int" else name  # int vs float is not a semantic error
    return v


_UNIT_SYNONYMS = {
    "$": "usd", "us$": "usd", "usdollar": "usd", "usdollars": "usd", "dollar": "usd", "dollars": "usd", "usd": "usd",
    "cad": "cad", "canadiandollar": "cad", "canadiandollars": "cad",
    "eur": "eur", "euro": "eur", "euros": "eur", "€": "eur",
    "gbp": "gbp", "poundsterling": "gbp", "£": "gbp",
    "inr": "inr", "rupee": "inr", "rupees": "inr", "₹": "inr",
    "%": "percent", "pct": "percent", "percent": "percent", "percentage": "percent",
    "in": "inch", "inch": "inch", "inches": "inch",
    "ft": "foot", "foot": "foot", "feet": "foot",
    "yd": "yard", "yard": "yard", "yards": "yard",
    "mi": "mile", "mile": "mile", "miles": "mile",
    "mm": "mm", "millimeter": "mm", "millimeters": "mm", "millimetre": "mm", "millimetres": "mm",
    "cm": "cm", "centimeter": "cm", "centimeters": "cm", "centimetre": "cm", "centimetres": "cm",
    "m": "m", "meter": "m", "meters": "m", "metre": "m", "metres": "m",
    "km": "km", "kilometer": "km", "kilometers": "km", "kilometre": "km", "kilometres": "km",
    "m2": "m2", "m^2": "m2", "m²": "m2", "sqm": "m2", "squaremeter": "m2", "squaremeters": "m2",
    "squaremetre": "m2", "squaremetres": "m2",
    "km2": "km2", "km^2": "km2", "km²": "km2", "sqkm": "km2", "squarekilometer": "km2", "squarekilometre": "km2",
    "g": "g", "gram": "g", "grams": "g",
    "kg": "kg", "kilogram": "kg", "kilograms": "kg",
    "lb": "lb", "lbs": "lb", "pound": "lb", "pounds": "lb",
    "oz": "oz", "ounce": "oz", "ounces": "oz",
    "s": "second", "sec": "second", "secs": "second", "second": "second", "seconds": "second",
    "min": "minute", "mins": "minute", "minute": "minute", "minutes": "minute",
    "h": "hour", "hr": "hour", "hrs": "hour", "hour": "hour", "hours": "hour",
    "d": "day", "day": "day", "days": "day",
    "wk": "week", "week": "week", "weeks": "week",
    "mo": "month", "month": "month", "months": "month",
    "yr": "year", "yrs": "year", "year": "year", "years": "year",
    "degc": "celsius", "°c": "celsius", "c": "celsius", "celsius": "celsius",
    "degf": "fahrenheit", "°f": "fahrenheit", "f": "fahrenheit", "fahrenheit": "fahrenheit",
    "k": "kelvin", "kelvin": "kelvin",
    "kg/m^3": "kg/m3", "kg/m3": "kg/m3", "kg/m³": "kg/m3", "kgm^-3": "kg/m3",
    "ppm": "ppm", "ratio": "ratio", "proportion": "ratio",
    "person": "person", "persons": "person", "people": "person",
    "count": "count", "unit": "count", "units": "count", "each": "count",
}

_SCALE_WORDS = {"thousand": 1e3, "thousands": 1e3, "k": 1e3, "million": 1e6, "millions": 1e6, "m": 1e6, "billion": 1e9, "billions": 1e9}


def _canon_unit_token(text: str) -> str:
    s = str(text).strip().lower()
    s = s.replace("kilometres", "km").replace("kilometers", "km").replace("kilometre", "km").replace("kilometer", "km")
    s = s.replace("metres", "meters").replace("metre", "meter").replace("litres", "liters").replace("litre", "liter")
    compact = re.sub(r"[\s_\-]+", "", s)
    if compact in _UNIT_SYNONYMS:
        return _UNIT_SYNONYMS[compact]
    if compact.endswith("s") and len(compact) > 3 and compact[:-1] in _UNIT_SYNONYMS:
        return _UNIT_SYNONYMS[compact[:-1]]
    return compact


def _norm_scale(val) -> float:
    if val is None or val == "":
        return 1.0
    if isinstance(val, (int, float)):
        return float(val) if val else 1.0
    s = str(val).strip().lower()
    if s in _SCALE_WORDS:
        return _SCALE_WORDS[s]
    try:
        return float(s)
    except ValueError:
        return 1.0


def _resolve_from_column(expr: str, model: Model | None):
    s = str(expr).strip()
    if model is not None:
        names = sorted(model.tables, key=len, reverse=True)
        for n in names:
            for pref in (n + ".", f'"{n}".', f"`{n}`."):
                if s.startswith(pref):
                    col = _strip_ident_quotes(s[len(pref):])
                    scol = _col_lookup(model.cols_of.get(n, {}), col)
                    files = model.tables.get(n)
                    if files:
                        return frozenset((f, scol.lower()) for f in files)
                    return scol.lower()
    # fallback: column name after last dot
    col = _strip_ident_quotes(s.rsplit(".", 1)[-1])
    return col.lower()


def norm_unit(v, model: Model | None = None):
    """Normalize EOB unit spec (dict with fixed/from_column/scale, or bare string) into a comparable canonical tuple."""
    if v is None:
        return None
    if isinstance(v, dict):
        scale = _norm_scale(v.get("scale"))
        if v.get("from_column"):
            return ("from_column", _resolve_from_column(v["from_column"], model), scale)
        raw = v.get("fixed") or v.get("name") or v.get("unit")
        if raw is not None:
            return ("fixed", _canon_unit_token(raw), scale)
        # unknown dict structure: ignore free-text description/note keys
        clean = {k: val for k, val in v.items() if k not in ("description", "note")}
        return ("other", re.sub(r"[\s_\-]+", "", json.dumps(clean, sort_keys=True).lower()), scale)
    return ("fixed", _canon_unit_token(str(v)), 1.0)


def _norm_code_val(x) -> str:
    if x is None:
        return "<null>"
    s = str(x).strip().lower()
    if re.fullmatch(r"-?\d+\.0+", s):
        s = s.split(".", 1)[0]
    return s


_PLACEHOLDER_LABELS = {"", "unknown", "n/a", "na", "none", "null", "?", "-", "unspecified", "tbd", "other"}


def _norm_label_text(v) -> str:
    return re.sub(r"[^a-z0-9]+", "", str(v or "").strip().lower())


def _match_value_labels(gv: dict, pv: dict) -> bool:
    """Compare gold and pred value_labels: normalized keys, recall >= 0.8, precision >= 0.5, and non-trivial values."""
    if not isinstance(gv, dict) or not gv or not isinstance(pv, dict) or not pv:
        return False
    gmap = {_norm_code_val(k): str(v or "").strip() for k, v in gv.items()}
    pmap = {_norm_code_val(k): str(v or "").strip() for k, v in pv.items()}
    inter = set(gmap) & set(pmap)
    if not inter:
        return False
    # Precision guard against flooding unrelated keys
    if len(inter) / len(pmap) < 0.5:
        return False
    good = 0
    for k in inter:
        gtxt = gmap[k]
        ptxt = pmap[k]
        gn = _norm_label_text(gtxt)
        pn = _norm_label_text(ptxt)
        kn = _norm_label_text(k)
        if not pn:
            continue
        # Reject placeholder pred value unless gold itself is a placeholder
        if ptxt.lower() in _PLACEHOLDER_LABELS and gtxt.lower() not in _PLACEHOLDER_LABELS:
            continue
        # If gold actually decodes the code (value != key), reject pred simply echoing the raw code key
        if gn and kn and gn != kn and pn == kn:
            continue
        good += 1
    return good >= 0.8 * len(gmap)


def _match_na_values(gn_raw, pn_raw) -> bool:
    """Compare gold and pred na_values: normalized case/numeric tokens, full recall, and anti-bloat cap."""
    g_list = gn_raw if isinstance(gn_raw, list) else [gn_raw]
    p_list = pn_raw if isinstance(pn_raw, list) else [pn_raw]
    gn = {_norm_code_val(x) for x in g_list}
    pn = {_norm_code_val(x) for x in p_list}
    if not gn or not pn:
        return False
    if not (gn <= pn):
        return False
    return len(pn) <= max(2 * len(gn), len(gn) + 4)


def match_concepts(gold: Model, pred: Model, min_jaccard: float = 0.5):
    """One-to-one gold entity concept <-> built entity concept matching on column overlap (Jaccard), Hungarian."""
    from scipy.optimize import linear_sum_assignment

    def cols(model):
        out = {}
        for a, cs in model.labels.items():
            for c in cs:
                if c in model.vt_concepts:
                    continue  # exclude ValueTypes written at top-level concept_mappings
                out.setdefault(c, set()).add(a)
        return out

    gc, pc = cols(gold), cols(pred)
    gl, pl = sorted(gc), sorted(pc)
    if not gl or not pl:
        return [], gc, pc
    import numpy as np
    m = np.zeros((len(gl), len(pl)))
    for i, g in enumerate(gl):
        for j, q in enumerate(pl):
            inter = len(gc[g] & pc[q])
            if inter:
                m[i, j] = inter / len(gc[g] | pc[q])
    # Threshold BEFORE Hungarian assignment (+1.0 bias maximizes matched pairs first, then total Jaccard)
    w = np.where(m >= min_jaccard, 1.0 + m, 0.0)
    rows, colsi = linear_sum_assignment(-w)
    pairs = [(gl[i], pl[j], round(float(m[i, j]), 3)) for i, j in zip(rows, colsi) if m[i, j] >= min_jaccard]
    return pairs, gc, pc


def score(gold: Model, pred: Model, lake: LakeIndex) -> dict:
    out = {}
    gold_files = set().union(*[k for k in gold.tables.values() if k]) if any(gold.tables.values()) else set()
    pred_files = set().union(*[k for k in pred.tables.values() if k]) if any(pred.tables.values()) else set()
    out["coverage"] = {"gold_files": len(gold_files), "gold_files_covered": len(gold_files & pred_files),
                       "lake_files": len(lake.files), "lake_files_used": len(pred_files),
                       "pred_datasets": len(pred.tables), "gold_datasets": len(gold.tables),
                       "pred_unresolved_datasets": pred.unmapped_datasets[:20]}
    # ---------------- joins (gold relationships that never connect in the data are kept in gold but not scored)
    g = {edge_key(e): e for e in gold.edges if e[5] not in gold.excluded_rel}
    p = {edge_key(e): e for e in pred.edges}
    tp = set(g) & set(p)
    pred_pairs = {pp for k in p for pp in k}
    partial = {k for k in g if any(pp in pred_pairs for pp in k)}
    j = prf(len(tp), len(p), len(g))
    j["partial_recall"] = round(len(partial) / len(g), 3) if g else 0.0
    by_origin = {}
    for k, e in g.items():
        o = "gt" if e[4].endswith("_gt") else "inferred"
        by_origin.setdefault(o, [0, 0])
        by_origin[o][1] += 1
        by_origin[o][0] += k in tp
    j["recall_by_origin"] = {o: f"{a}/{b}" for o, (a, b) in by_origin.items()}
    j["gold_excluded"] = sorted(gold.excluded_rel)
    card = {"exact": 0, "too_tight": 0, "too_loose": 0, "missing": 0, "gold_missing": 0}
    for k in tp:
        ge, pe = g[k], p[k]
        if ge[3] is None:
            card["gold_missing"] += 1
            continue
        if pe[3] is None:
            card["missing"] += 1
            continue
        ps = pe[3] if pe[0] == ge[0] else (pe[3][1], pe[3][0])
        tight = any(a == "U" and b == "N" for a, b in zip(ps, ge[3]))
        loose = any(a == "N" and b == "U" for a, b in zip(ps, ge[3]))
        card["too_tight" if tight else "too_loose" if loose else "exact"] += 1
    scored = card["exact"] + card["too_tight"] + card["too_loose"] + card["missing"]
    # penalty: too tight 1.0, missing 1.0, too loose 0.25
    card["score"] = round(1 - (card["too_tight"] + card["missing"] + 0.25 * card["too_loose"]) / scored, 3) if scored else None
    j["cardinality"] = card
    g_jmeta = {edge_key(e): gold.join_meta.get(frozenset(frozenset(x) for x in e[2])) for e in gold.edges}
    p_jmeta = {edge_key(e): pred.join_meta.get(frozenset(frozenset(x) for x in e[2])) for e in pred.edges}
    nonequi = [k for k in tp if (g_jmeta.get(k) or {}).get("join_type") not in (None, "equi", "inner", "left")]
    j["join_type"] = {"gold_nonequi_matched": len(nonequi),
                      "agree": sum((p_jmeta.get(k) or {}).get("join_type") == (g_jmeta[k] or {}).get("join_type")
                                   for k in nonequi),
                      "gold_nonequi_total": sum((m or {}).get("join_type") not in (None, "equi", "inner", "left")
                                                for m in gold.join_meta.values())}
    # Semantic-weighted Join F1: couples cardinality (exact=1.0, too_loose=0.75, too_tight/missing=0.0)
    # and non-equi join_type accuracy (wrong type -> 0.5x) per TP edge.
    tp_eff = 0.0
    for k in tp:
        ge, pe = g[k], p[k]
        if ge[3] is None:
            w_c = 1.0
        elif pe[3] is None:
            w_c = 0.0
        else:
            ps = pe[3] if pe[0] == ge[0] else (pe[3][1], pe[3][0])
            tight = any(a == "U" and b == "N" for a, b in zip(ps, ge[3]))
            loose = any(a == "N" and b == "U" for a, b in zip(ps, ge[3]))
            w_c = 0.0 if tight else (0.75 if loose else 1.0)
        g_jt = (g_jmeta.get(k) or {}).get("join_type")
        p_jt = (p_jmeta.get(k) or {}).get("join_type")
        w_t = 0.5 if (g_jt not in (None, "equi", "inner", "left") and p_jt != g_jt) else 1.0
        tp_eff += w_c * w_t
    j_sem_p = round(tp_eff / len(p), 3) if p else 0.0
    j_sem_r = round(tp_eff / len(g), 3) if g else 0.0
    j_sem_f1 = round(2 * tp_eff / (len(p) + len(g)), 3) if (p or g) else 0.0
    j["semantic"] = {"tp_eff": round(tp_eff, 3), "p": j_sem_p, "r": j_sem_r, "f1": j_sem_f1}
    missed = set(g) - tp
    spurious = set(p) - tp
    j["missed_examples"] = [describe(g[k]) for k in (sorted(missed, key=str)[:6] if len(missed) <= 5000 else itertools.islice(missed, 6))]
    j["spurious_examples"] = [describe(p[k]) for k in (sorted(spurious, key=str)[:6] if len(spurious) <= 5000 else itertools.islice(spurious, 6))]
    out["joins"] = j
    # ---------------- column -> concept grouping (pairwise co-membership over columns labelled on both sides)
    common = sorted(set(gold.labels) & set(pred.labels), key=str)
    if len(common) > PAIR_SAMPLE:  # units whose datasets read hundreds of files (KramaBench astronomy): estimate
        import random
        common = random.Random(0).sample(common, PAIR_SAMPLE)
    tp_ = n_pred = n_gold = 0
    for a, b in itertools.combinations(common, 2):
        gs = bool(gold.labels[a] & gold.labels[b])
        ps = bool(pred.labels[a] & pred.labels[b])
        tp_ += gs and ps
        n_pred += ps
        n_gold += gs
    c = prf(tp_, n_pred, n_gold)
    c["columns_gold"] = len(gold.labels)
    c["columns_common"] = len(set(gold.labels) & set(pred.labels))
    c["sampled"] = len(common)
    out["concepts_pairwise"] = c
    # ---------------- concept-level matching (Hungarian on Jaccard of column sets)
    pairs, gc, pc = match_concepts(gold, pred)
    cm = prf(len(pairs), len(pc), len(gc))
    ident = [(gname, pname) for gname, pname, _ in pairs if gold.identity.get(gname)]
    cm["identify_by"] = {"compared": len(ident),
                         "agree": sum(gold.identity.get(gname, set()) == pred.identity.get(pname, set())
                                      for gname, pname in ident)}
    cm["pairs"] = pairs
    cm["unmatched_gold"] = sorted(set(gc) - {a for a, _, _ in pairs})[:15]
    out["concepts"] = cm
    # ---------------- primary keys / grain (multi-dataset safe + case-insensitive column sets)
    def _ci_set(s):
        return frozenset(str(x).lower() for x in s)

    g_pk_sets = gold.pk_sets or {k: [v] for k, v in gold.pk.items()}
    p_pk_sets = pred.pk_sets or {k: [v] for k, v in pred.pk.items()}
    pk_gold = pk_total = pk_ok = 0
    for fl, gsets in g_pk_sets.items():
        psets_ci = [_ci_set(ps) for ps in p_pk_sets.get(fl, ())]
        for gs in gsets:
            pk_gold += 1
            if psets_ci:
                pk_total += 1
                pk_ok += _ci_set(gs) in psets_ci
    out["primary_key"] = {"compared": pk_total, "exact": pk_ok, "gold_with_pk": pk_gold}

    g_gr_sets = gold.grain_sets or {k: [v] for k, v in gold.grain.items()}
    p_gr_sets = pred.grain_sets or {k: [v] for k, v in pred.grain.items()}
    gr_gold = gr_total = gr_ok = 0
    for fl, gsets in g_gr_sets.items():
        psets_ci = [_ci_set(ps) for ps in p_gr_sets.get(fl, ())]
        for gs in gsets:
            gr_gold += 1
            if psets_ci:
                gr_total += 1
                gr_ok += _ci_set(gs) in psets_ci
    out["grain"] = {"compared": gr_total, "exact": gr_ok, "gold_with_grain": gr_gold}
    # ---------------- attributes on common columns
    pred_attrs_ci = {(a[0], str(a[1]).lower()): pa for a, pa in pred.attrs.items()}
    attrs = {"datatype": [0, 0], "unit": [0, 0], "value_labels": [0, 0], "na_values": [0, 0]}
    for a, ga in gold.attrs.items():
        pa = pred.attrs.get(a)
        if pa is None:
            pa = pred_attrs_ci.get((a[0], str(a[1]).lower()))
        if pa is None:
            continue
        gdt, pdt = dt_class(ga.get("datatype")), dt_class(pa.get("datatype"))
        if gdt:
            attrs["datatype"][1] += 1
            attrs["datatype"][0] += gdt == pdt
        if a in gold.unscored:
            continue
        if ga.get("unit"):
            attrs["unit"][1] += 1
            gu = norm_unit(ga["unit"], gold)
            pu = norm_unit(pa.get("unit"), pred)
            attrs["unit"][0] += (gu is not None and gu == pu)
        if isinstance(ga.get("value_labels"), dict) and ga["value_labels"]:
            attrs["value_labels"][1] += 1
            attrs["value_labels"][0] += _match_value_labels(ga["value_labels"], pa.get("value_labels"))
        if ga.get("na_values"):
            attrs["na_values"][1] += 1
            attrs["na_values"][0] += _match_na_values(ga["na_values"], pa.get("na_values"))
    out["attributes"] = {k: {"agree": v[0], "compared": v[1], "rate": round(v[0] / v[1], 3) if v[1] else None}
                         for k, v in attrs.items()}
    # ---------------- lost points by error category (counts of gold items not recovered / wrong)
    unmatched_cols = sum(1 for a in common if not any(
        (gname in gold.labels[a] and pname in pred.labels[a]) for gname, pname, _ in pairs))
    out["errors"] = {
        "E01_missing_concept": len(gc) - len(pairs),
        "E02_concept_boundary": (n_pred - tp_) + (n_gold - tp_),
        "E03_column_mapping": unmatched_cols + (len(gold.labels) - len(common)),
        "E04_join": (len(g) - len(tp)) + (len(p) - len(tp)),
        "E05_cardinality": card["too_tight"] + card["missing"] + card["too_loose"],
        "E06_grain": (gr_total - gr_ok) + (gr_gold - gr_total),
        "E09_unit": attrs["unit"][1] - attrs["unit"][0],
        "E10_values": (attrs["value_labels"][1] - attrs["value_labels"][0]) + (attrs["na_values"][1] - attrs["na_values"][0]),
    }
    return out


def describe(edge):
    return " = ".join("+".join(f"{a[0]}.{a[1]}" for a in side) for side in
                      ([p[0] for p in edge[2]], [p[1] for p in edge[2]]))


def gold_lake_map(meta: Path, dataset: str, unit: str) -> dict:
    out = {}
    prefix = f"{dataset}/{unit}/"
    for line in (meta / "gold_to_lake.jsonl").read_text().splitlines():
        r = json.loads(line)
        if r["dataset"] == dataset and r["unit"] == unit and r.get("lake_files"):
            out[r["gold_dataset"]] = [f[len(prefix):] if f.startswith(prefix) else f for f in r["lake_files"]]
    return out


def _load_scoring_exclusions(gold_root: Path) -> dict | None:
    """Load `scoring_exclusions.json` from evaluation metadata if available."""
    cands = []
    if os.environ.get("EOB_EVAL_META_DIR"):
        cands.append(Path(os.environ["EOB_EVAL_META_DIR"]) / "scoring_exclusions.json")
    cands.extend([
        gold_root.parent / "evaluation" / "scoring_exclusions.json",
        gold_root / "scoring_exclusions.json",
    ])
    for p in cands:
        if p.exists():
            return json.loads(p.read_text(encoding="utf-8"))
    return None


def load_unscored(gold_root: Path, dataset: str, unit: str, gold: Model) -> None:
    """Mark anchors whose attributes the gold keeps only as speculation."""
    ex = _load_scoring_exclusions(gold_root)
    records = None
    if ex and isinstance(ex.get("unscored_anchors"), list):
        records = [r for r in ex["unscored_anchors"] if r.get("dataset") == dataset and str(r.get("unit")) == unit]
    else:
        path = gold_root / dataset / "_unscored.jsonl"
        if path.exists():
            records = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
            records = [r for r in records if str(r.get("unit")) == unit]
    if not records:
        return
    for r in records:
        for pth in r.get("paths") or []:
            m = re.search(r"\.mapping\.yaml/mappings/(.+)$", pth)
            if not m:
                continue
            expr = m.group(1)
            for (ds, fld), anchor in [((d, f), a) for a, (d, f) in gold.dataset_of_anchor.items()]:
                if expr == f"{ds}.{fld}":
                    gold.unscored.add(anchor)


def load_gt_defects(gold_root: Path, dataset: str, unit: str, gold: Model) -> None:
    """Exclude upstream source-GT relationships verified to contradict the data."""
    ex = _load_scoring_exclusions(gold_root)
    if ex and isinstance(ex.get("source_gt_relationship_defects"), list):
        for r in ex["source_gt_relationship_defects"]:
            if r.get("dataset") == dataset and str(r.get("unit")) == unit and r.get("relationship"):
                gold.excluded_rel.add(r["relationship"])
        return
