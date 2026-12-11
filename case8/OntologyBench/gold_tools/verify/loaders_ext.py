"""Readers for the source kinds and layouts that the generic reader in eobverify.py does not cover.

Every reader is driven by what the dataset's EOB block declares (source_kind, raw, parse, transforms).
It reproduces what the declaration says; it never reads a file a different way to make a check pass.
Each function returns a pandas DataFrame (or a dict table-name -> DataFrame) or raises.
"""
import datetime as dt
import glob
import json
import os
import re
import string
import xml.etree.ElementTree as ET

import pandas as pd


# ----------------------------------------------------------------------------- file resolution
def resolve_files(data_root, raw):
    """Files of a raw source: glob in raw.path, or raw.files (basenames or root-relative paths)."""
    path = raw.get("path") or ""
    files = raw.get("files")
    if isinstance(files, list) and files:
        out = []
        for f in files:
            if "/" in f:
                out.append(os.path.join(data_root, f))
            else:
                out.append(os.path.join(data_root, os.path.dirname(path), f))
        return out
    p = path.split(" + ")[0]
    full = os.path.join(data_root, p)
    if any(c in p for c in "*?["):
        return sorted(glob.glob(full))
    return [full]


# ----------------------------------------------------------------------------- csv helpers
def trimmed_copy(path, cache_dir):
    """Copy of a CSV without the bytes after its last line break (a record cut by truncation)."""
    os.makedirs(cache_dir, exist_ok=True)
    out = os.path.join(cache_dir, re.sub(r"[^A-Za-z0-9_.-]", "_", path.strip("/")))
    if os.path.exists(out) and os.path.getmtime(out) >= os.path.getmtime(path):
        return out
    with open(path, "rb") as f:
        data = f.read()
    cut = data.rfind(b"\n")
    with open(out, "wb") as g:
        g.write(data[: cut + 1] if cut >= 0 and cut < len(data) - 1 else data)
    return out


# ----------------------------------------------------------------------------- text
LOADER_TABLE_RE = re.compile(r"^\s*([A-Za-z_][A-Za-z0-9_]*)\s*\(([^)]*)\)")


def read_text(data_root, raw, parse, fields):
    files = resolve_files(data_root, raw)
    if not files:
        raise FileNotFoundError(raw.get("path"))
    fmt = str(parse.get("format", ""))
    # TLE: consecutive pairs of lines '1 ...' / '2 ...'
    if fmt.upper().startswith("TLE"):
        rows = []
        for p in files:
            lines = [l.rstrip("\n").rstrip() for l in open(p, encoding="ascii", errors="replace")]
            lines = [l for l in lines if l.strip()]
            rec = 0
            i = 0
            while i + 1 < len(lines):
                if lines[i].startswith("1 ") and lines[i + 1].startswith("2 "):
                    rec += 1
                    rows.append({"source_file": os.path.basename(p), "record_no": rec, "line1": lines[i], "line2": lines[i + 1]})
                    i += 2
                else:
                    i += 1
        return pd.DataFrame(rows)
    # whitespace table with names and comment lines
    if isinstance(parse.get("names"), list):
        frames = []
        for p in files:
            df = pd.read_csv(p, sep=r"\s+", comment=parse.get("comment") or None, header=None,
                             names=parse["names"], engine="python")
            df.insert(0, "source_file", os.path.basename(p))
            frames.append(df)
        return pd.concat(frames, ignore_index=True)
    # line table declared as loader_table: name(source_file, line_no, line)
    m = LOADER_TABLE_RE.match(str(parse.get("loader_table", "")))
    if m:
        cols = [c.strip() for c in m.group(2).split(",")]
        rows = []
        for p in files:
            enc = (parse.get("encoding") or "utf-8").split()[0]
            for n, l in enumerate(open(p, encoding=enc, errors="replace"), 1):
                rows.append({"source_file": os.path.basename(p), "line_no": n, "line": l.rstrip("\n").rstrip()})
        df = pd.DataFrame(rows)
        return df[[c for c in cols if c in df.columns]]
    raise ValueError("text layout not declared (no format TLE / names / loader_table)")


# ----------------------------------------------------------------------------- fixed width, several files
def read_fixed_width(data_root, raw, parse, fields):
    files = resolve_files(data_root, raw)
    names = parse["names"]
    frames = []
    for p in files:
        if isinstance(parse.get("widths"), list):
            df = pd.read_fwf(p, widths=parse["widths"][: len(names)], names=names, header=None)
        else:
            df = pd.read_csv(p, sep=r"\s+", names=names, header=None)
        if len(files) > 1 or "source_file" in fields:
            df.insert(0, "source_file", os.path.basename(p))
        frames.append(df)
    df = pd.concat(frames, ignore_index=True)
    na = parse.get("na_values")
    if isinstance(na, dict):
        for c, vals in na.items():
            if c in df.columns:
                vals = vals if isinstance(vals, list) else [vals]
                num = [float(v) for v in vals if _isnum(v)]
                df[c] = df[c].mask(df[c].isin(num) | df[c].astype(str).isin([str(v) for v in vals]))
    return df


def _isnum(v):
    try:
        float(v)
        return True
    except Exception:
        return False


# ----------------------------------------------------------------------------- SP3-c orbits
def _f(s):
    s = s.strip()
    return float(s) if s else None


def read_sp3(data_root, raw, parse, fields):
    files = resolve_files(data_root, raw)
    na = parse.get("na_values") or {}
    rows = []
    for p in files:
        ep = None
        cur = {}
        for line in open(p, encoding="ascii", errors="replace"):
            if line.startswith("*"):
                t = line[3:31].split()
                sec = float(t[5])
                ep = dt.datetime(int(t[0]), int(t[1]), int(t[2]), int(t[3]), int(t[4])) + dt.timedelta(seconds=sec)
            elif line.startswith("P") and ep is not None:
                veh = line[1:4].strip()
                r = {"source_file": os.path.basename(p), "epoch": ep, "vehicle": veh,
                     "x": _f(line[4:18]), "y": _f(line[18:32]), "z": _f(line[32:46]), "clock": _f(line[46:60]),
                     "vx": None, "vy": None, "vz": None, "clock_rate": None}
                cur[(ep, veh)] = r
                rows.append(r)
            elif line.startswith("V") and ep is not None:
                veh = line[1:4].strip()
                r = cur.get((ep, veh))
                if r is not None:
                    r.update(vx=_f(line[4:18]), vy=_f(line[18:32]), vz=_f(line[32:46]), clock_rate=_f(line[46:60]))
    df = pd.DataFrame(rows)
    for c, vals in na.items():
        if c in df.columns:
            df[c] = df[c].mask(df[c].isin([float(v) for v in vals]))
    return df


def read_sp3_headers(data_root, raw, parse, fields):
    """Earth Explorer .HDR (XML) + SP3 header lines, one row per product (declared in parse.hdr / parse.sp3_header)."""
    path = raw.get("path", "")
    hdr_glob = os.path.join(data_root, path.split(" + ")[0])
    hdrs = sorted(glob.glob(hdr_glob))
    rows = []
    for h in hdrs:
        tree = ET.parse(h)
        root = tree.getroot()

        def find(tag):
            for el in root.iter():
                if el.tag.split("}")[-1] == tag:
                    return el
            return None

        def txt(tag):
            el = find(tag)
            return (el.text or "").replace("UTC=", "").strip() if el is not None and el.text else None

        vp = find("Validity_Period")
        vstart = vstop = None
        if vp is not None:
            for el in vp:
                n = el.tag.split("}")[-1]
                if n == "Validity_Start":
                    vstart = (el.text or "").replace("UTC=", "").strip()
                if n == "Validity_Stop":
                    vstop = (el.text or "").replace("UTC=", "").strip()
        r = {"source_file": os.path.basename(h), "product": os.path.splitext(os.path.basename(h))[0],
             "file_description": txt("File_Description"), "mission": txt("Mission"), "file_type": txt("File_Type"),
             "validity_start": vstart, "validity_stop": vstop, "file_version": txt("File_Version"),
             "creation_date": txt("Creation_Date"), "proc_center": txt("Proc_Center")}
        sp3 = os.path.splitext(h)[0] + ".sp3"
        if os.path.exists(sp3):
            with open(sp3, encoding="ascii", errors="replace") as f:
                lines = [next(f) for _ in range(13)]
            l1, l2, l13 = lines[0], lines[1], lines[12]
            r.update(sp3_version=l1[0:2].strip(), sp3_pos_vel_flag=l1[2:3].strip(), sp3_first_epoch=l1[3:31].strip(),
                     sp3_number_of_epochs=int(l1[32:39]), sp3_data_used=l1[40:45].strip(),
                     sp3_coordinate_system=l1[46:51].strip(), sp3_orbit_type=l1[52:55].strip(),
                     sp3_agency=l1[56:60].strip(), sp3_gps_week=int(l2[3:7]), sp3_seconds_of_week=float(l2[8:23]),
                     sp3_epoch_interval_s=float(l2[24:38]), sp3_mjd_start=int(l2[39:44]),
                     sp3_time_system=l13[9:12].strip())
        rows.append(r)
    if not rows:
        raise FileNotFoundError(hdr_glob)
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------- CDF
def read_cdf(data_root, raw, parse, fields):
    import cdflib
    files = resolve_files(data_root, raw)
    if isinstance(parse.get("global_attributes"), list):
        rows = []
        for p in files:
            c = cdflib.CDF(p)
            ga = c.globalattsget()
            r = {"source_file": os.path.basename(p)}
            for a in parse["global_attributes"]:
                v = ga.get(a)
                if isinstance(v, (list, tuple)):
                    v = v[0] if len(v) == 1 else "; ".join(str(x) for x in v)
                r[a.lower()] = v
            rows.append(r)
        return pd.DataFrame(rows)
    frames = []
    vec = parse.get("vectors_flattened") or {}
    for p in files:
        c = cdflib.CDF(p)
        info = c.cdf_info()
        zvars = list(info.zVariables) if hasattr(info, "zVariables") else list(info["zVariables"])
        cols = {}
        n = None
        for v in zvars:
            arr = c.varget(v)
            if v == "time":
                arr = pd.to_datetime(cdflib.cdfepoch.to_datetime(arr))
            if hasattr(arr, "ndim") and arr.ndim == 2 and v in vec:
                for i, name in enumerate(vec[v]):
                    cols[name] = arr[:, i]
            elif hasattr(arr, "ndim") and arr.ndim == 1:
                cols[v] = arr
            elif not hasattr(arr, "ndim"):
                cols[v] = arr
        df = pd.DataFrame(cols)
        df.insert(0, "source_file", os.path.basename(p))
        frames.append(df)
    df = pd.concat(frames, ignore_index=True)
    na = parse.get("na_values") or {}
    for pat, vals in na.items():
        if pat.startswith("*_"):
            sufs = [s.strip() for s in pat[1:].split("/")]
            sufs = ["_" + s.lstrip("_") for s in sufs]
            for c in df.columns:
                if any(c.endswith(s) for s in sufs) and c != "source_file":
                    df[c] = df[c].mask(df[c].isin([float(v) for v in vals]))
        elif pat in df.columns:
            df[pat] = df[pat].mask(df[pat].isin([float(v) for v in vals]))
    return df


# ----------------------------------------------------------------------------- npz
def read_npz(data_root, raw, parse, fields):
    import numpy as np
    p = resolve_files(data_root, raw)[0]
    z = np.load(p)
    m = LOADER_TABLE_RE.match(str(parse.get("loader_table", "")))
    arrays = list((parse.get("arrays") or {}).keys()) or list(z.files)
    rows = []
    for a in arrays:
        for i, v in enumerate(np.asarray(z[a]).ravel()):
            rows.append({"axis": a, "idx": i, "value": float(v)})
    df = pd.DataFrame(rows)
    if m:
        cols = [c.strip() for c in m.group(2).split(",")]
        df = df[[c for c in cols if c in df.columns]]
    return df


# ----------------------------------------------------------------------------- GeoPackage
def read_gpkg(data_root, raw, parse, fields):
    import pyogrio
    p = resolve_files(data_root, raw)[0]
    layer = parse.get("layer") or raw.get("layer") or raw.get("table")
    df = pyogrio.read_dataframe(p, layer=layer, fid_as_index=True)
    gcol = parse.get("geometry_column") or "geom"
    geo = df.geometry
    out = pd.DataFrame(df.drop(columns=[df.geometry.name]))
    out.insert(0, "fid", df.index.values)
    out[gcol] = geo.to_wkt().values
    return out


# ----------------------------------------------------------------------------- xlsx
def col_letters_to_idx(s):
    n = 0
    for ch in s:
        n = n * 26 + (ord(ch.upper()) - 64)
    return n - 1


def xlsx_sheets(data_root, raw, parse):
    """raw.sheets + raw.tables: one table per sheet (header 0 unless declared)."""
    p = resolve_files(data_root, raw)[0]
    out = {}
    sheets = raw["sheets"]
    tables = raw.get("tables") or sheets
    full = raw.get("full_sheet_names") or sheets
    xl = pd.ExcelFile(p)
    for sh, tb, fs in zip(sheets, tables, full):
        name = sh if sh in xl.sheet_names else (fs if fs in xl.sheet_names else None)
        if name is None:
            cands = [s for s in xl.sheet_names if s.startswith(sh.rstrip()) or s.startswith(sh)]
            name = cands[0] if cands else sh
        kw = {"sheet_name": name}
        if "names" in parse:
            kw["header"] = None
            kw["names"] = parse["names"]
        else:
            kw["header"] = parse.get("header", 0) if parse.get("header", 0) is not None else None
        if isinstance(parse.get("na_strings"), list):
            kw["na_values"] = [str(x) for x in parse["na_strings"]]
            kw["keep_default_na"] = False
        from eobverify import mixed_to_text
        if "cell types kept" in str(parse.get("dtype", "")):
            kw["dtype"] = object
        df = mixed_to_text(pd.read_excel(p, **kw))
        df.columns = [str(c) for c in df.columns]
        out[tb] = df
    return out


def xlsx_multirow_header(data_root, raw, parse, fields):
    """header: null + header_rows [r1, r2] + first_data_row / last_data_row (+ blank_rows, columns, row_number_column).
    Column name = lower header row cell if present, else upper header row cell; parse.columns (letter -> name) wins."""
    p = resolve_files(data_root, raw)[0]
    sheet = parse.get("sheet") or raw.get("sheet") or 0
    df = pd.read_excel(p, sheet_name=sheet, header=None)
    hr = parse["header_rows"]
    hr = hr if isinstance(hr, list) else [hr]
    names = []
    for j in range(df.shape[1]):
        nm = None
        for r in reversed(hr):
            v = df.iat[r - 1, j] if r - 1 < len(df) else None
            if v is not None and not (isinstance(v, float) and pd.isna(v)) and str(v).strip():
                nm = v
                break
        if isinstance(nm, float) and nm.is_integer():
            nm = int(nm)
        names.append(str(nm) if nm is not None else f"col{j}")
    cmap = parse.get("columns") or {}
    for k, v in cmap.items():
        if re.fullmatch(r"[A-Z]+", k):
            names[col_letters_to_idx(k)] = v
    first, last = parse.get("first_data_row"), parse.get("last_data_row")
    body = df.iloc[(first - 1):(last if last else None)].copy()
    body.columns = names
    rn = parse.get("row_number_column") or {}
    excel_rows = list(range(first, first + len(body)))
    blank = set(parse.get("blank_rows") or [])
    keep = [i for i, r in enumerate(excel_rows) if r not in blank]
    body = body.iloc[keep]
    if isinstance(rn, dict) and rn.get("name"):
        body.insert(0, rn["name"], [excel_rows[i] for i in keep])
    elif "sheet_row" in fields:
        body.insert(0, "sheet_row", [excel_rows[i] for i in keep])
    return body.reset_index(drop=True)


# ----------------------------------------------------------------------------- csv layouts
def csv_beach_datasheets(data_root, raw, parse, fields):
    """header_rows 3 with a sampling-point line above (Tag, Enterococcus) pairs, unpivoted per point (parse.layout / unpivot)."""
    files = resolve_files(data_root, raw)
    na = parse.get("na_values")
    rows = []
    for p in files:
        raw_lines = pd.read_csv(p, header=None, dtype=str, keep_default_na=False)
        title = raw_lines.iat[0, 0]
        points = list(raw_lines.iloc[1])
        head = list(raw_lines.iloc[2])
        base_idx = [i for i, h in enumerate(head) if h in ("Date", "1-Day Rain", "2-Day Rain", "3-Day Rain")]
        pairs = [i for i, h in enumerate(head) if h == "Tag"]
        for r in range(3, len(raw_lines)):
            line = raw_lines.iloc[r]
            base = {head[i]: line[i] for i in base_idx}
            if not any(str(v).strip() for v in base.values()):
                continue
            for i in pairs:
                row = {"datasheet": os.path.basename(p), "title": title, "sheet_row": r + 1, **base,
                       "Location": points[i], "Tag": line[i], "Enterococcus": line[i + 1] if i + 1 < len(line) else None}
                rows.append(row)
    df = pd.DataFrame(rows)
    if isinstance(na, list):
        df = df.replace({str(v): None for v in na})
    # declared pandas_equivalent is read_csv with its default type inference: numeric columns become numbers
    for c in df.columns:
        if c in ("datasheet", "title", "sheet_row", "Date", "Location", "Tag"):
            continue
        try:
            df[c] = pd.to_numeric(df[c])
        except (ValueError, TypeError):
            pass
    return df


def csv_union_from_filenames(data_root, raw, parse, fields):
    """Files stacked with columns taken from the file name (parse.union mentions it). For the NIFC cause tables the
    names are nifc_<cause>_caused_<measure>.csv; measure 'wildfires' -> 'fires'."""
    files = resolve_files(data_root, raw)
    frames = []
    for p in files:
        df = pd.read_csv(p, sep=parse.get("delimiter", ","), header=0, dtype=str, keep_default_na=False)
        df.columns = [str(c).replace("*", "").strip() for c in df.columns]
        base = os.path.basename(p)
        m = re.match(r"nifc_([a-z]+)_caused_([a-z]+)\.csv$", base)
        if m:
            df.insert(0, "measure", "fires" if m.group(2) == "wildfires" else m.group(2))
            df.insert(0, "cause", m.group(1).capitalize())   # declared values: Human / Lightning
        df.insert(0, "source_file", base)
        rn = parse.get("row_number_column") or {}
        if isinstance(rn, dict) and rn.get("name"):
            df.insert(0, rn["name"], range(1, len(df) + 1))
        frames.append(df)
    df = pd.concat(frames, ignore_index=True)
    for v in parse.get("na_values") or []:
        df = df.replace({str(v): None})
    return df
