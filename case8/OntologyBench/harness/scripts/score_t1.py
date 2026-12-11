"""Score all T1 runs listed in <t1-dir>/summary.csv (11-metric objective scoring: core + layers + parse check).

  python scripts/score_t1.py --t1-dir <runs_dir> --gold-dir <gold_dir> --lake-dir <lake_dir> --meta-dir <eval_meta_dir> [--jobs 8]

Writes <out-dir>/runs.jsonl (one record per run, resumable: finished records are kept).
Then run `python scripts/score_report_11metrics.py --in-dir <out-dir>` to generate the 11-metric summary tables.
"""
import argparse
import concurrent.futures as cf
import csv
import json
import os
import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = ROOT.parent
sys.path.insert(0, str(ROOT))
from eob_t1.score import parsecheck  # noqa: E402
from eob_t1.score.core import LakeIndex, build_model, gold_lake_map, load_gt_defects, load_unscored, score  # noqa: E402
from eob_t1.score.layers import ao_native_labels, build_layers, score_layers  # noqa: E402

DEFAULT_DATA = Path(os.environ.get("EOB_DATA_DIR", str(REPO_ROOT.parent / "data")))
LAKE = Path(os.environ.get("EOB_LAKE_DIR", str(REPO_ROOT.parent / "eob-lake")))
META = Path(os.environ.get("EOB_EVAL_META_DIR", str(DEFAULT_DATA / "evaluation")))
GOLD = Path(os.environ.get("EOB_GOLD_DIR", str(DEFAULT_DATA / "gold-ontology")))
T1 = Path(os.environ.get("EOB_T1_DIR", str(ROOT / "runs" / "t1")))
OUT = T1 / "scores-11metrics"
JUDGE_THREADS = 7


PARSE_TIMEOUT = 900
PREV = {}  # --reuse-parse: earlier records, whose parse check (independent of the other metrics) is kept


def _parse_child(q, args):
    gold, pred, gdir, path, ds, u, draft, gcache = args
    try:
        q.put(parsecheck.check(gold, pred, gdir, path, ds, u, LAKE, META,
                               pred_uses_gold_paths=draft, gold_cache_dir=gcache))
    except Exception as ex:  # noqa: BLE001
        q.put({"error": f"{type(ex).__name__}: {ex}"[:300]})


def _init_worker(prev_data: dict, lake_dir: str, meta_dir: str, gold_dir: str):
    global LAKE, META, GOLD
    LAKE, META, GOLD = Path(lake_dir), Path(meta_dir), Path(gold_dir)
    PREV.clear()
    PREV.update(prev_data)


def parse_with_timeout(*args):
    """The parse check executes the built ontology's own SQL on the data; a pathological query can run for hours.
    Run it in a spawned child process (safe after DuckDB/GDAL init on macOS) and count it as unloadable after timeout."""
    import multiprocessing as mp
    import queue
    import time
    ctx = mp.get_context("spawn")
    q = ctx.Queue()
    p = ctx.Process(target=_parse_child, args=(q, args))
    p.start()
    deadline = time.monotonic() + PARSE_TIMEOUT
    res = None
    while True:
        rem = deadline - time.monotonic()
        if rem <= 0:
            res = {"error": f"parse check timeout after {PARSE_TIMEOUT}s"}
            break
        try:
            res = q.get(timeout=min(1.0, rem))
            break
        except queue.Empty:
            if not p.is_alive():
                try:
                    res = q.get_nowait()
                except queue.Empty:
                    res = {"error": f"parse check child exited with code {p.exitcode}"}
                break
    p.join(5)
    if p.is_alive():
        p.kill()
    return res


def score_unit(
    unit: str,
    rows: list,
    use_judge: bool,
    out_dir: Path = OUT,
    gold_cache_dir: Path | None = None,
    reuse_parse: bool = True,
) -> list:
    ds, u = unit.split("/")
    lake = LakeIndex(LAKE / ds / u)
    gmap = gold_lake_map(META, ds, u)
    gold = build_model(GOLD / ds / u, u, lake, gmap)
    load_unscored(GOLD, ds, u, gold)
    load_gt_defects(GOLD, ds, u, gold)
    gl = build_layers(GOLD / ds / u, gold)
    gcache = gold_cache_dir if gold_cache_dir is not None else (out_dir / "parse_gold_cache")
    grain_cache = out_dir / "grain_cache"
    cons_cache = out_dir / "constraint_cache"
    out = []
    for r in rows:
        rec = {"config": r["config"], "method": r["method"], "model": r["model"], "dataset": ds, "unit": u,
               "status": r["status"], "audit_clean": r.get("audit_clean", "")}
        path = Path(r["path"]) if r["path"] else None
        if not path or not path.exists() or not list(path.glob("*.semantic_model.yaml")):
            rec["score"] = None
            out.append(rec)
            continue
        try:
            draft = r.get("status") == "ref"
            pred = build_model(path, u, lake, gmap if draft else None)
            if r["method"] == "auto_ontology":
                rec["ao_native_labels"] = ao_native_labels(path.parent, pred, lake)
            s = score(gold, pred, lake)
            pl = build_layers(path, pred)
            s["layers"] = score_layers(gold, pred, gl, pl, s["concepts"]["pairs"], LAKE / ds / u, grain_cache, cons_cache)
            prev = (PREV.get((r["config"], ds, u)) or {}).get("score") or {}
            if reuse_parse and "parse" in prev and "child exited with code" not in str(prev["parse"].get("error", "")):
                s["parse"] = prev["parse"]
            else:
                s["parse"] = parse_with_timeout(gold, pred, GOLD / ds / u, path, ds, u, draft, gcache)
            s["concepts"].pop("pairs", None)
            rec["score"] = s
        except Exception as ex:  # noqa: BLE001
            rec["score"] = None
            rec["error"] = f"{type(ex).__name__}: {ex}\n{traceback.format_exc()[-800:]}"
        out.append(rec)
    return out


def main():
    global LAKE, META, GOLD, T1, OUT
    ap = argparse.ArgumentParser(description="Score T1 runs with the 11-metric objective evaluator")
    ap.add_argument("--t1-dir", default=str(T1), help="T1 runs root containing summary.csv and runs/")
    ap.add_argument("--gold-dir", default=str(GOLD), help="Gold ontology root directory")
    ap.add_argument("--lake-dir", default=str(LAKE), help="Masked data lake root directory")
    ap.add_argument("--meta-dir", default=str(META), help="Evaluation metadata dir containing gold_to_lake.jsonl")
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--configs", nargs="*")
    ap.add_argument("--units", nargs="*")
    ap.add_argument("--rescore", action="store_true",
                    help="recompute all metrics, reusing earlier parse checks")
    ap.add_argument("--fresh-parse", action="store_true",
                    help="do not reuse previous parse results; recompute parsecheck for every run")
    ap.add_argument("--out-dir", help="output directory (default: <t1-dir>/scores-11metrics)")
    ap.add_argument("--reuse-prev-from", help="load previous runs.jsonl (for descriptions / parse) from this path")
    ap.add_argument("--gold-cache-dir", help="directory for parse_gold_cache (default: <out-dir>/parse_gold_cache)")
    ap.add_argument("--out-file", help="write records here instead of <out-dir>/runs.jsonl (parallel partial runs)")
    ap.add_argument("--split-runs", action="store_true",
                    help="parallelize at (unit, config) granularity instead of unit granularity")
    a = ap.parse_args()
    T1 = Path(a.t1_dir).resolve()
    GOLD = Path(a.gold_dir).resolve()
    LAKE = Path(a.lake_dir).resolve()
    META = Path(a.meta_dir).resolve()
    out_dir = Path(a.out_dir).resolve() if a.out_dir else (T1 / "scores-11metrics")
    out_dir.mkdir(parents=True, exist_ok=True)
    gold_cache_dir = Path(a.gold_cache_dir) if a.gold_cache_dir else (out_dir / "parse_gold_cache")
    done_path = out_dir / "runs.jsonl"
    write_path = Path(a.out_file) if a.out_file else done_path
    done = {}
    if done_path.exists():
        for line in done_path.read_text().splitlines():
            rec = json.loads(line)
            ok = rec.get("score") is not None or "error" not in rec
            if ok:
                done[(rec["config"], rec["dataset"], rec["unit"])] = rec
    if a.reuse_prev_from:
        prev_src = Path(a.reuse_prev_from)
        if prev_src.exists():
            for line in prev_src.read_text().splitlines():
                rec = json.loads(line)
                PREV[(rec["config"], rec["dataset"], rec["unit"])] = rec
    if a.rescore:
        PREV.update(done)
        done = {}
    by_unit = {}
    for r in csv.DictReader(open(T1 / "summary.csv")):
        cfg = f"{r['method']}-{r['model']}"
        unit = f"{r['dataset']}/{r['unit']}"
        if (a.configs and cfg not in a.configs) or (a.units and unit not in a.units):
            continue
        eob_sub = r.get("eob_dir") or "eob"
        cand_runs = T1 / "runs" / cfg / f"{r['dataset']}-{r['unit']}" / eob_sub
        if not cand_runs.exists():
            cand_runs = T1 / cfg / f"{r['dataset']}-{r['unit']}" / eob_sub
        path = str(cand_runs) if cand_runs.exists() else ""
        by_unit.setdefault(unit, []).append({"config": cfg, "method": r["method"], "model": r["model"],
                                             "status": r["status"], "audit_clean": r.get("audit_clean", ""), "path": path})
    todo = {unit: [r for r in rows if (r["config"], *unit.split("/")) not in done] for unit, rows in by_unit.items()}
    todo = {k: v for k, v in todo.items() if v}
    print(f"{sum(map(len, todo.values()))} runs to score in {len(todo)} units ({len(done)} already done)", flush=True)
    records = dict(done)
    if a.split_runs or (len(todo) < a.jobs and sum(map(len, todo.values())) > len(todo)):
        jobs_list = [(unit, [r]) for unit, rows in todo.items() for r in rows]
    else:
        jobs_list = list(todo.items())
    reuse_parse = not a.fresh_parse
    with cf.ProcessPoolExecutor(a.jobs, initializer=_init_worker, initargs=(PREV, str(LAKE), str(META), str(GOLD))) as pool:  # processes: the parse check changes the working directory
        futs = {pool.submit(score_unit, unit, rows, False, out_dir, gold_cache_dir, reuse_parse): (unit, rows[0]["config"] if len(rows) == 1 else "*")
                for unit, rows in jobs_list}
        for i, f in enumerate(cf.as_completed(futs), 1):
            try:
                for rec in f.result():
                    records[(rec["config"], rec["dataset"], rec["unit"])] = rec
            except Exception as ex:  # noqa: BLE001
                print(f"job {futs[f]} failed: {ex}", flush=True)
            if i % 5 == 0 or i == len(futs):
                write_path.write_text("".join(json.dumps(r, ensure_ascii=False, default=str) + "\n"
                                              for r in records.values()))
                print(f"{i}/{len(futs)} jobs ({futs[f]})", flush=True)
    write_path.write_text("".join(json.dumps(r, ensure_ascii=False, default=str) + "\n" for r in records.values()))


if __name__ == "__main__":
    main()
