"""Per-layer objective scoring, v2+ (audited & hardened): what core.score does not cover.

core.score compares the semantic model (files, joins, keys, grain, column attributes) and the column -> concept
grouping of the mapping. This module adds, on the same column anchors:

- semantic model: field recall, metrics (aggregation + referenced columns), join reachability (a gold join counts as
  reached when its two files are connected in the built join graph), lenient grain (a built grain that differs from
  gold but is minimal & unique on the data);
- mapping: column mapping coverage;
- ontology: entity relationships and their multiplicity (incl. self-loops, without leaky name-fallback on columned
  concepts), entity hierarchy (abstract-parent alignment + transitive closure F1), value types (pairwise F1, base
  type, and executable/data-validated constraints F1);
- consistency (built ontology only, no gold): joins whose two sides map to concepts that are related or equal.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import os
import re
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

from .core import PAIR_SAMPLE, Model, _col_lookup, _strip_ident_quotes, dt_class, eob, load_yaml, prf, source_column

BUILTIN = {"string", "integer", "decimal", "float", "boolean", "date", "datetime", "time", "datetimetz", "opaque"}
AGG = re.compile(r"\b(SUM|AVG|AVERAGE|COUNT|MIN|MAX|MEDIAN|STDDEV\w*|VAR\w*|PERCENTILE\w*)\s*\(", re.I)


@dataclass
class Layers:
    concepts: dict = field(default_factory=dict)   # name -> {type, extends, requires, requires_clauses, rels}
    vt: dict = field(default_factory=dict)         # anchor -> set(value type concepts)
    metrics: list = field(default_factory=list)    # (frozenset(aggs), frozenset(anchors))
    fields: set = field(default_factory=set)       # anchors declared as fields
    cond_mappings: list = field(default_factory=list)  # (frozenset(when_anchors_ci), frozenset(all_anchors_ci))


def _first_expr(e):
    if isinstance(e, dict):
        ds = e.get("dialects") or []
        for d in ds:
            if str(d.get("dialect", "")).upper() == "ANSI_SQL":
                return str(d.get("expression", ""))
        return str(ds[0].get("expression", "")) if ds else ""
    return str(e or "")


def build_layers(unit_dir: Path, model: Model) -> Layers:
    out = Layers()
    sm = load_yaml(next(iter(sorted(unit_dir.glob("*.semantic_model.yaml"))), unit_dir / "missing"))
    on = load_yaml(next(iter(sorted(unit_dir.glob("*.ontology.yaml"))), unit_dir / "missing"))
    mp = load_yaml(next(iter(sorted(unit_dir.glob("*.mapping.yaml"))), unit_dir / "missing"))
    cols_of = {ds.get("name"): {f.get("name"): source_column(f) for f in ds.get("fields") or []}
               for ds in sm.get("datasets") or []}

    def anchors(ds, fld):
        key = model.tables.get(ds)
        return [(f, _col_lookup(cols_of.get(ds, {}), fld)) for f in sorted(key)] if key else []

    for ds, flds in cols_of.items():
        for fld in flds:
            out.fields.update(anchors(ds, fld))
    names = sorted(cols_of, key=len, reverse=True)
    names_re = re.compile(
        r'(?:"(?P<dq>' + "|".join(re.escape(n) for n in names) + r')"|(?P<bare>'
        + "|".join(re.escape(n) for n in names) + r'))\.(?:"(?P<cq>[^"]+)"|`(?P<cb>[^`]+)`|(?P<cc>[A-Za-z_]\w*))'
    ) if names else None

    def anchors_of(expr):
        if isinstance(expr, dict):
            expr = _first_expr(expr)
        if not isinstance(expr, str):
            return []
        s = expr.strip()
        for n in names:
            for pref in (n + ".", f'"{n}".', f"`{n}`."):
                if s.startswith(pref):
                    return anchors(n, _strip_ident_quotes(s[len(pref):]))
        if names_re is not None:
            out_a, seen_a = [], set()
            for m in names_re.finditer(s):
                n = m.group("dq") or m.group("bare")
                col = m.group("cq") or m.group("cb") or m.group("cc")
                for a in anchors(n, col):
                    if a not in seen_a:
                        seen_a.add(a)
                        out_a.append(a)
            return out_a
        return []

    for c in on.get("ontology") or []:
        if not isinstance(c, dict) or not c.get("concept"):
            continue
        rels = []
        for r in c.get("relationships") or []:
            if isinstance(r, dict):
                rels.append((r.get("name"), [x.get("concept") for x in r.get("roles") or [] if isinstance(x, dict)],
                             r.get("multiplicity")))
        ext = c.get("extends") or []
        req = c.get("requires")
        if isinstance(req, list):
            req_clauses = [str(x).strip() for x in req if x is not None and str(x).strip()]
        elif req is not None and str(req).strip():
            req_clauses = [str(req).strip()]
        else:
            req_clauses = []
        out.concepts[c["concept"]] = {
            "type": c.get("type"),
            "extends": ext if isinstance(ext, list) else [ext],
            "requires": bool(req_clauses),
            "requires_clauses": req_clauses,
            "rels": rels,
        }

    def target(concept, rel):
        for name, targets, _ in (out.concepts.get(concept) or {}).get("rels", []):
            if name == rel and targets:
                return targets[-1]
        return None

    def is_vt(c):
        return (out.concepts.get(c) or {}).get("type") == "ValueType"

    def walk_om(om, concept):
        if not isinstance(om, dict):
            return
        concept = om.get("concept") or concept
        if om.get("expression") and concept and is_vt(concept):
            for a in anchors_of(om["expression"]):
                out.vt.setdefault(a, set()).add(concept)
        for rm in om.get("referent_mappings") or []:
            if isinstance(rm, dict):
                walk_om(rm, target(concept, rm.get("relationship")) if not rm.get("concept") else rm.get("concept"))

    for cm in mp.get("concept_mappings") or []:
        c = cm.get("concept")
        for om in cm.get("object_mappings") or []:
            walk_om(om, c)
        for lm in cm.get("link_mappings") or []:
            walk_om(lm.get("object_mapping") or {}, c)
            for ch in lm.get("children") or []:
                if isinstance(ch, dict):
                    om = ch.get("object_mapping") or {}
                    walk_om(om, om.get("concept") or target(c, ch.get("relationship")))
    pairs = [(n, f) for n in names for f in cols_of[n]]
    for m in sm.get("metrics") or []:
        text = _first_expr(m.get("expression"))
        aggs = frozenset(x.upper().replace("AVERAGE", "AVG") for x in AGG.findall(text))
        refs = set()
        for n, f in pairs:
            if f"{n}.{f}" in text or f'{n}."{f}"' in text or f"{n}.`{f}`" in text:
                refs.update(anchors(n, f))
        if refs:
            out.metrics.append((aggs, frozenset(refs)))

    # Non-trivial EOB conditional_mappings (exclude when == true / empty / 1=1 / always)
    def _cond_anchors(text: str) -> frozenset:
        if not text or not names:
            return frozenset()
        found = set()
        for n in names:
            pat = rf'(?:"?{re.escape(n)}"?)\.(?:"([^"]+)"|`([^`]+)`|([A-Za-z0-9_@\-]+))'
            for m_ in re.finditer(pat, text):
                fld = m_.group(1) or m_.group(2) or m_.group(3)
                for f_path, scol in anchors(n, fld):
                    found.add((f_path, str(scol).lower()))
        return frozenset(found)

    for cm_ in eob(mp).get("conditional_mappings") or []:
        if not isinstance(cm_, dict):
            continue
        w_str = str(cm_.get("when") or "").strip()
        if w_str.lower() in ("", "true", "1=1", "always"):
            continue
        when_ancs = _cond_anchors(w_str)
        role_blob = json.dumps(cm_.get("roles") or cm_.get("mapping") or cm_, ensure_ascii=False)
        all_ancs = when_ancs | _cond_anchors(role_blob)
        if all_ancs:
            out.cond_mappings.append((when_ancs, all_ancs))
    return out


def base_type(L: Layers, concept, seen=None) -> str | None:
    seen = seen or set()
    if concept is None or concept in seen:
        return None
    if str(concept).lower() in BUILTIN:
        return dt_class(str(concept))
    seen.add(concept)
    for p in (L.concepts.get(concept) or {}).get("extends", []):
        b = base_type(L, p, seen)
        if b:
            return b
    return None


def has_constraint(L: Layers, concept, seen=None) -> bool:
    seen = seen or set()
    if concept in seen or concept not in L.concepts:
        return False
    seen.add(concept)
    c = L.concepts[concept]
    return c["requires"] or any(has_constraint(L, p, seen) for p in c["extends"])


def collect_constraint_clauses(L: Layers, concept, seen=None) -> list[tuple[str, str]]:
    """Collect (owner_concept, clause_text) along a ValueType's inheritance chain."""
    seen = seen or set()
    if concept in seen or concept not in L.concepts:
        return []
    seen.add(concept)
    c = L.concepts[concept]
    out = [(concept, cl) for cl in c.get("requires_clauses") or []]
    for p in c.get("extends") or []:
        out.extend(collect_constraint_clauses(L, p, seen))
    return out


def _concept_ancestors(L: Layers, concept, seen=None) -> set[str]:
    seen = seen or set()
    if concept in seen or concept not in L.concepts:
        return set()
    seen.add(concept)
    out = set()
    for p in L.concepts[concept].get("extends") or []:
        out.add(p)
        out |= _concept_ancestors(L, p, seen)
    return out


def is_trivial_clause(clause: str, concept: str) -> bool:
    """Reject vacuous/non-domain constraints (TRUE, 1=1, IS NOT NULL, non-empty string checks)."""
    s = str(clause).strip()
    if not s:
        return True
    low = re.sub(r"\s+", " ", s.lower()).strip("()")
    c = concept.lower()
    if low in ("true", "1=1", "1 = 1", f"{c} is not null", "value is not null", "self is not null"):
        return True
    if re.fullmatch(rf"({re.escape(c)}|value|self)\s*(!=|<>)\s*''", low):
        return True
    if re.fullmatch(rf"(char_)?len(gth)?\s*\(\s*({re.escape(c)}|value|self)\s*\)\s*(>\s*0|>=\s*1)", low):
        return True
    if re.fullmatch(rf"trim\s*\(\s*({re.escape(c)}|value|self)\s*\)\s*(!=|<>)\s*''", low):
        return True
    return False


def _prepare_constraint_sql(clause: str, owner_concept: str, ancestors: set[str], col_sql: str) -> str | None:
    """Rewrite an Ossie `requires` clause into a DuckDB SQL predicate over `col_sql`. Returns None if no variable ref."""
    s = str(clause).strip()
    if not s:
        return None
    # SQL equality uses '=' rather than '=='
    s = re.sub(r"(?<![!<>])==(?!=)", "=", s)
    names = sorted({owner_concept, *ancestors, "value", "self"}, key=len, reverse=True)
    replaced = False
    for nm in names:
        if nm and re.search(rf"\b{re.escape(nm)}\b", s):
            s = re.sub(rf"\b{re.escape(nm)}\b", col_sql, s)
            replaced = True
    return s if replaced else None


def _syntax_valid_duckdb(con, clause: str, owner_concept: str, ancestors: set[str]) -> bool:
    pred = _prepare_constraint_sql(clause, owner_concept, ancestors, "__v__")
    if pred is None:
        return False
    for typ in ("DOUBLE", "VARCHAR", "TIMESTAMP"):
        try:
            con.execute(f"EXPLAIN SELECT 1 FROM (SELECT CAST(NULL AS {typ}) AS __v__) _t WHERE ({pred})")
            return True
        except Exception:  # noqa: BLE001
            pass
    return False


_COMMON_NULL_STRS = ("", "nan", "none", "null", "n/a", "na")


def _load_table_into_duckdb(con, path: Path, tbl: str, limit: int | None = 200000) -> list[str] | None:
    """Load a lake file (parquet/csv/tsv/txt/xlsx) into DuckDB temp table `tbl`. Returns column list or None."""
    suf = path.suffix.lower()
    lim = f" LIMIT {limit}" if limit else ""
    try:
        if suf == ".parquet":
            con.execute(f"CREATE OR REPLACE TEMP TABLE {tbl} AS SELECT * FROM read_parquet('{path}'){lim}")
        elif suf in (".csv", ".tsv", ".txt"):
            con.execute(
                f"CREATE OR REPLACE TEMP TABLE {tbl} AS SELECT * FROM read_csv_auto('{path}', ignore_errors=true){lim}"
            )
        elif suf == ".xlsx":
            import pandas as pd
            df = pd.read_excel(path, nrows=limit)
            df.columns = [str(c) for c in df.columns]
            con.register("_tmp_xlsx_df", df)
            con.execute(f"CREATE OR REPLACE TEMP TABLE {tbl} AS SELECT * FROM _tmp_xlsx_df")
            con.unregister("_tmp_xlsx_df")
        else:
            return None
        return [r[0] for r in con.execute(f"DESCRIBE {tbl}").fetchall()]
    except Exception:  # noqa: BLE001
        return None


def validate_model_constraints(model: Model, L: Layers, lake_unit: Path, cache_dir: Path | None) -> dict:
    """Validate ValueType `requires` constraints per anchor: non-trivial + syntax-valid + data-consistent (<=1% viol).

    Returns {"valid": set(anchors), "raw": set(anchors), "trivial": int, "invalid_syntax": int, "violated": int}.
    """
    import duckdb

    raw_anchors = set()
    by_file = defaultdict(list)  # file -> list[(anchor, col, clauses, ancestors_set, na_vals)]
    for a, vts in L.vt.items():
        clauses = []
        ancs = set()
        for vt in sorted(vts):
            clauses.extend(collect_constraint_clauses(L, vt))
            ancs.add(vt)
            ancs |= _concept_ancestors(L, vt)
        if not clauses:
            continue
        raw_anchors.add(a)
        na_raw = (model.attrs.get(a) or {}).get("na_values") or []
        na_list = na_raw if isinstance(na_raw, list) else [na_raw]
        by_file[a[0]].append((a, a[1], clauses, ancs, [str(x).strip().lower() for x in na_list if x is not None]))

    if not raw_anchors:
        return {"valid": set(), "raw": set(), "trivial": 0, "invalid_syntax": 0, "violated": 0}

    valid = set()
    trivial = invalid_syntax = violated = 0
    con = duckdb.connect()
    try:
        for fl, items in by_file.items():
            # First try cache lookup per item
            uncached = []
            for item in items:
                a, col, clauses, ancs, na_vals = item
                non_triv = [(oc, cl) for oc, cl in clauses if not is_trivial_clause(cl, oc)]
                if not non_triv:
                    trivial += 1
                    continue
                if cache_dir is not None:
                    h = hashlib.sha1(
                        json.dumps([str(lake_unit / fl), col, non_triv, sorted(na_vals)], sort_keys=True).encode()
                    ).hexdigest()[:20]
                    cpath = cache_dir / f"{h}.json"
                    if cpath.exists():
                        st = json.loads(cpath.read_text())["status"]
                        if st == "valid":
                            valid.add(a)
                        elif st == "violated":
                            violated += 1
                        else:
                            invalid_syntax += 1
                        continue
                    uncached.append((item, non_triv, cpath))
                else:
                    uncached.append((item, non_triv, None))

            if not uncached:
                continue

            path = lake_unit / fl
            cols = None
            if path.exists() and (path.suffix.lower() == ".parquet" or path.stat().st_size <= 200 * 2**20):
                cols = _load_table_into_duckdb(con, path, "_c_tbl", limit=200000)
            cmap = {c.lower(): c for c in (cols or [])}

            for (a, col, clauses, ancs, na_vals), non_triv, cpath in uncached:
                status = "invalid_syntax"
                real_col = (col if cols and col in cols else cmap.get(str(col).lower())) if cols else None
                if real_col is not None:
                    qcol = '"' + real_col.replace('"', '""') + '"'
                    na_set = set(_COMMON_NULL_STRS) | set(na_vals)
                    na_sql = ", ".join("'" + x.replace("'", "''") + "'" for x in sorted(na_set))
                    not_na = f"{qcol} IS NOT NULL AND LOWER(TRIM(CAST({qcol} AS VARCHAR))) NOT IN ({na_sql})"
                    try:
                        n_nn = con.execute(f"SELECT count(*) FROM _c_tbl WHERE {not_na}").fetchone()[0]
                    except Exception:  # noqa: BLE001
                        n_nn = 0
                    if n_nn > 0:
                        parsed_ok = 0
                        bad_clauses = 0
                        for oc, cl in non_triv:
                            exec_done = False
                            for expr_col in (qcol, f"TRY_CAST({qcol} AS DOUBLE)", f"CAST({qcol} AS VARCHAR)"):
                                pred_sql = _prepare_constraint_sql(cl, oc, ancs, expr_col)
                                if pred_sql is None:
                                    break
                                try:
                                    cond = f"({not_na}) AND ({expr_col}) IS NOT NULL"
                                    n_eval = con.execute(f"SELECT count(*) FROM _c_tbl WHERE {cond}").fetchone()[0]
                                    if n_eval == 0:
                                        continue
                                    bad = con.execute(
                                        f"SELECT count(*) FROM _c_tbl WHERE {cond} AND NOT ({pred_sql})"
                                    ).fetchone()[0]
                                    exec_done = True
                                    parsed_ok += 1
                                    if bad > max(0, int(0.01 * n_eval)):
                                        bad_clauses += 1
                                    break
                                except Exception:  # noqa: BLE001
                                    continue
                            if not exec_done and _syntax_valid_duckdb(con, cl, oc, ancs):
                                parsed_ok += 1
                        if parsed_ok == 0:
                            status = "invalid_syntax"
                        elif bad_clauses > 0:
                            status = "violated"
                        else:
                            status = "valid"
                    else:
                        # All-null column: fall back to syntax validity
                        status = "valid" if all(_syntax_valid_duckdb(con, cl, oc, ancs) for oc, cl in non_triv) else "invalid_syntax"
                else:
                    # Derived column or non-tabular binary file: verify SQL predicate syntax via DuckDB EXPLAIN
                    status = "valid" if all(_syntax_valid_duckdb(con, cl, oc, ancs) for oc, cl in non_triv) else "invalid_syntax"

                if status == "valid":
                    valid.add(a)
                elif status == "violated":
                    violated += 1
                else:
                    invalid_syntax += 1

                if cpath is not None:
                    cache_dir.mkdir(parents=True, exist_ok=True)
                    tmp = cpath.with_suffix(f".{os.getpid()}.tmp")
                    tmp.write_text(json.dumps({"status": status}))
                    os.replace(tmp, cpath)
    finally:
        con.close()

    return {
        "valid": valid,
        "raw": raw_anchors,
        "trivial": trivial,
        "invalid_syntax": invalid_syntax,
        "violated": violated,
    }


def entity_edges(L: Layers) -> dict:
    """{frozenset({A, B}): (A, B, multiplicity)} between entity types (ValueType targets are attributes).

    Includes self-loops (frozenset({A})) so reflexive entity relationships are scored.
    """
    out = {}
    for a, c in L.concepts.items():
        if c["type"] == "ValueType":
            continue
        for _, targets, mult in c["rels"]:
            for b in targets:
                if b and (L.concepts.get(b) or {}).get("type") != "ValueType" and b in L.concepts:
                    out.setdefault(frozenset((a, b)), (a, b, mult))
    return out


def _sides(a, b, mult):
    """(side of a, side of b): U = that role's instance is unique per instance of the other."""
    m = str(mult or "").lower()
    if m == "manytoone":
        return {a: "N", b: "U"}
    if m == "onetoone":
        return {a: "U", b: "U"}
    return {a: "N", b: "N"}


def pairwise(common, label_a, label_b):
    if len(common) > PAIR_SAMPLE:  # quadratic: estimate on a fixed random sample
        import random
        common = random.Random(0).sample(common, PAIR_SAMPLE)
    tp = n_a = n_b = 0
    for x, y in itertools.combinations(common, 2):
        sa, sb = bool(label_a[x] & label_a[y]), bool(label_b[x] & label_b[y])
        tp += sa and sb
        n_a += sa
        n_b += sb
    return tp, n_a, n_b


def grain_unique(
    lake_unit: Path,
    file: str,
    cols,
    cache_dir: Path,
    max_mb: int = 500,
    require_minimal: bool = True,
) -> bool | None:
    """Is the column set unique (and optionally minimal) on the lake file? None when the file cannot be checked."""
    path = lake_unit / file
    if not path.exists() or not cols:
        return None
    suffix = path.suffix.lower()
    # DuckDB reads parquet column-wise, so even multi-GB parquet files (e.g. rel-amazon) are fast to check
    if suffix != ".parquet" and path.stat().st_size > max_mb * 2 ** 20:
        return None
    if suffix not in (".parquet", ".csv", ".txt", ".tsv", ".xlsx"):
        return None
    sorted_cols = sorted(str(c) for c in cols)
    key = hashlib.sha1(f"v2|min={int(require_minimal)}|{path}|{sorted_cols}".encode()).hexdigest()[:20]
    hit = cache_dir / f"{key}.json"
    if hit.exists():
        return json.loads(hit.read_text())["unique"]

    import duckdb
    con = duckdb.connect()
    res: bool | None = None
    try:
        if suffix == ".parquet":
            src = f"read_parquet('{path}')"
            file_cols = [r[0] for r in con.execute(f"DESCRIBE SELECT * FROM {src}").fetchall()]
        elif suffix in (".csv", ".txt", ".tsv"):
            src = f"read_csv_auto('{path}', all_varchar=true, ignore_errors=true)"
            file_cols = [r[0] for r in con.execute(f"DESCRIBE SELECT * FROM {src}").fetchall()]
        else:  # .xlsx
            import pandas as pd
            df = pd.read_excel(path)
            df.columns = [str(c) for c in df.columns]
            con.register("_g_xlsx", df)
            src = "_g_xlsx"
            file_cols = list(df.columns)

        cmap = {c.lower(): c for c in file_cols}
        real_cols = []
        for c in sorted_cols:
            if c in file_cols:
                real_cols.append(c)
            elif c.lower() in cmap:
                real_cols.append(cmap[c.lower()])
            else:
                res = False  # declared column does not exist
                break

        if res is None:
            def _is_uniq(clist):
                q = ", ".join('"' + x.replace('"', '""') + '"' for x in clist)
                if len(clist) > 1:
                    n, d = con.execute(f"SELECT count(*), count(DISTINCT ({q})) FROM {src}").fetchone()
                else:
                    n, d = con.execute(f"SELECT count(*), count(DISTINCT {q}) FROM {src}").fetchone()
                return bool(n) and n == d

            if not _is_uniq(real_cols):
                res = False
            elif require_minimal and len(real_cols) > 1:
                # Anti-gaming: reject non-minimal supersets (e.g. declaring all table columns as grain)
                res = True
                for i in range(min(len(real_cols), 15)):
                    sub = real_cols[:i] + real_cols[i + 1:]
                    if _is_uniq(sub):
                        res = False
                        break
            else:
                res = True
    except Exception:  # noqa: BLE001
        res = False
    finally:
        con.close()
    cache_dir.mkdir(parents=True, exist_ok=True)
    tmp = hit.with_suffix(f".{os.getpid()}.tmp")
    tmp.write_text(json.dumps({"file": file, "cols": sorted_cols, "unique": res}))
    os.replace(tmp, hit)
    return res


def rate(ok, n):
    return round(ok / n, 3) if n else None


def _transitive_closure(edges: set[tuple[str, str]]) -> set[tuple[str, str]]:
    adj = defaultdict(set)
    for a, b in edges:
        if a != b:
            adj[a].add(b)
    res = {(a, b) for a, b in edges if a != b}
    changed = True
    while changed:
        changed = False
        for a, b in list(res):
            for c in adj.get(b, ()):
                if c != a and (a, c) not in res:
                    res.add((a, c))
                    changed = True
    return res


def _align_abstract_concepts(gold: Model, pred: Model, gl: Layers, pl: Layers, to_gold: dict[str, str]) -> dict[str, str]:
    """Align concepts to column-less gold abstract concepts (which match_concepts can never match).

    Columned gold concepts are NEVER aligned by name fallback (they must match via column anchors in `to_gold`).
    A pred concept not in `to_gold` may align to a column-less gold abstract concept if it is either column-less
    itself or acts as a superclass in `pl` (e.g. `Event` with a mapped timestamp column).
    """
    gold_col_concepts = {c for cs in gold.labels.values() for c in cs if c not in gold.vt_concepts}
    pred_col_concepts = {c for cs in pred.labels.values() for c in cs if c not in pred.vt_concepts}
    taken = set(to_gold.values())

    def _descendants(L: Layers) -> dict[str, set[str]]:
        edges = {(a, p) for a, v in L.concepts.items() if v["type"] != "ValueType"
                 for p in v["extends"] if p in L.concepts and L.concepts[p]["type"] != "ValueType"}
        cl = _transitive_closure(edges)
        desc = defaultdict(set)
        for child, anc in cl:
            desc[anc].add(child)
        return desc

    g_desc = _descendants(gl)
    p_desc = _descendants(pl)

    gold_abs = {c for c, v in gl.concepts.items() if v["type"] != "ValueType" and c not in gold_col_concepts and c not in taken}
    pred_abs = {
        c for c, v in pl.concepts.items()
        if v["type"] != "ValueType" and c not in to_gold and (c not in pred_col_concepts or bool(p_desc.get(c)))
    }
    if not gold_abs or not pred_abs:
        return {}

    matched_gold = set(to_gold.values())

    # Represent each abstract parent by its set of matched concrete descendants in gold space
    g_sig = {g: g_desc[g] & matched_gold for g in gold_abs if g_desc[g] & matched_gold}
    p_sig = {p: {to_gold[ch] for ch in p_desc[p] if ch in to_gold} for p in pred_abs}
    p_sig = {p: s for p, s in p_sig.items() if s}

    abs_map: dict[str, str] = {}
    if g_sig and p_sig:
        import numpy as np
        from scipy.optimize import linear_sum_assignment
        gl_a, pl_a = sorted(g_sig), sorted(p_sig)
        m = np.zeros((len(gl_a), len(pl_a)))
        for i, g in enumerate(gl_a):
            for j, p in enumerate(pl_a):
                inter = g_sig[g] & p_sig[p]
                if not inter:
                    continue
                # Require >=2 shared matched descendants, or 1 shared descendant with matching name
                if len(inter) >= 2 or g.lower() == p.lower():
                    m[i, j] = len(inter) / len(g_sig[g] | p_sig[p])
        w = np.where(m >= 0.5, 1.0 + m, 0.0)
        rows, cols = linear_sum_assignment(-w)
        for i, j in zip(rows, cols):
            if m[i, j] >= 0.5:
                abs_map[pl_a[j]] = gl_a[i]

    # Secondary fallback (into column-less gold abstract concepts only): case-insensitive exact name match
    taken_abs = set(abs_map.values())
    gold_abs_ci = {}
    for g in sorted(gold_abs - taken_abs):
        gold_abs_ci.setdefault(g.lower(), g)
    for p in sorted(pred_abs - set(abs_map)):
        g = gold_abs_ci.get(p.lower())
        if g and g not in taken_abs:
            abs_map[p] = g
            taken_abs.add(g)
    return abs_map


def score_layers(
    gold: Model,
    pred: Model,
    gl: Layers,
    pl: Layers,
    concept_pairs,
    lake_unit: Path,
    cache_dir: Path,
    constraint_cache_dir: Path | None = None,
) -> dict:
    out = {}
    # ---------------- semantic model extras
    out["field_recall"] = {"gold": len(gl.fields), "found": len(gl.fields & pl.fields),
                           "rate": rate(len(gl.fields & pl.fields), len(gl.fields))}
    gm = set(gl.metrics)
    pm = set(pl.metrics)
    loose = sum(1 for ga, gr in gm if any(pr == gr and (not ga or not pa or ga & pa) for pa, pr in pm))
    loose_p = sum(1 for pa, pr in pm if any(pr == gr and (not ga or not pa or ga & pa) for ga, gr in gm))
    mt = prf(loose, len(pm), len(gm))
    mt["p"] = round(loose_p / len(pm), 3) if pm else 0.0
    mt["f1"] = round(2 * mt["p"] * mt["r"] / (mt["p"] + mt["r"]), 3) if mt["p"] + mt["r"] else 0.0
    out["metrics"] = mt
    parent = {}  # union-find over files connected by built joins

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for e in pred.edges:
        parent[find(e[0])] = find(e[1])

    def connected(a, b):
        return find(a) == find(b)

    gedges = [e for e in gold.edges if e[5] not in gold.excluded_rel]
    out["join_reach"] = {"gold": len(gedges), "reached": sum(connected(e[0], e[1]) for e in gedges)}
    out["join_reach"]["rate"] = rate(out["join_reach"]["reached"], len(gedges))

    # ---------------- grain_lenient (multi-dataset safe, minimal alternative key, unchecked excluded from denom)
    def _ci_set(s):
        return frozenset(str(x).lower() for x in s)

    g_gr_sets = gold.grain_sets or {k: [v] for k, v in gold.grain.items()}
    p_gr_sets = pred.grain_sets or {k: [v] for k, v in pred.grain.items()}
    exact = alt = unknown = total_grain = 0
    for f, gsets in g_gr_sets.items():
        psets = p_gr_sets.get(f) or []
        psets_ci = [_ci_set(ps) for ps in psets]
        for gset in gsets:
            total_grain += 1
            if not psets:
                continue
            if _ci_set(gset) in psets_ci:
                exact += 1
                continue
            saw_true = False
            saw_none = False
            for ps in psets:
                u = grain_unique(lake_unit, f, ps, cache_dir, require_minimal=True)
                if u is True:
                    saw_true = True
                    break
                if u is None:
                    saw_none = True
            if saw_true:
                alt += 1
            elif saw_none:
                unknown += 1
    eff_gold_grain = total_grain - unknown
    out["grain_lenient"] = {
        "gold": total_grain,
        "exact": exact,
        "unique_alternative": alt,
        "unchecked": unknown,
        "rate": rate(exact + alt, eff_gold_grain),
    }

    # ---------------- mapping
    gcols = set(gold.labels)
    pcols_ci = {(a[0], str(a[1]).lower()) for a in pred.labels}
    mapped_cnt = sum(1 for a in gcols if a in pred.labels or (a[0], str(a[1]).lower()) in pcols_ci)
    out["column_mapping"] = {"gold": len(gcols), "mapped": mapped_cnt, "rate": rate(mapped_cnt, len(gcols))}

    # Column-to-concept binding F1: evaluates (anchor, aligned_entity_concept) pairs using Hungarian concept alignment
    to_gold = {p: g for g, p, _ in concept_pairs}
    g_bind = {((a[0], str(a[1]).lower()), c) for a, cs in gold.labels.items() for c in (cs - gold.vt_concepts)}
    p_bind = {((a[0], str(a[1]).lower()), to_gold.get(c, f"~{c}")) for a, cs in pred.labels.items() for c in (cs - pred.vt_concepts)}
    out["column_binding"] = prf(len(g_bind & p_bind), len(p_bind), len(g_bind))

    # Non-trivial conditional_mappings F1 (E07 polysemous / conditional column bindings)
    g_cm = sorted(set(gl.cond_mappings), key=str)
    p_cm = sorted(set(pl.cond_mappings), key=str)
    cm_tp = 0
    if g_cm and p_cm:
        import numpy as np
        from scipy.optimize import linear_sum_assignment
        mat = np.zeros((len(g_cm), len(p_cm)))
        for i, (gw, ga) in enumerate(g_cm):
            for j, (pw, pa) in enumerate(p_cm):
                inter = len(ga & pa)
                if inter:
                    jacc = inter / len(ga | pa)
                    if jacc >= 0.5 and (not gw or not pw or bool(gw & pw)):
                        mat[i, j] = jacc
        ri, ci = linear_sum_assignment(-mat)
        cm_tp = sum(1 for i, j in zip(ri, ci) if mat[i, j] >= 0.5)
    out["conditional_mapping"] = prf(cm_tp, len(p_cm), len(g_cm))

    # ---------------- ontology: concepts aligned through column anchors (+ abstract-only alignment)
    abs_map = _align_abstract_concepts(gold, pred, gl, pl, to_gold)

    def tr(c):
        if c in to_gold:
            return to_gold[c]
        if c in abs_map:
            return abs_map[c]
        return f"~{c}"

    ge, pe = entity_edges(gl), entity_edges(pl)
    pe_t = {}
    for k, (a, b, m) in pe.items():
        ta, tb = tr(a), tr(b)
        if a != b and ta == tb:
            continue  # drop spurious self-loop caused by collapsing two distinct pred concepts
        pe_t.setdefault(frozenset((ta, tb)), (ta, tb, m))
    tp = set(ge) & set(pe_t)
    rel = prf(len(tp), len(pe_t), len(ge))
    mult = {"exact": 0, "too_tight": 0, "too_loose": 0}
    for k in tp:
        ga, gb, gmult = ge[k]
        pa, pb, pmult = pe_t[k]
        gs, ps = _sides(ga, gb, gmult), _sides(pa, pb, pmult)
        tight = any(ps[x] == "U" and gs[x] == "N" for x in gs)
        loose_ = any(ps[x] == "N" and gs[x] == "U" for x in gs)
        mult["too_tight" if tight else "too_loose" if loose_ else "exact"] += 1
    n = sum(mult.values())
    mult["score"] = round(1 - (mult["too_tight"] + 0.25 * mult["too_loose"]) / n, 3) if n else None
    rel["multiplicity"] = mult
    out["relations"] = rel

    def ent_ext(L, f=lambda c: c):
        return {(f(a), f(p)) for a, c in L.concepts.items() if c["type"] != "ValueType"
                for p in c["extends"] if p in L.concepts and L.concepts[p]["type"] != "ValueType" and f(a) != f(p)}

    gh_dir, ph_dir = ent_ext(gl), ent_ext(pl, tr)
    if gh_dir:
        gh_cl, ph_cl = _transitive_closure(gh_dir), _transitive_closure(ph_dir)
        h_res = prf(len(gh_cl & ph_cl), len(ph_cl), len(gh_cl))
        h_dir = prf(len(gh_dir & ph_dir), len(ph_dir), len(gh_dir))
        h_res["direct_f1"] = h_dir["f1"]
        h_res["direct_gold"] = len(gh_dir)
        out["hierarchy"] = h_res
    else:
        out["hierarchy"] = {"gold": 0, "f1": None}

    common = sorted(set(gl.vt) & set(pl.vt), key=str)
    tp_, n_p, n_g = pairwise(common, pl.vt, gl.vt)
    vt = prf(tp_, n_p, n_g)
    vt["columns_gold"], vt["columns_common"] = len(gl.vt), len(common)
    bt_ok = bt_n = 0
    for a in common:
        gb = {base_type(gl, c) for c in gl.vt[a]} - {None}
        pb = {base_type(pl, c) for c in pl.vt[a]} - {None}
        if gb:
            bt_n += 1
            bt_ok += bool(gb & pb)
    vt["base_type"] = {"compared": bt_n, "agree": bt_ok, "rate": rate(bt_ok, bt_n)}

    # ---------------- executable & anti-gaming constraints F1
    ccache = constraint_cache_dir if constraint_cache_dir is not None else (cache_dir.parent / "constraint_cache")
    g_con = validate_model_constraints(gold, gl, lake_unit, ccache)
    p_con = validate_model_constraints(pred, pl, lake_unit, ccache)
    g_ci = {(a[0], str(a[1]).lower()) for a in g_con["valid"]}
    p_valid_ci = {(a[0], str(a[1]).lower()) for a in p_con["valid"]}
    p_raw_ci = {(a[0], str(a[1]).lower()) for a in p_con["raw"]}
    c_tp = len(g_ci & p_valid_ci)
    # Precision denominator includes ALL declared pred constraint anchors (penalizing trivial/invalid/violated spam)
    c_prf = prf(c_tp, len(p_raw_ci), len(g_ci))
    c_prf["recalled"] = c_tp
    c_prf["rate"] = c_prf["f1"] if g_ci else None
    c_prf["pred_valid"] = len(p_valid_ci)
    c_prf["pred_raw"] = len(p_raw_ci)
    c_prf["pred_trivial"] = p_con["trivial"]
    c_prf["pred_invalid_syntax"] = p_con["invalid_syntax"]
    c_prf["pred_violated"] = p_con["violated"]
    c_prf["gold_raw"] = len(g_con["raw"])
    vt["constraints"] = c_prf
    out["value_types"] = vt

    # ---------------- consistency of the built ontology (no gold): joins vs concept relationships
    pe_pairs = set(pe)
    cons = n_j = 0
    labels = pred.labels
    for e in pred.edges:
        pairs_e = e[2]
        if len(pairs_e) == 1:
            la = labels.get(pairs_e[0][0])
            lb = labels.get(pairs_e[0][1])
        else:
            la = set().union(*(labels.get(x[0], ()) for x in pairs_e))
            lb = set().union(*(labels.get(x[1], ()) for x in pairs_e))
        if not la or not lb:
            continue
        n_j += 1
        cons += bool(la & lb) or any(frozenset((x, y)) in pe_pairs for x in la for y in lb)
    ents = [c for c, v in pl.concepts.items() if v["type"] != "ValueType"]
    out["consistency"] = {"joins_mapped": n_j, "joins_with_relation": cons, "rate": rate(cons, n_j),
                          "entities": len(ents)}
    descs = [v.get("description") for v in pred.attrs.values()]
    out["description_coverage"] = rate(sum(bool(d) for d in descs), len(descs))
    return out


def _slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", str(s or "").strip().lower()).strip("_")


def ao_native_labels(run_dir: Path, model: Model, lake) -> int:
    """auto-ontology binds each term to columns in its native model (semantic_layer.terms[].columns_attributes
    [].column_id), but its Ossie exporter writes an empty mapping. Fill the column -> concept labels from the native
    model so the mapping layer is scored on what the method produced. Returns the number of anchors labelled."""
    native = load_yaml(run_dir / "raw" / "auto-ontology-model.yaml")
    # Build slug index of lake files and model.tables (AO normalizes CSV filenames to lowercase_underscore table names)
    tables_ci = {str(k).lower(): v for k, v in model.tables.items() if v}
    tables_slug = {_slug(k): v for k, v in model.tables.items() if v}
    lake_by_slug = defaultdict(list)
    for f in lake.files:
        stem = os.path.splitext(os.path.basename(f))[0]
        lake_by_slug[_slug(stem)].append(f)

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

    # Match native term names (e.g. 'Sales Market') to Ossie ontology concept names (e.g. 'SalesMarket')
    def _compact(s: str) -> str:
        return re.sub(r"[^a-z0-9]+", "", str(s or "").lower())

    onto_by_compact = {_compact(c): c for c in model.concept_desc}

    cols = {}
    for db in (native.get("data_layer") or {}).get("databases") or []:
        for sc in db.get("schemas") or []:
            for t in sc.get("tables") or []:
                key = _resolve_ao_table(t.get("name"))
                for c in t.get("columns") or []:
                    cols[c.get("id")] = (key, c.get("name"))
    n = 0
    for term in (native.get("semantic_layer") or {}).get("terms") or []:
        tname = term.get("name")
        if not tname:
            continue
        cname = onto_by_compact.get(_compact(tname), tname)
        for at in term.get("columns_attributes") or []:
            key, col = cols.get(at.get("column_id"), (None, None))
            for f in sorted(key or []):
                a = (f, col)
                if cname not in model.labels.get(a, ()):
                    model.labels.setdefault(a, set()).add(cname)
                    n += 1
    return n
