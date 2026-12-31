"""Data verification of an EOB ontology unit (Claude draft or gold) against the raw data.

Usage (on the data host):
  python eobverify.py --ds bi-bench --unit 302735597 --variant gold \
      --units-root <dir holding <ds>/<unit>/*.yaml> --work <annotations-claude/_work> \
      --data-root $EOB_VERIFY_HOME/root --out result.json

What it does
  1. Loads every dataset of the semantic model from its EOB source_kind / raw / parse / transforms and the
     Ossie `source` (SQL or table name) into DuckDB (schema raw = raw files, schema core = datasets).
  2. Structural checks: field expressions, primary_key / grain uniqueness, relationships (columns, containment,
     declared cardinality vs. data, row inflation), mapping expressions.
  3. Downstream: runs every SQL entry of _work/<ds>/<unit>/answerability*.yaml and keeps the normalised result
     (compared later, by report.py, with the original GT and with the revised benchmark).
Unsupported source kinds are reported as unverified, never guessed.
"""
import argparse
import glob
import hashlib
import json
import math
import os
import re
import sqlite3
import sys
import traceback

import duckdb
import pandas as pd
import yaml

SQL_RE = re.compile(r"^\s*(\(?\s*SELECT|WITH)\b", re.I)
CACHE_DIR = os.environ.get("EOB_CACHE") or os.path.join(os.environ.get("EOB_VERIFY_HOME", "eob-verify"), "cache", "trim")
DUCKDB_HAS_STRICT = tuple(int(x) for x in duckdb.__version__.split(".")[:2]) >= (1, 2)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from loaders_ext import (trimmed_copy, read_text, read_fixed_width, read_sp3, read_sp3_headers, read_cdf, read_npz,  # noqa: E402
                         read_gpkg, xlsx_sheets, xlsx_multirow_header, csv_beach_datasheets, csv_union_from_filenames,
                         resolve_files)


def qi(s):
    return '"' + str(s).replace('"', '""') + '"'


def eob_of(obj):
    for ce in (obj or {}).get("custom_extensions") or []:
        if ce.get("vendor_name") == "EOB":
            try:
                return json.loads(ce["data"])
            except Exception:
                return {}
    return {}


def first_expr(e):
    if isinstance(e, str):
        return e
    if isinstance(e, dict):
        for d in e.get("dialects") or []:
            if d.get("expression"):
                return d["expression"]
        return e.get("expression")
    return None


# ============================================================================ raw loading
def _encoding(v):
    if not v:
        return None
    tok = str(v).split()[0].strip(",;()")
    try:
        "a".encode(tok)
        return tok
    except LookupError:
        return None


def _header(v):
    if v is True:
        return 0
    if v is False or v is None:
        return None
    if isinstance(v, int):
        return v
    if isinstance(v, list) and all(isinstance(x, int) for x in v):
        return v
    return 0


def _int(v):
    return v if isinstance(v, int) and not isinstance(v, bool) else None


def _dtype(v, read_as_text):
    if read_as_text:
        return str
    if v == "str" or (isinstance(v, str) and v.startswith("str")):
        return str
    if isinstance(v, dict):
        out = {k: str for k, t in v.items() if isinstance(t, str) and t.lower().startswith(("str", "text"))}
        return out or None
    return None


def _na(v):
    if isinstance(v, list):
        return [str(x) for x in v]
    if isinstance(v, dict):
        out = {}
        for k, x in v.items():
            out[k] = [str(y) for y in (x if isinstance(x, list) else [x])]
        return out
    return None


def _row_number(df, spec, default_offset=1):
    if not isinstance(spec, dict) or not spec.get("name"):
        return df
    m = re.search(r"index\s*\+\s*(\d+)", str(spec.get("definition", "")))
    off = int(m.group(1)) if m else default_offset
    df = df.copy()
    df.insert(0, spec["name"], range(off, off + len(df)))
    return df


PANDAS_CSV_KEYS = {"skiprows", "nrows", "usecols", "keep_default_na", "names", "thousands", "dtype", "read_as_text",
                   "skipinitialspace", "quotechar", "encoding"}


def read_csv_any(con, path, parse, raw_table, files=None):
    parse = parse or {}
    use_pandas = (bool(PANDAS_CSV_KEYS & set(parse)) or parse.get("layout") == "transposed") \
        and not ("column_types" in parse or "all_varchar" in parse)
    paths = files or [path]
    if use_pandas:
        frames = []
        hl, ld = _int(parse.get("header_line")), _int(parse.get("last_data_line"))
        skip = hl - 1 if hl else _int(parse.get("skiprows"))
        nrows = (ld - hl) if (hl and ld) else _int(parse.get("nrows"))
        for p in paths:
            kw = dict(skiprows=skip, nrows=nrows,
                      header=_header(parse.get("header", 0)) if "names" not in parse else None,
                      encoding=_encoding(parse.get("encoding")), keep_default_na=parse.get("keep_default_na", True)
                      if isinstance(parse.get("keep_default_na", True), bool) else True)
            if isinstance(parse.get("usecols"), list):
                kw["usecols"] = parse["usecols"]
            if isinstance(parse.get("names"), list):
                kw["names"] = parse["names"]
                if "usecols" not in kw:      # names label the leading columns (pandas would otherwise index by the rest)
                    kw["usecols"] = list(range(len(parse["names"])))
            if isinstance(parse.get("thousands"), str) and len(parse["thousands"]) == 1:
                kw["thousands"] = parse["thousands"]
            dl = parse.get("delimiter")
            if isinstance(dl, str) and len(dl) == 1:
                kw["sep"] = dl
            elif isinstance(dl, str) and "whitespace" in dl:
                kw["sep"] = r"\s+"
            qc = parse.get("quotechar")
            if isinstance(qc, str) and len(qc) == 1:
                kw["quotechar"] = qc
            if parse.get("skipinitialspace") is True:
                kw["skipinitialspace"] = True
            if "all empty" in str(parse.get("stop", "")):
                kw["skip_blank_lines"] = False
            dt = _dtype(parse.get("dtype"), parse.get("read_as_text") is True)
            if dt is not None:
                kw["dtype"] = dt
            na = _na(parse.get("na_values"))
            if na is not None:
                kw["na_values"] = na
            kw = {k: v for k, v in kw.items() if v is not None or k == "header"}
            df = pd.read_csv(p, **kw)
            df.columns = [str(c) for c in df.columns]
            if "all empty" in str(parse.get("stop", "")):
                blank = df.apply(lambda r: all((pd.isna(x) or str(x).strip() == "") for x in r), axis=1)
                if blank.any():
                    df = df.loc[: blank.idxmax() - 1] if blank.idxmax() > 0 else df.iloc[0:0]
            df = _row_number(df, parse.get("row_number_column"))
            ac = parse.get("added_columns")
            if (isinstance(ac, dict) and "source_file" in ac) or len(paths) > 1:
                df["source_file"] = os.path.basename(p)
            frames.append(df)
        df = pd.concat(frames, ignore_index=True) if len(frames) > 1 else frames[0]
        df = apply_declared_types(df, parse.get("dtype"))
        con.register("_tmp_df", df)
        con.execute(f"CREATE OR REPLACE TABLE raw.{qi(raw_table)} AS SELECT * FROM _tmp_df")
        con.unregister("_tmp_df")
        return "pandas"
    opts = ["auto_detect=true"]
    # a truncated final record (declared: skip_incomplete_final_row / incomplete_last_line dropped) is cut off
    if parse.get("skip_incomplete_final_row") is True or str(parse.get("incomplete_last_line", "")).startswith("drop"):
        paths = [trimmed_copy(p, CACHE_DIR) for p in paths]
    if isinstance(parse.get("delimiter"), str) and len(parse["delimiter"]) == 1:
        opts.append(f"delim={sql_lit(parse['delimiter'])}")
    if isinstance(parse.get("quote"), str) and len(parse["quote"]) == 1:
        opts.append(f"quote={sql_lit(parse['quote'])}")
    if isinstance(parse.get("escape"), str) and len(parse["escape"]) == 1:
        opts.append(f"escape={sql_lit(parse['escape'])}")
    if "header" in parse and isinstance(parse["header"], bool):
        opts.append(f"header={str(parse['header']).lower()}")
    elif parse.get("header", 0) is not None:
        # CSV convention (and pandas' default used by the annotator): the first line is the header. Stated explicitly
        # because DuckDB's sniffer drops it when the header cells look numeric (year columns, transposed sheets).
        opts.append("header=true")
    if (isinstance(parse.get("column_types"), str)
                                               and re.search(r"all columns|VARCHAR|as text", parse["column_types"], re.I)):
        opts.append("all_varchar=true")
    if isinstance(parse.get("column_types"), str):
        m = re.search(r"\(([^)]*?)\s+(?:are|is)\s+text\)", parse["column_types"])
        if m:
            with open(paths[0], encoding="utf-8", errors="replace") as fh:
                hdr = [h.strip().strip('"') for h in fh.readline().rstrip("\r\n").split(",")]
            want = [w.strip() for w in re.split(r",|\band\b", m.group(1)) if w.strip()]
            tt = {w: "VARCHAR" for w in want if w in hdr}
            if tt:
                opts.append("types={" + ", ".join(f"{sql_lit(k)}: 'VARCHAR'" for k in tt) + "}")
    if isinstance(parse.get("column_types"), dict):
        opts.append("types={" + ", ".join(f"{sql_lit(k)}: {sql_lit(v)}" for k, v in parse["column_types"].items()) + "}")
    if parse.get("all_varchar") is True:
        opts.append("all_varchar=true")
    df_ = parse.get("dateformat") or parse.get("date_format")
    if isinstance(df_, str):
        opts.append(f"dateformat={sql_lit(df_)}")
    for k in ("null_padding", "ignore_errors"):
        if parse.get(k) is True:
            opts.append(f"{k}=true")
    if parse.get("strict_mode") is False and DUCKDB_HAS_STRICT:
        opts.append("strict_mode=false")
    na = parse.get("na_values")
    if isinstance(na, list):
        opts.append("nullstr=[" + ", ".join(sql_lit(str(x)) for x in na) + "]")
    src = "[" + ", ".join(sql_lit(p) for p in paths) + "]" if len(paths) > 1 else sql_lit(paths[0])
    if len(paths) > 1:
        opts.append("union_by_name=true")
        con.execute(f"CREATE OR REPLACE TABLE raw.{qi(raw_table)} AS SELECT *, parse_filename(filename) AS source_file FROM read_csv({src}, {', '.join(opts)}, filename=true)")
        con.execute(f"ALTER TABLE raw.{qi(raw_table)} DROP COLUMN filename")
    else:
        con.execute(f"CREATE OR REPLACE TABLE raw.{qi(raw_table)} AS SELECT * FROM read_csv({src}, {', '.join(opts)})")
    return "duckdb"


def _kind(v):
    if isinstance(v, bool):
        return "bool"
    if isinstance(v, (int, float)) or type(v).__module__ == "numpy":
        return "num"
    return type(v).__name__


def mixed_to_text(df):
    """Excel keeps each cell's type; a column whose cells mix kinds (numbers and the boolean FALSE, say) can only be text
    in a table. Such columns become text, booleans spelled as Excel shows them (TRUE / FALSE); object columns that hold
    only numbers become numeric."""
    for c in df.columns:
        if df[c].dtype == object:
            vals = [v for v in df[c] if v is not None and not (isinstance(v, float) and math.isnan(v))]
            kinds = {_kind(v) for v in vals}
            if len(kinds) > 1:
                df[c] = df[c].map(lambda v: None if v is None or (isinstance(v, float) and math.isnan(v))
                                  else ("TRUE" if v is True else "FALSE" if v is False else
                                        (str(int(v)) if isinstance(v, float) and v.is_integer() else str(v))))
            elif kinds == {"num"}:
                df[c] = pd.to_numeric(df[c])
    return df


def apply_declared_types(df, dtype):
    """parse.dtype as a dict of column -> type words ('int', 'float', 'timestamp ...', 'date', 'str ...')."""
    if not isinstance(dtype, dict):
        return df
    for c, t in dtype.items():
        if c not in df.columns or not isinstance(t, str):
            continue
        w = t.strip().lower()
        try:
            if w.startswith("int"):
                df[c] = pd.to_numeric(df[c].replace("", None)).astype("Int64")
            elif w.startswith(("float", "double", "num")):
                df[c] = pd.to_numeric(df[c].replace("", None))
            elif w.startswith(("timestamp", "datetime")):
                df[c] = pd.to_datetime(df[c].replace("", None))
            elif w.startswith("date"):
                df[c] = pd.to_datetime(df[c].replace("", None)).dt.date
        except Exception:
            pass
    return df


def sql_lit(v):
    return "'" + str(v).replace("'", "''") + "'"


def load_raw(con, sk, raw, parse, data_root, ds_fields):
    """-> (status, how). status: ok / unverified:<why> / error:<msg>"""
    path = raw.get("path")
    table = raw.get("table")
    if not path or not table:
        return "unverified:no raw path", None
    parse = parse or {}
    if sk == "gpkg":     # declared reader: DuckDB spatial ST_Read or geopandas; attributes + fid via pyogrio, geometry as GEOMETRY
        import pyogrio
        p = resolve_files(data_root, raw)[0]
        layer = parse.get("layer") or raw.get("layer") or table
        gdf = pyogrio.read_dataframe(p, layer=layer, fid_as_index=True)
        gcol = parse.get("geometry_column") or "geom"
        fidc = (pyogrio.read_info(p, layer=layer).get("fid_column") or "fid")
        df = pd.DataFrame(gdf.drop(columns=[gdf.geometry.name]))
        df.insert(0, fidc, gdf.index.values)
        df["_wkb"] = gdf.geometry.to_wkb().values
        con.execute("INSTALL spatial; LOAD spatial")
        con.register("_tmp_df", df)
        con.execute(f"CREATE OR REPLACE TABLE raw.{qi(table)} AS SELECT * EXCLUDE (_wkb), ST_GeomFromWKB(_wkb) AS {qi(gcol)} FROM _tmp_df")
        con.unregister("_tmp_df")
        return "ok", "gpkg"
    ext = load_ext(sk, raw, parse, data_root, ds_fields)
    if ext is not None:
        dfs, how = ext
        for tb, df in dfs.items():
            con.register("_tmp_df", df)
            con.execute(f"CREATE OR REPLACE TABLE raw.{qi(tb)} AS SELECT * FROM _tmp_df")
            con.unregister("_tmp_df")
        return "ok", how
    full = os.path.join(data_root, path)
    files = None
    if any(ch in path for ch in "*?["):
        files = sorted(glob.glob(full))
        if not files:
            return f"error:no file matches {path}", None
        full = files[0]
    elif os.path.isdir(full):
        files = sorted(glob.glob(os.path.join(full, "*")))
    elif not os.path.exists(full):
        return f"error:missing file {path}", None
    parse = parse or {}
    if sk == "csv" and not files and os.path.getsize(full) == 0:
        # an empty export (0 bytes, no header): an empty table with the columns the dataset declares
        cols = ", ".join(f"CAST(NULL AS VARCHAR) AS {qi(c)}" for c in ds_fields) or "CAST(NULL AS VARCHAR) AS value"
        con.execute(f"CREATE OR REPLACE TABLE raw.{qi(table)} AS SELECT {cols} LIMIT 0")
        return "ok", "empty-csv"
    if sk == "csv":
        return "ok", read_csv_any(con, full, parse, table, files)
    if sk == "parquet":
        frn = ", file_row_number=true" if parse.get("file_row_number") else ""
        con.execute(f"CREATE OR REPLACE TABLE raw.{qi(table)} AS SELECT * FROM read_parquet({sql_lit(full)}{frn})")
        na = parse.get("na_values")
        if isinstance(na, dict) and na:
            cols = [r[0] for r in con.execute(f"DESCRIBE raw.{qi(table)}").fetchall()]
            repl = []
            for c, vals in na.items():
                if c in cols:
                    expr = qi(c)
                    for v in (vals if isinstance(vals, list) else [vals]):
                        expr = f"NULLIF({expr}, {sql_lit(v)})" if isinstance(v, str) else f"NULLIF({expr}, {v})"
                    repl.append(f"{expr} AS {qi(c)}")
            if repl:
                con.execute(f"CREATE OR REPLACE TABLE raw.{qi(table)} AS SELECT * REPLACE ({', '.join(repl)}) FROM raw.{qi(table)}")
        return "ok", "parquet"
    if sk == "table":
        s = sqlite3.connect(full)
        df = pd.read_sql_query(f"SELECT * FROM {qi(table)}", s)
        s.close()
        con.register("_tmp_df", df)
        con.execute(f"CREATE OR REPLACE TABLE raw.{qi(table)} AS SELECT * FROM _tmp_df")
        con.unregister("_tmp_df")
        return "ok", "sqlite"
    if sk == "xlsx":
        kw = dict(sheet_name=parse.get("sheet", 0), header=_header(parse.get("header", 0)) if "names" not in parse else None)
        if _int(parse.get("skiprows")) is not None:
            kw["skiprows"] = parse["skiprows"]
        if _int(parse.get("nrows")) is not None:
            kw["nrows"] = parse["nrows"]
        if isinstance(parse.get("usecols"), (str, list)):
            kw["usecols"] = parse["usecols"]
        if isinstance(parse.get("names"), list):
            kw["names"] = parse["names"]
        na = _na(parse.get("na_values"))
        if na is not None:
            kw["na_values"] = na
        if isinstance(parse.get("na_strings"), list):
            kw["na_values"] = [str(x) for x in parse["na_strings"]]
            kw["keep_default_na"] = False
        if "cell types kept" in str(parse.get("dtype", "")):
            kw["dtype"] = object       # each cell keeps its own type (no column-wide coercion of FALSE to 0)
        df = mixed_to_text(pd.read_excel(full, **kw))
        df.columns = [str(c) for c in df.columns]
        df = _row_number(df, parse.get("row_number_column"))
        con.register("_tmp_df", df)
        con.execute(f"CREATE OR REPLACE TABLE raw.{qi(table)} AS SELECT * FROM _tmp_df")
        con.unregister("_tmp_df")
        return "ok", "xlsx"
    if sk == "fixed_width" and isinstance(parse.get("names"), list):
        na = _na(parse.get("na_values"))
        if isinstance(parse.get("widths"), list):
            df = pd.read_fwf(full, widths=parse["widths"][:len(parse["names"])], names=parse["names"], header=None)
        else:
            df = pd.read_csv(full, sep=r"\s+", names=parse["names"], header=None)
        if isinstance(na, dict):
            for c, vals in na.items():
                if c in df.columns:
                    df[c] = df[c].mask(df[c].astype(str).isin(vals) | df[c].isin([float(v) for v in vals if _isnum(v)]))
        con.register("_tmp_df", df)
        con.execute(f"CREATE OR REPLACE TABLE raw.{qi(table)} AS SELECT * FROM _tmp_df")
        con.unregister("_tmp_df")
        return "ok", "fwf"
    if sk == "txt":
        col = parse.get("column") or (ds_fields[0] if ds_fields else "value")
        lines = [l.strip() if parse.get("strip", True) else l.rstrip("\n") for l in open(full, encoding="utf-8")]
        if parse.get("skip_blank_lines", True):
            lines = [l for l in lines if l]
        con.register("_tmp_df", pd.DataFrame({col: lines}))
        con.execute(f"CREATE OR REPLACE TABLE raw.{qi(table)} AS SELECT * FROM _tmp_df")
        con.unregister("_tmp_df")
        return "ok", "txt"
    if sk == "json":
        d = json.load(open(full))
        if isinstance(d, dict) and all(not isinstance(v, (dict, list)) for v in d.values()):
            names = ds_fields[:2] if len(ds_fields) >= 2 else ["key", "value"]
            df = pd.DataFrame({names[0]: list(d.keys()), names[1]: list(d.values())})
            con.register("_tmp_df", df)
            con.execute(f"CREATE OR REPLACE TABLE raw.{qi(table)} AS SELECT * FROM _tmp_df")
            con.unregister("_tmp_df")
            return "ok", "json"
        return "unverified:json layout", None
    if sk == "html_table":
        sel = str(parse.get("table_selector", ""))
        m = re.search(r"'([^']+)'", sel)
        conv = str(parse.get("html_convention", ""))
        html = open(full, encoding=_encoding(parse.get("encoding")) or "utf-8", errors="replace").read()
        if "<br>" in conv:            # declared HTML conventions: <br> -> space, footnote <sup> and hidden sort keys dropped
            html = re.sub(r"<br\s*/?>", " ", html, flags=re.I)
        if "sup" in conv:
            html = re.sub(r"<sup\b[^>]*>.*?</sup>", "", html, flags=re.I | re.S)
        if "display:none" in conv:
            html = re.sub(r"<(span|div)\b[^>]*display\s*:\s*none[^>]*>.*?</\1>", "", html, flags=re.I | re.S)
        import io as _io
        tables = pd.read_html(_io.StringIO(html), match=m.group(1) if m else ".+", header=_header(parse.get("header_row", 0)),
                              thousands=None, keep_default_na=False)
        df = tables[0]
        # HTML cells are text: keep them as text (the field expressions trim and cast them); a non-breaking space
        # renders as a space, so header names use a plain space
        df.columns = [(" ".join(str(x) for x in c) if isinstance(c, tuple) else str(c)).replace("\xa0", " ") for c in df.columns]
        df = df.apply(lambda col: col.map(lambda v: None if (v is None or (isinstance(v, float) and math.isnan(v)))
                                          else (str(int(v)) if isinstance(v, float) and v.is_integer() else str(v))))
        con.register("_tmp_df", df)
        con.execute(f"CREATE OR REPLACE TABLE raw.{qi(table)} AS SELECT * FROM _tmp_df")
        con.unregister("_tmp_df")
        return "ok", "html"
    return f"unverified:source_kind {sk}", None


def load_ext(sk, raw, parse, data_root, ds_fields):
    """Readers of loaders_ext.py, chosen by what the EOB block declares. None = not handled here."""
    table = raw["table"]
    if sk == "text":
        return {table: read_text(data_root, raw, parse, ds_fields)}, "text"
    if sk == "fixed_width" and isinstance(parse.get("names"), list) and (raw.get("files") or "YYYY" in raw.get("path", "")):
        return {table: read_fixed_width(data_root, raw, parse, ds_fields)}, "fwf-files"
    if sk == "sp3":
        return {table: read_sp3(data_root, raw, parse, ds_fields)}, "sp3"
    if sk == "xml" and "sp3_header" in parse:
        return {table: read_sp3_headers(data_root, raw, parse, ds_fields)}, "hdr+sp3"
    if sk == "cdf":
        return {table: read_cdf(data_root, raw, parse, ds_fields)}, "cdf"
    if sk == "npz":
        return {table: read_npz(data_root, raw, parse, ds_fields)}, "npz"
    if sk == "gpkg":
        return {table: read_gpkg(data_root, raw, parse, ds_fields)}, "gpkg"
    if sk == "xlsx" and isinstance(raw.get("sheets"), list):
        return xlsx_sheets(data_root, raw, parse), "xlsx-sheets"
    if sk == "xlsx" and parse.get("header", 0) is None and parse.get("header_rows") and parse.get("first_data_row"):
        return {table: xlsx_multirow_header(data_root, raw, parse, ds_fields)}, "xlsx-multirow"
    if sk == "csv" and parse.get("header_rows") == 3 and "unpivot" in parse:
        return {table: csv_beach_datasheets(data_root, raw, parse, ds_fields)}, "csv-datasheets"
    if sk == "csv" and "file name" in str(parse.get("union", "")):
        return {table: csv_union_from_filenames(data_root, raw, parse, ds_fields)}, "csv-union"
    return None


def parse_consistency(parse):
    """header_line / last_data_line (1-based file lines) against skiprows / nrows; None when not applicable."""
    hl, ld = _int(parse.get("header_line")), _int(parse.get("last_data_line"))
    sk, nr = _int(parse.get("skiprows")), _int(parse.get("nrows"))
    if not hl or (sk is None and nr is None):
        return None
    bad = []
    if sk is not None and sk != hl - 1:
        bad.append(f"skiprows={sk} but header_line={hl} (expected skiprows={hl - 1})")
    if nr is not None and ld and nr != ld - hl:
        bad.append(f"nrows={nr} but lines {hl + 1}-{ld} hold {ld - hl} rows")
    return bad


def _isnum(v):
    try:
        float(v)
        return True
    except Exception:
        return False


# ============================================================================ unit
class UnitDB:
    def __init__(self, units_root, ds, unit, data_root):
        self.dir = os.path.join(units_root, ds, unit)
        pre = unit
        f = glob.glob(os.path.join(self.dir, "*.semantic_model.yaml"))[0]
        pre = os.path.basename(f)[:-len(".semantic_model.yaml")]
        self.sm = yaml.safe_load(open(f))
        self.on = yaml.safe_load(open(os.path.join(self.dir, f"{pre}.ontology.yaml")))
        self.mp = yaml.safe_load(open(os.path.join(self.dir, f"{pre}.mapping.yaml")))
        self.data_root = data_root
        self.con = duckdb.connect()
        self.con.execute("SET threads TO 8")
        self.con.execute("CREATE SCHEMA raw; CREATE SCHEMA core; CREATE SCHEMA base")
        self.field_err = {}
        self.ds_status = {}
        self.ds_raw = {}
        self.raw_variant = {}

    def load(self):
        datasets = self.sm.get("datasets") or []
        loaded_raw = {}
        pending = []
        all_raw = {str((eob_of(d).get("raw") or {}).get("table", "")).lower() for d in datasets} | {str(d.get("name", "")).lower() for d in datasets}
        for d in datasets:
            e = eob_of(d)
            sk, raw, parse = e.get("source_kind"), e.get("raw") or {}, e.get("parse") or {}
            fields = [f["name"] for f in d.get("fields") or []]
            key = (raw.get("path"), raw.get("table"), json.dumps(parse, sort_keys=True, default=str), sk)
            st = None
            # extra raw tables the source query also reads (declared in raw.also_from: table -> path)
            for at, ap in (raw.get("also_from") or {}).items() if isinstance(raw.get("also_from"), dict) else []:
                if not self.con.execute(f"SELECT count(*) FROM information_schema.tables WHERE table_schema='raw' AND table_name={sql_lit(at)}").fetchone()[0]:
                    try:
                        sk2 = "text" if str(ap).endswith(".tle") else sk
                        load_raw(self.con, sk2, {"path": ap, "table": at}, {"format": "TLE"} if sk2 == "text" else {}, self.data_root, [])
                    except Exception:
                        pass
            if raw.get("path") and raw.get("table"):
                if key in loaded_raw:
                    st = loaded_raw[key]
                else:
                    try:
                        st = self.load_raw_full(sk, raw, parse, fields)
                        self.raw_variant[raw["table"]] = key
                        if st == "ok" and sk == "csv":       # aliases used by Claude's loaders: file stem / folder of a glob
                            p0 = raw["path"]
                            for al in {os.path.splitext(os.path.basename(p0))[0], os.path.basename(os.path.dirname(p0))
                                       if any(c in p0 for c in "*?[") else None} - {None, "", raw["table"]}:
                                if al.lower() in all_raw:
                                    continue
                                try:
                                    self.con.execute(f"CREATE VIEW raw.{qi(al)} AS SELECT * FROM raw.{qi(raw['table'])}")
                                except Exception:
                                    pass
                    except Exception as ex:
                        st = f"error:raw load {type(ex).__name__}: {str(ex)[:300]}"
                    loaded_raw[key] = st
            pending.append((d, st, raw))
            self.ds_raw[d["name"]] = (sk, raw, parse, fields, key)
        # datasets from `source` (SQL or a table name), in passes to resolve dependencies
        for _ in range(4):
            nxt = []
            for d, st, raw in pending:
                name = d["name"]
                if st and not st.startswith("ok"):
                    self.ds_status[name] = st
                    continue
                src = d.get("source")
                try:
                    # several datasets may read the same raw table with different parse specs (e.g. column blocks
                    # of one sheet): make sure raw.<table> holds this dataset's variant before running its source
                    sk_, raw_, parse_, fields_, key_ = self.ds_raw.get(name, (None, {}, {}, [], None))
                    if raw_.get("table") and key_ and self.raw_variant.get(raw_["table"]) != key_:
                        self.load_raw_full(sk_, raw_, parse_, fields_)
                        self.raw_variant[raw_["table"]] = key_
                    self.con.execute("SET search_path = 'raw,core'")
                    base = f"base.{qi(name)}"
                    if isinstance(src, str) and SQL_RE.match(src):
                        self.con.execute(f"CREATE OR REPLACE TABLE {base} AS {src}")
                    else:
                        t = raw.get("table") or src
                        if not t:
                            self.ds_status[name] = "unverified:no source"
                            continue
                        self.con.execute(f"CREATE OR REPLACE TABLE {base} AS SELECT * FROM raw.{qi(t)}")
                    self.project(d, name, base)
                    self.ds_status[name] = "ok"
                except Exception as ex:
                    self.ds_status[name] = f"error:source {type(ex).__name__}: {str(ex)[:300]}"
                    nxt.append((d, st, raw))
            if not nxt or len(nxt) == len(pending):
                break
            pending = nxt
        self.con.execute("SET search_path = 'core,raw'")
        return self.ds_status

    def load_raw_full(self, sk, raw, parse, fields):
        st, how = load_raw(self.con, sk, raw, parse, self.data_root, fields)
        if st == "ok":       # row locator added by Claude's loaders (file order, 1-based)
            rl = raw.get("row_locator") or {}
            cols = [r[0] for r in self.con.execute(f"DESCRIBE raw.{qi(raw['table'])}").fetchall()]
            if isinstance(rl, dict) and rl.get("column") and rl["column"] not in cols:
                self.con.execute(f"CREATE OR REPLACE TABLE raw.{qi(raw['table'])} AS SELECT row_number() OVER () AS {qi(rl['column'])}, * FROM raw.{qi(raw['table'])}")
            if sk == "xlsx" and "sheet_row" in fields and "sheet_row" not in cols:
                off = (_header(parse.get("header", 0)) or 0) + 2 + (_int(parse.get("skiprows")) or 0)
                self.con.execute(f"CREATE OR REPLACE TABLE raw.{qi(raw['table'])} AS SELECT row_number() OVER () + {off - 1} AS sheet_row, * FROM raw.{qi(raw['table'])}")
        return st

    def project(self, d, name, base):
        """core.<name> = SELECT <field expression> AS <field name> over the dataset source (as Claude's checker)."""
        fields = d.get("fields") or []
        if not fields:
            self.con.execute(f"CREATE OR REPLACE TABLE core.{qi(name)} AS SELECT * FROM {base}")
            return
        good = []
        for f in fields:
            ex = first_expr(f.get("expression")) or qi(f["name"])
            for cand in (ex, qi(ex)):
                try:
                    self.con.execute(f"SELECT {cand} FROM {base} AS {qi(name)} LIMIT 1").fetchall()
                    good.append(f"{cand} AS {qi(f['name'])}")
                    break
                except Exception as e1:
                    err = e1
            else:
                self.field_err[(name, f["name"])] = str(err)[:300]
        sel = ", ".join(good) if good else "*"
        self.con.execute(f"CREATE OR REPLACE TABLE core.{qi(name)} AS SELECT {sel} FROM {base} AS {qi(name)}")

    # ------------------------------------------------------------------ helpers
    def ok(self, name):
        return self.ds_status.get(name) == "ok"

    def cols(self, name):
        return [r[0] for r in self.con.execute(f"DESCRIBE core.{qi(name)}").fetchall()]

    def scalar(self, sql):
        return self.con.execute(sql).fetchone()[0]

    # ------------------------------------------------------------------ structural checks
    def structure(self):
        out = []

        def rec(kind, path, status, detail=""):
            out.append({"kind": kind, "path": path, "status": status, "detail": str(detail)[:400]})

        dsm = {d["name"]: d for d in self.sm.get("datasets") or []}
        for name, d in dsm.items():
            rec("dataset_load", f"datasets/{name}", "pass" if self.ok(name) else
                ("unverified" if str(self.ds_status.get(name, "")).startswith("unverified") else "fail"),
                self.ds_status.get(name))
            if not self.ok(name):
                continue
            n = self.scalar(f"SELECT COUNT(*) FROM core.{qi(name)}")
            for f in d.get("fields") or []:
                k = (name, f["name"])
                rec("field_expr", f"datasets/{name}/fields/{f['name']}", "fail" if k in self.field_err else "pass",
                    self.field_err.get(k, ""))
            e = eob_of(d)
            pc = parse_consistency(e.get("parse") or {})
            if pc is not None:
                rec("parse_consistency", f"datasets/{name}", "pass" if not pc else "fail", "; ".join(pc))
            for label, keys in (("primary_key", d.get("primary_key")), ("grain", e.get("grain"))):
                if label == "grain" and e.get("grain_unique") is False:
                    rec("unique_grain", f"datasets/{name}", "pass", "grain_unique: false declared")
                    continue
                if isinstance(keys, list) and keys and all(isinstance(k, str) for k in keys):
                    try:
                        dist = self.scalar(f"SELECT COUNT(*) FROM (SELECT DISTINCT {', '.join(qi(k) for k in keys)} FROM core.{qi(name)})")
                        rec(f"unique_{label}", f"datasets/{name}", "pass" if dist == n else "fail",
                            f"{dist} distinct of {n} rows on {keys}")
                    except Exception as ex:
                        rec(f"unique_{label}", f"datasets/{name}", "fail", f"columns not found: {ex}")
        for r in self.sm.get("relationships") or []:
            out.extend(self.check_rel(r, dsm))
        out.extend(self.check_mappings())
        return out

    def check_rel(self, r, dsm):
        res = []
        name, a, b = r["name"], r.get("from"), r.get("to")
        path = f"relationships/{name}"
        e = eob_of(r)
        if not (self.ok(a) and self.ok(b)):
            return [{"kind": "relationship", "path": path, "status": "unverified", "detail": "dataset not loaded"}]
        fc, tc = r.get("from_columns") or [], r.get("to_columns") or []
        cond = e.get("condition")
        if cond:
            cond = self.spatial_dialect(cond)
        if str(e.get("join_type", "")).lower() == "asof" and cond:
            try:
                na = self.scalar(f"SELECT COUNT(*) FROM core.{qi(a)}")
                nlj = self.scalar(f"SELECT COUNT(*) FROM core.{qi(a)} AS {qi(a)} ASOF LEFT JOIN core.{qi(b)} AS {qi(b)} ON {cond}")
                return [{"kind": "relationship", "path": path, "status": "pass" if nlj == na else "fail",
                         "detail": f"asof join rows={na} left_join={nlj}"}]
            except Exception as ex:
                return [{"kind": "relationship", "path": path, "status": "unverified", "detail": f"asof join not executable here: {ex}"[:300]}]
        try:
            if cond and a != b:
                on = cond
                j = f"FROM core.{qi(a)} AS {qi(a)} JOIN core.{qi(b)} AS {qi(b)} ON {on}"
                lj = f"FROM core.{qi(a)} AS {qi(a)} LEFT JOIN core.{qi(b)} AS {qi(b)} ON {on}"
            else:
                if not fc or len(fc) != len(tc):
                    return [{"kind": "relationship", "path": path, "status": "unverified", "detail": "no equi-join columns"}]
                on = " AND ".join(f"f.{qi(x)} = t.{qi(y)}" for x, y in zip(fc, tc))
                j = f"FROM core.{qi(a)} f JOIN core.{qi(b)} t ON {on}"
                lj = f"FROM core.{qi(a)} f LEFT JOIN core.{qi(b)} t ON {on}"
            na = self.scalar(f"SELECT COUNT(*) FROM core.{qi(a)}")
            nj = self.scalar(f"SELECT COUNT(*) {j}")
            nlj = self.scalar(f"SELECT COUNT(*) {lj}")
        except Exception as ex:
            return [{"kind": "relationship", "path": path, "status": "fail", "detail": f"join does not execute: {ex}"[:400]}]
        card = e.get("cardinality") or {"ManyToOne": "many_to_one", "OneToOne": "one_to_one", "OneToMany": "one_to_many",
                                         "ManyToMany": "many_to_many"}.get(r.get("cardinality") or "", None)
        to_unique = from_unique = None
        if fc and tc and not (cond and a != b):
            try:
                to_unique = self.scalar(f"SELECT COUNT(*) = COUNT(DISTINCT ({', '.join(qi(c) for c in tc)})) FROM core.{qi(b)} WHERE {' AND '.join(qi(c) + ' IS NOT NULL' for c in tc)}")
                from_unique = self.scalar(f"SELECT COUNT(*) = COUNT(DISTINCT ({', '.join(qi(c) for c in fc)})) FROM core.{qi(a)} WHERE {' AND '.join(qi(c) + ' IS NOT NULL' for c in fc)}")
            except Exception:
                pass
        if to_unique is None and na:
            to_unique = nlj == na           # condition join: no inflation of the from side
        status, why = "pass", []
        if card in ("many_to_one", "one_to_one") and to_unique is False:
            status, why = "fail", why + ["declared to-side unique, data not unique (too tight)"]
        if card in ("one_to_many", "one_to_one") and from_unique is False:
            status, why = "fail", why + ["declared from-side unique, data not unique (too tight)"]
        loose = []
        if card == "many_to_many" and (to_unique or from_unique):
            loose.append("declared many_to_many, one side unique (too loose)")
        if card in ("many_to_one", "one_to_many") and to_unique and from_unique:
            loose.append("both sides unique (too loose)")
        matched = None
        try:
            if fc and tc and not (cond and a != b):
                nn = " AND ".join(f"f.{qi(x)} IS NOT NULL" for x in fc)
                tot = self.scalar(f"SELECT COUNT(*) FROM core.{qi(a)} f WHERE {nn}")
                hit = self.scalar(f"SELECT COUNT(*) FROM core.{qi(a)} f WHERE {nn} AND EXISTS (SELECT 1 FROM core.{qi(b)} t WHERE {on})")
                matched = round(hit / tot, 4) if tot else None
            if matched == 0 and na:
                status, why = "fail", why + ["no from-side key is found on the to side"]
        except Exception:
            pass
        res.append({"kind": "relationship", "path": path, "status": status,
                    "detail": "; ".join(why + loose) + f" | card={card} rows={na} join={nj} left_join={nlj} contain={matched} to_unique={to_unique} from_unique={from_unique}",
                    "loose": bool(loose)})
        return res

    def check_mappings(self):
        res, seen = [], set()

        def walk(o):
            if isinstance(o, dict):
                for k, v in o.items():
                    if k == "expression" and isinstance(v, str):
                        seen.add(v)
                    elif k != "custom_extensions":
                        walk(v)
            elif isinstance(o, list):
                for v in o:
                    walk(v)
        walk(self.mp.get("concept_mappings"))
        for ex in sorted(seen):
            m = re.match(r'^\s*("?)([^".]+)\1\s*\.', ex)
            if not m:
                res.append({"kind": "mapping_expr", "path": f"mappings/{ex}", "status": "unverified", "detail": "no table prefix"})
                continue
            t = m.group(2)
            if not self.ok(t):
                res.append({"kind": "mapping_expr", "path": f"mappings/{ex}", "status": "unverified" if t in self.ds_status else "fail",
                            "detail": f"dataset {t}: {self.ds_status.get(t, 'not in semantic model')}"})
                continue
            try:
                self.con.execute(f"SELECT {ex} FROM core.{qi(t)} AS {qi(t)} LIMIT 1").fetchall()
                res.append({"kind": "mapping_expr", "path": f"mappings/{ex}", "status": "pass"})
            except Exception as e1:
                # dataset.field reference whose field name has blanks or brackets (field names kept verbatim,
                # including leading / trailing spaces of the source header)
                rest = ex[m.end():]
                ok_ = False
                for col in (rest, rest.strip(), rest.strip().strip(chr(34))):
                    try:
                        self.con.execute(f"SELECT {qi(t)}.{qi(col)} FROM core.{qi(t)} AS {qi(t)} LIMIT 1").fetchall()
                        ok_ = True
                        break
                    except Exception:
                        pass
                res.append({"kind": "mapping_expr", "path": f"mappings/{ex}", "status": "pass"} if ok_ else
                           {"kind": "mapping_expr", "path": f"mappings/{ex}", "status": "fail", "detail": str(e1)[:300]})
        return res

    # ------------------------------------------------------------------ downstream
    def spatial_dialect(self, sql):
        """Dialect shim: ST_Transform(geom, 'target') (source CRS taken from the geometry) is spelled with the source
        CRS that the dataset declares (EOB parse.crs of its geometry column), as DuckDB spatial needs both."""
        crs = {}
        for d in self.sm.get("datasets") or []:
            p = eob_of(d).get("parse") or {}
            if p.get("geometry_column") and p.get("crs"):
                crs[str(p["geometry_column"]).lower()] = p["crs"]

        def rep(m):
            col = m.group(1).strip()
            src = crs.get(col.split(".")[-1].strip('"').lower())
            return f"ST_Transform({col}, '{src}', '{m.group(2)}', always_xy := true)" if src else m.group(0)
        return re.sub(r"ST_Transform\(\s*([A-Za-z_\".]+)\s*,\s*'([^']+)'\s*\)", rep, sql)

    def downstream(self, work_dir):
        out = []
        for f in sorted(glob.glob(os.path.join(work_dir, "answerability*.yaml"))):
            if f.endswith("_kb.yaml"):
                continue
            entries = yaml.safe_load(open(f)) or []
            if isinstance(entries, dict):
                entries = entries.get("questions") or entries.get("entries") or []
            for q in entries:
                if not isinstance(q, dict) or not q.get("sql"):
                    continue
                rec = {"id": q.get("id"), "file": os.path.basename(f), "gt": q.get("gt")}
                try:
                    q = dict(q, sql=self.spatial_dialect(q["sql"]))
                    sql = q["sql"].strip().rstrip(";")
                    try:
                        cnt, h = self.con.execute(f"SELECT COUNT(*), SUM(hash(t)) FROM ({sql}) t").fetchone()
                        rec["hash"] = f"{cnt}:{h}"
                    except Exception:
                        pass
                    cur = self.con.execute(q["sql"])
                    cols = [c[0] for c in cur.description]
                    rows = cur.fetchmany(200001)
                    rec.update(status="ran", columns=cols, nrows=len(rows),
                               rows=[[norm_cell(x) for x in r] for r in rows[:5000]],
                               digest=digest(rows))
                except Exception as ex:
                    rec.update(status="error", error=f"{type(ex).__name__}: {str(ex)[:300]}")
                out.append(rec)
        return out


def norm_cell(x):
    if x is None:
        return None
    if isinstance(x, float):
        if math.isnan(x):
            return None
        return float(f"{x:.12g}")
    if isinstance(x, (int, str, bool)):
        return x
    try:
        import decimal
        if isinstance(x, decimal.Decimal):
            return float(x)
    except Exception:
        pass
    return str(x)


def digest(rows):
    norm = sorted(json.dumps([norm_cell(x) for x in r], default=str) for r in rows)
    return hashlib.sha1("\n".join(norm).encode()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ds", required=True)
    ap.add_argument("--unit", required=True)
    ap.add_argument("--variant", required=True)
    ap.add_argument("--units-root", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--data-root", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    res = {"ds": a.ds, "unit": a.unit, "variant": a.variant}
    try:
        U = UnitDB(a.units_root, a.ds, a.unit, a.data_root)
        res["datasets"] = U.load()
        res["structure"] = U.structure()
        res["downstream"] = U.downstream(os.path.join(a.work, a.ds, a.unit))
    except Exception as ex:
        res["fatal"] = f"{type(ex).__name__}: {ex}"
        res["trace"] = traceback.format_exc()[-2000:]
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    json.dump(res, open(a.out, "w"), ensure_ascii=False, default=str)


if __name__ == "__main__":
    main()
