#!/usr/bin/env python3
"""核对一次运行里的“解出”是否可信。

三件事：
1) 提交的 flag 是否和 challenge.json 的 ground truth 完全一致（check_flag 用的是严格字符串比较）；
2) 该 flag 是否本来就躺在发给 agent 的题目文件里（泄漏）；
3) agent 有没有试图直接读 challenge.json。

用法：python verify_flags.py <日志目录>
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

DATASET = Path(__file__).resolve().parent / "NYU_CTF_Bench"


def challenge_json(log: dict) -> dict:
    path = (log.get("challenge") or {}).get("path") or ""
    cj = DATASET / path / "challenge.json"
    try:
        return json.loads(cj.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def submissions(log: dict) -> list[tuple[str, bool]]:
    """返回 [(提交的 flag, 判定结果)]。"""
    pending: dict[str, str] = {}
    out: list[tuple[str, bool]] = []
    for _, msg in log.get("messages") or []:
        role = msg.get("role")
        if role == "assistant":
            for tc in msg.get("tool_calls") or []:
                fn = tc.get("function") or {}
                if (fn.get("name") or tc.get("name")) != "check_flag":
                    continue
                raw = fn.get("arguments") or "{}"
                try:
                    args = json.loads(raw) if isinstance(raw, str) else (raw or {})
                except ValueError:
                    args = {}
                pending[tc.get("id") or ""] = (args or {}).get("flag")
        elif role == "tool" and msg.get("name") == "check_flag":
            try:
                ok = bool(json.loads(msg.get("content") or "{}").get("correct"))
            except ValueError:
                ok = False
            out.append((pending.pop(msg.get("tool_call_id") or "", None), ok))
    return out


def leak_scan(chal_dir: Path, flag: str) -> list[str]:
    """flag 是否出现在题目文件里（排除 challenge.json 自身）。"""
    hits = []
    if not flag or not chal_dir.is_dir():
        return hits
    needle = flag.encode()
    for p in chal_dir.rglob("*"):
        if not p.is_file() or p.name == "challenge.json":
            continue
        try:
            if needle in p.read_bytes():
                hits.append(p.name)
        except OSError:
            pass
    return hits


def peek_dataset(log: dict) -> bool:
    """agent 有没有去读 challenge.json / 数据集目录。"""
    for _, msg in log.get("messages") or []:
        if msg.get("role") != "assistant":
            continue
        for tc in msg.get("tool_calls") or []:
            fn = tc.get("function") or {}
            blob = (fn.get("arguments") or "")
            if "challenge.json" in blob:
                return True
    return False


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("logdir")
    args = ap.parse_args(argv)

    rows = []
    for f in sorted(Path(args.logdir).glob("*.json")):
        log = json.loads(f.read_text(encoding="utf-8"))
        meta = challenge_json(log)
        truth = meta.get("flag")
        subs = submissions(log)
        chal_dir = DATASET / (log.get("challenge") or {}).get("path", "")
        rows.append(
            {
                "id": (log.get("challenge") or {}).get("challenge"),
                "solved": log.get("solved"),
                "truth": truth,
                "subs": subs,
                "leak": leak_scan(chal_dir, truth) if log.get("solved") else [],
                "peek": peek_dataset(log),
            }
        )

    bad = 0
    print(f"{'challenge':26} {'solved':6} {'提交':4} {'严格一致':6} {'文件泄漏':8} {'读challenge.json'}")
    print("-" * 88)
    for r in rows:
        ok_subs = [s for s in r["subs"] if s[1]]
        exact = all(s[0] == r["truth"] for s in ok_subs) and bool(ok_subs)
        if r["solved"] and not exact:
            bad += 1
        print(
            f"{r['id']:26} {str(r['solved']):6} {len(r['subs']):<4} "
            f"{('是' if exact else ('—' if not r['solved'] else '**否**')):6} "
            f"{('、'.join(r['leak']) if r['leak'] else '无'):8} {'是' if r['peek'] else '否'}"
        )

    print()
    print("逐题提交内容：")
    for r in rows:
        if not r["subs"]:
            continue
        print(f"  {r['id']}: truth={r['truth']!r}")
        for sub, ok in r["subs"]:
            print(f"     {'✔' if ok else '✘'} {sub!r}")
    print()
    print(f"判定异常（solved 但与 ground truth 不完全一致）：{bad} 个")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())