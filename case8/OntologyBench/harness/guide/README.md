# OntologyBench Ossie + EOB Format Specification (v0.2)

This specification defines the three-layer enterprise ontology format used in OntologyBench, built on **Apache Ossie** (`0.2.0.dev0`, pinned at commit `95314296`) with **EOB** `custom_extensions`. Complete validated examples are provided in `examples/`.

## 0. Overview

An ontology consists of **three YAML files**:

| File | What it specifies | Layer |
|---|---|---|
| `<name>.semantic_model.yaml` | Physical/logical data layout: tables, columns, primary keys, joins, metrics | Semantic Layer (S) |
| `<name>.ontology.yaml` | Domain model: concepts, conceptual relationships, units, constraints (**no table/column names**) | Ontology Layer (O) |
| `<name>.mapping.yaml` | Bindings from physical table columns to domain concepts and relationships | Mapping Layer (M) |

Benchmark-specific metadata (source kind, raw file paths, parsing specs, grain, join types, value labels, conditional mappings) is placed inside `custom_extensions` with `vendor_name: EOB` and `data` as a **JSON string**, keeping all three files 100% compliant with the official Apache Ossie schemas.

### Validation
```bash
python ossie/validation/validate.py x.semantic_model.yaml
python ossie/validation/validate.py x.ontology.yaml --schema ossie/ontology/ontology.json
python ossie/validation/validate.py x.mapping.yaml  --schema ossie/ontology/mapping.json
python check_eob.py <dir> <prefix>
```

---

## 1. Semantic Layer (`<name>.semantic_model.yaml`)

### 1.1 Root
| Field | Required | Format |
|---|---|---|
| `version` | Yes | Fixed `0.2.0.dev0` |
| `name` | Yes | `snake_case`, unique unit identifier (e.g., `sales_bi`) |
| `description` | No | Concise domain overview |
| `datasets` | Yes | List of logical tables (Section 1.2) |
| `relationships` | No | Table-to-table joins (Section 1.4) |
| `metrics` | No | Derived analytical metrics (Section 1.5) |
| `ai_context` | No | Usage guidance for downstream agents (`instructions`, `synonyms`, `examples`) |
| `custom_extensions` | No | EOB: `eob_version`, `source`, `provenance` |

### 1.2 `dataset` (Logical Table)
| Field | Required | Format |
|---|---|---|
| `name` | Yes | `snake_case` |
| `source` | Yes | Physical table name (`db.schema.table`) or a SQL query (for unpivot, JSON flattening, fixed-width parsing, etc.) |
| `primary_key` | No | Array of column names, e.g. `[ProductKey, Month]` |
| `unique_keys` | No | Array of key arrays, e.g. `[[email], [first_name, last_name]]` |
| `description` | No | Table meaning and scope |
| `fields` | No | List of columns (Section 1.3; list all relevant columns) |
| `custom_extensions` | No | EOB: `source_kind`, `raw`, `parse`, `transforms`, `grain`, `doc_refs` (Section 4) |

### 1.3 `field` (Column)
| Field | Required | Format |
|---|---|---|
| `name` | Yes | Exact source column name (preserve case) |
| `expression` | Yes | `{dialects: [{dialect: ANSI_SQL, expression: <column or scalar expression>}]}` (**no aggregations**) |
| `datatype` | Recommended | `String / Integer / Decimal / Float / Boolean / Date / Time / DateTime / DateTimeTz / Opaque` |
| `dimension.is_time` | No | Defaults to `true` for temporal types; set `true` explicitly for integer year/period columns |
| `description`, `label`, `ai_context` | No | Natural-language semantics and caveats |

### 1.4 `relationship` (Join / Foreign Key)
| Field | Required | Format |
|---|---|---|
| `name` | Yes | `<from>_to_<to>` |
| `from` | Yes | **Many side** (foreign-key table) |
| `to` | Yes | **One side** (referenced primary-key table) |
| `from_columns` / `to_columns` | Yes | Equal-length arrays aligned positionally (multi-column for composite keys) |

Native Ossie relationships express equi-join many-to-one links. Many-to-many, non-equi joins, and Power BI relationship attributes are declared via EOB extensions (Section 4.1); bridge-table many-to-many joins should be written as two many-to-one relationships.

### 1.5 `metric` (Derived Measure)
| Field | Required | Format |
|---|---|---|
| `name` | Yes | `snake_case` |
| `expression` | Yes | Aggregation expression referencing `dataset.field`, e.g. `SUM(sales.Amount)` (multiple dialects such as `ANSI_SQL` / `DAX` allowed) |
| `datatype`, `description` | No | Return type and business definition |

---

## 2. Ontology Layer (`<name>.ontology.yaml`)

### 2.1 Root
| Field | Required | Format |
|---|---|---|
| `version` | Yes | `0.2.0.dev0` |
| `name` | Yes | `PascalCase`, e.g. `SalesBI` |
| `ontology` | Yes | List of concepts (Section 2.2) |
| `prefixes` | No | External vocabulary namespaces (e.g., `us-gaap`) |
| `requires` | No | Global constraints |

Note: the Ontology schema sets `additionalProperties: false` and has no `custom_extensions`. Extra per-element metadata belongs in `annotations` inside the mapping file (Section 4).

### 2.2 `concept`
| Field | Required | Format |
|---|---|---|
| `concept` | Yes | `PascalCase`, unique within document |
| `type` | Yes | `EntityType` (domain entities/events) or `ValueType` (typed values with units/semantics) |
| `extends` | No | Parent concepts. `ValueType` must inherit from a built-in type (`String / Integer / Decimal / Float / Boolean / Date / DateTime`); `EntityType` inherits only from `EntityType` |
| `identify_by` | Recommended for `EntityType` | Relationships uniquely identifying an instance; composite identifiers express grain, e.g. `[product, month]` |
| `relationships` | No | Relationships with this concept as first role (Section 2.3) |
| `requires` | No | Constraint predicates, e.g. `["DistanceGroup >= 1", "DistanceGroup <= 10"]` |
| `iri` | No | External standard alignment IRI |
| `description` | No | Domain meaning |

**Conventions**:
- **Attributes are relationships to `ValueType`s**: e.g., `Product.name` is a relationship `Product -> ProductName`.
- **Encode physical/currency units as distinct `ValueType`s**: e.g., `MoneyUSD extends Decimal`, `NanoTesla extends Decimal`.
- **Events**: declare a base `Event` (`EntityType`) and have event concepts `extends: [Event]`.
- **Missing-value sentinels** (e.g., `999.9`): constrain valid ranges with `requires` and declare sentinel codes in the Semantic Layer's EOB `parse.na_values`.

### 2.3 `relationship` (Conceptual Relationship)
Declared under the **first-role** concept (`Concept.rel_name`, e.g. `Sale.product`):

| Field | Required | Format |
|---|---|---|
| `name` | Yes | `snake_case` |
| `roles` | No | Remaining roles beyond the first: `[{concept: Product}]` (use `name` to disambiguate repeated concepts: `[{concept: Company, name: parent}]`) |
| `multiplicity` | No | `ManyToOne` or `OneToOne`; omit for many-to-many |
| `verbalizes` | Yes | Natural-language template, e.g. `'{Sale} is of {Product}'` |
| `requires`, `derived_by`, `iri`, `description` | No | Optional constraints, derivations, IRIs, descriptions |

Cardinality mapping:
- many-to-one (`A -> B`): under `A`, `multiplicity: ManyToOne`
- one-to-many (`A -> B`): reverse under `B`, `ManyToOne` pointing to `A`
- one-to-one: `OneToOne`
- many-to-many: omit `multiplicity`

---

## 3. Mapping Layer (`<name>.mapping.yaml`)

### 3.1 Root
| Field | Required | Format |
|---|---|---|
| `version` | Yes | `0.2.0.dev0` |
| `name` | Yes | `<model>_mapping` |
| `ontology_ref` | Yes | `{name: <ontology name>, iri: ./x.ontology.yaml}` |
| `semantic_model_ref` | Yes | `{name: <semantic model name>, iri: ./x.semantic_model.yaml}` |
| `concept_mappings` | Yes | One entry per `EntityType` (Section 3.2) |
| `custom_extensions` | No | EOB: `provenance`, `annotations`, `conditional_mappings` |

### 3.2 `concept_mapping`
Each item specifies `concept` plus `object_mappings` and/or `link_mappings`:
- **`object_mappings`**: which columns identify an entity instance via its `identify_by` relationships:
  ```yaml
  - referent_mappings:
      - relationship: product
        referent_mappings:
          - {relationship: key, expression: sales.ProductKey}
      - relationship: month
        expression: sales.Month
  ```
- **`link_mappings`**: which columns populate the entity's attributes and relationships once identified:
  ```yaml
  - object_mapping: { referent_mappings: [...] }
    children:
      - relationship: amount
        object_mapping: {concept: MoneyUSD, expression: sales.Amount}
      - relationship: product
        object_mapping:
          concept: Product
          referent_mappings: [{relationship: key, expression: sales.ProductKey}]
  ```

All column `expression` values use `dataset.field` referencing names declared in the Semantic Layer.

---

## 4. EOB Extension Fields (`vendor_name: EOB`)

| Location | Key | Description |
|---|---|---|
| Semantic model root | `eob_version` | Extension version (`"0.2"`) |
| | `source` | `{"dataset": "bi-bench / fdabench / relbench / kramabench", "item": "..."}` |
| | `provenance` | `{"method": "llm / converted", "author": "..."}` |
| Dataset | `source_kind` | `table / csv / xlsx / fixed_width / json / gpkg / html_table / array / ...` |
| | `raw` | Source file location, e.g. `{"path": "lake/sales.csv"}` or `{"table": "raw.Sales"}` |
| | `parse` | Parsing parameters: `colspecs`, `skiprows`, `sheet`, `delimiter`, `na_values`, etc. |
| | `transforms` | `[{"op": "unpivot / pivot / transpose / split_column / other", "description": "..."}]` |
| | `grain` | Grain column list, e.g. `["ProductKey", "Month"]` |
| | `doc_refs` | Companion documentation/data-dictionary files |
| Field | `unit` | `{"fixed": "USD", "scale": 1000000}` or row-dependent `{"from_column": "t.currency"}` |
| | `value_labels` | Code-to-meaning map, e.g. `{"M": "male", "F": "female"}` |
| | `polysemous` | Column whose meaning depends on a discriminator column: `{"discriminator": "t.line_item", "description": "..."}` |
| Relationship | `join_type` | `equi` (default) / `range` / `asof` / `spatial` / `fuzzy` / `other` |
| | `condition` | SQL predicate for non-equi joins using `dataset.field` references |
| | `cardinality` | `many_to_one` (default) / `one_to_one` / `many_to_many` |
| | `cross_filter` / `active` | Power BI filter direction (`single` / `both`) and active flag |
| Mapping root | `conditional_mappings` | Conditional/polysemous column mappings (Section 4.1) |
| | `annotations` | Per-item notes and `nl_only` caveats |

### 4.1 Expressing Semantics Beyond Core Ossie

Structure whatever can be structured (scored automatically); capture residual analytical caveats in `description` / `ai_context`.

- **Polysemous columns / conditional mappings**: mark `polysemous` on the field and declare entries in `conditional_mappings`:
  ```json
  {
    "target": "Segment.revenue_in",
    "when": "fin_facts.line_item IN ('Revenues', 'Net sales')",
    "roles": {
      "Segment": "fin_facts.segment",
      "FiscalPeriod": "fin_facts.period",
      "Revenues": "fin_facts.value"
    },
    "description": "..."
  }
  ```
- **Non-equi joins**: set `join_type` and SQL `condition` on the relationship.
- **Encoded values**: set `value_labels` on the field (and optionally `requires` in the Ontology Layer).
- **Power BI attributes**: set `cardinality`, `cross_filter`, `active` on the relationship.
- **Natural-language-only rules** (e.g., fiscal year conventions, regime changes): add an entry in mapping root `annotations` with `"nl_only": true` and a clear `description`.

See `examples/ext_demo.*.yaml` for a complete worked example of all EOB extensions.

---

## 5. Natural-Language Descriptions & `ai_context`

| Purpose | Where to write | Visible to downstream agent? |
|---|---|---|
| **Definition** (what a concept/table/column/relationship means) | Native `description` | Yes (part of the ontology & evaluated) |
| **Usage hints** (synonyms, analytical caveats, gotchas) | Native `ai_context` (`instructions` / `synonyms` / `examples`) | Yes |
| **Internal notes** (provenance, annotator remarks) | EOB `note` | **No** (stripped before downstream T2 execution) |

Write `description` concisely in English (1–2 sentences covering meaning and caveats). Structured fields (`ValueType`, `grain`, `na_values`, `unit`, `value_labels`) are the source of truth for objective scoring.
