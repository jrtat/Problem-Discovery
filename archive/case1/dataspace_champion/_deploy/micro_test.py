#!/usr/bin/env python
"""微实验：确认 60 题里到底是哪些格式细节让 evaluator 判失败。

把 gold 改造成不同格式的"正确数据"，看官方 evaluator 是否仍然 PASS：
  - 通过 → 该差异是 evaluator 能归一化的，不算错
  - 失败 → 该写法确实过不了（模型必须避开）
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

import pandas as pd

WS = Path(__file__).resolve().parents[1]
B = WS / "dataspace" / "DataSpace-Benchmark"
EV = WS / "dataspace" / "dataspace_evaluator" / "evaluation" / "evaluate.py"
GOLD = _gold_root(B)

TMP = Path(tempfile.mkdtemp(prefix="micro_"))

state = {"tid": ""}


def score(pred_root: Path) -> tuple:
    out = TMP / f"s_{state['tid']}_{pred_root.name}.json"
    subprocess.run(
        [sys.executable, str(EV), "--prediction-root", str(pred_root),
         "--gold-root", str(GOLD), "--config-root", str(B / "evaluation" / "configs"),
         "--output", str(out)], capture_output=True, text=True, check=False)
    d = json.loads(out.read_text(encoding="utf-8"))
    t = next(x for x in d["tasks"] if x["task_id"] == state["tid"])
    return t["passed"], t.get("error_code")


def variant(tid: str, label: str, transform) -> None:
    state["tid"] = tid
    root = TMP / f"{tid}_{len(list(TMP.iterdir()))}"
    (root / tid).mkdir(parents=True, exist_ok=True)
    g = pd.read_csv(GOLD / tid / "gold.csv", dtype=str, keep_default_na=False)
    transform(g).to_csv(root / tid / "prediction.csv", index=False, encoding="utf-8")
    ok, code = score(root)
    print(f"  {tid:9} {label:28} -> {'PASS' if ok else 'FAIL'} {code or ''}")


print("== task_168 储备资产（类型 number, significant_digits）==")
variant("task_168", "gold 原样", lambda d: d)
variant("task_168", "千分位 1,473,950", lambda d: d.map(lambda v: f"{float(v):,.0f}"))
variant("task_168", "单位 1473950元", lambda d: d.map(lambda v: f"{float(v):.0f}元"))
variant("task_168", "千分位+单位", lambda d: d.map(lambda v: f"{float(v):,.0f}元"))
variant("task_168", "两位小数 1473950.00", lambda d: d.map(lambda v: f"{float(v):.2f}"))

print("== task_35 EndDate（类型 date）+ 数字列 ==")
variant("task_35", "gold 原样", lambda d: d)
variant("task_35", "ISO YYYY-MM-DD",
        lambda d: d.assign(EndDate=pd.to_datetime(d["EndDate"]).dt.strftime("%Y-%m-%d")))
variant("task_35", "斜杠 YYYY/MM/DD",
        lambda d: d.assign(EndDate=pd.to_datetime(d["EndDate"]).dt.strftime("%Y/%m/%d")))
variant("task_35", "中文 YYYY年MM月DD日",
        lambda d: d.assign(EndDate=pd.to_datetime(d["EndDate"]).dt.strftime("%Y年%m月%d日")))
variant("task_35", "带时间戳 YYYY-MM-DD 00:00:00",
        lambda d: d.assign(EndDate=pd.to_datetime(d["EndDate"]).dt.strftime("%Y-%m-%d %H:%M:%S")))
variant("task_35", "数字带千分位",
        lambda d: d.assign(**{c: d[c].map(lambda v: f"{float(v):,.1f}")
                              for c in ["单位存款/企业存款", "财政性存款"]}))

print("== task_322 数值列（unit=percentage_points, allow_percent_sign=true）==")
variant("task_322", "gold 原样", lambda d: d)
variant("task_322", "加百分号 -1.0%",
        lambda d: d.assign(BenchGRForThisWeek=d["BenchGRForThisWeek"].map(lambda v: f"{v}%")))

print("== task_402 信任公司持股比例（unit=percentage_points）==")
def p_pct(d):
    return d.assign(TrustCompaniesHoldPropA_percent=d["TrustCompaniesHoldPropA_percent"].map(lambda v: f"{v}%"))
def p_frac(d):
    return d.assign(TrustCompaniesHoldPropA_percent=d["TrustCompaniesHoldPropA_percent"].map(lambda v: str(float(v)/100)))
def p_small(d):
    return d.assign(TrustCompaniesHoldPropA_percent=d["TrustCompaniesHoldPropA_percent"].map(lambda v: str(float(v)/10000)))
variant("task_402", "gold 原样 2.3388", lambda d: d)
variant("task_402", "带百分号 2.3388%", p_pct)
variant("task_402", "小数形式 0.023388", p_frac)
variant("task_402", "再小 100 倍 0.00023388", p_small)

print("== 列顺序 / 表头文字 是否计分 ==")
def swap(d):
    return d[list(d.columns)[::-1]]
variant("task_322", "列顺序反转", swap)
def rename(d):
    return d.rename(columns={list(d.columns)[0]: "随便什么表头"})
variant("task_322", "表头改中文", rename)
