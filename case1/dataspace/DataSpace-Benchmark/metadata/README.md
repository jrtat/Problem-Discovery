# Public task metadata

`task_metadata.csv` contains one row per task and describes only the released
input workspace.

| Field | Meaning |
| --- | --- |
| `task_id` | Public task identifier. |
| `has_csv`, `has_json`, `has_sqlite` | Whether the workspace contains the corresponding structured-data modality. |
| `has_markdown`, `has_pdf`, `has_video` | Whether the workspace contains the corresponding document or video modality. |
| `*_files` | Number of files for the corresponding modality. |
| `context_file_count` | Total number of workspace files. |
| `context_bytes` | Total workspace size in bytes. |
| `reference_available` | Whether this release includes `gold.csv` and an evaluation configuration for the task. |

`public_reference_tasks.json` lists the 60 task identifiers for which reference
packages are public. Metadata for withheld tasks does not expose answer
dimensions, types, row-order semantics, or solution-path annotations.
