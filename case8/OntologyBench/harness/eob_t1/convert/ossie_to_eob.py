"""Convert a method's Apache Ossie documents (OGDA, auto-ontology) into the EOB three-layer layout.

    python -m eob_t1.convert.ossie_to_eob --sm SM --on ON --mp MP --out DIR --prefix P --dataset D --unit U \
        --author "ogda:deepseek" [--vendor OGDA]

What changes (the content the method produced is kept; only its encoding is normalized):
1. Files become <prefix>.semantic_model.yaml / .ontology.yaml / .mapping.yaml; mapping refs point at them.
2. Field expressions `{sql: X}` become the official `{dialects: [{dialect: ANSI_SQL, expression: X}]}`.
3. The method's dataset extension (OGDA: path, sheet, header and data rows, layout) is translated into EOB
   `source_kind`, `raw`, `parse`; the original extension is kept next to it.
4. Mapping referents written as `Concept.rel` become `rel` (EOB style).
5. A mapping expression that is not a plain `dataset.field` (a literal, a function of columns) becomes a derived
   field of that dataset (`_derived_N`, EOB note `derived_by_converter`) and the mapping points at it. A literal in
   a link mapping goes to the dataset the rest of the link reads from (e.g. unpivot roles State = 'AL').
6. Nested n-ary link children (OGDA: Year -> Acres -> burned_in) become EOB `conditional_mappings`.
7. Joins: core `relationships` are derived where a link child identifies an EntityType by columns of the parent
   dataset and that EntityType is identified by columns of another dataset (EOB origin `derived_from_mapping`).
Provenance: {"method": "llm", "author": <author>}. Nothing is invented beyond 5-7, which only re-encode.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import yaml

COLUMN = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)\.([^.()'\"]+)$")
SUFFIX_KIND = {".csv": "csv", ".tsv": "csv", ".txt": "txt", ".xlsx": "xlsx", ".xlsm": "xlsx", ".xls": "xlsx",
               ".parquet": "parquet", ".json": "json", ".jsonl": "json", ".dat": "fixed_width", ".gpkg": "gpkg",
               ".sqlite": "table", ".db": "table"}


def eob(data: dict) -> dict:
    return {"vendor_name": "EOB", "data": json.dumps(data, ensure_ascii=False, indent=1)}


def ext(obj: dict, vendor: str) -> dict | None:
    for e in obj.get("custom_extensions") or []:
        if e.get("vendor_name") == vendor:
            try:
                return json.loads(e["data"])
            except (TypeError, json.JSONDecodeError):
                return None
    return None


def set_eob(obj: dict, data: dict) -> None:
    others = [e for e in obj.get("custom_extensions") or [] if e.get("vendor_name") != "EOB"]
    obj["custom_extensions"] = others + [eob(data)]


def norm_expression(expression):
    if isinstance(expression, dict) and "sql" in expression and "dialects" not in expression:
        return {"dialects": [{"dialect": "ANSI_SQL", "expression": expression["sql"]}]}
    if isinstance(expression, str):
        return {"dialects": [{"dialect": "ANSI_SQL", "expression": expression}]}
    return expression


def field_sql(field: dict) -> str:
    expr = field.get("expression") or {}
    if "dialects" in expr:
        return expr["dialects"][0]["expression"]
    return expr.get("sql", json.dumps(field["name"]))


class Converter:
    def __init__(self, sm: dict, on: dict, mp: dict, vendor: str | None, sources: dict | None = None):
        self.sm, self.on, self.mp, self.vendor = sm, on, mp, vendor
        self.sources = sources or {}  # table name -> EOB source fields (for methods that read an imported database)
        self.datasets = {d["name"]: d for d in sm.get("datasets") or []}
        self.fields = {f"{d['name']}.{f['name']}": f for d in self.datasets.values() for f in d.get("fields") or []}
        self.concepts = {c["concept"]: c for c in on.get("ontology") or []}
        self.derived: dict[tuple[str, str], str] = {}
        self.derived_source: dict[str, tuple[str, bool]] = {}  # ds._derived_N -> (ds.single_raw_field, is_normalized)
        self.conditional: list[dict] = []
        self.nary_refs: list[tuple[str, dict, list[dict], str]] = []
        self.counter = 0
        self.notes: list[str] = []

    # ------------------------------------------------------------ core layer --
    def convert_core(self) -> None:
        for ds in self.datasets.values():
            for f in ds.get("fields") or []:
                f["expression"] = norm_expression(f.get("expression"))
            region = ext(ds, self.vendor) if self.vendor else None
            data = ext(ds, "EOB") or {}
            if region and "path" in region:
                suffix = Path(region["path"]).suffix.lower()
                data.setdefault("source_kind", SUFFIX_KIND.get(suffix, suffix.lstrip(".") or "file"))
                raw = {"path": region["path"]}
                if region.get("sheet"):
                    raw["sheet"] = region["sheet"]
                data.setdefault("raw", raw)
                parse = {k: region[k] for k in ("sheet", "header_row", "header_rows", "start_row", "end_row")
                         if region.get(k) is not None}
                if parse:
                    data.setdefault("parse", parse)
                extra = {k: region[k] for k in ("origin", "path_pattern", "layout_of", "relation", "relation_to",
                                                "documentation") if region.get(k) not in (None, [], "part")}
                if extra:
                    data.setdefault("method_layout", extra)
            table = str(ds.get("source") or ds["name"]).rsplit(".", 1)[-1]
            for key, value in (self.sources.get(table) or self.sources.get(ds["name"]) or {}).items():
                data.setdefault(key, value)
            if data:
                set_eob(ds, data)

    # --------------------------------------------------------- mapping layer --
    def column_ref(self, expression, context: str | None):
        """A `dataset.field` reference for `expression`, adding a derived field when needed."""
        if not isinstance(expression, str):
            return expression
        if expression in self.fields:
            return expression
        match = COLUMN.match(expression.strip())
        if match and expression.strip() in self.fields:
            return expression.strip()
        refs = sorted({m.group(1) for m in re.finditer(r"\b([A-Za-z_][A-Za-z0-9_]*)\.([A-Za-z_][A-Za-z0-9_]*)\b",
                                                       expression) if m.group(1) in self.datasets})
        dataset = refs[0] if len(refs) == 1 else context
        if dataset is None or dataset not in self.datasets:
            self.notes.append(f"unplaced expression kept as-is: {expression}")
            return expression
        key = (dataset, expression)
        if key not in self.derived:
            sql = expression
            single_ref = sorted({
                f"{m.group(1)}.{m.group(2)}"
                for m in re.finditer(r"\b([A-Za-z_][A-Za-z0-9_]*)\.([A-Za-z_][A-Za-z0-9_]*)\b", expression)
                if m.group(1) == dataset and f"{m.group(1)}.{m.group(2)}" in self.fields
            })
            for name, field in sorted(((n, f) for n, f in self.fields.items() if n.startswith(dataset + ".")),
                                      key=lambda item: -len(item[0])):
                sql = sql.replace(name, f"({field_sql(field)})")
            self.counter += 1
            fname = f"_derived_{self.counter}"
            field = {"name": fname, "expression": norm_expression(sql), "datatype": "String",
                     "description": f"Computed by the method's mapping: {expression}"}
            set_eob(field, {"note": "derived_by_converter", "method_expression": expression})
            self.datasets[dataset].setdefault("fields", []).append(field)
            self.fields[f"{dataset}.{fname}"] = field
            self.derived[key] = f"{dataset}.{fname}"
            if len(single_ref) == 1:
                self.derived_source[f"{dataset}.{fname}"] = (single_ref[0], True)
        return self.derived[key]

    @staticmethod
    def dataset_of(ref) -> str | None:
        return ref.split(".", 1)[0] if isinstance(ref, str) and "." in ref else None

    def strip_rel(self, rel: str, concept: str | None) -> str:
        if concept and rel.startswith(concept + "."):
            return rel[len(concept) + 1:]
        if "." in rel:
            head, tail = rel.split(".", 1)
            if head in self.concepts:
                return tail
        return rel

    def walk_referents(self, refs: list, concept: str | None, context: str | None) -> str | None:
        for rm in refs or []:
            target = self.role_concept(concept, self.strip_rel(rm["relationship"], concept))
            rm["relationship"] = self.strip_rel(rm["relationship"], concept)
            if "expression" in rm:
                rm["expression"] = self.column_ref(rm["expression"], context)
                context = self.dataset_of(rm["expression"]) or context
            context = self.walk_referents(rm.get("referent_mappings"), target, context) or context
        return context

    def role_concept(self, concept: str | None, rel: str) -> str | None:
        for r in (self.concepts.get(concept) or {}).get("relationships") or []:
            if r["name"] == rel and r.get("roles"):
                return r["roles"][-1]["concept"]
        return None

    def walk_object(self, om: dict, concept: str | None, context: str | None) -> str | None:
        c = om.get("concept", concept)
        if "expression" in om:
            om["expression"] = self.column_ref(om["expression"], context)
            context = self.dataset_of(om["expression"]) or context
        return self.walk_referents(om.get("referent_mappings"), c, context) or context

    def subtree_dataset(self, node) -> str | None:
        """The single dataset referenced by `dataset.field` expressions anywhere under `node`, else None."""
        found, stack = set(), [node]
        while stack:
            n = stack.pop()
            if isinstance(n, dict):
                e = n.get("expression")
                if isinstance(e, str):
                    es = e.strip()
                    if self.dataset_of(es) in self.datasets and es in self.fields:
                        found.add(self.dataset_of(es))
                    else:
                        for m in re.finditer(r"\b([A-Za-z_][A-Za-z0-9_]*)\.([A-Za-z_][A-Za-z0-9_]*)\b", es):
                            if m.group(1) in self.datasets and f"{m.group(1)}.{m.group(2)}" in self.fields:
                                found.add(m.group(1))
                stack.extend(v for v in n.values() if isinstance(v, (dict, list)))
            elif isinstance(n, list):
                stack.extend(n)
        return found.pop() if len(found) == 1 else None

    def identity_columns(self, om: dict) -> list[str]:
        out = []
        for rm in om.get("referent_mappings") or []:
            if isinstance(rm.get("expression"), str):
                out.append(rm["expression"])
            out += self.identity_columns(rm)
        return out

    def unwrap_col(self, ref: str) -> str:
        """Unwrap a single-column converter-derived field (e.g. normalized SQL wrapper) back to its raw field."""
        seen = set()
        while ref in self.derived_source and ref not in seen:
            seen.add(ref)
            ref = self.derived_source[ref][0]
        return ref

    def convert_mapping(self) -> None:
        kept_cms = []
        for cm in self.mp.get("concept_mappings") or []:
            concept = cm["concept"]
            kept_oms = []
            for om in cm.get("object_mappings") or []:
                ds_ctx = self.subtree_dataset(om)
                if ds_ctx is None and not any(c in self.fields for c in self.identity_columns(om)):
                    self.notes.append(f"dropped dataset-less object_mapping under {concept}")
                    continue
                self.walk_object(om, concept, ds_ctx)
                kept_oms.append(om)
            if cm.get("object_mappings") is not None:
                if kept_oms:
                    cm["object_mappings"] = kept_oms
                else:
                    cm.pop("object_mappings")
            kept = []
            for lm in cm.get("link_mappings") or []:
                # literal referents ('AL', a URL) need the dataset the link is read from: take it from any column
                # reference in the link (owner or children) before walking, so literals become derived fields there
                ds_ctx = self.subtree_dataset(lm)
                if ds_ctx is None:
                    self.notes.append(f"dropped dataset-less link_mapping under {concept}")
                    continue
                context = self.walk_object(lm["object_mapping"], concept, ds_ctx)
                children = []
                for ch in lm.get("children") or []:
                    if "relationship" in ch and not ch.get("children"):
                        self.walk_object(ch["object_mapping"], None, context)
                        ch["relationship"] = self.strip_rel(ch["relationship"], concept)
                        children.append(ch)
                    else:
                        self.nary(concept, lm["object_mapping"], ch, context)
                if children:
                    lm["children"] = children
                    kept.append(lm)
            if cm.get("link_mappings") is not None:
                if kept:
                    cm["link_mappings"] = kept
                else:
                    cm.pop("link_mappings")
            if cm.get("object_mappings") or cm.get("link_mappings"):
                kept_cms.append(cm)
            else:
                self.notes.append(f"dropped empty concept_mapping for {concept}")
        self.mp["concept_mappings"] = kept_cms

    def nary(self, concept: str, owner: dict, child: dict, context: str | None) -> None:
        """Nested children (role, role, ..., relationship on the innermost) -> one EOB conditional_mapping."""
        chain, node = [], child
        while True:
            om = node["object_mapping"]
            self.walk_object(om, None, context)
            chain.append(om)
            if "relationship" in node and not node.get("children"):
                rel = self.strip_rel(node["relationship"], concept)
                break
            if not node.get("children"):
                self.notes.append(f"n-ary child without relationship under {concept}; dropped")
                return
            node = node["children"][0]
        self.nary_refs.append((concept, owner, chain, rel))
        roles = {concept: (self.identity_columns(owner) or [None])[0]}
        # key each role by its role name (`name`, else the concept), in the relationship's role order, so two
        # roles played by one concept (MoneyAmount: unit_price, unit_cost) stay apart
        spec = next((r.get("roles") or [] for r in (self.concepts.get(concept) or {}).get("relationships") or []
                     if r["name"] == rel), [])
        free = [x for x in spec]
        for om in chain:
            col = om.get("expression") or (self.identity_columns(om) or [None])[0]
            c = om.get("concept", "?")
            slot = next((x for x in free if x.get("concept") == c), None)
            if slot is not None:
                free.remove(slot)
            roles[slot.get("name", c) if slot else c] = col
        self.conditional.append({"target": f"{concept}.{rel}", "roles": roles,
                                 "description": "Converted from the method's nested link mapping (n-ary relationship)"})

    # ----------------------------------------------------------------- joins --
    def _layout_group_root(self, ds_name: str) -> str:
        ds = self.datasets.get(ds_name) or {}
        e = ext(ds, "EOB") or {}
        lo = (e.get("method_layout") or {}).get("layout_of")
        return lo or ds_name

    def _raw_field_names(self, ds_name: str) -> frozenset[str]:
        ds = self.datasets.get(ds_name) or {}
        return frozenset(f["name"] for f in ds.get("fields") or [] if not f["name"].startswith("_derived_"))

    def _is_horizontal_partition(self, d1: str, d2: str) -> bool:
        if d1 == d2:
            return True
        if self._layout_group_root(d1) == self._layout_group_root(d2):
            return True
        f1, f2 = self._raw_field_names(d1), self._raw_field_names(d2)
        return bool(f1) and f1 == f2

    def _id_cols_unwrapped(self, om: dict) -> tuple[str, list[str]] | None:
        raw_cols = self.identity_columns(om)
        if not raw_cols or not all(c in self.fields for c in raw_cols):
            return None
        cols = [self.unwrap_col(c) for c in raw_cols]
        datasets = {self.dataset_of(c) for c in cols}
        if len(datasets) != 1:
            return None
        ds = datasets.pop()
        if ds not in self.datasets or not all(c in self.fields for c in cols):
            return None
        return ds, cols

    def _is_entity(self, concept: str | None) -> bool:
        return bool(concept and (self.concepts.get(concept) or {}).get("type") == "EntityType")

    def _collect_nested_entity_refs(self, om: dict, concept: str | None, out: list) -> None:
        """Walk referent_mappings inside an object_mapping to collect compound-key entity FK references."""
        for rm in om.get("referent_mappings") or []:
            rel = rm.get("relationship")
            target = self.role_concept(concept, rel) if (concept and rel) else None
            if rm.get("referent_mappings"):
                if self._is_entity(target):
                    res = self._id_cols_unwrapped(rm)
                    if res is not None:
                        src, cols = res
                        out.append((src, cols, target, f"{concept}.{rel}", "many_to_one"))
                self._collect_nested_entity_refs(rm, target, out)

    def derive_joins(self) -> list[dict]:
        primary_in: dict[str, list[tuple[str, list[str]]]] = {}
        owner_in: dict[str, list[tuple[str, list[str]]]] = {}
        ds_with_primary: set[str] = set()

        def _add_site(bucket: dict, concept: str, ds: str, cols: list[str]) -> None:
            lst = bucket.setdefault(concept, [])
            if (ds, cols) not in lst:
                lst.append((ds, cols))

        for cm in self.mp.get("concept_mappings") or []:
            concept = cm["concept"]
            for om in cm.get("object_mappings") or []:
                res = self._id_cols_unwrapped(om)
                if res is not None:
                    ds, cols = res
                    _add_site(primary_in, concept, ds, cols)
                    ds_with_primary.add(ds)
            for lm in cm.get("link_mappings") or []:
                res = self._id_cols_unwrapped(lm["object_mapping"])
                if res is not None:
                    ds, cols = res
                    _add_site(owner_in, concept, ds, cols)

        # Restrict fallback owner_in to datasets without a different primary object_mapping
        # (so e.g. `people`->Customer and `product`->Product act as dimension targets, while
        # an embedded concept inside a fact table with its own primary entity does not).
        fallback_in: dict[str, list[tuple[str, list[str]]]] = {}
        for concept, sites in owner_in.items():
            for ds, cols in sites:
                if ds not in ds_with_primary:
                    _add_site(fallback_in, concept, ds, cols)

        # Collect all entity FK references: (src_ds, src_cols, target_concept, via_label, cardinality, allow_fallback)
        refs: list[tuple[str, list[str], str, str, str, bool]] = []
        for cm in self.mp.get("concept_mappings") or []:
            concept = cm["concept"]
            rels = (self.concepts.get(concept) or {}).get("relationships") or []
            for om in cm.get("object_mappings") or []:
                nested = []
                self._collect_nested_entity_refs(om, concept, nested)
                for src, cols, target, via, card in nested:
                    refs.append((src, cols, target, via, card, True))
            for lm in cm.get("link_mappings") or []:
                # Link owner itself may reference a primary-defined entity (e.g. bridge/fact table with rows=None)
                res = self._id_cols_unwrapped(lm["object_mapping"])
                if res is not None:
                    src, cols = res
                    if self._is_entity(concept):
                        refs.append((src, cols, concept, f"{concept} (owner)", "many_to_one", False))
                nested = []
                self._collect_nested_entity_refs(lm["object_mapping"], concept, nested)
                for src, cols, target, via, card in nested:
                    refs.append((src, cols, target, via, card, True))
                for ch in lm.get("children") or []:
                    target = ch["object_mapping"].get("concept")
                    res = self._id_cols_unwrapped(ch["object_mapping"])
                    if target and res is not None:
                        src, cols = res
                        mult = next((r.get("multiplicity") for r in rels if r["name"] == ch.get("relationship")), None)
                        card = {"ManyToOne": "many_to_one", "OneToOne": "one_to_one", "OneToMany": "one_to_many",
                                "ManyToMany": "many_to_many"}.get(mult, "many_to_one")
                        refs.append((src, cols, target, f"{concept}.{ch.get('relationship')} -> {target}", card, True))
                    nested = []
                    self._collect_nested_entity_refs(ch["object_mapping"], target, nested)
                    for src, cols, t2, via, card in nested:
                        refs.append((src, cols, t2, via, card, True))

        # Also harvest entity references from n-ary link_mappings converted to conditional_mappings
        for concept, owner, chain, rel in self.nary_refs:
            res = self._id_cols_unwrapped(owner)
            if res is not None and self._is_entity(concept):
                src, cols = res
                refs.append((src, cols, concept, f"{concept}.{rel} (n-ary owner)", "many_to_one", False))
            for om in chain:
                target = om.get("concept")
                if self._is_entity(target):
                    res = self._id_cols_unwrapped(om)
                    if res is not None:
                        src, cols = res
                        refs.append((src, cols, target, f"{concept}.{rel} (n-ary) -> {target}", "many_to_one", True))

        joins, seen = [], set()

        def _emit(src: str, cols: list[str], dst: str, idcols: list[str], card: str, via: str, alts: list[str]) -> None:
            key = (src, tuple(cols), dst, tuple(idcols))
            rev = (dst, tuple(idcols), src, tuple(cols))
            if key in seen or rev in seen:
                return
            seen.add(key)
            join = {"name": f"{src}_to_{dst}_{len(joins) + 1}", "from": src, "to": dst,
                    "from_columns": [c.split(".", 1)[1] for c in cols],
                    "to_columns": [c.split(".", 1)[1] for c in idcols]}
            set_eob(join, {"origin": "derived_from_mapping", "cardinality": card,
                           "via": via, "alternatives": alts})
            joins.append(join)

        for src, cols, target, via, card, allow_fb in refs:
            candidates = [(d, ic) for d, ic in primary_in.get(target, [])
                          if not self._is_horizontal_partition(src, d) and len(ic) == len(cols)]
            if not candidates and allow_fb:
                candidates = [(d, ic) for d, ic in fallback_in.get(target, [])
                              if not self._is_horizontal_partition(src, d) and len(ic) == len(cols)]
            if not candidates:
                continue
            # Prefer a canonical non-layout-member target with richest schema
            candidates.sort(key=lambda item: (
                self._layout_group_root(item[0]) != item[0],
                -len(self._raw_field_names(item[0])),
                item[0],
            ))
            dst, idcols = candidates[0]
            _emit(src, cols, dst, idcols, card, via, [d for d, _ in candidates[1:]])

        # Vertical-split shared entities: multiple non-partition primary datasets for the same EntityType
        # (e.g. studies / designs / eligibilities all identifying Study) -> one_to_one to canonical hub table.
        for concept, sites in primary_in.items():
            if len(sites) < 2:
                continue
            # Group by horizontal partition so we only pick one representative per partition group,
            # or connect each distinct non-partition dataset to the canonical hub.
            ranked = sorted(sites, key=lambda item: (
                self._layout_group_root(item[0]) != item[0],
                -len(self._raw_field_names(item[0])),
                item[0],
            ))
            hub_ds, hub_cols = ranked[0]
            for ds, cols in ranked[1:]:
                if self._is_horizontal_partition(ds, hub_ds) or len(cols) != len(hub_cols):
                    continue
                _emit(ds, cols, hub_ds, hub_cols, "one_to_one", f"{concept} (shared entity)", [])

        return joins

    def run(self) -> None:
        self.convert_core()
        self.convert_mapping()
        joins = self.derive_joins()
        if joins:
            names = {r["name"] for r in self.sm.get("relationships") or []}
            self.sm["relationships"] = (self.sm.get("relationships") or []) + [j for j in joins if j["name"] not in names]
        self.sm["datasets"] = list(self.datasets.values())
        self.relationship_fields()

    def relationship_fields(self) -> None:
        """Relationship columns must name fields. auto-ontology writes the raw column (`Product ID`) where the field
        is `product_id` with that column as its plain expression: map such columns to the field name."""
        by_column = {}
        for ds in self.sm.get("datasets") or []:
            cols = {}
            for f in ds.get("fields") or []:
                for d in (f.get("expression") or {}).get("dialects") or []:
                    expr = str(d.get("expression", "")).strip().strip('"`')
                    cols.setdefault(expr, f["name"])
            by_column[ds["name"]] = (cols, {f["name"] for f in ds.get("fields") or []})
        for r in self.sm.get("relationships") or []:
            for side, key in (("from", "from_columns"), ("to", "to_columns")):
                cols, names = by_column.get(r.get(side), ({}, set()))
                mapped = [c if c in names else cols.get(c, c) for c in r.get(key) or []]
                if mapped != r.get(key):
                    self.notes.append(f"relationship {r['name']}: {key} {r[key]} -> {mapped} (raw column to field)")
                    r[key] = mapped


def convert(sm_path, on_path, mp_path, out_dir, prefix, dataset, unit, author, vendor=None, sources=None) -> dict:
    sm, on, mp = (yaml.safe_load(Path(p).read_text()) for p in (sm_path, on_path, mp_path))
    conv = Converter(sm, on, mp, vendor, sources)
    conv.run()
    provenance = {"method": "llm", "author": author}
    root = ext(sm, "EOB") or {}
    root.update({"eob_version": "0.2", "source": {"dataset": dataset, "item": unit}, "provenance": provenance})
    set_eob(sm, root)
    mroot = ext(mp, "EOB") or {}
    mroot["provenance"] = provenance
    if conv.conditional:
        mroot["conditional_mappings"] = (mroot.get("conditional_mappings") or []) + conv.conditional
    set_eob(mp, mroot)
    mp["ontology_ref"] = {"name": on.get("name", prefix), "iri": f"./{prefix}.ontology.yaml"}
    mp["semantic_model_ref"] = {"name": sm.get("name", prefix), "iri": f"./{prefix}.semantic_model.yaml"}
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for kind, doc in (("semantic_model", sm), ("ontology", on), ("mapping", mp)):
        (out / f"{prefix}.{kind}.yaml").write_text(yaml.safe_dump(doc, sort_keys=False, allow_unicode=True, width=120))
    report = {"datasets": len(conv.datasets), "derived_fields": len(conv.derived),
              "conditional_mappings": len(conv.conditional),
              "derived_joins": len(sm.get("relationships") or []), "notes": conv.notes}
    (out / "_convert_report.json").write_text(json.dumps(report, indent=1, ensure_ascii=False))
    return report


def main() -> None:
    p = argparse.ArgumentParser()
    for a in ("--sm", "--on", "--mp", "--out", "--prefix", "--dataset", "--unit", "--author"):
        p.add_argument(a, required=True)
    p.add_argument("--vendor")
    a = p.parse_args()
    print(json.dumps(convert(a.sm, a.on, a.mp, a.out, a.prefix, a.dataset, a.unit, a.author, a.vendor), indent=1))


if __name__ == "__main__":
    main()
