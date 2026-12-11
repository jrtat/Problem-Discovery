"""Batch / smoke runner for OntologyBench T2 downstream task evaluation.

Examples:
  # Smoke test (3 datasets, deepseek, codex + claude, high effort, none / gold / pred):
  python scripts/run_t2.py --smoke --methods codex claude --model deepseek --effort high \
      --ontologies none gold pred:codex-deepseek --out-dir runs/t2-smoke --jobs 3

  # Full horizontal sweep (fixed codex-deepseek across ontologies):
  python scripts/run_t2.py --methods codex --model deepseek --effort high \
      --ontologies none gold pred:auto_ontology-deepseek pred:ogda-deepseek pred:codex-deepseek pred:claude-deepseek \
      --out-dir runs/t2-full-ds --jobs 4
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from eob_t2.evaluate import T2_DATA, evaluate_runs, summarize_delivery  # noqa: E402
from eob_t2.runner import T2RunSpec, run_one  # noqa: E402

# Curated smoke subset: 3 datasets x 1 unit x 4 questions = 12 questions covering multi-table joins,
# dirty file parsing, HTML/CSV merging, and corrected FDABench Lite items.
SMOKE_QIDS = {
    # BI-Bench: 280113507 (24 CSV tables, 4 questions)
    "bi-bench/280113507/280113507-1",
    "bi-bench/280113507/280113507-2",
    "bi-bench/280113507/280113507-3",
    "bi-bench/280113507/280113507-4",
    # FDABench Lite: superstore (6 parquet tables, 4 questions incl. multi-region union & composite join)
    "fdabench/superstore/fdabench_bird141",
    "fdabench/superstore/fdabench_bird143",
    "fdabench/superstore/fdabench_bird148",
    "fdabench/superstore/fdabench_bird150",
    # KramaBench: legal (60+ dirty CSVs + HTML, 4 questions: 3 easy + 1 hard)
    "kramabench/legal/legal-easy-3",
    "kramabench/legal/legal-easy-9",
    "kramabench/legal/legal-easy-10",
    "kramabench/legal/legal-hard-1",
}


def load_questions(path: Path) -> list[dict]:
    if not path.exists():
        raise FileNotFoundError(
            f"Questions file not found: {path}. Pass --questions <path/to/questions.jsonl> or set EOB_T2_DATA_DIR."
        )
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--methods", nargs="+", default=["codex", "claude"], choices=["codex", "claude"])
    ap.add_argument("--model", default="deepseek")
    ap.add_argument("--effort", default="high")
    ap.add_argument("--ontologies", nargs="+", default=["none", "gold", "pred:codex-deepseek"])
    ap.add_argument("--datasets", nargs="*", help="Filter datasets: kramabench bi-bench fdabench")
    ap.add_argument("--units", nargs="*", help="Filter units (dataset/unit or unit)")
    ap.add_argument("--smoke", action="store_true", help="Use curated 3-dataset 12-question smoke subset")
    ap.add_argument("--granularity", choices=["unit", "question"], default="unit",
                    help="unit: all selected questions of a unit in one agent session (each writes out/<qid>.json); "
                         "question: one isolated session per question")
    ap.add_argument("--max-batch-size", type=int, default=0,
                    help="When granularity=unit, split units with more than N questions into batches of size N (0 = no split)")
    ap.add_argument("--timeout", type=int, default=1800)
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--questions", default=str(T2_DATA / "questions.jsonl"))
    ap.add_argument("--overwrite", action="store_true")
    ap.add_argument("--eval-every", type=int, default=40,
                    help="Refresh summary.md every N completed runs (0 = only at end)")
    a = ap.parse_args()

    qpath = Path(a.questions)
    qs = load_questions(qpath)
    if a.smoke:
        qs = [q for q in qs if q["uid"] in SMOKE_QIDS]
    if a.datasets:
        qs = [q for q in qs if q["dataset"] in a.datasets]
    if a.units:
        u_set = set(a.units)
        qs = [q for q in qs if q["unit"] in u_set or f"{q['dataset']}/{q['unit']}" in u_set]

    if not qs:
        sys.exit("No questions matched filters.")

    # Group questions into runs
    groups: list[tuple[str, str, str, list[dict]]] = []  # (dataset, unit, run_slug, questions)
    if a.granularity == "unit":
        by_u: dict[tuple[str, str], list[dict]] = defaultdict(list)
        for q in qs:
            by_u[(q["dataset"], q["unit"])].append(q)
        for (ds, u), sub in sorted(by_u.items()):
            sub = sorted(sub, key=lambda x: x["qid"])
            if a.max_batch_size > 0 and len(sub) > a.max_batch_size:
                for bi, start in enumerate(range(0, len(sub), a.max_batch_size), 1):
                    chunk = sub[start:start + a.max_batch_size]
                    groups.append((ds, u, f"{ds}-{u}__b{bi:02d}", chunk))
            else:
                groups.append((ds, u, f"{ds}-{u}", sub))
    else:
        for q in qs:
            groups.append((q["dataset"], q["unit"], f"{q['dataset']}-{q['unit']}-{q['qid']}", [q]))

    out_root = Path(a.out_dir).resolve()
    specs: list[T2RunSpec] = []
    skipped = 0
    for method in a.methods:
        for onto in a.ontologies:
            onto_slug = onto.replace(":", "_").replace("/", "_")
            cfg_dir = out_root / f"{method}-{a.model}__{onto_slug}"
            for ds, u, slug, sub in groups:
                rdir = cfg_dir / slug
                if not a.overwrite and (rdir / "run.json").exists():
                    prev = json.loads((rdir / "run.json").read_text(encoding="utf-8"))
                    if prev.get("status") in ("ok", "invalid", "partial"):
                        skipped += 1
                        continue
                specs.append(T2RunSpec(
                    method=method, model=a.model, ontology_spec=onto,
                    dataset=ds, unit=u, questions=sub, out_dir=rdir,
                    effort=a.effort, timeout=a.timeout,
                ))

    # Schedule largest question batches first to avoid long-tail stragglers
    specs.sort(key=lambda s: (-len(s.questions), s.dataset, s.unit, s.method, s.ontology_spec))

    print(f"T2 batch: {len(specs)} runs to execute ({skipped} skipped), "
          f"{len(qs)} questions across {len(groups)} group(s), jobs={a.jobs}, effort={a.effort}", flush=True)

    has_gt = any(("gt" in q or "gt_tables" in q) for q in qs)

    def _refresh_summary(tag: str) -> None:
        try:
            res = evaluate_runs(out_root, qpath) if has_gt else summarize_delivery(out_root)
            print(f"\n--- {tag} ---\n{res['summary_md']}", flush=True)
        except Exception as ex:  # noqa: BLE001
            print(f"[{tag} error] {ex}", flush=True)

    with cf.ThreadPoolExecutor(max_workers=a.jobs) as pool:
        futs = {pool.submit(run_one, s): s for s in specs}
        for i, f in enumerate(cf.as_completed(futs), 1):
            s = futs[f]
            try:
                rec = f.result()
                u = rec.get("usage_norm") or {}
                print(
                    f"[{i}/{len(specs)}] {s.method}-{s.model} onto={s.ontology_spec} {s.out_dir.name} "
                    f"status={rec['status']} ans={rec['n_answer_files']}/{rec['n_questions']} "
                    f"audit={rec['audit_clean']} {rec['wall_seconds']}s "
                    f"in={u.get('input_total',0)/1000:.0f}K out={u.get('output_total',0)/1000:.1f}K",
                    flush=True,
                )
            except Exception as ex:  # noqa: BLE001
                print(f"[{i}/{len(specs)}] FAILED {s.method}-{s.model} {s.ontology_spec} {s.out_dir.name}: {ex}",
                      flush=True)
            if a.eval_every > 0 and i % a.eval_every == 0 and i < len(specs):
                _refresh_summary(f"Interim summary at {i}/{len(specs)}")

    _refresh_summary("Final summary" if not has_gt else "Evaluating all runs")


if __name__ == "__main__":
    main()
