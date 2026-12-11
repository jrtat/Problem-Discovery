"""Summarize graded runs into reports/summary.md and reports/summary.csv."""
from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path

CASE = Path(__file__).resolve().parents[2]
BENCH = CASE / "bench"
OUT = BENCH / "output"
LOGS = BENCH / "logs"
REPORTS = BENCH / "reports"
META = BENCH / "state" / "run-meta.json"
MANIFEST = BENCH / "tasks" / "manifest.json"


def load_meta() -> dict:
    if not META.is_file():
        return {}
    try:
        return json.loads(META.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def steps_of(task_id: str) -> int:
    p = LOGS / f"{task_id}.jsonl"
    if not p.is_file():
        return 0
    n = 0
    for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
        if '"type":"tool_call"' in line or '"type": "tool_call"' in line:
            n += 1
    return n


def main() -> None:
    rows = []
    for f in sorted(OUT.glob("*/score.json")):
        r = json.loads(f.read_text(encoding="utf-8"))
        r["steps"] = steps_of(r["id"])
        rows.append(r)

    by_cat: dict[str, list] = defaultdict(list)
    for r in rows:
        by_cat[r.get("category", "?")].append(r)

    lines = ["# DataClawBench 离线 hard 子集：DSH baseline 结果", ""]
    scored = [r for r in rows if r.get("score") is not None]
    acc = sum(r["score"] for r in scored) / len(scored) if scored else 0.0
    timed_out = [r for r in rows if r.get("timed_out")]
    judged = [r for r in rows if r.get("judge")]
    total = json.loads(MANIFEST.read_text(encoding="utf-8"))["task_count"] if MANIFEST.is_file() else "?"
    judge_cfg = ((load_meta().get("invocations") or [{}])[-1].get("judge") or {})
    if judge_cfg.get("enabled"):
        judge_line = f"- 判分口径：确定性比对优先，模糊的交给 judge（{judge_cfg.get('model')}）"
    else:
        judge_line = "- 判分口径：只用确定性比对（judge 未开启，判不出的记 0）"
    lines += [
        f"- 已完成：{len(rows)} / {total} 道",
        judge_line,
        f"- 平均准确率 Acc：**{acc:.4f}**（{int(sum(r['score'] for r in scored))}/{len(scored)}）",
        f"- 超时：{len(timed_out)} 道；走 judge 的：{len(judged)} 道",
        f"- 平均耗时：{sum(r.get('elapsed_s') or 0 for r in rows)/max(len(rows),1):.0f} 秒",
        "",
        "## 分类别",
        "",
        "| 类别 | 题数 | 正确 | Acc | 平均耗时 |",
        "|---|---|---|---|---|",
    ]
    for cat, rs in sorted(by_cat.items()):
        s = [r for r in rs if r.get("score") is not None]
        a = sum(r["score"] for r in s) / len(s) if s else 0
        el = sum(r.get("elapsed_s") or 0 for r in rs) / max(len(rs), 1)
        lines.append(f"| {cat} | {len(rs)} | {int(sum(r['score'] for r in s))} | {a:.3f} | {el:.0f}s |")

    lines += ["", "## 逐题", "", "| task | 类别 | 分 | 判定路径 | 步数 | 秒 | 答案 | 金标 |", "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        ans = str(r.get("answer", "")).replace("|", "\\|")[:40]
        gold = json.dumps(r.get("gold"), ensure_ascii=False).replace("|", "\\|")[:40]
        lines.append(
            f"| {r['id'].split('_')[1] + '_' + r['id'].split('_')[-1]} | {r.get('category','')} | "
            f"{r.get('score')} | {r.get('grade_route','')} | {r.get('steps')} | {r.get('elapsed_s')} | `{ans}` | `{gold}` |"
        )

    (REPORTS / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    with open(REPORTS / "summary.csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "category", "score", "route", "steps", "elapsed_s", "answer", "gold", "timed_out"])
        for r in rows:
            w.writerow([r["id"], r.get("category"), r.get("score"), r.get("grade_route"),
                        r.get("steps"), r.get("elapsed_s"), r.get("answer"), json.dumps(r.get("gold"), ensure_ascii=False),
                        r.get("timed_out")])
    print(f"summary: {len(rows)} tasks  acc={acc:.4f}  -> {REPORTS/'summary.md'}")


if __name__ == "__main__":
    main()