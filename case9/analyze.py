#!/usr/bin/env python
"""Summarise one KC-Bench sampling tier.

  python analyze.py --tier M

Reads tier_<Tier>.json, the three simulations files and usage_<Tier>.jsonl,
then writes results_<Tier>.md and prints the same summary.
"""
from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

from sample_tasks import STRAT, load

ROOT = Path(__file__).resolve().parent
SIM = ROOT / "KC-Bench" / "data" / "KC-Bench" / "simulations"
DOMAINS = ("region", "retail", "personalAssistant")


def stratum_map() -> dict[str, dict[str, str]]:
    out = {}
    for domain in DOMAINS:
        out[domain] = {t["id"]: STRAT[domain](t) for t in load(domain)}
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tier", default="M")
    args = ap.parse_args()
    tier = args.tier

    sims: dict[str, list[dict]] = {}
    for domain in DOMAINS:
        path = SIM / f"tier_{tier}_{domain}.json"
        sims[domain] = json.loads(path.read_text(encoding="utf-8"))["simulations"] if path.exists() else []

    smap = stratum_map()
    lines: list[str] = []
    lines.append(f"# KC-Bench 结果汇总（档位 {tier}）\n")
    lines.append(f"模型：agent/user = deepseek-v4.1-flash，裁判 = qwen3.8-max；temperature 0，max_steps 30，seed 300\n")

    total_n = total_ok = 0
    total_dur = 0.0
    lines.append("## 分域结果\n")
    lines.append("| 域 | 题数 | 成功 | 成功率 | 平均时长 | 最长 | 平均消息数 | 终止原因 |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---|")
    for domain in DOMAINS:
        runs = sims[domain]
        if not runs:
            lines.append(f"| {domain} | 0 | - | - | - | - | - | 未运行 |")
            continue
        n = len(runs)
        ok = sum(1 for r in runs if (r.get("reward_info") or {}).get("reward") == 1.0)
        durs = [r.get("duration") or 0.0 for r in runs]
        msgs = [len(r.get("messages") or []) for r in runs]
        terms = Counter(r.get("termination_reason") for r in runs)
        total_n += n
        total_ok += ok
        total_dur += sum(durs)
        lines.append(
            f"| {domain} | {n} | {ok} | {ok / n:.1%} | {sum(durs) / n:.1f}s | {max(durs):.1f}s | "
            f"{sum(msgs) / n:.1f} | {', '.join(f'{k}×{v}' for k, v in terms.items())} |"
        )
    if total_n:
        lines.append(f"| **合计** | {total_n} | {total_ok} | **{total_ok / total_n:.1%}** | {total_dur / total_n:.1f}s | - | - | - |")

    lines.append("\n## 按分层维度\n")
    lines.append("| 域 | 分层 | 题数 | 成功 | 成功率 |")
    lines.append("|---|---|---:|---:|---:|")
    for domain in DOMAINS:
        agg: dict[str, list[int]] = defaultdict(list)
        for r in sims[domain]:
            st = smap[domain].get(r.get("task_id"), "?")
            agg[st].append(1 if (r.get("reward_info") or {}).get("reward") == 1.0 else 0)
        for st, vals in sorted(agg.items()):
            lines.append(f"| {domain} | {st} | {len(vals)} | {sum(vals)} | {sum(vals) / len(vals):.1%} |")

    usage_path = ROOT / f"usage_{tier}.jsonl"
    if usage_path.exists():
        rows = [json.loads(l) for l in usage_path.read_text(encoding="utf-8").splitlines() if l.strip()]
        pin = sum(r["usage"]["prompt_tokens"] for r in rows)
        pout = sum(r["usage"]["completion_tokens"] for r in rows)
        lines.append("\n## token 用量（实测）\n")
        lines.append("| 项 | 数值 |")
        lines.append("|---|---:|")
        lines.append(f"| LLM 调用次数 | {len(rows)} |")
        lines.append(f"| prompt tokens | {pin:,} |")
        lines.append(f"| completion tokens | {pout:,} |")
        lines.append(f"| 合计 | {pin + pout:,} |")
        if total_n:
            lines.append(f"| 每题平均 | {(pin + pout) // total_n:,} |")

    failed = [
        (d, r) for d in DOMAINS for r in sims[d]
        if (r.get("reward_info") or {}).get("reward") != 1.0
    ]
    if failed:
        lines.append("\n## 失败样本（前 15 条）\n")
        lines.append("| 域 | 题号 | 分层 | 终止 | 裁判理由（截断） |")
        lines.append("|---|---|---|---|---|")
        for d, r in failed[:15]:
            ri = r.get("reward_info") or {}
            checks = ri.get("nl_assertions") or []
            why = ""
            if checks:
                why = str(checks[0].get("justification") or checks[0].get("reason") or "")[:160].replace("|", "/")
            lines.append(
                f"| {d} | {r.get('task_id')} | {smap[d].get(r.get('task_id'), '?')} | "
                f"{r.get('termination_reason')} | {why} |"
            )

    out = ROOT / f"results_{tier}.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\nwritten: {out}")


if __name__ == "__main__":
    main()