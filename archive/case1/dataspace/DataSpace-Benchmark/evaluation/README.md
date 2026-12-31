# Public evaluation configurations

This directory contains frozen evaluation configurations for the 60 public
reference tasks. The corresponding identifiers are listed in
`../metadata/public_reference_tasks.json`.

Each `configs/task_N.json` specifies the task identifier, semantic result-column
types, numeric precision or unit rules where applicable, and whether row order
is significant. The `gold_name` field supports audit and is not compared with
prediction headers.

The evaluator implementation and complete format documentation are maintained
in the
[DataSpace GitHub repository](https://github.com/BugMaker-Boyan/DataSpace/tree/main/evaluation).

Run it with:

```bash
python3 /path/to/DataSpace/evaluation/evaluate.py \
  --prediction-root /path/to/predictions \
  --gold-root /path/to/DataSpace-Benchmark/output \
  --config-root /path/to/DataSpace-Benchmark/evaluation/configs \
  --output /path/to/evaluation_summary.json
```

Missing or malformed predictions fail the affected task. Invalid official
references abort evaluation.
