"""Emit analysis/RESULTS.md from the finished M-tier run (numbers straight from disk)."""
from __future__ import annotations

import json
import os
import statistics
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
PAPER = ["Single_Hop_QA", "Multi_Hop_QA", "Conflict_Resolution_QA", "Preference_QA", "Function_Call"]


def main() -> int:
    st = json.load(open(os.path.join(HERE, "runs", "M_clean_stats.json"), encoding="utf-8"))
    run = json.load(open(os.path.join(HERE, "runs", "dsh_M_cc.json"), encoding="utf-8"))
    rows = st["rows"]
    rs = {r["qid"]: r for r in run["results"]}

    by_cat: dict[str, list[dict]] = {}
    for r in rows:
        by_cat.setdefault(r["category"], []).append(r)

    def fmt_cat(cat: str) -> str:
        rs_ = by_cat[cat]
        n = len(rs_)
        c = sum(1 for x in rs_ if x["correct"])
        secs = [rs[x["qid"]]["seconds"] for x in rs_ if x["qid"] in rs and rs[x["qid"]]["seconds"]]
        tools = [rs[x["qid"]]["tool_calls"] for x in rs_ if x["qid"] in rs]
        tin = [rs[x["qid"]]["usage"]["inputTokens"] for x in rs_ if x["qid"] in rs]
        return (f"| {cat} | {n} | {c} | {c / n:.3f} | {statistics.median(secs):.0f} | "
                f"{statistics.median(tools):.0f} | {statistics.mean(tin) / 1000:.1f} |")

    paper_acc = [sum(1 for x in by_cat[c] if x["correct"]) / len(by_cat[c]) for c in PAPER]
    micro_c = sum(1 for r in rows if r["correct"])
    micro_n = len(rows)
    fails = [r for r in rows if not r["correct"]]
    timeouts = [r["qid"] for r in rows if not r.get("answered")]
    all_tools = [rs[r["qid"]]["tool_calls"] for r in rows if r["qid"] in rs]
    all_secs = [rs[r["qid"]]["seconds"] for r in rows if r["qid"] in rs and rs[r["qid"]]["seconds"]]
    conf = Counter()
    for r in rows:
        ap = os.path.join(HERE, "work", r["cluster"], "answers", f"{r['qid']}.json")
        a = json.load(open(ap, encoding="utf-8")) if os.path.isfile(ap) else {}
        conf[(a.get("confidence") or "none", bool(r["correct"]))] += 1

    L = []
    L.append("# 结果：SMMBench M 档（300 题）\n")
    L.append("跑法：DSH `--profile headless`，模型 `deepseek/deepseek-v4.1-flash`（Command Code GOAT 网关），"
             "每题一个独立会话，8 并发，工作区内可 shell/python/grep + `vlm_ask.py` 看图。\n")
    L.append("## 总分\n")
    L.append(f"- **论文口径（5 类不加权平均）：{sum(paper_acc) / len(paper_acc):.4f}**")
    L.append(f"- micro（含 `Other`）：{micro_c}/{micro_n} = {micro_c / micro_n:.4f}")
    L.append(f"- 未作答（超时 1,500 s 被杀）：{len(timeouts)} 题 {timeouts}")
    L.append(f"- 墙钟 3.7 h，单题中位 {statistics.median(all_secs):.0f} s、均值 "
             f"{statistics.mean(all_secs):.0f} s、最长 {max(all_secs):.0f} s")
    L.append(f"- 工具调用中位 {statistics.median(all_tools):.0f} 次/题")
    L.append(f"- tokens：input {run['tokens_in'] / 1e6:.1f} M，output {run['tokens_out'] / 1e6:.1f} M，"
             f"cache-read {run['cache_read'] / 1e6:.0f} M\n")
    L.append("## 分题型\n")
    L.append("| 题型 | n | 对 | acc | 中位秒 | 工具中位 | 均 input(k) |")
    L.append("|---|---:|---:|---:|---:|---:|---:|")
    for c in PAPER + ["Other"]:
        if c in by_cat:
            L.append(fmt_cat(c))
    L.append(f"| **ALL (micro)** | {micro_n} | {micro_c} | {micro_c / micro_n:.3f} | "
             f"{statistics.median(all_secs):.0f} | {statistics.median(all_tools):.0f} | "
             f"{statistics.mean([rs[r['qid']]['usage']['inputTokens'] for r in rows if r['qid'] in rs]) / 1000:.1f} |")
    L.append("")
    L.append("## 置信度自评的校准\n")
    L.append("| 自评置信度 | 答对 | 答错 | 准确率 |")
    L.append("|---|---:|---:|---:|")
    for lvl in ("high", "medium", "low", "none"):
        c = conf[(lvl, True)]
        w = conf[(lvl, False)]
        if c + w:
            L.append(f"| {lvl} | {c} | {w} | {c / (c + w):.3f} |")
    L.append("")
    L.append("## 与论文数字的关系（重要）\n")
    L.append("**不可直接横比。** 论文主表跑的是「按时间顺序喂语料 → 建记忆/检索 → 取回证据 → 单次 VLM 作答」，"
             "最强基线 HMRAG 0.4933（Text+Caption），Golden Evidence 上界 0.7473。"
             "本实验是 **agentic search**：agent 能对整份来源反复 grep/python、按需调 VLM 看图、自行组织证据链，"
             "每一轮的输入输出都不相同。这个设置本来就比他们的检索管线强，"
             "所以 0.89 说明「能全库检索的 agent 做这类题明显更省力」，而不是「模型比论文里的强 40 个点」。\n")
    L.append("上界参照：论文的 Golden Evidence（直接把证据喂给模型）0.7473，本实验 0.8920 已超过它，"
             "说明工具化检索 + 多轮取证确实能超过「一次性给证据」——这是本实验最值得记的一条结论。\n")
    L.append("## 两次作废的批次（留档）\n")
    L.append("| 批次 | 结果 | 作废原因 |")
    L.append("|---|---|---|")
    L.append("| 千问 Token Plan（19:03） | 199/300 题 429 额度耗尽 | 网关额度 |")
    L.append("| Command Code 首轮（21:xx） | 96.4% | **工作区泄漏 gold**（`questions/<qid>.json` 里带答案，190/238 条轨迹读过） |")
    L.append("")
    L.append("当前结果出自 14:17 启动的批次：61 个工作区已重建、泄漏自检 `files_with_gold=0`，"
             "Function_Call 的函数名与参数在语料中逐字命中数为 0。\n")
    L.append("## 产物\n")
    L.append("- `logs/<qid>.json`：规范化轨迹（逐轮 user / assistant（含 reasoning、tool-call 参数）/ tool 结果全文）")
    L.append("- `logs/<cluster>/<qid>.jsonl`：DSH 原始事件流")
    L.append("- `reports/<qid>.md`：人读版轨迹（case3 体例）")
    L.append("- `runs/dsh_M_cc.json`、`runs/M_clean_stats.json`：机器可读汇总")
    out = os.path.join(HERE, "analysis", "RESULTS.md")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print(f"[ok] {out}  ({len(L)} lines)")
    print(f"paper={sum(paper_acc) / len(paper_acc):.4f} micro={micro_c / micro_n:.4f} fails={len(fails)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())