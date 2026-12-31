"""Generate docs/QUESTIONS.md: the 311-question index plus the lake file list for the 10 units used here."""
import json
import os
from collections import defaultdict

BASE = r"D:\DSH\final_task_find_problem\Problem Discovery\case8"
Q = os.path.join(BASE, "_artifacts", "OntologyBench-Data", "downstream", "questions.jsonl")
LAKE = os.path.join(BASE, "_artifacts", "eob-lake")
OUT = os.path.join(BASE, "docs", "QUESTIONS.md")

USED = [("fdabench", "superstore"), ("fdabench", "professional_basketball"),
        ("fdabench", "world_development_indicators"),
        ("kramabench", "legal"), ("kramabench", "archeology"), ("kramabench", "environment"),
        ("kramabench", "wildfire"), ("kramabench", "biomedical"),
        ("bi-bench", "151159190"), ("bi-bench", "101102807")]


def one_line(text, n=110):
    s = " ".join((text or "").split())
    return s if len(s) <= n else s[: n - 1] + "…"


def main():
    rows = [json.loads(l) for l in open(Q, encoding="utf-8-sig") if l.strip()]
    by_unit = defaultdict(list)
    for r in rows:
        by_unit[(r["dataset"], r["unit"])].append(r)

    L = ["# 题目清单（311 题）", "",
         "来源：`_artifacts/OntologyBench-Data/downstream/questions.jsonl`（不入库，按 `DATA.md` 下载）。",
         "本仓库实际跑过其中 10 个单元、156 题，标 ★。", ""]

    L += ["## 1. 按单元统计", "",
          "| 数据集 | 单元 | 题数 | 本仓库跑过 | 答案类型分布 |", "|---|---|---:|:---:|---|"]
    for key in sorted(by_unit):
        qs = by_unit[key]
        types = defaultdict(int)
        for q in qs:
            types[q["answer_type"]] += 1
        dist = ", ".join(f"{k} {v}" for k, v in sorted(types.items(), key=lambda x: -x[1]))
        L.append(f"| {key[0]} | {key[1]} | {len(qs)} | {'★' if key in USED else ''} | {dist} |")
    L.append("")

    L += ["## 2. 本仓库跑过的 10 个单元", ""]
    total = 0
    for key in USED:
        qs = by_unit.get(key, [])
        total += len(qs)
        lake_dir = os.path.join(LAKE, key[0], key[1])
        files = []
        if os.path.isdir(lake_dir):
            for root, _dirs, fs in os.walk(lake_dir):
                for f in fs:
                    p = os.path.join(root, f)
                    files.append((os.path.relpath(p, lake_dir).replace("\\", "/"), os.path.getsize(p)))
        L += [f"### {key[0]}/{key[1]}（{len(qs)} 题，{len(files)} 个数据文件）", "",
              "| 题号 | 类型 | 题面 |", "|---|---|---|"]
        for q in qs:
            L.append(f"| `{q['qid']}` | {q['answer_type']} | {one_line(q['question']).replace('|', '/')} |")
        L.append("")
        if files:
            L += ["<details><summary>数据文件</summary>", "", "| 文件 | 大小 |", "|---|---:|"]
            for name, size in sorted(files)[:80]:
                L.append(f"| `{name}` | {size/1024:.0f} KB |")
            if len(files) > 80:
                L.append(f"| …其余 {len(files)-80} 个 | |")
            L += ["", "</details>", ""]
    L += [f"合计 **{total} 题**。", ""]

    L += ["## 3. 其余单元的题单", "",
          "未列出的单元按同样方式查：", "",
          "```powershell",
          'python -c "import json;[print(json.loads(l)[\'uid\'], json.loads(l)[\'question\'][:80]) for l in open(r\'_artifacts\\OntologyBench-Data\\downstream\\questions.jsonl\',encoding=\'utf-8-sig\') if json.loads(l)[\'unit\']==\'<unit>\']"',
          "```", "",
          "金标在 `gt`（KramaBench）或 `gt_tables`（FDA/BI）字段；判分排除表见",
          "`_artifacts/OntologyBench-Data/evaluation/scoring_exclusions.json`。", ""]

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print(f"{OUT}: {sum(len(v) for v in by_unit.values())} questions, {len(by_unit)} units")


if __name__ == "__main__":
    main()
