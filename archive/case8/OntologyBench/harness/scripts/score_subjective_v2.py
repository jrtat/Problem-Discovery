"""Layered high-information subjective ontology evaluator (v2: S / M / O) using an OpenAI-compatible LLM judge.

Uses the frozen 6,360-item evaluation slice (`evaluation/subjective_v2_slice.jsonl`) or rebuilds it from gold:
- `judge_cache/`: prompt-hash cached LLM responses (resumable, zero duplicate calls)
- `runs.jsonl`: per-(config, dataset, unit) layered subjective scores
- `summary.md` & `by_config.csv`: aggregated tables (main / strict / ok-only + conditional quality + criteria)

Usage:
  export OPENAI_BASE_URL=https://api.deepseek.com/v1
  export OPENAI_API_KEY=<your-key>
  python scripts/score_subjective_v2.py --t1-dir <runs_dir> --model deepseek-v4.1-flash --threads 16 --batch-size 20
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import csv
import json
import os
import sys
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = ROOT.parent
sys.path.insert(0, str(ROOT))

from eob_t1.score.subjective_v2 import (  # noqa: E402
    DEFAULT_MODEL,
    M_CRITERIA,
    SO_CRITERIA,
    build_unit_slice,
    call_judge_batch,
    extract_candidate_texts,
)

DEFAULT_DATA = Path(os.environ.get("EOB_DATA_DIR", str(REPO_ROOT.parent / "data")))
GOLD = Path(os.environ.get("EOB_GOLD_DIR", str(DEFAULT_DATA / "gold-ontology")))
LAKE = Path(os.environ.get("EOB_LAKE_DIR", str(REPO_ROOT.parent / "eob-lake")))
META = Path(os.environ.get("EOB_EVAL_META_DIR", str(DEFAULT_DATA / "evaluation")))
T1 = Path(os.environ.get("EOB_T1_DIR", str(ROOT / "runs" / "t1")))
OUT = T1 / "scores-subjective-v2"

DATASETS = ["bi-bench", "fdabench", "relbench", "kramabench"]
CONFIGS = [
    "claude-claude", "claude-glm", "claude-deepseek",
    "codex-gpt", "codex-glm", "codex-deepseek",
    "ogda-gpt", "ogda-glm", "ogda-deepseek",
    "auto_ontology-gpt", "auto_ontology-glm", "auto_ontology-deepseek",
]


def _load_env():
    pass


def _all_gold_units() -> list[tuple[str, str]]:
    units = []
    for ds in DATASETS:
        for udir in sorted((GOLD / ds).iterdir()):
            if udir.is_dir() and not udir.name.startswith("_") and list(udir.glob("*.semantic_model.yaml")):
                units.append((ds, udir.name))
    return units


def load_or_build_slice(out_dir: Path, prep_jobs: int = 6, rebuild: bool = False, slice_file: Path | None = None) -> dict[tuple[str, str], list[dict]]:
    slice_path = slice_file or (META / "subjective_v2_slice.jsonl")
    if not slice_path.exists():
        slice_path = out_dir / "slice.jsonl"
    if slice_path.exists() and not rebuild:
        by_unit: dict[tuple[str, str], list[dict]] = defaultdict(list)
        for line in slice_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                it = json.loads(line)
                by_unit[(it["dataset"], it["unit"])].append(it)
        return dict(by_unit)

    units = _all_gold_units()
    print(f"[slice] building frozen high-info slice for {len(units)} gold units (jobs={prep_jobs})...", flush=True)
    t0 = time.time()
    by_unit = {}
    with cf.ThreadPoolExecutor(max_workers=prep_jobs) as ex:
        futs = {ex.submit(build_unit_slice, GOLD, LAKE, META, ds, u): (ds, u) for ds, u in units}
        for fut in cf.as_completed(futs):
            ds, u = futs[fut]
            by_unit[(ds, u)] = fut.result()

    out_dir.mkdir(parents=True, exist_ok=True)
    all_items = []
    for ds, u in units:
        all_items.extend(by_unit[(ds, u)])
    slice_path.write_text(
        "".join(json.dumps(it, ensure_ascii=False) + "\n" for it in all_items),
        encoding="utf-8",
    )
    by_layer = defaultdict(int)
    by_kind = defaultdict(int)
    n_rev = 0
    for it in all_items:
        by_layer[it["layer"]] += 1
        by_kind[it["kind"]] += 1
        n_rev += int(bool(it.get("human_revised")))
    print(
        f"[slice] wrote {len(all_items)} items across {len(units)} units in {time.time() - t0:.1f}s "
        f"| layers={dict(by_layer)} | kinds={dict(by_kind)} | human_revised={n_rev}",
        flush=True,
    )
    return by_unit


def _load_t1_tasks(t1_dir: Path) -> list[dict]:
    tasks = []
    for r in csv.DictReader((t1_dir / "summary.csv").open(encoding="utf-8")):
        cfg = f"{r['method']}-{r['model']}"
        eob_sub = r.get("eob_dir") or "eob"
        pdir = t1_dir / "runs" / cfg / f"{r['dataset']}-{r['unit']}" / eob_sub
        if not pdir.exists():
            pdir = t1_dir / cfg / f"{r['dataset']}-{r['unit']}" / eob_sub
        tasks.append({
            "config": cfg,
            "method": r["method"],
            "model": r["model"],
            "dataset": r["dataset"],
            "unit": r["unit"],
            "status": r["status"],
            "path": str(pdir) if pdir.exists() else "",
        })
    return tasks


def _prep_run(task: dict, unit_slice: list[dict]) -> tuple[dict, list[dict]]:
    if not task["path"] or task["status"] not in ("ok", "invalid", "ref"):
        return task, []
    pdir = Path(task["path"])
    if not list(pdir.glob("*.semantic_model.yaml")):
        return task, []
    items = extract_candidate_texts(
        unit_slice=unit_slice,
        gold_root=GOLD,
        lake_root=LAKE,
        meta_root=META,
        pred_dir=pdir,
        ds=task["dataset"],
        unit=task["unit"],
        is_ref=(task["status"] == "ref"),
        is_ao=(task["method"] == "auto_ontology"),
    )
    return task, items


def _summarize_unit_run(task: dict, unit_slice: list[dict], extracted: list[dict], scored_map: dict[str, dict]) -> dict:
    """Compute per-layer scores (overall incl. uncovered=0, conditional quality on covered, coverage, criteria)."""
    by_id = {it["item_id"]: it for it in extracted}
    layer_stats: dict[str, dict] = {}
    rev_grounded_all = []
    rev_grounded_cov = []

    for layer in ("S", "M", "O"):
        sl = [it for it in unit_slice if it["layer"] == layer]
        if not sl:
            layer_stats[layer] = None
            continue
        criteria = M_CRITERIA if layer == "M" else SO_CRITERIA
        n_tot = len(sl)
        n_cov = 0
        n_judged = 0
        norm_all = []
        norm_cov = []
        crit_all = {c: [] for c in criteria}
        crit_cov = {c: [] for c in criteria}
        by_kind_all = defaultdict(list)

        for it in sl:
            iid = it["item_id"]
            ex = by_id.get(iid)
            if not ex or not ex.get("covered"):
                norm_all.append(0.0)
                by_kind_all[it["kind"]].append(0.0)
                for c in criteria:
                    crit_all[c].append(0.0)
                if it.get("human_revised") and layer in ("S", "O"):
                    rev_grounded_all.append(0.0)
                continue
            n_cov += 1
            sc = scored_map.get(iid)
            if sc is None:
                continue
            n_judged += 1
            norm_all.append(sc["norm"])
            norm_cov.append(sc["norm"])
            by_kind_all[it["kind"]].append(sc["norm"])
            for c in criteria:
                crit_all[c].append(sc[c] / 3.0)
                crit_cov[c].append(sc[c] / 3.0)
            if it.get("human_revised") and layer in ("S", "O"):
                rev_grounded_all.append(sc["groundedness"] / 3.0)
                rev_grounded_cov.append(sc["groundedness"] / 3.0)

        layer_stats[layer] = {
            "n_total": n_tot,
            "n_covered": n_cov,
            "n_judged": n_judged,
            "coverage": round(n_cov / n_tot, 4) if n_tot else None,
            "score": round(sum(norm_all) / len(norm_all), 4) if norm_all else None,
            "cond_quality": round(sum(norm_cov) / len(norm_cov), 4) if norm_cov else None,
            "criteria": {c: (round(sum(v) / len(v), 4) if v else None) for c, v in crit_all.items()},
            "criteria_cond": {c: (round(sum(v) / len(v), 4) if v else None) for c, v in crit_cov.items()},
            "by_kind": {k: round(sum(v) / len(v), 4) for k, v in by_kind_all.items() if v},
        }

    valid_layers = [layer_stats[l]["score"] for l in ("S", "M", "O") if layer_stats[l] and layer_stats[l]["score"] is not None]
    valid_cond = [layer_stats[l]["cond_quality"] for l in ("S", "M", "O") if layer_stats[l] and layer_stats[l]["cond_quality"] is not None]
    return {
        "config": task["config"],
        "method": task["method"],
        "model": task["model"],
        "dataset": task["dataset"],
        "unit": task["unit"],
        "status": task["status"],
        "subjective_v2": round(sum(valid_layers) / len(valid_layers), 4) if valid_layers else 0.0,
        "cond_quality": round(sum(valid_cond) / len(valid_cond), 4) if valid_cond else None,
        "layers": layer_stats,
        "human_revised_groundedness": {
            "n": len(rev_grounded_all),
            "n_cov": len(rev_grounded_cov),
            "all": round(sum(rev_grounded_all) / len(rev_grounded_all), 4) if rev_grounded_all else None,
            "cond": round(sum(rev_grounded_cov) / len(rev_grounded_cov), 4) if rev_grounded_cov else None,
        },
    }


def _mean(vs: list[float | None]) -> float | None:
    xs = [x for x in vs if x is not None]
    return sum(xs) / len(xs) if xs else None


def _fmt(v: float | None) -> str:
    return "" if v is None else f"{v:.3f}"


def write_report(records: list[dict], out_dir: Path):
    by_cfg = defaultdict(list)
    for r in records:
        by_cfg[r["config"]].append(r)

    def agg(rs: list[dict], getter, view: str = "main") -> float | None:
        per_ds = []
        for ds in DATASETS:
            vals = []
            for r in rs:
                if r["dataset"] != ds:
                    continue
                is_valid = r["status"] in ("ok", "ref") or (r["status"] == "invalid" and view != "strict")
                if view == "okonly":
                    if r["status"] in ("ok", "invalid", "ref"):
                        vals.append(getter(r))
                else:
                    vals.append(getter(r) if is_valid else 0.0)
            m = _mean(vals)
            if m is not None:
                per_ds.append(m)
        return _mean(per_ds)

    lines = [
        "# T1 Layered Subjective Evaluation v2 (S / M / O High-Information Slice)",
        "",
        "Protocol: fixed 6,360-item high-information slice (S: unit overview + all datasets + high-semantics fields; M: high-semantics field mapping paths + conditional_mappings; O: all EntityTypes).",
        "Each item merges `description + ai_context.instructions`; **omitted or empty items score 0** (zero omission bias).",
        "Layer score = mean over full slice (uncovered = 0); Conditional quality = mean over covered items only; Overall = `(S + M + O) / 3`, averaged per dataset and equally across datasets.",
        "",
        "## Main Table (Main / Strict / Ok-Only)",
        "",
        "| Config | Subj (Main) | S | M | O | Subj (Strict) | Subj (Ok-Only) | Cond. Quality (Ok-Only) | Coverage S/M/O (Ok-Only) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    csv_rows = []
    for cfg in CONFIGS:
        rs = by_cfg.get(cfg)
        if not rs:
            continue
        tot_m = agg(rs, lambda r: r["subjective_v2"], "main")
        s_m = agg(rs, lambda r: (r["layers"]["S"] or {}).get("score"), "main")
        m_m = agg(rs, lambda r: (r["layers"]["M"] or {}).get("score"), "main")
        o_m = agg(rs, lambda r: (r["layers"]["O"] or {}).get("score"), "main")
        tot_st = agg(rs, lambda r: r["subjective_v2"], "strict")
        tot_ok = agg(rs, lambda r: r["subjective_v2"], "okonly")
        cond_ok = agg(rs, lambda r: r["cond_quality"], "okonly")
        cs = agg(rs, lambda r: (r["layers"]["S"] or {}).get("coverage"), "okonly")
        cm = agg(rs, lambda r: (r["layers"]["M"] or {}).get("coverage"), "okonly")
        co = agg(rs, lambda r: (r["layers"]["O"] or {}).get("coverage"), "okonly")
        cov_str = f"{_fmt(cs)} / {_fmt(cm)} / {_fmt(co)}"
        lines.append(
            f"| {cfg} | {_fmt(tot_m)} | {_fmt(s_m)} | {_fmt(m_m)} | {_fmt(o_m)} | "
            f"{_fmt(tot_st)} | {_fmt(tot_ok)} | {_fmt(cond_ok)} | {cov_str} |"
        )
        csv_rows.append([cfg, _fmt(tot_m), _fmt(s_m), _fmt(m_m), _fmt(o_m), _fmt(tot_st), _fmt(tot_ok), _fmt(cond_ok), _fmt(cs), _fmt(cm), _fmt(co)])

    lines += [
        "",
        "## Per-Layer Criteria Breakdown (Ok-Only, Full Slice incl. Uncovered=0, Normalized 0-1)",
        "",
        "| Config | S:acc | S:grd | S:cmp | M:role | M:disamb | O:acc | O:grd | O:cmp | Revised Subset grd (All/Cond) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for cfg in CONFIGS:
        rs = by_cfg.get(cfg)
        if not rs:
            continue
        s_acc = agg(rs, lambda r: ((r["layers"]["S"] or {}).get("criteria") or {}).get("accuracy"), "okonly")
        s_grd = agg(rs, lambda r: ((r["layers"]["S"] or {}).get("criteria") or {}).get("groundedness"), "okonly")
        s_cmp = agg(rs, lambda r: ((r["layers"]["S"] or {}).get("criteria") or {}).get("completeness"), "okonly")
        m_rol = agg(rs, lambda r: ((r["layers"]["M"] or {}).get("criteria") or {}).get("role_fidelity"), "okonly")
        m_dis = agg(rs, lambda r: ((r["layers"]["M"] or {}).get("criteria") or {}).get("disambiguation"), "okonly")
        o_acc = agg(rs, lambda r: ((r["layers"]["O"] or {}).get("criteria") or {}).get("accuracy"), "okonly")
        o_grd = agg(rs, lambda r: ((r["layers"]["O"] or {}).get("criteria") or {}).get("groundedness"), "okonly")
        o_cmp = agg(rs, lambda r: ((r["layers"]["O"] or {}).get("criteria") or {}).get("completeness"), "okonly")
        hr_all = agg(rs, lambda r: (r.get("human_revised_groundedness") or {}).get("all"), "okonly")
        hr_cond = agg(rs, lambda r: (r.get("human_revised_groundedness") or {}).get("cond"), "okonly")
        lines.append(
            f"| {cfg} | {_fmt(s_acc)} | {_fmt(s_grd)} | {_fmt(s_cmp)} | {_fmt(m_rol)} | {_fmt(m_dis)} | "
            f"{_fmt(o_acc)} | {_fmt(o_grd)} | {_fmt(o_cmp)} | {_fmt(hr_all)} / {_fmt(hr_cond)} |"
        )

    lines += [
        "",
        "## By Dataset (Overall Subjective v2, Main View)",
        "",
        "| Config | " + " | ".join(DATASETS) + " |",
        "|---|" + "---:|" * len(DATASETS),
    ]
    for cfg in CONFIGS:
        rs = by_cfg.get(cfg)
        if not rs:
            continue
        cells = [_fmt(agg([r for r in rs if r["dataset"] == ds], lambda r: r["subjective_v2"], "main")) for ds in DATASETS]
        lines.append(f"| {cfg} | " + " | ".join(cells) + " |")

    md = "\n".join(lines) + "\n"
    (out_dir / "summary.md").write_text(md, encoding="utf-8")
    with (out_dir / "by_config.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["config", "subj_main", "S_main", "M_main", "O_main", "subj_strict", "subj_okonly", "cond_quality_okonly", "cov_S", "cov_M", "cov_O"])
        w.writerows(csv_rows)
    return md


def main():
    global GOLD, LAKE, META, T1, OUT
    _load_env()
    ap = argparse.ArgumentParser(description="Layered subjective v2 ontology evaluator")
    ap.add_argument("--t1-dir", default=str(T1), help="T1 runs root containing summary.csv and runs/")
    ap.add_argument("--gold-dir", default=str(GOLD))
    ap.add_argument("--lake-dir", default=str(LAKE))
    ap.add_argument("--meta-dir", default=str(META))
    ap.add_argument("--slice-path", default=None, help="Path to frozen subjective_v2_slice.jsonl")
    ap.add_argument("--out-dir", default=None, help="Output directory (default: <t1-dir>/scores-subjective-v2)")
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--base-url", default=None, help="OpenAI-compatible judge base URL (or set EOB_JUDGE_BASE_URL / OPENAI_BASE_URL)")
    ap.add_argument("--api-key-env", default=None, help="Env var holding API key (default: EOB_JUDGE_API_KEY / OPENAI_API_KEY)")
    ap.add_argument("--threads", type=int, default=16)
    ap.add_argument("--prep-jobs", type=int, default=6)
    ap.add_argument("--batch-size", type=int, default=20)
    ap.add_argument("--units", nargs="*", help="Filter units, e.g. fdabench/movielens relbench/rel-f1")
    ap.add_argument("--configs", nargs="*", help="Filter configs, e.g. claude-claude codex-gpt")
    ap.add_argument("--rebuild-slice", action="store_true")
    ap.add_argument("--build-slice-only", action="store_true")
    ap.add_argument("--rescore", action="store_true", help="Re-evaluate runs already present in runs.jsonl (still uses judge_cache)")
    a = ap.parse_args()

    T1 = Path(a.t1_dir).resolve()
    GOLD = Path(a.gold_dir).resolve()
    LAKE = Path(a.lake_dir).resolve()
    META = Path(a.meta_dir).resolve()
    out_dir = Path(a.out_dir).resolve() if a.out_dir else (T1 / "scores-subjective-v2")
    out_dir.mkdir(parents=True, exist_ok=True)
    cache_dir = out_dir / "judge_cache"
    runs_path = out_dir / "runs.jsonl"

    slice_file = Path(a.slice_path).resolve() if a.slice_path else None
    slice_by_unit = load_or_build_slice(out_dir, prep_jobs=a.prep_jobs, rebuild=a.rebuild_slice, slice_file=slice_file)
    if a.build_slice_only:
        return

    key_env = a.api_key_env or os.environ.get("EOB_JUDGE_API_KEY_ENV") or "OPENAI_API_KEY"
    if not (os.environ.get(key_env) or os.environ.get("EOB_JUDGE_API_KEY") or os.environ.get("OPENAI_API_KEY")):
        sys.exit(f"API key not found in environment ({key_env} / EOB_JUDGE_API_KEY / OPENAI_API_KEY)")

    tasks = _load_t1_tasks(T1)
    if a.units:
        uset = set(a.units)
        tasks = [t for t in tasks if f"{t['dataset']}/{t['unit']}" in uset]
    if a.configs:
        cset = set(a.configs)
        tasks = [t for t in tasks if t["config"] in cset]

    existing: dict[tuple[str, str, str], dict] = {}
    if runs_path.exists():
        for line in runs_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                existing[(r["config"], r["dataset"], r["unit"])] = r

    pending = [t for t in tasks if a.rescore or (t["config"], t["dataset"], t["unit"]) not in existing]
    print(f"[run] total matched tasks={len(tasks)}, already done={len(tasks) - len(pending)}, pending={len(pending)}", flush=True)
    if not pending:
        md = write_report(list(existing.values()), out_dir)
        print(md)
        return

    t0 = time.time()
    print(f"[prep] extracting aligned candidate texts for {len(pending)} runs (jobs={a.prep_jobs})...", flush=True)
    prepped: list[tuple[dict, list[dict]]] = []
    with cf.ThreadPoolExecutor(max_workers=a.prep_jobs) as ex:
        futs = [ex.submit(_prep_run, t, slice_by_unit[(t["dataset"], t["unit"])]) for t in pending]
        for fut in cf.as_completed(futs):
            prepped.append(fut.result())

    # Track how many batches each run has so we can incrementally flush completed runs
    run_meta = {
        (t["config"], t["dataset"], t["unit"]): (t, extracted)
        for t, extracted in prepped
    }
    remaining_batches: dict[tuple[str, str, str], int] = defaultdict(int)
    batch_jobs: list[tuple[tuple[str, str, str], str, list[dict]]] = []
    covered_total = 0
    for task, extracted in prepped:
        run_key = (task["config"], task["dataset"], task["unit"])
        for mode in ("SO", "M"):
            cov_items = [it for it in extracted if it["covered"] and it["mode"] == mode]
            covered_total += len(cov_items)
            for i in range(0, len(cov_items), a.batch_size):
                batch_jobs.append((run_key, mode, cov_items[i : i + a.batch_size]))
                remaining_batches[run_key] += 1

    # Immediately finalize runs with 0 covered items (e.g. failed/no_output)
    newly_done_runs = 0
    for rk, (task, extracted) in run_meta.items():
        if remaining_batches[rk] == 0:
            existing[rk] = _summarize_unit_run(task, slice_by_unit[(task["dataset"], task["unit"])], extracted, {})
            newly_done_runs += 1

    print(
        f"[judge] prep done in {time.time() - t0:.1f}s | covered items={covered_total}, "
        f"LLM batches={len(batch_jobs)} (batch_size={a.batch_size}, threads={a.threads})",
        flush=True,
    )

    def _flush_checkpoint():
        ordered = [existing[k] for k in sorted(existing)]
        tmp = runs_path.with_suffix(".jsonl.tmp")
        tmp.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in ordered), encoding="utf-8")
        tmp.replace(runs_path)
        write_report(ordered, out_dir)

    scored_by_run: dict[tuple[str, str, str], dict[str, dict]] = defaultdict(dict)
    t_j = time.time()
    done_batches = 0
    failed_items = 0
    completed_runs_since_flush = 0
    with cf.ThreadPoolExecutor(max_workers=a.threads) as ex:
        futs = {
            ex.submit(call_judge_batch, b_items, mode, cache_dir, a.model, 300, 4, True, a.base_url, a.api_key_env): (run_key, len(b_items))
            for run_key, mode, b_items in batch_jobs
        }
        for fut in cf.as_completed(futs):
            run_key, expected_n = futs[fut]
            res = fut.result()
            scored_by_run[run_key].update(res)
            failed_items += max(0, expected_n - len(res))
            done_batches += 1
            remaining_batches[run_key] -= 1
            if remaining_batches[run_key] == 0:
                task, extracted = run_meta[run_key]
                uslice = slice_by_unit[(task["dataset"], task["unit"])]
                existing[run_key] = _summarize_unit_run(task, uslice, extracted, scored_by_run.pop(run_key, {}))
                newly_done_runs += 1
                completed_runs_since_flush += 1
            if completed_runs_since_flush >= 30:
                _flush_checkpoint()
                completed_runs_since_flush = 0
            if done_batches % 25 == 0 or done_batches == len(batch_jobs):
                elapsed = time.time() - t_j
                rate = done_batches / elapsed if elapsed > 0 else 0
                eta = (len(batch_jobs) - done_batches) / rate if rate > 0 else 0
                print(
                    f"  [judge] {done_batches}/{len(batch_jobs)} batches | runs_done={newly_done_runs}/{len(pending)} "
                    f"({elapsed:.0f}s elapsed, ETA ~{eta:.0f}s, missed_items={failed_items})",
                    flush=True,
                )

    _flush_checkpoint()
    md = (out_dir / "summary.md").read_text(encoding="utf-8")
    print(f"[done] total elapsed {time.time() - t0:.1f}s | saved to {out_dir}", flush=True)
    print("\n" + md)


if __name__ == "__main__":
    main()
