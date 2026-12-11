"""EOB ontology cross-layer consistency checker (complements official Ossie validate.py).

Usage: python check_eob.py <dir> <prefix>
  Reads <dir>/<prefix>.semantic_model.yaml, .ontology.yaml, and .mapping.yaml, and verifies:
  1. Every EOB custom_extensions `data` field is valid JSON
  2. Every mapping `expression` references an existing dataset.field in the semantic model
  3. Every concept / relationship referenced in mappings exists in the ontology
  4. Every `conditional_mappings` target exists, roles cover all relationship roles, and referenced columns exist
  5. Every `annotations` target exists
  6. Every core relationship's `from`/`to` datasets and columns exist with equal column counts
Requires: pyyaml
"""
import json
import sys

import yaml


def load(d, p, kind):
    with open(f"{d}/{p}.{kind}.yaml") as f:
        return yaml.safe_load(f)


def eob_blocks(o, out):
    if isinstance(o, dict):
        for e in o.get("custom_extensions") or []:
            if e.get("vendor_name") == "EOB":
                out.append(e["data"])
        for v in o.values():
            eob_blocks(v, out)
    elif isinstance(o, list):
        for v in o:
            eob_blocks(v, out)


def expressions(o, out):
    if isinstance(o, dict):
        if isinstance(o.get("expression"), str):
            out.append(o["expression"])
        for k, v in o.items():
            if k != "custom_extensions":
                expressions(v, out)
    elif isinstance(o, list):
        for v in o:
            expressions(v, out)


def main(d, p):
    sm, on, mp = (load(d, p, k) for k in ("semantic_model", "ontology", "mapping"))
    errs = []
    datasets = {ds["name"]: {f["name"] for f in ds.get("fields", [])} for ds in sm["datasets"]}
    cols = {f"{n}.{f}" for n, fs in datasets.items() for f in fs}
    concepts = {c["concept"]: c for c in on["ontology"]}
    rels = {
        f"{c['concept']}.{r['name']}": [c["concept"]] + [x.get("name", x["concept"]) for x in r.get("roles", [])]
        for c in on["ontology"]
        for r in c.get("relationships", [])
    }

    # 1. EOB JSON
    exts = []
    for doc in (sm, mp):
        raw = []
        eob_blocks(doc, raw)
        for s in raw:
            try:
                exts.append(json.loads(s))
            except json.JSONDecodeError as e:
                errs.append(f"EOB data is not valid JSON: {e}: {s[:80]}")

    # 2. mapping expressions
    ex = []
    expressions(mp.get("concept_mappings", []), ex)
    errs += [f"mapping expression not a dataset.field: {e}" for e in ex if e not in cols]

    # 3. mapping concepts / relationships
    def check_om(om, concept):
        c = om.get("concept", concept)
        if c not in concepts and c not in {"String", "Integer", "Decimal", "Float", "Boolean", "Date", "DateTime", "Any"}:
            errs.append(f"unknown concept in mapping: {c}")
        for rm in om.get("referent_mappings", []):
            check_rm(rm, c)

    def check_rm(rm, concept):
        key = f"{concept}.{rm['relationship']}"
        if key not in rels:
            errs.append(f"unknown relationship in mapping: {key}")
            return
        target = rels[key][-1]
        player = next(
            (x["concept"] for r in concepts[concept].get("relationships", []) if r["name"] == rm["relationship"] for x in r.get("roles", [])[-1:]),
            target,
        )
        for sub in rm.get("referent_mappings", []):
            check_rm(sub, player)

    for cm in mp.get("concept_mappings", []):
        c = cm["concept"]
        for om in cm.get("object_mappings", []):
            check_om(om, c)
        for lm in cm.get("link_mappings", []):
            check_om(lm["object_mapping"], c)
            for ch in lm.get("children", []):
                if f"{c}.{ch['relationship']}" not in rels:
                    errs.append(f"unknown relationship in mapping: {c}.{ch['relationship']}")
                check_om(ch["object_mapping"], None)

    # 4/5. conditional_mappings, annotations
    for x in exts:
        for cm in x.get("conditional_mappings", []):
            t = cm.get("target")
            if t in rels:
                if set(cm.get("roles", {})) != set(rels[t]):
                    errs.append(f"conditional_mapping {t}: roles {sorted(cm.get('roles', {}))} != {rels[t]}")
            elif t not in concepts:
                errs.append(f"conditional_mapping target not found: {t}")
            errs += [f"conditional_mapping {t}: unknown column {c}" for c in cm.get("roles", {}).values() if c not in cols]
        for a in x.get("annotations", []):
            if a.get("target") not in concepts and a.get("target") not in rels:
                errs.append(f"annotation target not found: {a.get('target')}")

    # 6. core relationships
    for r in sm.get("relationships", []):
        for side, colkey in (("from", "from_columns"), ("to", "to_columns")):
            ds = r[side]
            if ds not in datasets:
                errs.append(f"relationship {r['name']}: unknown dataset {ds}")
                continue
            errs += [f"relationship {r['name']}: {ds}.{c} not a field" for c in r[colkey] if c not in datasets[ds]]
        if len(r["from_columns"]) != len(r["to_columns"]):
            errs.append(f"relationship {r['name']}: column count mismatch")

    for e in errs:
        print("ERROR", e)
    print(f"{p}: {len(exts)} EOB blocks, {len(errs)} errors")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
