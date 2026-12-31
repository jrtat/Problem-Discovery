"""Parse correctness: load each lake file the way the gold declares it and the way the built ontology declares it,
using the verifier's readers (`gold_tools/verify/eobverify.py`), and compare contents.

Unit of comparison: a gold dataset whose source is not a parquet / database table (parsing those is trivial). The
built candidates are datasets that read exactly the same lake files. A gold column is "recovered" if some column of
the candidate has the same multiset of normalised values (so renamed columns still count). A gold dataset is parsed
correctly when the row count matches and at least 90% of its columns are recovered.
"""
from __future__ import annotations

import contextlib
import datetime as _dt
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
VERIFY = Path(os.environ.get("EOB_VERIFY_CODE_DIR", str(REPO_ROOT / "gold_tools" / "verify")))
TRIVIAL = {"parquet", "table", "sqlite", "duckdb", None}
DATE0 = re.compile(r"^(\d{4}-\d{2}-\d{2})[ T]00:00:00(\.0+)?$")
DATETIME_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})[ T](\d{2}:\d{2}:\d{2})(\.0+)?$")
NUM = re.compile(r"^[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?$")


def _verifier():
    if str(VERIFY) not in sys.path:
        sys.path.insert(0, str(VERIFY))
    os.environ.setdefault("EOB_CACHE", str(Path(tempfile.gettempdir()) / "eob-score-cache"))
    import eobverify  # noqa: E402
    return eobverify


TIME_EPOCHS = ("1899-12-30", "1899-12-31", "1900-01-01", "1970-01-01")  # time-of-day stored as a datetime


def norm(v):
    if v is None:
        return None
    if isinstance(v, _dt.datetime):
        d, t = v.date().isoformat(), v.time().isoformat()
        return t if d in TIME_EPOCHS else (d if t == "00:00:00" else f"{d} {t}")
    if isinstance(v, _dt.time):
        return v.isoformat()
    if isinstance(v, _dt.date):
        return v.isoformat()
    if isinstance(v, float):
        return None if math.isnan(v) else float(f"{v:.10g}")
    if isinstance(v, bool):
        return v
    if isinstance(v, int):
        return float(v)
    s = str(v).strip()
    if s == "" or s.lower() in ("nan", "none", "null"):
        return None
    if s.lower() == "true":
        return True
    if s.lower() == "false":
        return False
    m = DATE0.match(s)
    if m:
        return m.group(1)
    m = DATETIME_RE.match(s)
    if m and m.group(1) in TIME_EPOCHS:
        return m.group(2)
    if NUM.match(s) and not (len(s) > 1 and s[0] == "0" and s[1].isdigit()):
        try:
            return float(f"{float(s):.10g}")
        except ValueError:
            pass
    return s


def col_hash(values) -> str:
    vals = sorted(json.dumps(norm(x), default=str) for x in values)
    return hashlib.sha1("\n".join(vals).encode()).hexdigest()


def table_profile(con, qualified: str, limit: int = 300000) -> dict | None:
    try:
        cols = [r[0] for r in con.execute(f"DESCRIBE {qualified}").fetchall()]
        n = con.execute(f"SELECT count(*) FROM {qualified}").fetchone()[0]
        rows = con.execute(f"SELECT * FROM {qualified} LIMIT {limit}").fetchall()
    except Exception:  # noqa: BLE001
        return None
    hashes = {c: col_hash(r[i] for r in rows) for i, c in enumerate(cols)}
    return {"rows": n, "cols": cols, "hashes": hashes}


@contextlib.contextmanager
def chdir(path):
    old = os.getcwd()
    os.chdir(path)
    try:
        yield
    finally:
        os.chdir(old)


def _link(src: Path, dst: Path):
    dst.parent.mkdir(parents=True, exist_ok=True)
    if not dst.exists():
        try:
            os.symlink(src, dst)
            return
        except OSError:
            pass  # Windows without Developer Mode: no unprivileged symlinks (WinError 1314)
        src = Path(src)
        if src.is_dir():
            # A directory junction needs no privilege and works across volumes.
            r = subprocess.run(["cmd", "/c", "mklink", "/J", str(dst), str(src)],
                               capture_output=True, text=True)
            if r.returncode == 0:
                return
            shutil.copytree(src, dst)
            return
        try:
            os.link(src, dst)   # same-volume hardlink
        except OSError:
            shutil.copy2(src, dst)


def gold_root(meta: Path, lake_root: Path, dataset: str, unit: str, tmp: Path) -> Path:
    """A data root that mirrors the gold raw paths (relative to the original data root) with links to lake files."""
    for line in (meta / "gold_to_lake.jsonl").read_text().splitlines():
        r = json.loads(line)
        if r["dataset"] != dataset or r["unit"] != unit or not r.get("lake_files"):
            continue
        raw_path = (r.get("raw") or {}).get("path") or ""
        if not raw_path:
            continue
        p0 = raw_path.split(" + ")[0]
        if any(c in p0 for c in "*?[") or len(r["lake_files"]) > 1:
            for lf in r["lake_files"]:
                _link(lake_root / lf, tmp / os.path.dirname(p0) / os.path.basename(lf))
        else:
            _link(lake_root / r["lake_files"][0], tmp / p0)
    return tmp


def pred_root(lake_unit: Path, tmp: Path) -> Path:
    """Data root for a built ontology: raw paths may be 'lake/x', './lake/x', '/abs/.../lake/x' or 'x'."""
    _link(lake_unit, tmp / "lake")
    for f in lake_unit.iterdir():
        _link(f, tmp / f.name)
    return tmp


def load_unit(units_root: Path, dataset: str, unit: str, data_root: Path):
    ev = _verifier()
    db = ev.UnitDB(str(units_root), dataset, unit, str(data_root))
    with chdir(data_root):
        status = db.load()
    return db, status


def kind_of(ds) -> str | None:
    from .core import eob
    return eob(ds).get("source_kind")


def check(gold_model, pred_model, gold_dir: Path, pred_dir: Path, dataset: str, unit: str, lake_root: Path,
          meta: Path, pred_uses_gold_paths: bool = False, gold_cache_dir: Path | None = None) -> dict:
    import yaml
    sm_g = yaml.safe_load(next(gold_dir.glob("*.semantic_model.yaml")).read_text())
    targets = [d for d in sm_g.get("datasets") or [] if kind_of(d) not in TRIVIAL and gold_model.tables.get(d["name"])]
    if not targets:
        return {"applicable": 0}
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        groot = gold_root(meta, lake_root, dataset, unit, t / "groot")
        proot = groot if pred_uses_gold_paths else pred_root(lake_root / dataset / unit, t / "proot")
        (t / "pu" / dataset).mkdir(parents=True)
        if pred_uses_gold_paths:
            os.symlink(pred_dir.resolve(), t / "pu" / dataset / unit)
        else:
            normalized_copy(pred_dir, t / "pu" / dataset / unit, dataset=dataset, unit=unit)
        cache_file = (gold_cache_dir / f"{dataset}__{unit}.json") if gold_cache_dir else None
        if cache_file and cache_file.exists():
            cached = json.loads(cache_file.read_text())
            gst, gprofs = cached["gst"], cached["gprofs"]
        else:
            gdb, gst = load_unit(gold_dir.parent.parent, dataset, unit, groot)
            gprofs = {}
            for d in targets:
                name = d["name"]
                if gst.get(name) == "ok":
                    gprofs[name] = table_profile(gdb.con, f"core.{gdb_q(name)}")
            if cache_file:
                gold_cache_dir.mkdir(parents=True, exist_ok=True)
                tmp_c = cache_file.with_suffix(f".{os.getpid()}.tmp")
                tmp_c.write_text(json.dumps({"gst": gst, "gprofs": gprofs}, ensure_ascii=False))
                os.replace(tmp_c, cache_file)
        try:
            pdb, pst = load_unit(t / "pu", dataset, unit, proot)
        except Exception as ex:  # noqa: BLE001
            return {"applicable": len(targets), "error": f"built ontology not loadable: {type(ex).__name__}: {ex}"[:300]}
        pred_by_key, pred_failed = {}, {}
        for name, key in pred_model.tables.items():
            if key and pst.get(name) == "ok":
                pred_by_key.setdefault(key, []).append(name)
            elif key:
                pred_failed.setdefault(key, []).append(name)
        results = []
        for d in targets:
            name, key = d["name"], gold_model.tables[d["name"]]
            if gst.get(name) != "ok" or not gprofs.get(name):
                results.append({"dataset": name, "status": "gold_unloadable"})
                continue
            gprof = gprofs[name]
            cands = pred_by_key.get(key, [])
            if not cands:
                if pred_failed.get(key):  # modelled, but its declared reading does not execute on the data
                    results.append({"dataset": name, "status": "pred_unloadable",
                                    "pred_status": {c: str(pst.get(c))[:200] for c in pred_failed[key]}})
                else:
                    results.append({"dataset": name, "status": "not_modelled"})
                continue
            best = None
            for c in cands:
                pprof = table_profile(pdb.con, f"core.{gdb_q(c)}")
                if not pprof:
                    continue
                ph = set(pprof["hashes"].values())
                gcols = [k for k in gprof["cols"] if k not in ("csv_row", "sheet_row")]
                rec = sum(gprof["hashes"][k] in ph for k in gcols)
                cand = {"dataset": name, "pred": c, "rows_gold": gprof["rows"], "rows_pred": pprof["rows"],
                        "cols_gold": len(gcols), "cols_recovered": rec}
                cand["recall"] = round(rec / len(gcols), 3) if gcols else 0.0
                cand["status"] = "ok" if cand["rows_gold"] == cand["rows_pred"] and cand["recall"] >= 0.9 else "wrong"
                if best is None or (cand["status"] == "ok", cand["recall"]) > (best["status"] == "ok", best["recall"]):
                    best = cand
            results.append(best or {"dataset": name, "status": "pred_unloadable",
                                    "pred_status": {c: pst.get(c) for c in cands}})
        scored = [r for r in results if r["status"] in ("ok", "wrong", "not_modelled", "pred_unloadable")]
        return {"applicable": len(scored), "ok": sum(r["status"] == "ok" for r in scored),
                "rate": round(sum(r["status"] == "ok" for r in scored) / len(scored), 3) if scored else None,
                "mean_col_recall": round(sum(r.get("recall", 0) for r in scored) / len(scored), 3) if scored else None,
                "gold_unloadable": sum(r["status"] == "gold_unloadable" for r in results),
                "details": results[:60]}


def gdb_q(name):
    return '"' + str(name).replace('"', '""') + '"'


EXT_KIND = {".csv": "csv", ".tsv": "csv", ".txt": "csv", ".parquet": "parquet", ".xlsx": "xlsx", ".json": "json"}


def _norm_pred_raw_path(p: str, dataset: str = "", unit: str = "") -> str:
    q = str(p).strip().replace("\\", "/")
    if "/lake/" in q:
        q = q.split("/lake/", 1)[1]
    q = re.sub(r"^(\./)?(lake/)?", "", q)
    if dataset and unit:
        pref = f"{dataset}/{unit}/"
        if q.startswith(pref):
            q = q[len(pref):]
    return q


def normalized_copy(pred_dir: Path, dst: Path, dataset: str = "", unit: str = "") -> None:
    """Copy a built ontology, filling the reading conventions the gold verifier needs but the format does not
    require: raw.table, normalized raw.path/paths/files/glob, safe dict raw/parse, non-empty parse.na_values, and
    source_kind for plain files. Declared parse options are kept so the check still measures parse correctness."""
    import shutil
    import yaml
    shutil.copytree(pred_dir.resolve(), dst)
    sm_path = next(dst.glob("*.semantic_model.yaml"), None)
    if sm_path is None:
        return
    sm = yaml.safe_load(sm_path.read_text()) or {}
    for d in sm.get("datasets") or []:
        if not isinstance(d, dict):
            continue
        for ce in d.get("custom_extensions") or []:
            if not isinstance(ce, dict) or ce.get("vendor_name") != "EOB":
                continue
            data = ce.get("data")
            try:
                e = data if isinstance(data, dict) else json.loads(data or "{}")
            except Exception:  # noqa: BLE001
                e = {}
            if not isinstance(e, dict):
                continue

            # Sanitize parse block (eobverify expects a dict; DuckDB rejects empty nullstr=[])
            parse_blk = e.get("parse")
            if parse_blk is not None and not isinstance(parse_blk, dict):
                e["parse"] = {}
            elif isinstance(parse_blk, dict):
                if isinstance(parse_blk.get("na_values"), list) and len(parse_blk["na_values"]) == 0:
                    parse_blk.pop("na_values", None)

            # Sanitize raw block: handle str / list / paths / files / glob cleanly without crashing eobverify
            raw_val = e.get("raw")
            if isinstance(raw_val, str):
                raw = {"path": raw_val}
                e["raw"] = raw
            elif isinstance(raw_val, list):
                extracted = []
                for item in raw_val:
                    if isinstance(item, dict) and isinstance(item.get("path"), str):
                        extracted.append(item["path"])
                    elif isinstance(item, str) and ("/" in item or "." in item):
                        extracted.append(item)
                raw = {"path": extracted[0], "files": extracted} if extracted else {}
                e["raw"] = raw
            elif isinstance(raw_val, dict):
                raw = raw_val
            else:
                raw = {}
                if raw_val is not None:
                    e["raw"] = raw

            if not raw.get("path"):
                if isinstance(raw.get("glob"), str) and raw["glob"].strip():
                    raw["path"] = raw["glob"].strip()
                else:
                    plist = raw.get("paths") or raw.get("files")
                    if isinstance(plist, str) and plist.strip():
                        raw["path"] = plist.strip()
                    elif isinstance(plist, list):
                        str_paths = [x for x in plist if isinstance(x, str) and x.strip()]
                        if str_paths:
                            raw["path"] = str_paths[0]
                            if len(str_paths) > 1 and not raw.get("files"):
                                raw["files"] = str_paths
            if not raw.get("path") and isinstance(e.get("path"), str) and e["path"].strip():
                raw["path"] = e["path"].strip()
                e["raw"] = raw

            if isinstance(raw.get("path"), str) and raw["path"].strip():
                # Normalize lake/<dataset>/<unit>/ prefixes on every segment of ' + ' joined paths
                segs = [_norm_pred_raw_path(s, dataset, unit) for s in raw["path"].split(" + ")]
                raw["path"] = " + ".join(segs)
                if isinstance(raw.get("files"), list):
                    raw["files"] = [_norm_pred_raw_path(x, dataset, unit) for x in raw["files"] if isinstance(x, str)]
                if isinstance(raw.get("table"), str) and raw["table"].lower().startswith("raw."):
                    raw["table"] = raw["table"][4:]
                if not raw.get("table"):
                    raw["table"] = re.sub(r"\W+", "_", str(d.get("name")))
                ext = os.path.splitext(raw["path"].split(" + ")[0])[1].lower()
                if e.get("source_kind") in (None, "table") and ext in EXT_KIND:
                    e["source_kind"] = EXT_KIND[ext]

            ce["data"] = json.dumps(e, ensure_ascii=False)
    sm_path.write_text(yaml.safe_dump(sm, sort_keys=False, allow_unicode=True))
