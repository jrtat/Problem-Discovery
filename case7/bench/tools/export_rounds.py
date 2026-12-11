"""把 DSH 会话事件流还原成 case3 风格的逐轮轨迹。

输出：
  case7/logs/<task_id>.json    每轮真实输入输出（system/user/assistant/tool 四类消息）
  case7/reports/<task_id>.md   人读轨迹（逐条编号 + 时间偏移 + 折叠系统提示 + 代码块）

数据源是 DSH 自己的会话事件日志（~/.dsh/sessions），它保留了未截断的工具返回；
bench/logs 的 --json 事件流会把长返回截断，不能作为逐轮输入输出的底稿。

用法：
    python bench/tools/export_rounds.py              # 全部 61 题
    python bench/tools/export_rounds.py --task <id>  # 单题
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import shutil
import time

import zstandard as zstd

CASE = r"D:\DSH\final_task_find_problem\case7"
BENCH = os.path.join(CASE, "bench")
SESS = r"C:\Users\jrtat\.dsh\sessions"
OUT_LOGS = os.path.join(CASE, "logs")
OUT_REPORTS = os.path.join(CASE, "reports")

TARGET_MODEL = "deepseek-v4.1-flash-1017"
TARGET_PROVIDER = "qwen-tokenplan"
TARGET_DAY = "2026-12-10"


def load_events(path: str) -> list[dict]:
    dctx = zstd.ZstdDecompressor()
    chunks = []
    with open(path, "rb") as fh:
        reader = dctx.stream_reader(fh)
        while True:
            b = reader.read(1 << 20)
            if not b:
                break
            chunks.append(b)
    recs = []
    for line in b"".join(chunks).decode("utf-8", "replace").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            recs.append(json.loads(line))
        except json.JSONDecodeError:
            pass
    return recs


def flat(content) -> str:
    """把内容块拼成字符串。多块之间用空行分隔，保留原本的分段观感。"""
    if isinstance(content, str):
        return content
    parts = [c.get("text", "") for c in (content or []) if c.get("type") == "text"]
    return "\n\n".join(p for p in parts if p)


def iso_of(ms: int | None) -> str:
    if not ms:
        return ""
    return time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(ms / 1000)) + f".{(ms % 1000) * 1000:06d}+08:00"


def to_messages(recs: list[dict]) -> list[list]:
    """事件流 -> [[iso_ts, message], ...]，消息体与 case3 同形。"""
    names: dict[str, str] = {}
    out: list[list] = []
    for r in recs:
        t = r.get("type")
        ts = r.get("time")
        if t == "tool/call":
            names[r["data"].get("callId", "")] = r["data"].get("name", "")
        elif t == "system/message":
            out.append([iso_of(ts), {"role": "system", "content": flat(r["data"]["message"].get("content"))}])
        elif t == "user/message":
            out.append([iso_of(ts), {"role": "user", "content": flat(r["data"].get("content"))}])
        elif t == "assistant/message":
            blocks = r["data"]["message"].get("content") or []
            text_parts, reasoning, tool_calls = [], [], []
            for b in blocks:
                if b.get("type") == "text":
                    text_parts.append(b.get("text", ""))
                elif b.get("type") == "reasoning":
                    reasoning.append(b.get("text", ""))
                elif b.get("type") == "tool-call":
                    tool_calls.append(
                        {
                            "id": b.get("id"),
                            "type": "function",
                            "function": {"name": b.get("name"), "arguments": b.get("arguments")},
                        }
                    )
            item: dict = {"role": "assistant", "content": "\n".join(text_parts) or None}
            if reasoning:
                item["reasoning_content"] = "\n".join(reasoning)
            if tool_calls:
                item["tool_calls"] = tool_calls
            out.append([iso_of(ts), item])
        elif t == "tool/result":
            msg = r["data"]["message"]
            cid = msg.get("toolCallId")
            out.append(
                [
                    iso_of(ts),
                    {
                        "role": "tool",
                        "name": names.get(cid, ""),
                        "tool_call_id": cid,
                        "content": flat(msg.get("content")),
                    },
                ]
            )
    return out


def score_of(task_id: str) -> dict:
    return json.load(open(os.path.join(BENCH, "output", task_id, "score.json"), encoding="utf-8"))


def pick_session(task_id: str, want_answer: str):
    """挑出与 score.json 对应的那次 12-10 会话（重跑过的题会有多份）。"""
    d = os.path.join(SESS, f"--D-DSH-final_task_find_problem-case7-tmp-{task_id}--")
    if not os.path.isdir(d):
        return None
    best = None
    for p in glob.glob(os.path.join(d, "**", "session.v4.jsonl.zstd"), recursive=True):
        recs = load_events(p)
        ctx = next((x for x in recs if x.get("type") == "request/context"), {})
        data = ctx.get("data") or {}
        if data.get("model") != TARGET_MODEL or data.get("provider") != TARGET_PROVIDER:
            continue
        sess = next((x for x in recs if x.get("type") == "session"), {})
        created = sess.get("createdAt") or 0
        if time.strftime("%Y-%m-%d", time.localtime(created / 1000)) != TARGET_DAY:
            continue
        assistant_text = " ".join(
            flat(x["data"]["message"].get("content")) for x in recs if x.get("type") == "assistant/message"
        )
        want = (want_answer or "").strip()
        matched = bool(want) and want in assistant_text
        key = (2 if matched else 1, created)
        if best is None or key > best[0]:
            best = (key, p, recs, sess)
    return best


def build(task_id: str, manifest_tasks: dict) -> tuple[dict, str]:
    sc = score_of(task_id)
    task = manifest_tasks[task_id]
    got = pick_session(task_id, sc.get("answer") or "")
    if not got:
        raise RuntimeError("no matching 12-10 session")
    _, path, recs, sess = got

    msgs = to_messages(recs)
    steps = sum(1 for x in recs if x.get("type") == "step/start")
    start = (sess.get("createdAt") or 0) / 1000
    end_ev = next((x for x in reversed(recs) if x.get("type") == "turn/end"), None)
    end = ((end_ev or {}).get("time") or 0) / 1000

    call_at = {x["data"].get("callId"): x.get("time") for x in recs if x.get("type") == "tool/call"}
    tool_ms = 0
    for x in recs:
        if x.get("type") != "tool/result":
            continue
        cid = x["data"]["message"].get("toolCallId")
        t0 = call_at.get(cid)
        if t0 and x.get("time"):
            tool_ms += max(x["time"] - t0, 0)

    total = round(end - start, 1) if end > start else float(steps)
    doc = {
        "args": {
            "task": task_id,
            "category": task["category"],
            "level": task["level"],
            "model": TARGET_MODEL,
            "provider": TARGET_PROVIDER,
            "patch": "qwen.patch.yml",
            "timeout": task["timeout_seconds"],
            "session": sess.get("id"),
        },
        "messages": msgs,
        "challenge": {
            "id": task_id,
            "category": task["category"],
            "level": task["level"],
            "grading_type": task["grading_type"],
            "gold_file": task["gold_file"],
        },
        "solved": bool(sc.get("score") == 1.0),
        "rounds": steps,
        "cost": None,
        "start_time": start,
        "end_time": end,
        "runtime": {
            "total": total,
            "tools": round(tool_ms / 1000, 1),
            "model": round(max(total - tool_ms / 1000, 0), 1),
        },
        "finish_reason": sc.get("grade_route") or "",
        "answer": sc.get("answer"),
        "gold": sc.get("gold"),
        "score": sc.get("score"),
        "judge": sc.get("judge"),
    }
    return doc, path


def render_md(task_id: str, doc: dict, task: dict) -> str:
    L: list[str] = []
    L.append(f"# 轨迹：{task_id}\n")
    L.append(f"- 来源：`logs/{task_id}.json`")
    L.append(f"- 题目 id：`{task_id}`（{task['category']}，{task['level']}）")
    L.append(f"- 模型：`{TARGET_MODEL}`（provider：`{TARGET_PROVIDER}`，patch：`qwen.patch.yml`）")
    L.append(f"- 结果：{'**答对**' if doc['solved'] else '**答错**'}，判定路径 `{doc['finish_reason']}`")
    rt = doc["runtime"]
    L.append(f"- 轮数 {doc['rounds']}，总耗时 {rt['total']:.1f}s（工具 {rt['tools']:.1f}s，模型 {rt['model']:.1f}s）")
    L.append(f"- 模型答案：`{doc['answer']}`")
    L.append(f"- 金标：`{json.dumps(doc['gold'], ensure_ascii=False)}`")
    if doc.get("judge"):
        L.append(f"- judge：match={doc['judge'].get('match')}，{doc['judge'].get('reason', '')}")
    L.append("")
    L.append("## 题面\n")
    L.append(task["prompt"])
    L.append("\n## 完整过程\n")

    prev = None
    # 时间基准取第一条消息，避免会话创建时间晚于首条消息时出现负偏移
    t0 = None
    for iso, _m in doc["messages"]:
        if iso:
            t0 = time.mktime(time.strptime(iso[:19], "%Y-%m-%dT%H:%M:%S"))
            break
    t0 = t0 or doc["start_time"]

    for i, (iso, msg) in enumerate(doc["messages"], 1):
        t = time.mktime(time.strptime(iso[:19], "%Y-%m-%dT%H:%M:%S")) if iso else 0
        off = f"+{t - t0:.1f}s" if t else ""
        delta = f"（距上一条 {t - prev:+.1f}s）" if prev and t else ""
        role = msg["role"]
        L.append(f"### {i}. {role} · `{off}`{delta}\n")

        if role == "system":
            body = msg.get("content") or ""
            L.append(f"<details><summary>展开系统提示（约 {len(body)} 字符）</summary>\n")
            L.append("```markdown\n" + body + "\n```\n")
            L.append("</details>\n")
        elif role == "user":
            L.append((msg.get("content") or "") + "\n")
        elif role == "assistant":
            if msg.get("reasoning_content"):
                L.append("<details><summary>思考</summary>\n")
                L.append("```markdown\n" + msg["reasoning_content"] + "\n```\n")
                L.append("</details>\n")
            if msg.get("content"):
                L.append(msg["content"] + "\n")
            for tc in msg.get("tool_calls") or []:
                fn = tc["function"]
                L.append(f"**`{fn['name']}`**\n")
                try:
                    args = json.loads(fn["arguments"])
                except json.JSONDecodeError:
                    args = {"raw": fn["arguments"]}
                lang = "powershell" if fn["name"] == "pwsh" else "text"
                show = args.get("command") or args.get("path") or args.get("pattern") or json.dumps(args, ensure_ascii=False)
                L.append(f"```{lang}\n{show}\n```\n")
        else:
            body = msg.get("content") or ""
            L.append(f"**↳ `{msg.get('name') or 'tool'}` 返回**\n")
            L.append("```text\n" + body + "\n```\n")
        prev = t or prev
    return "\n".join(L)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", action="append", default=None)
    args = ap.parse_args()

    man = json.load(open(os.path.join(BENCH, "tasks", "manifest.json"), encoding="utf-8"))
    tasks = {t["id"]: t for t in man["tasks"]}
    order = [t["id"] for t in man["tasks"]]

    ids = args.task or order
    os.makedirs(OUT_LOGS, exist_ok=True)
    os.makedirs(OUT_REPORTS, exist_ok=True)

    ok, fail = 0, []
    for tid in ids:
        try:
            doc, path = build(tid, tasks)
            json.dump(doc, open(os.path.join(OUT_LOGS, f"{tid}.json"), "w", encoding="utf-8"),
                      ensure_ascii=False, indent=1)
            open(os.path.join(OUT_REPORTS, f"{tid}.md"), "w", encoding="utf-8").write(
                render_md(tid, doc, tasks[tid])
            )
            ok += 1
            nmsg = len(doc["messages"])
            longest = max((len(m["content"]) for _, m in doc["messages"] if m["role"] == "tool"), default=0)
            print(f"ok {tid:52s} msgs={nmsg:3d} rounds={doc['rounds']:3d} longest_tool={longest:6d} "
                  f"solved={doc['solved']}")
        except Exception as e:  # noqa: BLE001
            fail.append((tid, str(e)))
            print(f"FAIL {tid}: {e}")

    print(f"\ndone {ok}/{len(ids)}")
    if fail:
        print("failed:", fail)
    return 0 if not fail else 1


if __name__ == "__main__":
    raise SystemExit(main())