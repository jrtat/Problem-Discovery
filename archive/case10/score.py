"""Score DSH runs with the official SMMBench matchers.

Reuses `evaluation/utils.py` (check_answer_match_multiple_choice,
evaluate_function_call_response) so the numbers are computed with the same
normalisation rules as the official harness.

Usage:
  python score.py --run runs/dsh_cluster_61.json
  python score.py --runs runs/dsh_*.json          # aggregate several clusters
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "SMMBench-main", "evaluation"))
try:
    from utils import check_answer_match_multiple_choice, evaluate_function_call_response  # noqa: E402
except Exception as exc:  # pragma: no cover - import guard
    print(f"WARN: official utils not importable ({exc}); using the vendored copy below", file=sys.stderr)
    check_answer_match_multiple_choice = None
    evaluate_function_call_response = None

try:  # verbatim copy of the Function-Call path, independent of openai/pandas
    import fc_eval
except Exception as exc:  # pragma: no cover
    print(f"WARN: fc_eval not importable ({exc})", file=sys.stderr)
    fc_eval = None

PAPER_TYPES = ["Single_Hop_QA", "Multi_Hop_QA", "Conflict_Resolution_QA", "Preference_QA", "Function_Call"]
LETTERS = ["A", "B", "C", "D"]


def _equal_with_or_without_parentheses(answer: str, raw_response: str) -> bool:
    """Vendored from evaluation/utils.py:706-710 (same semantics)."""
    def norm(s: str) -> str:
        return (s or "").replace("(", "").replace(")", "").strip()
    return norm(answer) == norm(raw_response)


def _vendored_mc_match(answer: str, raw_response: str) -> bool:
    """Vendored from evaluation/utils.py:712-733 (same semantics)."""
    try:
        predicted = (raw_response or "").lower().strip()
        gt = (answer or "").lower().strip()
        if _equal_with_or_without_parentheses(gt, predicted):
            return True
        if "<|begin_of_box|>" in predicted:
            predicted = predicted.replace("<|begin_of_box|>", "").replace("<|end_of_box|>", "").strip()
            if _equal_with_or_without_parentheses(gt, predicted):
                return True
        if gt and gt in predicted:
            return True
        return False
    except Exception:
        return False


def mc_match(answer: str, raw_response: str) -> bool:
    if check_answer_match_multiple_choice is not None:
        return bool(check_answer_match_multiple_choice(answer, raw_response))
    return _vendored_mc_match(answer, raw_response)


def gold_for(cluster: str, index: int) -> dict:
    path = os.path.join(HERE, "SMMBench-main", "Dataset", "Samples", cluster, "QA_sample.json")
    with open(path, encoding="utf-8") as f:
        samples = json.load(f)
    s = samples[index]
    mc = s.get("multi_choice_QA") or {}
    gi = mc.get("multi_choice_QA_answer")
    return {
        "category": s.get("category"),
        "gold_letter": LETTERS[gi] if gi is not None and gi < 4 else None,
        "gold_answer": s.get("answer"),
        "n_options": len(mc.get("multi_choice_QA_options") or []),
    }


def is_correct(pred: str | None, gold_letter: str | None, category: str, gold_answer,
               calls=None) -> bool:
    if category == "Function_Call":
        payload = calls if calls is not None else pred
        if payload is None:
            return False
        matcher = evaluate_function_call_response or (fc_eval.evaluate_function_call_response if fc_eval else None)
        if matcher is None:
            return False
        ok, _ = matcher(payload, gold_answer)
        return bool(ok)
    if not pred:
        return False
    if not gold_letter:
        return False
    return mc_match(f"({gold_letter})", pred)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", action="append", default=[])
    ap.add_argument("--runs", default="")
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    paths = list(args.run)
    if args.runs:
        paths += sorted(glob.glob(args.runs))
    if not paths:
        raise SystemExit("give --run FILE or --runs GLOB")

    per_cat = defaultdict(lambda: [0, 0])
    rows = []
    for path in paths:
        data = json.load(open(path, encoding="utf-8"))
        cluster = data["cluster"]
        for r in data["results"]:
            gold = gold_for(cluster, r_qid_index(r, cluster))
            cat = r.get("category") or gold["category"]
            ok = is_correct(r.get("choice"), gold["gold_letter"], cat, gold["gold_answer"], r.get("calls"))
            per_cat[cat][0] += int(ok)
            per_cat[cat][1] += 1
            rows.append({"cluster": cluster, "qid": r["qid"], "category": cat,
                         "choice": r.get("choice"), "gold": gold["gold_letter"], "correct": ok,
                         "seconds": r.get("seconds"), "tokens_in": (r.get("usage") or {}).get("inputTokens")})

    print(f"{'category':<24}{'correct':>8}{'n':>6}{'acc':>8}")
    for cat, (c, n) in sorted(per_cat.items(), key=lambda kv: -kv[1][1]):
        print(f"{cat:<24}{c:>8}{n:>6}{c/n:>8.4f}")
    total_c = sum(v[0] for v in per_cat.values())
    total_n = sum(v[1] for v in per_cat.values())
    print(f"{'ALL (micro)':<24}{total_c:>8}{total_n:>6}{total_c/total_n:>8.4f}")

    paper = [(cat, per_cat[cat][0] / per_cat[cat][1]) for cat in PAPER_TYPES if per_cat[cat][1]]
    if len(paper) == len(PAPER_TYPES):
        print(f"{'PAPER 口径 (5 类不加权)':<24}{'':>8}{'':>6}{sum(v for _, v in paper)/len(paper):>8.4f}")
    else:
        missing = [c for c in PAPER_TYPES if not per_cat[c][1]]
        print(f"[note] paper 口径需要五类都有结果，缺: {missing}")

    summary = {"files": paths, "per_category": {k: {"correct": v[0], "n": v[1]} for k, v in per_cat.items()},
               "micro": {"correct": total_c, "n": total_n, "acc": round(total_c / total_n, 4) if total_n else 0.0},
               "rows": rows}
    out = args.out or os.path.join(HERE, "runs", "score_summary.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=1)
    print(f"[out] {out}")
    return 0


def r_qid_index(r: dict, cluster: str) -> int:
    qid = r.get("qid") or ""
    tail = qid.rsplit("_", 1)[-1]
    return int(tail) if tail.isdigit() else 0


if __name__ == "__main__":
    sys.exit(main())
