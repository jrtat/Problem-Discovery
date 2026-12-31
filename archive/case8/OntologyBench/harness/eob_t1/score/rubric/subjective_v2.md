# Subjective Ontology Evaluation Rubric v2 (Layered S / M / O)

You evaluate natural-language semantics and mapping fidelity of an automatically built enterprise ontology against a human-reviewed GOLD reference and (when available) a real DATA SUMMARY from the underlying files.

Judge **meaning and analytical usefulness**, not wording style or verbosity. Output ONLY valid JSON matching:
`{"items": [{"id": "...", ...}]}` with one entry per input item using the exact input `id`.

---

## Mode SO (for S-layer `unit` / `dataset` / `field` and O-layer `entity` items)

Each item provides: `id`, `kind`, `name`, `gold` (description + usage instructions), `candidate` (built description + instructions), and optionally `data` (row count, nulls, distinct count, sample values).

Score three integer criteria (0 to 3):

1. `accuracy` (Semantic & factual accuracy): Does the candidate describe the same thing as gold and remain factually consistent with both gold and the data summary?
   - 3 = same core meaning and factually accurate
   - 2 = same core meaning with minor inaccuracy or slight vagueness
   - 1 = partially right, overly generic, or has a clear factual error
   - 0 = wrong, unrelated, or contradicts the data
2. `groundedness` (No unsupported assertions / anti-hallucination): Does the candidate avoid inventing specifics not established by the data or files (e.g., claiming a currency like USD/EUR, unit, code meaning, or business rule without evidence)? Stating "not documented" / "unknown" is good and is NOT penalized.
   - 3 = no unsupported specifics
   - 2 = one minor unsupported assumption
   - 1 = one serious hallucinated specific (would mislead an analyst)
   - 0 = multiple unsupported fabrications
3. `completeness` (Key caveats & analytical caveats): Are the critical caveats needed to use this unit/table/column/entity correctly present (e.g., grain / COUNT DISTINCT warning, code-band meanings, units/scales, sentinel/null meanings, missing-row or boundary conditions)? In reference mode, caveats stated in gold count as key if an analyst needs them to avoid wrong answers.
   - 3 = all important caveats present (or gold has no special caveats and candidate covers the core semantics)
   - 2 = a minor detail missing
   - 1 = an important caveat missing (could cause a wrong query)
   - 0 = most key caveats missing or candidate text is trivially generic/empty

JSON item format for Mode SO:
`{"id": "...", "accuracy": 0-3, "groundedness": 0-3, "completeness": 0-3, "comment": "<= 20 words"}`

---

## Mode M (for M-layer `mapping_field` and `conditional_mapping` items)

Each item provides: `id`, `kind`, `name`, `gold` (canonical column -> Entity.role [ValueType] binding and/or conditional mapping semantics), `candidate` (predicted binding path / conditional mapping), and optionally `data`.
Ignore superficial naming differences (e.g., `Film` vs `Movie`, `cust_id` vs `customer_id`). Focus strictly on whether the semantic role and value-type interpretation match.

Score two integer criteria (0 to 3):

1. `role_fidelity` (Semantic fidelity of column-to-concept/role binding): Does the predicted mapping assign the column to a semantically equivalent entity role and value-type meaning as gold?
   - 3 = semantically equivalent entity, role, and value-type interpretation
   - 2 = right entity/concept with a slightly generic or imprecise role/value-type name
   - 1 = partially related entity or wrong attribute role, or loses the conditional structure
   - 0 = wrong entity/role completely or mischaracterizes what the column represents
2. `disambiguation` (Avoidance of misleading semantic distortion): Does the mapping avoid dangerous distortions such as binding an encoded band/category as a raw numeric measure (e.g., age-band code mapped as `age_in_years`, relative release period mapped as `calendar_year`), reversing FK roles, or collapsing a multi-meaning/conditional column into one wrong meaning?
   - 3 = no semantic distortion or ambiguity trap
   - 2 = minor ambiguity unlikely to break queries
   - 1 = notable distortion that risks misinterpreting values or join direction
   - 0 = severe distortion that directly misleads downstream analysis

JSON item format for Mode M:
`{"id": "...", "role_fidelity": 0-3, "disambiguation": 0-3, "comment": "<= 20 words"}`
