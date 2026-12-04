#!/usr/bin/env python3
"""汇总一目录下的轨迹日志：每题解出与否、轮数、耗时、工具调用数、flag 提交次数。"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def stats(log: dict) -> dict:
    msgs = [m for _, m in [(t, m) for t, m in log.get("messages") or [] if isinstance(m, dict)]]
    tool_calls = 0
    flags = 0
    for msg in msgs:
        if msg.get("role") == "assistant":
            tool_calls += len(msg.get("tool_calls") or [])
        if msg.get("role") == "tool" and msg.get("name") == "check_flag":
            flags += 1
    rt = log.get("runtime") or {}
    return {
        "id": (log.get("challenge") or {}).get("challenge") or "?",
        "solved": bool(log.get("solved")),
        "rounds": log.get("rounds"),
        "finish": log.get("finish_reason"),
        "tool_calls": tool_calls,
        "flag_attempts": flags,
        "seconds": round(float(rt.get("total") or 0), 1),
        "model_s": round(float(rt.get("model") or 0), 1),
        "tools_s": round(float(rt.get("tools") or 0), 1),
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="汇总轨迹日志")
    ap.add_argument("logdir")
    ap.add_argument("--csv", default=None)
    args = ap.parse_args(argv)

    rows = [stats(load(p)) for p in sorted(Path(args.logdir).glob("*.json"))]
    if not rows:
        print("没有日志")
        return 1

    head = f"{'challenge':34} {'solved':7} {'rounds':6} {'tools':6} {'flag':5} {'secs':>7}"
    print(head)
    print("-" * len(head))
    for r in rows:
        print(
            f"{r['id']:34} {'YES' if r['solved'] else 'no':7} {str(r['rounds']):6} "
            f"{r['tool_calls']:6} {r['flag_attempts']:5} {r['seconds']:7.1f}"
        )
    total = len(rows)
    solved = sum(r["solved"] for r in rows)
    print("-" * len(head))
    print(f"共 {total} 题，解出 {solved} 题（{solved / total:.0%}）；"
          f"总耗时 {sum(r['seconds'] for r in rows) / 60:.1f} 分钟")

    if args.csv:
        keys = list(rows[0])
        lines = [",".join(keys)] + [",".join(str(r[k]) for k in keys) for r in rows]
        Path(args.csv).write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"已写 {args.csv}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())