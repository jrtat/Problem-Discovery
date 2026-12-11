# OntologyBench Masked Data Lake Builder (`lake_build`)

This directory contains **no data files**. It deterministically downloads pinned revisions of the four upstream benchmarks from their official sources, strips all ground-truth schema metadata, and verifies every generated file against `manifest.jsonl` (via SHA-256 and canonical Parquet content hashes).

**Masking principle**: Every file in the built lake is an independent raw file. No primary/foreign keys, Power BI relationships, precomputed transforms, column descriptions, downstream questions, answers, or READMEs are included.

## Quickstart

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python build_lake.py --out ./eob-lake
```

A successful build ends with:

```text
RESULT: OK, lake matches the reference
```

## CLI Options

| Option | Description |
|---|---|
| `--out DIR` | Target lake directory (required). Contains only masked data files. |
| `--cache DIR` | Download cache (default: `<out>-cache`). Resumable; also stores `build.log` and `verify_report.json`. |
| `--datasets ...` | Build a subset of datasets: `bi-bench`, `fdabench`, `relbench`, `kramabench`. |
| `--units ...` | Build specific units (e.g., `101102807 superstore rel-f1 legal`). See `units.json`. |
| `--lite` | Skip the three largest units: `rel-amazon`, `rel-ratebeer`, `world_development_indicators`. |
| `--verify-only` | Verify an existing lake against `manifest.jsonl` without downloading. |
| `--keep-intermediate` | Keep extracted BIRD `train_databases.zip` (9.3 GB); deleted by default after export. |
| `--relbench-v2-fallback` | Download `rel-arxiv` / `rel-ratebeer` / `rel-salt` from HF mirror `stanford-star/relbench-v2-extra` if the Stanford download server is slow or unavailable. |
| `--jobs N` | Parallel download workers (default: 4). |

## Requirements & Disk Footprint

- **Python**: 3.10–3.14 on macOS or Linux. Requires only `pyarrow` and `numpy` (see `requirements.txt`).
- **Disk**:
  - Full lake: **~13.4 GB** (peak cache during download/extraction: ~40 GB; cache may be deleted afterward).
  - `--lite`: **~6.3 GB** (peak cache: ~30 GB).

## Pinned Upstream Sources (`sources.json`)

| Dataset | Units | Upstream Source & Pinned Revision | Masking Applied |
|---|---:|---|---|
| **BI-Bench** | 83 | `Hu-Chuxuan/bi-agent` (`release`, commit `1e9bee2`, Git LFS CSVs verified by SHA-256) | Keep only raw CSVs under `bi-bench/<case>/`; drop metadata, joins, transforms, `queries.json`, `gt/`. |
| **FDABench** | 10 | Official BIRD `train.zip` (fixed SHA-256) | Export each SQLite table to Parquet preserving values/NULLs; strip DDL, constraints, keys, and column descriptions. |
| **RelBench** | 10 | v1 (7 DBs): HF `stanford-star/relbench-v1` (`7abf5d46`); v2 (3 DBs: `rel-arxiv`, `rel-ratebeer`, `rel-salt`): `relbench.stanford.edu` (fixed SHA-256) | Rewrite each Parquet table stripping all key-value schema metadata (`fkey_col_to_pkey_table`, `pkey_col`, `time_col`); drop manifests and tasks. |
| **KramaBench** | 6 | `mitdbg/KramaBench` (commit `b2e0d775`) | Keep only raw files under `data/<domain>/input/`; drop workloads and solutions. |

## Upstream Licensing

This script downloads data directly from upstream sources and does **not** redistribute any dataset files. Users must comply with each upstream dataset's license terms:

- **BIRD**: CC BY-SA 4.0.
- **RelBench**: Per-database licenses apply (`rel-avito`, `rel-event`, `rel-hm` follow Kaggle competition terms prohibiting redistribution; `rel-f1` is CC BY-NC-SA; see RelBench documentation for details).
- **BI-Bench / KramaBench**: Refer to the upstream GitHub repositories.
