"""Naive import of a lake unit into one DuckDB file for relational-only systems (auto-ontology).

    python lake_to_duckdb.py <unit lake dir> <out.duckdb> <tables.json>

One table per file, read with DuckDB's defaults (csv/tsv/txt: read_csv_auto; parquet: read_parquet; json/jsonl:
read_json_auto; xlsx: first sheet via pandas). No primary/foreign keys, no views, no comments, no query history.
Files that cannot be read this way are listed as skipped. Table names: the file path without extension, lowercased,
non-alphanumerics -> "_", de-duplicated; the file -> table map is written to tables.json (outside the sandbox input).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import duckdb

READERS = {".csv": "read_csv_auto", ".tsv": "read_csv_auto", ".txt": "read_csv_auto", ".parquet": "read_parquet",
           ".json": "read_json_auto", ".jsonl": "read_json_auto"}


def table_name(rel: str, used: set[str]) -> str:
    base = re.sub(r"[^0-9a-zA-Z]+", "_", rel.rsplit(".", 1)[0]).strip("_").lower() or "t"
    if base[0].isdigit():
        base = "t_" + base
    name, i = base, 2
    while name in used:
        name, i = f"{base}_{i}", i + 1
    used.add(name)
    return name


def main() -> None:
    lake, db_path, map_path = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    if db_path.exists():
        db_path.unlink()
    con = duckdb.connect(str(db_path))
    used: set[str] = set()
    tables, skipped = {}, {}
    for path in sorted(p for p in lake.rglob("*") if p.is_file()):
        rel = str(path.relative_to(lake))
        suffix = path.suffix.lower()
        name = table_name(rel, used)
        try:
            if suffix in READERS:
                con.execute(f'CREATE TABLE "{name}" AS SELECT * FROM {READERS[suffix]}(?)', [str(path)])
            elif suffix in (".xlsx", ".xlsm", ".xls"):
                import pandas as pd
                frame = pd.read_excel(path, sheet_name=0)
                con.register("_frame", frame)
                con.execute(f'CREATE TABLE "{name}" AS SELECT * FROM _frame')
                con.unregister("_frame")
            else:
                used.discard(name)
                skipped[rel] = f"unsupported format {suffix or '(none)'}"
                continue
            tables[rel] = name
        except Exception as error:  # noqa: BLE001
            used.discard(name)
            skipped[rel] = f"{type(error).__name__}: {str(error)[:200]}"
    con.close()
    map_path.write_text(json.dumps({"tables": tables, "skipped": skipped}, indent=1, ensure_ascii=False))
    print(json.dumps({"tables": len(tables), "skipped": len(skipped)}))


if __name__ == "__main__":
    main()
