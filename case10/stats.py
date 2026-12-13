"""Aggregate an M-tier run from what is on disk (answers + event streams).

Deliberately does NOT depend on run_dsh having finished: if the runner dies, the
per-question answers/<qid>.json and logs/<cluster>/<qid>.jsonl are still there,
so this can rebuild the result table.

Usage:
  python stats.py --manifest runs/sample_pc50.json
  python stats.py --manifest runs/sample_pc50.json --run runs/dsh_M_pc50.json --out runs/M_stats.json
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
SAMPLES = os.path.join(HERE, "SMMBench-main", "Dataset", "Samples")
PAPER_TYPES = ["Single_Hop_QA", "Multi_Hop_QA", "Conflict_Resolution_QA", "Preference_QA", "Function_Call"]
LETTERS = "ABCD"

try:
    import fc_eval
except Exception:  # pragma: no cover
    fc_eval = None
try:
    import sys
    sys.path.insert(0, os.path.join(HERE, "SMMBench-main", "evaluation"))
    from utils import check_answer_match_multiple_choice as _official_mc  # type: ignore
except Exception:
    _official_mc = None


def mc_match(gold_letter: str, pred: str) -> bool:
    if _official_mc is not None:
        try:
            return bool(_official_mc(f"({gold_letter})", pred))
        except Exception:
            pass
    return pred.strip().upper()[:1] == gold_letter


def load_gold(cluster: str) -> list[dict]:
    p = os.path.join(SAMPLES, cluster, "QA_sample.json")
    if not os.path.isfile(p):
        return []
    return json.load(open(p, encoding="utf-8"))


def usage_of(cluster: str, qid: str) -> dict:
    """Sum token usage and count tool calls from the event stream."""
    path = os.path.join(HERE, "logs", cluster, f"{qid}.jsonl")
    out = {"inputTokens": 0, "outputTokens": 0, "cacheReadTokens": 0, "tool_calls": 0, "seconds": 0.0}
    if not os.path.isfile(path):
        return out
    import time as _t
    times = []
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue
        if e.get("type") == "status" and isinstance(e.get("usage"), dict):
            for k in ("inputTokens", "outputTokens", "cacheReadTokens"):
                out[k] += int(e["usage"].get(k) or 0)
        elif e.get("type") == "tool_call":
            out["tool_calls"] += 1
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--run", default="")
    ap.add_argument("--out", default="")
    ap.add_argument("--show-failures", type=int, default=20)
    args = ap.parse_args()

    man = json.load(open(args.manifest, encoding="utf-8"))
    items = man["items"]
    run_results = {}
    if args.run and os.path.isfile(args.run):
        for r in json.load(open(args.run, encoding="utf-8")).get("results", []):
            run_results[r["qid"]] = r

    gold_cache: dict[str, list[dict]] = {}
    rows = []
    for it in items:
        cluster, idx = it["cluster"], int(it["index"])
        qid = f"{cluster}_{idx:03d}"
        if cluster not in gold_cache:
            gold_cache[cluster] = load_gold(cluster)
        sample = gold_cache[cluster][idx] if idx < len(gold_cache[cluster]) else {}
        cat = sample.get("category") or it.get("category")
        mc = sample.get("multi_choice_QA") or {}
        gi = mc.get("multi_choice_QA_answer")
        gold_letter = LETTERS[gi] if isinstance(gi, int) and gi < 4 else None

        ans_path = os.path.join(HERE, "work", cluster, "answers", f"{qid}.json")
        ans = json.load(open(ans_path, encoding="utf-8")) if os.path.isfile(ans_path) else {}
        u = usage_of(cluster, qid)
        rr = run_results.get(qid, {})
        secs = rr.get("seconds") or 0.0

        if cat == "Function_Call":
            calls = ans.get("calls")
            if fc_eval is not None and calls is not None:
                ok, _ = fc_eval.evaluate_function_call_response(calls, sample.get("answer"))
                correct = bool(ok)
            else:
                correct = False
        else:
            # grade from the answer file only: the run record may hold a value
            # from an earlier invalid attempt
            pred = (ans.get("choice") or "").strip().upper()[:1]
            correct = bool(pred and gold_letter and mc_match(gold_letter, pred))
        rows.append({"qid": qid, "cluster": cluster, "category": cat, "correct": correct,
                     "answered": bool(ans), "seconds": secs,
                     "tools": u["tool_calls"], "in": u["inputTokens"], "out": u["outputTokens"]})

    by_cat: dict[str, list[dict]] = {}
    for r in rows:
        by_cat.setdefault(r["category"], []).append(r)

    def line(name: str, rs: list[dict]) -> str:
        n = len(rs)
        c = sum(1 for x in rs if x["correct"])
        sec = [x["seconds"] for x in rs if x["seconds"]]
        tools = [x["tools"] for x in rs if x["tools"]]
        tin = [x["in"] for x in rs if x["in"]]
        return (f"| {name} | {n} | {c} | {c / n:.3f} | "
                f"{statistics.mean(sec):.0f} | {statistics.median(tools) if tools else 0:.0f} | "
                f"{statistics.mean(tin) / 1000 if tin else 0:.1f} |")

    print("| 题型 | n | 对 | acc | 均秒 | 工具中位 | 均 input(k) |")
    print("|---|---:|---:|---:|---:|---:|---:|")
    for cat in PAPER_TYPES + ["Other"]:
        if by_cat.get(cat):
            print(line(cat, by_cat[cat]))
    micro_c = sum(1 for r in rows if r["correct"])
    micro_n = len(rows)
    print(line("**ALL (micro)**", rows))

    paper = [by_cat[t] for t in PAPER_TYPES if by_cat.get(t)]
    if len(paper) == len(PAPER_TYPES):
        accs = [sum(1 for x in rs if x["correct"]) / len(rs) for rs in paper]
        print(f"\n论文口径（5 类不加权平均）：**{sum(accs) / len(accs):.4f}**"
              f"　（{', '.join(f'{t}={a:.3f}' for t, a in zip(PAPER_TYPES, accs))}）")
    print(f"\nmicro：{micro_c}/{micro_n} = {micro_c / micro_n:.4f}；未作答 "
          f"{sum(1 for r in rows if not r['answered'])} 题")

    fails = [r for r in rows if not r["correct"]]
    if fails:
        print(f"\n失败 {len(fails)} 题（前 {args.show_failures}）：")
        for r in fails[: args.show_failures]:
            print(f"  - {r['qid']} ({r['category']}) {'未作答' if not r['answered'] else ''}")

    out = args.out or os.path.join(HERE, "runs", "M_stats.json")
    summary = {
        "manifest": args.manifest, "n": micro_n, "correct": micro_c,
        "micro": round(micro_c / micro_n, 4) if micro_n else 0.0,
        "per_category": {c: {"n": len(rs), "correct": sum(1 for x in rs if x["correct"]),
                             "acc": round(sum(1 for x in rs if x["correct"]) / len(rs), 4)}
                         for c, rs in by_cat.items()},
        "rows": rows,
    }
    if len(paper) == len(PAPER_TYPES):
        summary["paper_overall"] = round(sum(
            sum(1 for x in rs if x["correct"]) / len(rs) for rs in paper) / len(paper), 4)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump(summary, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"\n[out] {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
