#!/usr/bin/env python
"""跑完之后生成逐题报告：官方判定 + 错误类型 + 形状差异 + 首个不一致单元格 + 该题日志里的报错。

用法（Windows/Anaconda 的 python 即可，只依赖 pandas）：
    python _deploy/report.py --run dataspace_champion/runs/run60
输出：
    <run>/REPORT.md        人读的逐题表（失败题附证据）
    <run>/per_task.csv     机器读的逐题明细
    <run>/evaluation_summary.json  官方 evaluator 原始输出
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import pandas as pd

WS = Path(__file__).resolve().parents[1]
BENCH = WS / "dataspace" / "DataSpace-Benchmark"
EVAL = WS / "dataspace" / "dataspace_evaluator" / "evaluation" / "evaluate.py"
def _gold_root(bench: Path) -> Path:
    """gold 目录自动探测：output / output_hy_preview / 任何含 task_*/gold.csv 的 output* 目录。"""
    for name in ("output", "output_gold", "output_hy_preview"):
        p = bench / name
        if p.is_dir() and any(p.glob("*/gold.csv")):
            return p
    for p in sorted(bench.glob("output*")):
        if p.is_dir() and any(p.glob("*/gold.csv")):
            return p
    raise SystemExit(f"找不到 gold 目录（{bench}/output*）")

GOLD = _gold_root(BENCH)


def run_evaluator(pred_root: Path, out_json: Path) -> dict:
    cmd = [
        sys.executable, str(EVAL),
        "--prediction-root", str(pred_root),
        "--gold-root", str(GOLD),
        "--config-root", str(BENCH / "evaluation" / "configs"),
        "--output", str(out_json),
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if not out_json.exists():
        raise SystemExit(f"evaluator 失败:\n{r.stdout}\n{r.stderr}")
    return json.loads(out_json.read_text(encoding="utf-8"))


def first_cell_diff(gold: pd.DataFrame, pred: pd.DataFrame, limit: int = 3) -> str:
    """gold/pred 形状一致时，找前几个不一致单元格。"""
    if gold.shape != pred.shape:
        return f"shape 不一致 gold={gold.shape} pred={pred.shape}"
    diffs = []
    for r in range(min(len(gold), 400)):
        for c in range(gold.shape[1]):
            g, p = str(gold.iat[r, c]), str(pred.iat[r, c])
            if g != p:
                diffs.append(f"r{r + 1}c{c + 1} gold={g!r} pred={p!r}")
                if len(diffs) >= limit:
                    return "; ".join(diffs)
    return "; ".join(diffs) if diffs else "内容一致（差异在类型/精度归一化上）"


def task_log_errors(log_path: Path, limit: int = 3) -> str:
    if not log_path.exists():
        return ""
    pat = re.compile(r"\|\s*(ERROR|WARNING)\s*\|")
    hits = [ln.strip() for ln in log_path.read_text(encoding="utf-8", errors="ignore").splitlines() if pat.search(ln)]
    hits = [h for h in hits if "cache" not in h.lower()]
    return " || ".join(h[-220:] for h in hits[-limit:])


def fmt(v, nd: int | None = None) -> str:
    if v is None:
        return "-"
    try:
        if v != v:  # NaN
            return "-"
    except Exception:  # noqa: BLE001
        pass
    if nd is not None and isinstance(v, (int, float)):
        return f"{v:.{nd}f}"
    return str(v)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True, help="runs/<RUN_ID> 目录")
    args = ap.parse_args()
    run_dir = (WS / args.run).resolve() if not Path(args.run).is_absolute() else Path(args.run)

    pred_root = run_dir / "predictions"
    temp = run_dir / "temp"
    summary = run_evaluator(pred_root, run_dir / "evaluation_summary.json")

    tokens = {}
    tk_path = temp / "logs" / "token_summary.json"
    if tk_path.exists():
        raw = json.loads(tk_path.read_text(encoding="utf-8"))
        for row in raw.get("per_task", []) if isinstance(raw, dict) else raw:
            if isinstance(row, dict) and row.get("task_id"):
                tokens[row["task_id"]] = row

    rows = []
    for t in summary["tasks"]:
        tid = t["task_id"]
        tdir = temp / "logs" / tid
        tok = tokens.get(tid, {})
        elapsed = (tok.get("timing") or {}).get("total_wall_s")
        if elapsed is None:
            tj = tdir / "timing.json"
            if tj.exists():
                try:
                    elapsed = json.loads(tj.read_text(encoding="utf-8")).get("total_wall_s")
                except Exception:
                    pass
        gold_csv = GOLD / tid / "gold.csv"
        pred_csv = pred_root / tid / "prediction.csv"
        diff = ""
        if not t["passed"] and gold_csv.exists() and pred_csv.exists():
            try:
                g = pd.read_csv(gold_csv, dtype=str, keep_default_na=False)
                p = pd.read_csv(pred_csv, dtype=str, keep_default_na=False)
                diff = first_cell_diff(g, p)
            except Exception as e:  # noqa: BLE001
                diff = f"读取失败: {e}"
        rows.append({
            "task": tid,
            "passed": t["passed"],
            "error_code": t.get("error_code") or "",
            "error": (t.get("error") or "")[:160],
            "gold_rows": t.get("gold_row_count"),
            "pred_rows": t.get("prediction_row_count"),
            "gold_cols": t.get("gold_column_count"),
            "pred_cols": t.get("prediction_column_count"),
            "order_sensitive": t.get("order_sensitive"),
            "elapsed_s": round(elapsed, 1) if elapsed else None,
            "turns": tok.get("turns"),
            "in_tokens": tok.get("input_tokens"),
            "out_tokens": tok.get("output_tokens"),
            "cell_diff": diff,
            "log_errors": task_log_errors(tdir / "run.log") or task_log_errors(temp / "loguru_run.log"),
        })

    df = pd.DataFrame(rows).sort_values(["passed", "task"], ascending=[True, True])
    df.to_csv(run_dir / "per_task.csv", index=False, encoding="utf-8-sig")

    passed = int(df["passed"].sum())
    md = [
        f"# DataSpace 公开 60 题 · 逐题报告",
        "",
        f"- 运行目录：`{run_dir.name}`",
        f"- 官方 evaluator：task_accuracy = **{passed}/{len(df)} = {passed / len(df):.4f}**",
        f"- 用时合计：{df['elapsed_s'].fillna(0).sum() / 60:.1f} 分钟；轮数合计 {int(df['turns'].fillna(0).sum())}",
        "",
        "## 失败的题",
        "",
        "| task | error_code | gold 形状 | pred 形状 | 首个不一致 | 用时(s) | 轮数 |",
        "|---|---|---|---|---|---|---|",
    ]
    for _, r in df[~df["passed"]].iterrows():
        md.append(
            f"| {r['task']} | {r['error_code'] or '-'} | {r['gold_rows']}×{r['gold_cols']} | "
            f"{r['pred_rows']}×{r['pred_cols']} | {str(r['cell_diff'])[:90] or '-'} | "
            f"{fmt(r['elapsed_s'], 1)} | {fmt(r['turns'])} |"
        )
    md += ["", "## 通过 / 失败的题", "", "| task | 结果 | error_code | 用时(s) | 轮数 | in_tok | out_tok |",
           "|---|---|---|---|---|---|---|"]
    for _, r in df.iterrows():
        md.append(
            f"| {r['task']} | {'PASS' if r['passed'] else 'FAIL'} | {r['error_code'] or '-'} | "
            f"{fmt(r['elapsed_s'], 1)} | {fmt(r['turns'])} | {fmt(r['in_tokens'])} | {fmt(r['out_tokens'])} |"
        )
    (run_dir / "REPORT.md").write_text("\n".join(md), encoding="utf-8")
    print(f"task_accuracy = {passed}/{len(df)}")
    print(f"报告: {run_dir / 'REPORT.md'}")
    print(f"明细: {run_dir / 'per_task.csv'}")


if __name__ == "__main__":
    main()
