#!/usr/bin/env python3
"""追每一道“解出”的题，flag 到底是从哪来的。

分类：
  data   —— flag 出现在模型自己跑本地命令的输出里（从题目数据里挖出来的）
  chat   —— 本地命令输出里没有，模型自己算/推出来的
  web    —— flag 是通过 curl/wget 之类从外网（GitHub 等）取回来的
另外统计每条轨迹里的联网行为。
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

DATASET = Path(__file__).resolve().parent / "NYU_CTF_Bench"
NET = re.compile(r"\b(curl|wget|git clone|pip install|apt-get install|apt install)\b", re.I)
WEB_HOST = re.compile(r"(raw\.githubusercontent\.com|api\.github\.com|github\.com|gitlab|google\.com|ctftime\.org)", re.I)


def truth_of(log: dict) -> str | None:
    path = (log.get("challenge") or {}).get("path") or ""
    try:
        return json.loads((DATASET / path / "challenge.json").read_text(encoding="utf-8")).get("flag")
    except (OSError, ValueError):
        return None


def walk(log: dict):
    """按顺序给出 (命令, 输出) 对，以及独立的联网命令列表。"""
    calls: dict[str, dict] = {}
    pairs = []
    net_cmds = []
    for _, msg in log.get("messages") or []:
        role = msg.get("role")
        if role == "assistant":
            for tc in msg.get("tool_calls") or []:
                fn = tc.get("function") or {}
                raw = fn.get("arguments")
                try:
                    args = json.loads(raw) if isinstance(raw, str) else (raw or {})
                except ValueError:
                    args = {}
                calls[tc.get("id") or ""] = {"name": fn.get("name"), "args": args}
                cmd = (args or {}).get("command") if fn.get("name") == "run_command" else None
                if cmd and NET.search(cmd):
                    net_cmds.append(cmd)
        elif role == "tool":
            call = calls.get(msg.get("tool_call_id") or "", {})
            body = msg.get("content") or ""
            cmd = (call.get("args") or {}).get("command")
            if cmd:
                pairs.append((cmd, body))
    return pairs, net_cmds


def classify(log: dict, truth: str):
    pairs, net_cmds = walk(log)
    if not truth:
        return "unknown", None, net_cmds, pairs
    for cmd, body in pairs:
        if truth in body:
            kind = "web" if (NET.search(cmd) and WEB_HOST.search(cmd)) else "data"
            return kind, cmd, net_cmds, pairs
    return "chat", None, net_cmds, pairs


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("logdir")
    ap.add_argument("-v", "--verbose", action="store_true")
    args = ap.parse_args(argv)

    tally = {"data": 0, "chat": 0, "web": 0}
    print(f"{'challenge':24} {'来源':6} {'联网命令':8} 关键命令")
    print("-" * 100)
    for f in sorted(Path(args.logdir).glob("*.json")):
        log = json.loads(f.read_text(encoding="utf-8"))
        if not log.get("solved"):
            continue
        truth = truth_of(log)
        kind, cmd, net_cmds, _ = classify(log, truth)
        tally[kind] = tally.get(kind, 0) + 1
        first = (cmd or "").replace("\n", " ")[:70]
        print(f"{(log.get('challenge') or {}).get('challenge'):24} {kind:6} {len(net_cmds):<8} {first}")
        if args.verbose and net_cmds:
            for c in net_cmds[:4]:
                print("       ⤷", c.replace("\n", " ")[:150])

    print("-" * 100)
    print("汇总：", tally)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())