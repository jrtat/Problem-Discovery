"""Masking transforms. These must stay byte-for-byte equivalent to the code that produced the reference lake."""
import os, re, json, shutil, sqlite3
import pyarrow as pa
import pyarrow.parquet as pq

JUNK = {'.DS_Store', 'Thumbs.db', 'desktop.ini'}


def is_junk_name(name):
    return name in JUNK or name.startswith('.') or name == '__MACOSX'


def copy_file(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(src, dst)


def strip_parquet(src, dst):
    """Rewrite a parquet file without any file / schema / field key-value metadata (RelBench writes primary keys,
    foreign keys and time columns there) and without pandas index artefact columns. Values are unchanged."""
    pf = pq.ParquetFile(src)
    sch = pf.schema_arrow
    drop = [n for n in sch.names if re.fullmatch(r'__index_level_\d+__', n)]
    keep = [n for n in sch.names if n not in drop]
    out_schema = pa.schema([pa.field(f.name, f.type, f.nullable) for f in sch if f.name in keep])
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    tmp = dst + '.tmp'
    with pq.ParquetWriter(tmp, out_schema, compression='zstd') as w:
        for i in range(pf.num_row_groups):
            t = pf.read_row_group(i, columns=keep)
            w.write_table(pa.Table.from_arrays([t.column(n) for n in keep], schema=out_schema))
    os.replace(tmp, dst)
    return [k.decode() for k in (sch.metadata or {})], drop


def sqlite_tables(db):
    con = sqlite3.connect(f'file:{db}?mode=ro', uri=True)
    try:
        return [r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY rowid")]
    finally:
        con.close()


def export_sqlite_table(db, table, dst):
    """One SQLite table -> one parquet file. No constraints, no declared types, no schema metadata.
    Column types follow the SQLite storage classes actually present in the column."""
    con = sqlite3.connect(f'file:{db}?mode=ro', uri=True)
    try:
        cols = [r[1] for r in con.execute(f'PRAGMA table_info("{table}")')]
        fields, decisions = [], {}
        for c in cols:
            ks = {k for (k,) in con.execute(f'SELECT DISTINCT typeof("{c}") FROM "{table}"')} - {'null'}
            if ks == {'integer'}: ty = pa.int64()
            elif ks and ks <= {'integer', 'real'}: ty = pa.float64()
            elif ks == {'blob'}: ty = pa.binary()
            else: ty = pa.string()
            fields.append(pa.field(c, ty)); decisions[c] = f"{'+'.join(sorted(ks)) or 'all-null'}->{ty}"
        schema = pa.schema(fields)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        cur = con.execute(f'SELECT {", ".join(chr(34) + c + chr(34) for c in cols)} FROM "{table}"')
        tmp = dst + '.tmp'
        with pq.ParquetWriter(tmp, schema, compression='zstd') as w:
            while True:
                rows = cur.fetchmany(200000)
                if not rows:
                    break
                arrs = []
                for i, f in enumerate(fields):
                    vals = [r[i] for r in rows]
                    if pa.types.is_string(f.type):
                        vals = [None if v is None else (v if isinstance(v, str) else (v.decode('utf-8', 'replace') if isinstance(v, bytes) else str(v))) for v in vals]
                    arrs.append(pa.array(vals, type=f.type))
                w.write_table(pa.Table.from_arrays(arrs, schema=schema))
        os.replace(tmp, dst)
        return decisions
    finally:
        con.close()
