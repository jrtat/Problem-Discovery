"""Lightweight column data summary helper used by layered subjective v2 evaluation."""
from __future__ import annotations

from pathlib import Path


def summary(lake_unit: Path, file: str, column: str) -> dict | None:
    """Compute basic row/null/distinct counts and up to 8 sample values for a column."""
    import duckdb

    path = lake_unit / file
    if not path.exists():
        return None
    fn = "read_parquet" if path.suffix == ".parquet" else "read_csv_auto" if path.suffix.lower() in (".csv", ".txt") else None
    if not fn:
        return None
    con = duckdb.connect()
    try:
        q = '"' + column.replace('"', '""') + '"'
        src = f"{fn}('{str(path)}'" + (", all_varchar=true, ignore_errors=true)" if fn == "read_csv_auto" else ")")
        n, nulls, dist = con.execute(f"SELECT count(*), count(*) - count({q}), count(DISTINCT {q}) FROM {src}").fetchone()
        vals = [r[0] for r in con.execute(f"SELECT DISTINCT {q} FROM {src} WHERE {q} IS NOT NULL LIMIT 8").fetchall()]
        return {"rows": n, "nulls": nulls, "distinct": dist, "sample_values": [str(v)[:40] for v in vals]}
    except Exception:  # noqa: BLE001
        return None
    finally:
        con.close()
