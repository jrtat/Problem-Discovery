# DataSpace

DataSpace evaluates data agents on verifiable analytics over heterogeneous,
task-local workspaces. Each task provides a natural-language question and a
workspace containing a combination of CSV, JSON, SQLite, Markdown, PDF, and
video artifacts. The required output is a complete tabular result.

This public release contains all 410 task inputs and 60 representative
reference packages. A reference package consists of `gold.csv` and its
evaluation configuration. The remaining references are withheld for official
full-benchmark evaluation.

DataSpace is also the official benchmark of the
[KDD Cup 2026 Data Agent Track](https://dataagent.top).

## Directory layout

```text
DataSpace-Benchmark/
├── input/
│   └── task_N/
│       ├── task.json
│       └── context/
├── output/
│   └── task_N/
│       └── gold.csv
├── evaluation/
│   ├── README.md
│   └── configs/
│       └── task_N.json
├── metadata/
│   ├── README.md
│   ├── task_metadata.csv
│   └── public_reference_tasks.json
├── CITATION.cff
├── LICENSE
├── manifest.json
└── checksums.sha256
```

The `input/` directory contains all 410 tasks. The `output/` and
`evaluation/configs/` directories contain files only for the 60 tasks listed in
`metadata/public_reference_tasks.json`.

For each task, `task.json` has the following form:

```json
{
  "task_id": "task_N",
  "question": "..."
}
```

An agent should use only the corresponding `context/` directory as its data
workspace and produce one CSV answer.

## Prediction format

Predictions use this layout:

```text
predictions/
└── task_N/
    └── prediction.csv
```

Every `prediction.csv` must be a rectangular UTF-8 CSV with a header row.
Headers are not scored and prediction columns may appear in a different order.
The evaluator searches for a compatible one-to-one column alignment, performs
type-aware value comparison, preserves duplicate-row multiplicity, and checks
row order only when it is semantically required.

## Evaluation

The official evaluator is maintained in the
[DataSpace GitHub repository](https://github.com/BugMaker-Boyan/DataSpace/tree/main/evaluation):

```bash
python3 /path/to/DataSpace/evaluation/evaluate.py \
  --prediction-root /path/to/predictions \
  --gold-root /path/to/DataSpace-Benchmark/output \
  --config-root /path/to/DataSpace-Benchmark/evaluation/configs \
  --output /path/to/evaluation_summary.json
```

This command supports local evaluation on the 60 public-reference tasks. The
official metric is **Task Accuracy**, under which each complete task result is
either correct or incorrect. Full-benchmark submissions must provide
predictions for all 410 tasks; missing predictions are counted as incorrect.

## Metadata and integrity

`metadata/task_metadata.csv` describes only input-workspace properties and
whether a public reference is available. It does not reveal answer dimensions,
types, ordering semantics, or required evidence paths for withheld tasks.

`manifest.json` records release-level statistics.
`checksums.sha256` contains a SHA-256 checksum for every other file. Verify the
package from its root with:

```bash
sha256sum --check checksums.sha256
```

## License

DataSpace is released under the MIT License. See [`LICENSE`](LICENSE).
