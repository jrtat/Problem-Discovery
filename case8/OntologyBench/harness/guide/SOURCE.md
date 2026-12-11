# Guide & Validator Provenance

This directory vendors the format guide and validator schemas passed to agents during T1 and T3 runs:

- `README.md`, `check_eob.py`, `examples/`: OntologyBench Ossie three-layer + EOB extension specification and examples.
- `ossie/`: Official validator and JSON Schemas vendored from `apache/ossie` (commit `95314296`, Apache-2.0 license):
  - `validation/validate.py`
  - `core-spec/ossie-schema.json`
  - `ontology/ontology.json`
  - `ontology/mapping.json`
