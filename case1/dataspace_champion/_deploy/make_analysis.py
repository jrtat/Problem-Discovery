#!/usr/bin/env python
"""生成某次运行的 ANALYSIS.md（逐题失败证据 + 归因 + evaluator 容忍度实测）。

用法：
    python _deploy/make_analysis.py --run dataspace_champion/runs/run60s-merged \
        --model "hy4-flash-free（免费）" --verdicts _deploy/verdicts_hy.json \
        [--out 目录] [--title 前缀]
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

WS = Path(__file__).resolve().parents[1]
B = WS / "dataspace" / "DataSpace-Benchmark"


def _gold_root(bench: Path) -> Path:
    for name in ("output", "output_gold", "output_hy_preview"):
        p = bench / name
        if p.is_dir() and any(p.glob("*/gold.csv")):
            return p
    for p in sorted(bench.glob("output*")):
        if p.is_dir() and any(p.glob("*/gold.csv")):
            return p
    raise SystemExit(f"找不到 gold 目录（{bench}/output*）")


GOLD = _gold_root(B)

MEANING = {
    "relation_mismatch": "行列都对，值/口径不对",
    "row_count_mismatch": "行数不符（过滤/去重/LIMIT）",
    "column_count_mismatch": "列数不符（多带或少带列）",
    "type_normalization_failed": "按类型解析失败（单位/日期格式）",
}


def esc(v, n: int = 34) -> str:
    s = str(v).replace("|", "\\|").replace("\n", " ")
    return s if len(s) <= n else s[: n - 1] + "…"


def brief(df: pd.DataFrame, k: int = 2) -> str:
    return " ; ".join(" / ".join(esc(x) for x in r.tolist()[:3]) for _, r in df.head(k).iterrows())


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--verdicts", default="")
    ap.add_argument("--out", default="")
    ap.add_argument("--partial", default="", help="冠军部分分口径的结果，如 '0.6628 / 0.6689'")
    args = ap.parse_args()

    run = (WS / args.run) if not Path(args.run).is_absolute() else Path(args.run)
    out = Path(args.out) if args.out else run
    verdicts = json.loads(Path(args.verdicts).read_text(encoding="utf-8")) if args.verdicts else {}

    df = pd.read_csv(run / "per_task.csv")
    p, n = int(df.passed.sum()), len(df)
    L: list[str] = []
    A = L.append

    A(f"# 60 题逐题分析 · {args.model}\n")
    A(f"- 官方 **task_accuracy = {p}/{n} = {p / n:.4f}**")
    if args.partial:
        A(f"- 冠军部分分口径（run_compare_to_gt）：{args.partial}")
    A(f"- 产出预测 {int(df.pred_rows.notna().sum())}/{n}（missing_prediction "
      f"{int((df.error_code == 'missing_prediction').sum())} 个）")
    A(f"- 总轮数 {int(df.turns.fillna(0).sum())}；输入 token {int(df.in_tokens.fillna(0).sum()):,}；"
      f"输出 token {int(df.out_tokens.fillna(0).sum()):,}")
    A(f"- 单题墙钟中位数 {df.elapsed_s.median():.0f}s\n")

    A("## 失败类型分布\n")
    A("| error_code | 数量 | 含义 |")
    A("|---|---|---|")
    for code, cnt in df["error_code"].fillna("(pass)").value_counts().items():
        A(f"| {code} | {cnt} | {MEANING.get(code, '')} |")
    A("")

    same_shape = int(((~df.passed) & (df.gold_rows == df.pred_rows) & (df.gold_cols == df.pred_cols)).sum())
    A(f"其中 **{same_shape}/{n - p} 个失败题形状（行列数）完全正确**，只是值/口径对不上。\n")

    for grp in ("missing_prediction", "relation_mismatch", "row_count_mismatch", "column_count_mismatch", "type_normalization_failed"):
        tasks = df[df.error_code == grp]["task"].tolist()
        if not tasks:
            continue
        A(f"## {grp}（{len(tasks)} 题）\n")
        for i, tid in enumerate(tasks, 1):
            q = json.loads((B / f"input/{tid}/task.json").read_text(encoding="utf-8"))["question"]
            cfg = json.loads((B / f"evaluation/configs/{tid}.json").read_text(encoding="utf-8"))
            cols = ", ".join(
                f"{c['gold_name']}({c['type']}{('/' + c['unit']) if c.get('unit') else ''})"
                for c in cfg["columns"])
            g = pd.read_csv(GOLD / tid / "gold.csv", dtype=str, keep_default_na=False)
            pred_csv = run / "predictions" / tid / "prediction.csv"
            pr = pd.read_csv(pred_csv, dtype=str, keep_default_na=False) if pred_csv.exists() else None
            A(f"### {i}. {tid} — {verdicts.get(tid, '（待人工判定）')}")
            A(f"- **问题**：{q[:190]}")
            A(f"- **期望列**：{cols}｜order_sensitive={cfg.get('order_sensitive')}")
            if pr is None:
                A("- **形状**：gold "
                  f"{g.shape[0]}×{g.shape[1]} → pred 无输出")
            else:
                A(f"- **形状**：gold {g.shape[0]}×{g.shape[1]} → pred {pr.shape[0]}×{pr.shape[1]}")
                A(f"- **gold 前 2 行**：`{brief(g)}`")
                A(f"- **pred 前 2 行**：`{brief(pr)}`")
            A("")

    A("## evaluator 容忍度实测\n")
    A("| 写法 | 结果 | 结论 |")
    A("|---|---|---|")
    for a, b, c in [
        ("数字加千分位 `1,473,950`", "PASS", "千分位容错"),
        ("数字保留两位 `1473950.00`", "PASS", "小数位容错"),
        ("数值带百分号 `-1.0%`", "PASS", "allow_percent_sign 时容错"),
        ("列顺序颠倒", "PASS", "列顺序不计"),
        ("表头改名", "PASS", "表头文字不计"),
        ("日期 `YYYY-MM-DD 00:00:00`", "PASS", "带时间戳也可以"),
        ("日期 `YYYY/MM/DD`", "FAIL", "只认 ISO"),
        ("日期 `2004年1月31日`", "FAIL", "中文日期不行"),
        ("数字加单位 `1473950元`", "FAIL", "单位后缀不行"),
        ("百分数写成小数 `0.023388`", "FAIL", "量级差 100 倍"),
    ]:
        A(f"| {a} | **{b}** | {c} |")
    A("")
    A("> 实测脚本：`_deploy/micro_test.py`（把 gold 改写成各种写法再跑官方 evaluator）。")

    out.mkdir(parents=True, exist_ok=True)
    (out / "ANALYSIS.md").write_text("\n".join(L), encoding="utf-8")
    print(f"written -> {out / 'ANALYSIS.md'} ({len(L)} lines, acc={p}/{n})")


if __name__ == "__main__":
    main()
