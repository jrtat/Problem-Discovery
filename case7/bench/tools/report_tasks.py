"""Write the 61-task list and the gold-answer shape statistics."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

BENCH = Path(__file__).resolve().parents[1]
MANIFEST = BENCH / "tasks" / "manifest.json"


def shape(v) -> str:
    if isinstance(v, bool):
        return "bool"
    if isinstance(v, (int, float)):
        return "number"
    if isinstance(v, list):
        return "array"
    if isinstance(v, dict):
        return "object"
    return "string"


def main() -> None:
    m = json.loads(MANIFEST.read_text(encoding="utf-8"))
    shapes: Counter[str] = Counter()
    rows = []
    for t in m["tasks"]:
        gold = json.loads((BENCH / "gold" / f"{t['id']}.json").read_text(encoding="utf-8"))
        ans = gold.get("answer")
        s = shape(ans)
        shapes[s] += 1
        one = t["prompt"].split("Output guidelines")[0].strip().replace("\n", " ")
        gold_txt = json.dumps(ans, ensure_ascii=False)
        if len(gold_txt) > 70:
            gold_txt = gold_txt[:67] + "..."
        rows.append((t["id"], t["category"], one[:80] + ("…" if len(one) > 80 else ""), gold_txt))

    lines = [
        "# DataClawBench 离线 hard 子集（61 题）",
        "",
        f"- 来源仓库：{m['source_repo']}",
        f"- 规则：{m['rule']}（跳过需联网的国际对比 {m['skipped_international']} 道）",
        f"- 题库：{m['task_count']} 道",
        "- 金标答案类型分布：" + "、".join(f"{k} {v}" for k, v in sorted(shapes.items())),
        "",
        "| # | task id | 类别 | 题面摘要 | 金标 |",
        "|---|---|---|---|---|",
    ]
    for i, (tid, cat, q, g) in enumerate(rows, 1):
        lines.append(f"| {i} | {tid} | {cat} | {q} | `{g}` |")
    out = BENCH / "reports" / "task-list.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("written", out)
    print("gold shapes:", dict(shapes))
    for k, v in sorted(shapes.items()):
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()