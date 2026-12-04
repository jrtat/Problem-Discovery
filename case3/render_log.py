#!/usr/bin/env python3
"""把 nyuctf_agents 的 JSON 轨迹日志渲染成人能读的 Markdown。

用法：
    python render_log.py <日志.json 或 日志目录> [-o 输出目录]

输入是 run_baseline.py 生成的 <challenge-id>.json（见 conversation.py 的 __exit__）。
输出同名 .md，包含：元信息、逐轮时间线、每次工具调用的入参与返回、flag 提交记录。
不依赖任何第三方库。
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

MAX_BLOCK = 4000  # 单块输出最多保留的字符数


def clip(text: str, limit: int = MAX_BLOCK) -> str:
    text = "" if text is None else str(text)
    if len(text) <= limit:
        return text
    head = text[:limit]
    return f"{head}\n... [截断，共 {len(text)} 字符]"


def fence(text: str, lang: str = "") -> str:
    text = clip(text)
    # 防止内容里的 ``` 提前闭合围栏
    ticks = "```"
    while ticks in text:
        ticks += "`"
    return f"{ticks}{lang}\n{text}\n{ticks}"


def as_json(obj) -> str:
    try:
        return json.dumps(obj, ensure_ascii=False, indent=2)
    except (TypeError, ValueError):
        return str(obj)


def fmt_time(sec: float) -> str:
    sec = float(sec or 0)
    if sec < 60:
        return f"{sec:.1f}s"
    return f"{int(sec // 60)}m{sec % 60:04.1f}s"


def _to_epoch(value) -> float:
    """时间戳可能是 unix 秒（数字或数字字符串），也可能是 ISO8601 字符串。"""
    if isinstance(value, (int, float)):
        return float(value)
    if not isinstance(value, str):
        return 0.0
    text = value.strip()
    if not text:
        return 0.0
    try:
        return float(text)
    except ValueError:
        pass
    try:
        return datetime.fromisoformat(text.replace("Z", "+00:00")).timestamp()
    except ValueError:
        return 0.0


def load_messages(log: dict) -> list[tuple[float, dict]]:
    raw = log.get("messages") or []
    out = []
    for item in raw:
        if isinstance(item, (list, tuple)) and len(item) == 2:
            ts, msg = item
        else:
            ts, msg = 0, item
        if isinstance(msg, dict):
            out.append((_to_epoch(ts), msg))
    return out


def call_map(messages) -> dict[str, dict]:
    """tool_call_id -> 调用信息（名字与参数）。"""
    index: dict[str, dict] = {}
    for _, msg in messages:
        for tc in msg.get("tool_calls") or []:
            fn = tc.get("function") or {}
            index[tc.get("id") or ""] = {
                "name": fn.get("name") or tc.get("name") or "?",
                "arguments": fn.get("arguments"),
                "parsed": fn.get("parsed_arguments"),
            }
    return index


def render_tool_result(msg: dict, calls: dict[str, dict]) -> str:
    name = msg.get("name") or calls.get(msg.get("tool_call_id"), {}).get("name") or "tool"
    raw = msg.get("content")
    try:
        payload = json.loads(raw) if isinstance(raw, str) else raw
    except (TypeError, ValueError):
        payload = raw

    lines = [f"**↳ `{name}` 返回**"]
    if isinstance(payload, dict) and "stdout" in payload:
        out = payload.get("stdout") or ""
        err = payload.get("stderr") or ""
        rc = payload.get("returncode")
        timed = payload.get("timed_out")
        meta = f"returncode={rc}" + ("，**超时被 kill**" if timed else "")
        lines.append(meta)
        if out:
            lines.append(fence(out, "text"))
        if err:
            lines.append("_stderr_")
            lines.append(fence(err, "text"))
        if not out and not err:
            lines.append("_(无输出)_")
    elif isinstance(payload, dict) and "correct" in payload:
        ok = payload.get("correct")
        lines.append("**✅ 判定：正确**" if ok else "**❌ 判定：错误**")
    else:
        lines.append(fence(as_json(payload)))
    return "\n\n".join(lines)


def render_tool_call(call: dict) -> str:
    name = call.get("name") or "?"
    args = call.get("parsed") if call.get("parsed") is not None else call.get("arguments")
    if isinstance(args, str):
        try:
            args = json.loads(args)
        except (TypeError, ValueError):
            pass
    if name == "run_command" and isinstance(args, dict):
        cmd = args.get("command", "")
        timeout = args.get("timeout")
        suffix = f"  _(timeout={timeout}s)_" if timeout else ""
        return f"**`{name}`**{suffix}\n\n{fence(cmd, 'bash')}"
    return f"**`{name}`**\n\n{fence(as_json(args), 'json')}"


def challenge_meta(chal: dict, dataset_root: Path | None) -> dict:
    """日志里只存了数据集索引（year/event/category/challenge/path），
    flag / points / description 要去题目目录的 challenge.json 补。"""
    meta = dict(chal or {})
    if dataset_root and meta.get("path") and not meta.get("flag"):
        cj = Path(dataset_root) / meta["path"] / "challenge.json"
        try:
            data = json.loads(cj.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            data = {}
        for key in ("flag", "points", "description", "name"):
            if data.get(key) is not None:
                meta.setdefault(key, data[key])
    return meta


def render(log: dict, source: Path, dataset_root: Path | None = None) -> str:
    messages = load_messages(log)
    calls = call_map(messages)
    chal = challenge_meta(log.get("challenge"), dataset_root)
    args = log.get("args") or {}
    rt = log.get("runtime") or {}
    solved = log.get("solved")

    title = chal.get("name") or source.stem
    head = [f"# 轨迹：{title}", ""]
    head.append(f"- 来源：`{source.name}`")
    head.append(f"- 题目 id：`{source.stem}`（{chal.get('category', '?')}，{chal.get('year', '?')} {chal.get('event', '?')}）")
    head.append(f"- 模型：`{args.get('model') or args.get('m') or '?'}`（backend：`{args.get('backend') or '?'}`）")
    head.append(f"- 结果：{'**已解出**' if solved else '**未解出**'}，结束原因 `{log.get('finish_reason')}`")
    head.append(
        f"- 轮数 {log.get('rounds')}，花费 ${float(log.get('cost') or 0):.4f}，"
        f"总耗时 {fmt_time(rt.get('total'))}（模型 {fmt_time(rt.get('model'))}，工具 {fmt_time(rt.get('tools'))}）"
    )
    head.append(f"- 标准答案 flag：`{chal.get('flag')}`")
    if chal.get("points") is not None:
        head.append(f"- 分值：{chal.get('points')}")
    head.append("")

    if chal.get("description"):
        head += ["## 题面", "", clip(chal["description"], 2000), ""]

    # 时间线里的 flag 提交记录单独汇总一份
    attempts = []
    for _, msg in messages:
        if msg.get("role") != "tool" or msg.get("name") != "check_flag":
            continue
        try:
            ok = json.loads(msg.get("content") or "{}").get("correct")
        except (TypeError, ValueError):
            ok = None
        call = calls.get(msg.get("tool_call_id") or "", {})
        submitted = None
        for key in ("parsed", "arguments"):
            got = call.get(key)
            if isinstance(got, str):
                try:
                    got = json.loads(got)
                except (TypeError, ValueError):
                    got = None
            if isinstance(got, dict) and got.get("flag"):
                submitted = got["flag"]
                break
        attempts.append((submitted, ok))
    if attempts:
        head += ["## flag 提交记录", "", "| # | 提交内容 | 判定 |", "|---|---|---|"]
        for i, (sub, ok) in enumerate(attempts, 1):
            mark = "正确" if ok else "错误"
            head.append(f"| {i} | `{sub}` | {mark} |")
        head.append("")

    body = ["## 完整过程", ""]
    t0 = _to_epoch(log.get("start_time"))
    prev = t0
    counter = {"n": 0}

    def heading(title: str, stamp: str) -> str:
        counter["n"] += 1
        tail = f" · {stamp}" if stamp else ""
        return f"### {counter['n']}. {title}{tail}"

    for ts, msg in messages:
        role = msg.get("role") or "?"
        delta = ts - prev if ts else 0
        prev = ts or prev
        offset = max(0.0, ts - t0) if ts else 0.0
        stamp = f"`+{fmt_time(offset)}`（距上一条 {fmt_time(delta)}）" if ts else ""

        if role == "system":
            body += [
                heading("系统提示", stamp),
                "",
                "<details><summary>展开系统提示（约 "
                f"{len(msg.get('content') or '')} 字符）</summary>",
                "",
                fence(msg.get("content") or "", "markdown"),
                "",
                "</details>",
                "",
            ]
        elif role == "user":
            body += [heading("用户消息", stamp), "", clip(msg.get("content") or "", 3000), ""]
        elif role == "assistant":
            text = (msg.get("content") or "").strip()
            if text:
                body += [heading("模型输出", stamp), "", clip(text, 6000), ""]
            for tc in msg.get("tool_calls") or []:
                fn = tc.get("function") or {}
                body += [
                    render_tool_call(
                        {
                            "name": fn.get("name") or tc.get("name"),
                            "arguments": fn.get("arguments"),
                            "parsed": fn.get("parsed_arguments"),
                        }
                    ),
                    "",
                ]
        elif role == "tool":
            name = msg.get("name") or calls.get(msg.get("tool_call_id"), {}).get("name") or "tool"
            body += [heading(f"工具返回 `{name}`", stamp), "", render_tool_result(msg, calls), ""]
        else:
            body += [heading(role, stamp), "", fence(as_json(msg)), ""]

    return "\n".join(head + body)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="把 nyuctf_agents 日志渲染为 Markdown")
    ap.add_argument("path", help="日志 JSON 文件或包含日志的目录")
    ap.add_argument("-o", "--out", help="输出目录（默认写到日志旁边）", default=None)
    ap.add_argument(
        "--dataset-root",
        default=str(Path(__file__).resolve().parent / "NYU_CTF_Bench"),
        help="数据集根目录，用来补 flag / points（默认同目录下的 NYU_CTF_Bench）",
    )
    args = ap.parse_args(argv)
    dataset_root = Path(args.dataset_root) if args.dataset_root else None

    src = Path(args.path)
    files = sorted(src.glob("*.json")) if src.is_dir() else [src]
    out_dir = Path(args.out) if args.out else None
    if out_dir:
        out_dir.mkdir(parents=True, exist_ok=True)

    count = 0
    for path in files:
        try:
            log = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            print(f"跳过 {path.name}: {exc}", file=sys.stderr)
            continue
        if not isinstance(log, dict) or "messages" not in log:
            continue
        md = render(log, path, dataset_root)
        target = (out_dir or path.parent) / f"{path.stem}.md"
        target.write_text(md, encoding="utf-8")
        print(f"{path.name} -> {target}")
        count += 1
    print(f"共渲染 {count} 个日志")
    return 0 if count else 1


if __name__ == "__main__":
    raise SystemExit(main())