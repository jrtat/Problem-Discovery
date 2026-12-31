"""Deterministic, model-agnostic train/eval split generator for T3 (Feedback-Driven Ontology Refinement).

Version: eob-t3-splits-v2 (2026-12-02, aligned 311-question pool).

Design goals:
  1. Universal across all ontology versions (gold, pred:*, perturbed gold): depends ONLY on
     question metadata, physical table/file dependencies, and a fixed seed — NEVER on any model's
     T1/T2 predictions or errors.
  2. Balanced representation across all three sources (BI-Bench, FDABench, KramaBench) in all three splits:
     - Same-unit held-out (`seen_same_unit`, 20 multi-question units: KramaBench 4 domains + FDABench 6 DBs
       + BI-Bench 10 multi-question units):
       coverage-aware stratified ~50/50 split into `train_feedback` and `eval_same_unit_{covered,uncovered}`.
       Isolated-source singleton components (e.g., 6 items in `legal`) are split 50/50 stratified by difficulty
       between `train_feedback` and `eval_same_unit_uncovered`.
     - Cross-unit held-out (`unseen_cross_unit`, 44 units: KramaBench 2 domains + FDABench 4 DBs + BI-Bench 38 single-q units):
       zero feedback exposure, testing cross-unit transfer of structural repair principles.
     - Cross-unit feedback pool (`seen_cross_only`, BI-Bench 30 single-q units):
       all questions serve as cross-unit feedback sources without within-unit splitting.
  3. Excludes the 9 audited/defective dropped UIDs so splits.json matches the exact 311-question benchmark pool.

Outputs:
  - <EOB_DATA_DIR>/splits/splits.json
  - optional Markdown summary report

Usage:
  python -m eob_t2.splits [--out-json ...] [--out-md ...]
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = ROOT.parent
DEFAULT_DATA = Path(os.environ.get("EOB_DATA_DIR", str(REPO_ROOT.parent / "data")))
T2_DATA = Path(os.environ.get("EOB_T2_DATA_DIR", str(DEFAULT_DATA / "downstream")))
LAKE = Path(os.environ.get("EOB_LAKE_DIR", str(REPO_ROOT.parent / "eob-lake")))
WORK_FDA = Path(os.environ.get("EOB_FDA_WORK_DIR", str(DEFAULT_DATA / "_work" / "fdabench")))
GOLD = Path(os.environ.get("EOB_GOLD_DIR", str(DEFAULT_DATA / "gold-ontology")))
DEFAULT_MD = DEFAULT_DATA / "splits" / "splits_summary.md"

SEED = 20261202

# Official 9 excluded UIDs (6 FDABench gold-literal ambiguous + 3 audited unreproducible/contradictory)
DROP_UIDS = {
    "fdabench/genes/fdabench_bird227",
    "fdabench/genes/fdabench_bird228",
    "fdabench/genes/fdabench_bird230",
    "fdabench/soccer_2016/fdabench_bird7",
    "fdabench/superstore/fdabench_bird168",
    "fdabench/world_development_indicators/fdabench_bird88",
    "fdabench/app_store/fdabench_bird240",
    "kramabench/astronomy/astronomy-hard-11",
    "kramabench/environment/environment-hard-19",
}

# Fixed, domain-motivated unit-level partition (100% model-agnostic)
KB_SEEN = {"archeology", "biomedical", "environment", "legal"}   # 4 domains, 69 q -> ~35 train / ~34 same
KB_UNSEEN = {"astronomy", "wildfire"}                            # 2 domains, 30 q -> cross

FDA_SEEN = {
    "world_development_indicators",  # 26 q
    "professional_basketball",       # 19 q
    "app_store",                     # 12 q
    "shooting",                      # 9 q
    "genes",                         # 7 q
    "regional_sales",                # 6 q
}  # 6 DBs, 79 q -> ~40 train / ~39 same
FDA_UNSEEN = {
    "superstore",     # 19 q, retail star/transactional schema
    "movielens",      # 13 q, 7-table relational schema
    "soccer_2016",    # 4 q, 21-table large schema
    "music_tracker",  # 3 q, small relational schema
}  # 4 DBs, 39 q -> cross

# BI-Bench: all 10 multi-question units (26 q) -> seen_same_unit (exact 13 train / 13 same);
# 68 single-question units -> 30 seen_cross_only (train) + 38 unseen_cross_unit (cross).
BIBENCH_SINGLE_SEEN_COUNT = 30


def _question_stratum(q: dict) -> str:
    if q["dataset"] == "kramabench":
        for d in ("easy", "medium", "hard"):
            if f"-{d}-" in q["qid"]:
                return d
        return "other"
    return q.get("answer_type") or "other"


def _kramabench_sources(unit: str, qids: set[str]) -> dict[str, list[str]]:
    wl_path = T2_DATA / "kramabench" / "workload" / f"{unit}.json"
    items = json.loads(wl_path.read_text(encoding="utf-8"))
    out: dict[str, list[str]] = {}
    for it in items:
        if it["id"] in qids:
            out[it["id"]] = sorted(set(it.get("data_sources") or []))
    return out


def _fdabench_sources(unit: str, qids: set[str]) -> dict[str, list[str]]:
    parquets = sorted(p.stem for p in (LAKE / "fdabench" / unit).rglob("*.parquet"))
    work_u = WORK_FDA / unit
    src_texts = []
    for fn in ("make_answerability.py", "gold_check.py", "make_gt.py", "fdabench_gold.json", "gold.json"):
        p = work_u / fn
        if p.exists():
            src_texts.append(p.read_text(errors="replace"))
    big = "\n".join(src_texts)
    out: dict[str, list[str]] = {}
    for qid in sorted(qids):
        short = qid.replace("fdabench_", "")
        snippets = []
        for pat in (qid, short):
            for m in re.finditer(re.escape(pat), big):
                snippets.append(big[m.start():m.start() + 900])
        blob = " ".join(snippets).lower()
        hits = [t for t in parquets if re.search(rf"(?<![a-z0-9_]){re.escape(t.lower())}(?![a-z0-9_])", blob)]
        out[qid] = sorted(set(hits)) if hits else list(parquets)
    return out


def _bibench_unit_split(qs: list[dict], seed: int) -> tuple[set[str], set[str], set[str]]:
    """Deterministic partition of 78 BI-Bench units:
      - all 10 multi-q units -> seen_same_unit
      - 68 single-q units -> stratified by CSV table count into 30 seen_cross_only + 38 unseen_cross_unit
    """
    units = sorted({q["unit"] for q in qs if q["dataset"] == "bi-bench"})
    info = []
    for u in units:
        n_csv = len(list((LAKE / "bi-bench" / u).rglob("*.csv")))
        n_q = sum(1 for q in qs if q["dataset"] == "bi-bench" and q["unit"] == u)
        info.append((u, n_csv, n_q))

    rng = random.Random(seed)
    multi = sorted(x[0] for x in info if x[2] > 1)
    single = sorted((x for x in info if x[2] == 1), key=lambda x: (x[1], x[0]))

    seen_single: set[str] = set()
    need = BIBENCH_SINGLE_SEEN_COUNT
    n_strata = 10  # 30 / 10 = 3 picks per complexity stratum of ~6-7 units
    for i in range(n_strata):
        lo = (i * len(single)) // n_strata
        hi = ((i + 1) * len(single)) // n_strata
        chunk = list(single[lo:hi])
        k = need // (n_strata - i)
        picks = rng.sample(chunk, k)
        for p in picks:
            seen_single.add(p[0])
        need -= k

    seen_same = set(multi)
    unseen = {x[0] for x in single} - seen_single
    assert len(seen_same) == 10
    assert len(seen_single) == BIBENCH_SINGLE_SEEN_COUNT
    assert len(unseen) == len(single) - BIBENCH_SINGLE_SEEN_COUNT
    return seen_same, seen_single, unseen


def _split_same_unit_coverage_aware(
    sub: list[dict],
    q_sources: dict[str, list[str]],
    seed: int,
    prefer_train_odd: bool = True,
) -> dict[str, str]:
    """Split one unit's questions into train_feedback / eval_same_unit_covered / eval_same_unit_uncovered.

    Rules (100% model-agnostic):
      1. Build question-source bipartite graph and find connected components.
      2. Singleton components (size == 1, sources used by no other question):
         split 50/50 stratified by question stratum between `train_feedback` and `eval_same_unit_uncovered`.
      3. Multi-question components (size >= 2):
         - Split ~50/50 while stratifying by (stratum, is_multi_source) and maximizing source coverage
           of eval questions by train questions (hard preference: every eval_covered question shares >=1
           source with train_feedback).
    """
    rng = random.Random(seed)
    q_by_id = {q["qid"]: q for q in sub}
    src_to_qs: dict[str, set[str]] = collections.defaultdict(set)
    for qid, srcs in q_sources.items():
        for s in srcs:
            src_to_qs[s].add(qid)

    # Connected components
    visited: set[str] = set()
    comps: list[list[str]] = []
    for qid in sorted(q_by_id):
        if qid in visited:
            continue
        comp = []
        stack = [qid]
        visited.add(qid)
        while stack:
            cur = stack.pop()
            comp.append(cur)
            for s in q_sources.get(cur, []):
                for nb in sorted(src_to_qs[s]):
                    if nb not in visited:
                        visited.add(nb)
                        stack.append(nb)
        comps.append(sorted(comp))

    assign: dict[str, str] = {}
    singletons = []
    multi_comps = []
    for comp in comps:
        if len(comp) == 1:
            singletons.append(comp[0])
        else:
            multi_comps.append(comp)

    # Split isolated singletons 50/50 stratified by stratum (e.g. legal's 6 singletons -> 3 train / 3 eval_uncovered)
    if singletons:
        by_st: dict[str, list[str]] = collections.defaultdict(list)
        for qid in singletons:
            by_st[_question_stratum(q_by_id[qid])].append(qid)
        tr_s: list[str] = []
        ev_s: list[str] = []
        odd_s: list[str] = []
        for st in sorted(by_st):
            items = list(by_st[st])
            rng.shuffle(items)
            half = len(items) // 2
            tr_s.extend(items[:half])
            ev_s.extend(items[half:half * 2])
            if len(items) % 2 == 1:
                odd_s.append(items[-1])
        rng.shuffle(odd_s)
        for qid in odd_s:
            if len(tr_s) < len(ev_s) or (len(tr_s) == len(ev_s) and prefer_train_odd):
                tr_s.append(qid)
            else:
                ev_s.append(qid)
        for qid in tr_s:
            assign[qid] = "train_feedback"
        for qid in ev_s:
            assign[qid] = "eval_same_unit_uncovered"

    # Split each multi-question component with coverage-aware greedy + stratified balancing
    for comp in sorted(multi_comps, key=lambda c: (-len(c), c[0])):
        if len(comp) % 2 == 0:
            target_train = len(comp) // 2
        else:
            target_train = (len(comp) + 1) // 2 if prefer_train_odd else len(comp) // 2
            target_train = max(1, min(len(comp) - 1, target_train))

        def q_bucket(qid: str) -> tuple[str, int]:
            return (_question_stratum(q_by_id[qid]), 1 if len(q_sources.get(qid, [])) >= 2 else 0)

        by_bucket: dict[tuple[str, int], list[str]] = collections.defaultdict(list)
        for qid in comp:
            by_bucket[q_bucket(qid)].append(qid)

        best_split = None
        best_obj = None
        n_trials = 600
        for _ in range(n_trials):
            tr: set[str] = set()
            ev_set: set[str] = set()
            rem_odd: list[tuple[tuple[str, int], list[str]]] = []
            for b, items in sorted(by_bucket.items()):
                shuf = list(items)
                rng.shuffle(shuf)
                half = len(shuf) // 2
                tr.update(shuf[:half])
                ev_set.update(shuf[half:half * 2])
                if len(shuf) % 2 == 1:
                    rem_odd.append((b, [shuf[-1]]))
            rng.shuffle(rem_odd)
            for _b, tail in rem_odd:
                if len(tr) < target_train:
                    tr.add(tail[0])
                else:
                    ev_set.add(tail[0])

            cov = set()
            for qid in tr:
                cov.update(q_sources.get(qid, []))
            ev_cov = set()
            for qid in ev_set:
                ev_cov.update(q_sources.get(qid, []))

            n_any = sum(1 for e in ev_set if set(q_sources.get(e, [])) & cov)
            n_full = sum(1 for e in ev_set if set(q_sources.get(e, [])) <= cov)
            avg_tr = sum(len(q_sources.get(x, [])) for x in tr) / max(1, len(tr))
            avg_ev = sum(len(q_sources.get(x, [])) for x in ev_set) / max(1, len(ev_set))
            sym_penalty = -round(abs(avg_tr - avg_ev), 3)
            rev_any = sum(1 for t in tr if set(q_sources.get(t, [])) & ev_cov)
            obj = (n_any, n_full, sym_penalty, rev_any, rng.random())
            if best_obj is None or obj > best_obj:
                best_obj = obj
                best_split = (tr, ev_set, cov)

        assert best_split is not None
        train_set, eval_set, cov = best_split

        for qid in sorted(train_set):
            assign[qid] = "train_feedback"
        for qid in sorted(eval_set):
            if set(q_sources.get(qid, [])) & cov:
                assign[qid] = "eval_same_unit_covered"
            else:
                assign[qid] = "eval_same_unit_uncovered"

    return assign


def build_splits() -> dict:
    raw_qs = [json.loads(l) for l in (T2_DATA / "questions.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    qs = [q for q in raw_qs if q["uid"] not in DROP_UIDS]
    bi_seen_same, bi_seen_single, bi_unseen = _bibench_unit_split(qs, SEED)

    by_du: dict[tuple[str, str], list[dict]] = collections.defaultdict(list)
    for q in qs:
        by_du[(q["dataset"], q["unit"])].append(q)

    # Alternate odd-unit rounding per dataset so total train vs eval_same_unit stays balanced
    odd_toggle: dict[str, int] = collections.defaultdict(int)

    unit_records = []
    q_records = []

    for (ds, unit) in sorted(by_du):
        sub = sorted(by_du[(ds, unit)], key=lambda x: x["qid"])
        qids = {q["qid"] for q in sub}

        if ds == "kramabench":
            unit_role = "seen_same_unit" if unit in KB_SEEN else "unseen_cross_unit"
            q_sources = _kramabench_sources(unit, qids)
        elif ds == "fdabench":
            unit_role = "seen_same_unit" if unit in FDA_SEEN else "unseen_cross_unit"
            q_sources = _fdabench_sources(unit, qids)
        else:
            if unit in bi_seen_same:
                unit_role = "seen_same_unit"
            elif unit in bi_seen_single:
                unit_role = "seen_cross_only"
            else:
                unit_role = "unseen_cross_unit"
            # BI-Bench: all questions in a unit share the unit's CSV tables
            csvs = sorted(p.stem for p in (LAKE / "bi-bench" / unit).rglob("*.csv"))
            q_sources = {qid: list(csvs) for qid in qids}

        # Assign split per question
        if unit_role == "seen_same_unit":
            u_seed = SEED + sum(ord(c) * (i + 1) for i, c in enumerate(f"{ds}/{unit}"))
            prefer_train = (odd_toggle[ds] % 2 == 0)
            if len(sub) % 2 == 1:
                odd_toggle[ds] += 1
            q_split = _split_same_unit_coverage_aware(sub, q_sources, u_seed, prefer_train_odd=prefer_train)
        elif unit_role == "seen_cross_only":
            q_split = {q["qid"]: "train_feedback" for q in sub}
        else:
            q_split = {q["qid"]: "eval_cross_unit" for q in sub}

        train_sources: set[str] = set()
        for q in sub:
            if q_split[q["qid"]] == "train_feedback":
                train_sources.update(q_sources.get(q["qid"], []))

        gold_files = sorted(p.name for p in (GOLD / ds / unit).glob("*.yaml")) if (GOLD / ds / unit).is_dir() else []
        n_lake_files = sum(1 for p in (LAKE / ds / unit).rglob("*") if p.is_file()) if (LAKE / ds / unit).is_dir() else 0

        split_counts = collections.Counter(q_split.values())
        eval_cov_full = 0
        eval_cov_total = 0

        for q in sub:
            qid = q["qid"]
            sp = q_split[qid]
            srcs = q_sources.get(qid, [])
            shared = sorted(set(srcs) & train_sources) if unit_role == "seen_same_unit" else []
            full_cov = bool(srcs) and set(srcs) <= train_sources if unit_role == "seen_same_unit" else False
            if sp == "eval_same_unit_covered":
                eval_cov_total += 1
                if full_cov:
                    eval_cov_full += 1
            q_records.append({
                "uid": q["uid"],
                "dataset": ds,
                "unit": unit,
                "qid": qid,
                "unit_role": unit_role,
                "split": sp,
                "stratum": _question_stratum(q),
                "answer_type": q["answer_type"],
                "sources": srcs,
                "shared_sources_with_train": shared,
                "full_source_covered": full_cov,
            })

        unit_records.append({
            "dataset": ds,
            "unit": unit,
            "unit_slug": f"{ds}-{unit}",
            "unit_role": unit_role,
            "n_questions": len(sub),
            "split_counts": dict(split_counts),
            "n_lake_files": n_lake_files,
            "gold_ontology_dir": f"gold/{ds}/{unit}",
            "gold_ontology_files": gold_files,
            "pred_ontology_run_slug": f"{ds}-{unit}",
            "train_sources_count": len(train_sources),
            "eval_covered_full_rate": round(eval_cov_full / eval_cov_total, 4) if eval_cov_total else None,
        })

    tot_by_split = collections.Counter(r["split"] for r in q_records)
    tot_by_role = collections.Counter(u["unit_role"] for u in unit_records)
    return {
        "meta": {
            "version": "eob-t3-splits-v2",
            "date": "2026-12-02",
            "seed": SEED,
            "model_agnostic": True,
            "n_units": len(unit_records),
            "n_questions": len(q_records),
            "dropped_uids": sorted(DROP_UIDS),
            "units_by_role": dict(tot_by_role),
            "questions_by_split": dict(tot_by_split),
            "kb_seen": sorted(KB_SEEN),
            "kb_unseen": sorted(KB_UNSEEN),
            "fda_seen": sorted(FDA_SEEN),
            "fda_unseen": sorted(FDA_UNSEEN),
        },
        "units": unit_records,
        "questions": q_records,
    }


def render_markdown(data: dict) -> str:
    meta = data["meta"]
    units = data["units"]
    qs = data["questions"]

    eval_path = Path(os.environ.get("EOB_T2_EVAL_JSONL", ""))
    ev = {}
    if eval_path.is_file():
        for line in eval_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                ev[(r["method"] + "-" + r["model"], r["ontology_spec"], r["uid"])] = bool(r["passed"])

    lines = [
        "# OntologyBench T3 Fixed Model-Agnostic Splits (v2)",
        "",
        f"- **Version**: `{meta['version']}` (date: `{meta['date']}`, seed: `{meta['seed']}`)",
        "- **Model-agnostic**: constructed purely from dataset structure, table/file dependency graphs, question strata, and a fixed RNG seed.",
        f"- **Data file**: `splits.json` ({meta['n_units']} units, {meta['n_questions']} questions).",
        "",
        "## 1. Global Overview",
        "",
        "| Dataset | Seen-Same Units | Seen-Cross Units | Unseen Units | `train_feedback` | `eval_same_unit` (cov/uncov) | `eval_cross_unit` | Total Q |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for ds in ("bi-bench", "fdabench", "kramabench", "ALL"):
        u_sub = [u for u in units if ds == "ALL" or u["dataset"] == ds]
        q_sub = [q for q in qs if ds == "ALL" or q["dataset"] == ds]
        n_ss = sum(1 for u in u_sub if u["unit_role"] == "seen_same_unit")
        n_sc = sum(1 for u in u_sub if u["unit_role"] == "seen_cross_only")
        n_un = sum(1 for u in u_sub if u["unit_role"] == "unseen_cross_unit")
        c = collections.Counter(q["split"] for q in q_sub)
        same_tot = c["eval_same_unit_covered"] + c["eval_same_unit_uncovered"]
        lines.append(
            f"| **{ds}** | {n_ss} | {n_sc} | {n_un} | {c['train_feedback']} | "
            f"{same_tot} ({c['eval_same_unit_covered']}/{c['eval_same_unit_uncovered']}) | "
            f"{c['eval_cross_unit']} | {len(q_sub)} |"
        )

    lines += [
        "",
        "## 2. 20 Same-Unit Split Units (Seen · Same-Unit)",
        "",
        "Covers 4 KramaBench domains, 6 FDABench databases, and all 10 multi-question BI-Bench units; the 6 isolated-file questions in `legal` are split 3/3 by difficulty between `train_feedback` and `eval_same_unit_uncovered`.",
        "",
        "| Dataset | Unit | Total Q | `train` | `eval_cov` | `eval_uncov` | `eval_cov` Shared-Source Rate | `eval_cov` Full-Source Coverage | Strata (train vs eval_same) |",
        "|---|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for u in units:
        if u["unit_role"] != "seen_same_unit":
            continue
        ds, un = u["dataset"], u["unit"]
        sub = [q for q in qs if q["dataset"] == ds and q["unit"] == un]
        tr = [q for q in sub if q["split"] == "train_feedback"]
        ec = [q for q in sub if q["split"] == "eval_same_unit_covered"]
        eu = [q for q in sub if q["split"] == "eval_same_unit_uncovered"]
        any_rate = sum(1 for q in ec if q["shared_sources_with_train"]) / len(ec) if ec else 0.0
        full_rate = sum(1 for q in ec if q["full_source_covered"]) / len(ec) if ec else 0.0
        tr_st = dict(sorted(collections.Counter(q["stratum"] for q in tr).items()))
        ev_st = dict(sorted(collections.Counter(q["stratum"] for q in ec + eu).items()))
        lines.append(
            f"| {ds} | `{un}` | {len(sub)} | {len(tr)} | {len(ec)} | {len(eu)} | "
            f"{any_rate*100:.0f}% ({len(ec)}/{len(ec)}) | {full_rate*100:.0f}% | "
            f"{tr_st} vs {ev_st} |"
        )

    bi_seen_u = [u for u in units if u["dataset"] == "bi-bench" and u["unit_role"] == "seen_cross_only"]
    bi_unseen_u = [u for u in units if u["dataset"] == "bi-bench" and u["unit_role"] == "unseen_cross_unit"]
    lines += [
        "",
        "## 3. Cross-Unit Held-Out and Feedback Unit Lists",
        "",
        "- **KramaBench Unseen (2 domains, 30 Q)**: `astronomy` (11), `wildfire` (19)",
        "- **FDABench Lite Unseen (4 DBs, 39 Q)**: `superstore` (19), `movielens` (13), `soccer_2016` (4), `music_tracker` (3)",
        f"- **BI-Bench `seen_cross_only` ({len(bi_seen_u)} single-Q units / {sum(u['n_questions'] for u in bi_seen_u)} Q)**: "
        + ", ".join(f"`{u['unit']}`" for u in bi_seen_u),
        f"- **BI-Bench `unseen_cross_unit` ({len(bi_unseen_u)} single-Q units / {sum(u['n_questions'] for u in bi_unseen_u)} Q)**: "
        + ", ".join(f"`{u['unit']}`" for u in bi_unseen_u),
    ]

    if ev:
        solvers = ["codex-glm", "codex-deepseek", "claude-deepseek", "codex-gpt", "claude-claude"]
        lines += [
            "",
            "## 4. Post-Hoc Balance & Headroom Check (Read-Only, Never Used for Splitting)",
            "",
            "Mean accuracy across 5 primary solvers on the aligned 311-question evaluation pool:",
            "",
            "| Split | N | BI / FDA / KB Share | 5-Solver `none` | 5-Solver `pred` | 5-Solver `gold` | Headroom `gold - pred` |",
            "|---|---:|---|---:|---:|---:|---:|",
        ]
        groups = [
            ("train_feedback", [q for q in qs if q["split"] == "train_feedback"]),
            ("eval_same_unit", [q for q in qs if q["split"] in ("eval_same_unit_covered", "eval_same_unit_uncovered")]),
            ("eval_cross_unit", [q for q in qs if q["split"] == "eval_cross_unit"]),
        ]
        for label, sub in groups:
            n = len(sub)
            c = collections.Counter(q["dataset"] for q in sub)
            pct = f"{c['bi-bench']/n*100:.1f}% / {c['fdabench']/n*100:.1f}% / {c['kramabench']/n*100:.1f}%"
            pn = sum(ev.get((s, "none", q["uid"]), False) for s in solvers for q in sub) / (len(solvers) * n) * 100
            pp = sum(ev.get((s, f"pred:{s}", q["uid"]), False) for s in solvers for q in sub) / (len(solvers) * n) * 100
            pg = sum(ev.get((s, "gold", q["uid"]), False) for s in solvers for q in sub) / (len(solvers) * n) * 100
            lines.append(f"| `{label}` | {n} | {pct} | {pn:.1f}% | {pp:.1f}% | {pg:.1f}% | **+{pg - pp:.1f} pp** |")

    return "\n".join(lines) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-json", default=str(T2_DATA / "splits.json"))
    ap.add_argument("--out-md", default=str(DEFAULT_MD))
    a = ap.parse_args()

    data = build_splits()
    out_json = Path(a.out_json)
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    md = render_markdown(data)
    out_md = Path(a.out_md)
    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text(md, encoding="utf-8")
    print(md)


if __name__ == "__main__":
    main()
