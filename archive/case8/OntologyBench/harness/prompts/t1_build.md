You are given a data lake: the files under `./lake/` (read-only). Build an ontology of this lake from scratch.

Write exactly three files into `./out/`:
- `./out/{unit}.semantic_model.yaml` — the core layer: one dataset per logical table (how each file is read: format,
  header rows, sheets, transforms), its fields with datatypes and descriptions, and the joins between datasets
  (`relationships`, with cardinality and any non-equality condition);
- `./out/{unit}.ontology.yaml` — the concepts (entity and value types, identifiers) and their relationships;
- `./out/{unit}.mapping.yaml` — how dataset fields map to concepts and relationships.

The format is Apache Ossie (three layers) with the EOB extensions described in `./guide/README.md`; complete
examples are in `./guide/examples/`. Infer everything from the data itself: check keys for uniqueness, check how
many values of a candidate join key are found on the other side, look at value distributions, units, codes and
sentinel values. Put your evidence and uncertainty in EOB `note` / `confidence`, not in descriptions.

Rules (they are checked afterwards; a run that breaks them is discarded):
- No network access of any kind: no web search or fetch, no downloads, no package installation.
- Read only files under `./lake/` and `./guide/`. Do not look for, open or list any other file or directory on this
  machine.
- Write only under `./out/`.
- To inspect data use `python` (it has pandas, pyarrow, duckdb and openpyxl) or the file tools.

Before finishing, run these four checks and fix every error they report:
    python guide/ossie/validation/validate.py out/{unit}.semantic_model.yaml
    python guide/ossie/validation/validate.py --schema guide/ossie/ontology/ontology.json out/{unit}.ontology.yaml
    python guide/ossie/validation/validate.py --schema guide/ossie/ontology/mapping.json out/{unit}.mapping.yaml
    python guide/check_eob.py out {unit}
When all four pass, stop and reply with one line: DONE.
