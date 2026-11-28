#!/usr/bin/env python
"""对比两次运行的逐题结果。

用法：
    python _deploy/compare_runs.py \
        --a dataspace_champion/runs/run60s-merged/per_task.csv --a-name "hy4-flash-free" \
        --b dataspace_champion/runs/run60ds-merged/per_task.csv --b-name "deepseek-v4.1-flash" \
        [--out 输出目录]
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

WS = Path(__file__).resolve().parents[1]


def load(p: Path) -> pd.DataFrame:
    df = pd.read_csv(p)
    df["task"] = df["task"].astype(str)
    return df.set_index("task")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", required=True)
    ap.add_argument("--b", required=True)
    ap.add_argument("--a-name", default="A")
    ap.add_argument("--b-name", default="B")
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    pa = (WS / args.a) if not Path(args.a).is_absolute() else Path(args.a)
    pb = (WS / args.b) if not Path(args.b).is_absolute() else Path(args.b)
    a, b = load(pa), load(pb)
    common = sorted(set(a.index) & set(b.index))

    pa_ok = int(a.loc[common, "passed"].sum())
    pb_ok = int(b.loc[common, "passed"].sum())
    n = len(common)

    L: list[str] = []
    A = L.append
    A("# 两次运行对比\n")
    A(f"- {args.a_name}: **{pa_ok}/{n} = {pa_ok / n:.1%}**")
    A(f"- {args.b_name}: **{pb_ok}/{n} = {pb_ok / n:.1%}**")
    A(f"- 差值：{(pb_ok - pa_ok):+d} 题（{(pb_ok - pa_ok) / n:+.1%}）\n")

    A("## 失败类型分布对比\n")
    A(f"| error_code | {args.a_name} | {args.b_name} |")
    A("|---|---|---|")
    ca = a.loc[common, "error_code"].fillna("(pass)").value_counts()
    cb = b.loc[common, "error_code"].fillna("(pass)").value_counts()
    for code in sorted(set(ca.index) | set(cb.index)):
        A(f"| {code} | {int(ca.get(code, 0))} | {int(cb.get(code, 0))} |")
    A("")

    flipped_up = [t for t in common if not a.loc[t, "passed"] and b.loc[t, "passed"]]
    flipped_dn = [t for t in common if a.loc[t, "passed"] and not b.loc[t, "passed"]]
    both_bad = [t for t in common if not a.loc[t, "passed"] and not b.loc[t, "passed"]]
    A("## 翻盘明细\n")
    A(f"**修好的（{args.a_name} 错 → {args.b_name} 对）：{len(flipped_up)} 题**\n")
    if flipped_up:
        A("| task | 之前 error_code | 用时(s) | 轮数 |")
        A("|---|---|---|---|")
        for t in flipped_up:
            A(f"| {t} | {a.loc[t, 'error_code'] or '-'} | {b.loc[t, 'elapsed_s']:.0f} | {b.loc[t, 'turns']:.0f} |")
        A("")
    A(f"**退步的（{args.a_name} 对 → {args.b_name} 错）：{len(flipped_dn)} 题**\n")
    if flipped_dn:
        A("| task | 新 error_code | 用时(s) | 轮数 |")
        A("|---|---|---|---|")
        for t in flipped_dn:
            A(f"| {t} | {b.loc[t, 'error_code'] or '-'} | {b.loc[t, 'elapsed_s']:.0f} | {b.loc[t, 'turns']:.0f} |")
        A("")
    A(f"**两边都错的：{len(both_bad)} 题** — {', '.join(both_bad) if both_bad else '无'}\n")

    A("## 成本/效率对比\n")
    A(f"| 指标 | {args.a_name} | {args.b_name} |")
    A("|---|---|---|")
    for label, col in [("总轮数", "turns"), ("输入 token", "in_tokens"), ("输出 token", "out_tokens"),
                       ("单题墙钟中位数(s)", "elapsed_s")]:
        va = a.loc[common, col].fillna(0)
        vb = b.loc[common, col].fillna(0)
        if col == "elapsed_s":
            A(f"| {label} | {va.median():.0f} | {vb.median():.0f} |")
        else:
            A(f"| {label} | {int(va.sum()):,} | {int(vb.sum()):,} |")
    A("")

    md = "\n".join(L)
    if args.out:
        out = Path(args.out)
        if not out.is_absolute():
            out = WS / out
        out.mkdir(parents=True, exist_ok=True)
        (out / "COMPARISON.md").write_text(md, encoding="utf-8")
        print(f"written -> {out / 'COMPARISON.md'}")
    print(md[:1500])


if __name__ == "__main__":
    main()
