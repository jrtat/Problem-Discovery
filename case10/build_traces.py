"""Render DSH session records into case3-style logs/ and reports/.

For every `logs/<cluster>/<qid>.jsonl` (the `--json` event stream written by
run_dsh.py) this script finds the matching persisted Session
(`dsh_home/sessions/**/session-<id>/session.v4.jsonl.zstd`), which holds the
canonical per-round messages:

  user/message      – the exact text the agent received
  assistant/message – the exact model output (reasoning + tool-call parts)
  tool/result       – the exact tool output (full text)

It writes
  logs/<qid>.json    – one trajectory record (case3 shape: args/messages/rounds/cost/runtime)
  reports/<qid>.md   – a human-readable trajectory (case3 style, collapsible sections)

Usage:
  python build_traces.py                 # every qid found under logs/
  python build_traces.py --only cluster_42_003
  python build_traces.py --limit 5
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import time
from collections import defaultdict

import zstandard as zstd

HERE = os.path.dirname(os.path.abspath(__file__))
LOGS = os.path.join(HERE, "logs")
REPORTS = os.path.join(HERE, "reports")
SESS = os.path.join(HERE, "dsh_home", "sessions")

try:
    import fc_eval
except Exception:  # pragma: no cover
    fc_eval = None


def session_index() -> dict[str, str]:
    """sessionId -> path of the persisted session file."""
    out = {}
    for p in glob.glob(os.path.join(SESS, "**", "session.v4.jsonl.zstd"), recursive=True):
        sid = os.path.basename(os.path.dirname(p))
        if sid.startswith("session-"):
            out[sid] = p
    return out


def read_session(path: str) -> list[dict]:
    d = zstd.ZstdDecompressor()
    with open(path, "rb") as f:
        data = d.stream_reader(f).read()
    events = []
    for line in data.decode("utf-8", "replace").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return events


def text_of(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(text_of(c.get("text") if isinstance(c, dict) else c) for c in content)
    if isinstance(content, dict):
        return content.get("text") or json.dumps(content, ensure_ascii=False)
    return str(content)


def collect_rounds(events: list[dict]) -> list[dict]:
    """Linearise a session into rounds: user msgs, assistant steps, tool results."""
    rounds: list[dict] = []
    t0 = None
    for e in events:
        t = e.get("type")
        if t0 is None and e.get("time"):
            t0 = e["time"]
        data = e.get("data") or {}
        if t == "user/message":
            rounds.append({"kind": "user", "time": e.get("time"),
                           "text": text_of(data.get("content"))})
        elif t == "assistant/message":
            msg = data.get("message") or {}
            parts = []
            for part in msg.get("content") or []:
                pt = part.get("type")
                if pt == "reasoning":
                    parts.append({"type": "reasoning", "text": part.get("text", "")})
                elif pt == "text":
                    parts.append({"type": "text", "text": part.get("text", "")})
                elif pt == "tool-call":
                    args = part.get("arguments")
                    if isinstance(args, str):
                        try:
                            args = json.loads(args)
                        except json.JSONDecodeError:
                            pass
                    parts.append({"type": "tool_call", "id": part.get("id"),
                                  "name": part.get("name"), "arguments": args})
            src = msg.get("source") or {}
            rounds.append({"kind": "assistant", "time": e.get("time"),
                           "turn": data.get("turn"), "step": data.get("step"),
                           "model": src.get("model"), "provider": src.get("provider"),
                           "parts": parts})
        elif t == "tool/result":
            msg = data.get("message") or {}
            rounds.append({"kind": "tool", "time": e.get("time"),
                           "call_id": msg.get("toolCallId"),
                           "text": text_of(msg.get("content"))})
    return rounds, t0


def esc(text: str) -> str:
    return (text or "").replace("```", "ˋˋˋ")


CAP_TOOL = 4000
CAP_REASONING = 6000


def capped(text: str, cap: int, qid: str, what: str) -> str:
    """Keep the report readable: full text stays in logs/<qid>.json."""
    if len(text) <= cap:
        return text
    return (text[:cap] +
            f"\n\n…（此处截断，共 {len(text)} 字符；完整{what}见 logs/{qid}.json）")


def render_md(rec: dict, items: list[dict], t0: int | None) -> str:
    gold = rec.get("gold") or {}
    q = rec.get("question") or {}
    L = []
    L.append(f"# 轨迹：{rec['qid']}\n")
    L.append(f"- 来源：`logs/{rec['qid']}.json`")
    L.append(f"- 题目：`{rec['cluster']}` #{rec['index']}（{rec['category']}，domain `{q.get('domain')}`）")
    L.append(f"- 模型：`{rec.get('model')}`（provider `{rec.get('provider')}`）")
    verdict = "**答对**" if rec.get("correct") else ("**答错**" if rec.get("scored") else "**未判分**")
    if rec.get("category") == "Function_Call":
        pred_txt = json.dumps(rec.get("predicted_calls"), ensure_ascii=False)[:400]
        gold_txt = json.dumps(gold.get("answer"), ensure_ascii=False)[:400]
        L.append(f"- 结果：{verdict}　预测 {pred_txt} / 标准 {gold_txt}")
    else:
        L.append(f"- 结果：{verdict}　预测 `{rec.get('predicted')}` / 标准 `{gold.get('letter')}`")
    L.append(f"- 规模：{rec['rounds']} 轮、{rec['tool_calls']} 次工具调用、耗时 {rec['runtime']:.1f}s")
    L.append(f"- tokens：input {rec['usage']['inputTokens']} / output {rec['usage']['outputTokens']} "
             f"/ cache-read {rec['usage']['cacheReadTokens']}")
    L.append("")
    L.append("## 题目\n")
    L.append(f"> {q.get('question')}\n")
    if rec.get("options"):
        L.append("| 选项 | 内容 |")
        L.append("|---|---|")
        for i, o in enumerate(rec["options"]):
            mark = " ✅" if "ABCD"[i] == gold.get("letter") else ""
            L.append(f"| ({'ABCD'[i]}){mark} | {o} |")
        L.append("")
    L.append("## 最终作答\n")
    L.append("```json")
    L.append(json.dumps(rec.get("answer") or {}, ensure_ascii=False, indent=1))
    L.append("```\n")
    L.append("## 完整过程\n")

    step_no = 0
    last_t = t0
    for item in items:
        step_no += 1
        dt = (item.get("time") - last_t) / 1000 if (item.get("time") and last_t) else 0
        last_t = item.get("time") or last_t
        if item["kind"] == "user":
            L.append(f"### {step_no}. 用户消息 · `+{dt:.1f}s`\n")
            body = item["text"]
            L.append(f"<details><summary>展开（约 {len(body)} 字符）</summary>\n")
            L.append("```markdown")
            L.append(esc(body))
            L.append("```\n</details>\n")
        elif item["kind"] == "assistant":
            L.append(f"### {step_no}. 助手 · turn {item.get('turn')} / step {item.get('step')} · `+{dt:.1f}s`\n")
            for part in item["parts"]:
                if part["type"] == "reasoning":
                    body = capped(part["text"], CAP_REASONING, rec["qid"], "思考")
                    L.append(f"**思考**\n\n<details><summary>展开（约 {len(part['text'])} 字符）</summary>\n")
                    L.append("```")
                    L.append(esc(body))
                    L.append("```\n</details>\n")
                elif part["type"] == "text":
                    L.append(f"**回复**\n\n{part['text']}\n")
                elif part["type"] == "tool_call":
                    args = json.dumps(part["arguments"], ensure_ascii=False, indent=1)
                    L.append(f"**工具调用** `{part['name']}`（`{part['id']}`）\n")
                    L.append(f"<details><summary>展开入参（约 {len(args)} 字符）</summary>\n")
                    L.append("```json")
                    L.append(esc(args))
                    L.append("```\n</details>\n")
        elif item["kind"] == "tool":
            raw = item["text"]
            body = capped(raw, CAP_TOOL, rec["qid"], "工具输出")
            L.append(f"### {step_no}. 工具结果（`{item.get('call_id')}`）· `+{dt:.1f}s`\n")
            head = raw[:300].replace("\n", " ")
            L.append(f"> {head}{'…' if len(raw) > 300 else ''}\n")
            L.append(f"<details><summary>展开输出（约 {len(raw)} 字符{'，报告内截断' if len(raw) > CAP_TOOL else ''}）</summary>\n")
            L.append("```")
            L.append(esc(body))
            L.append("```\n</details>\n")
    return "\n".join(L)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--manifest", default="",
                    help="render only the questions listed in this sample manifest")
    args = ap.parse_args()

    wanted: set[str] | None = None
    if args.manifest:
        man = json.load(open(args.manifest, encoding="utf-8"))
        wanted = {f"{it['cluster']}_{int(it['index']):03d}" for it in man["items"]}

    os.makedirs(REPORTS, exist_ok=True)
    sid_map = session_index()
    qa_index: dict[str, list[dict]] = {}
    for cluster in sorted(os.listdir(os.path.join(HERE, "SMMBench-main", "Dataset", "Samples"))):
        p = os.path.join(HERE, "SMMBench-main", "Dataset", "Samples", cluster, "QA_sample.json")
        if os.path.isfile(p):
            qa_index[cluster] = json.load(open(p, encoding="utf-8"))

    done = 0
    for ev_path in sorted(glob.glob(os.path.join(LOGS, "*", "*.jsonl"))):
        qid = os.path.basename(ev_path)[:-6]
        if wanted is not None and qid not in wanted:
            continue
        if args.only and args.only != qid:
            continue
        if args.limit and done >= args.limit:
            break
        cluster, idx = qid.rsplit("_", 1)
        idx = int(idx)
        sample = qa_index.get(cluster, [])
        q = sample[idx] if idx < len(sample) else {}
        mc = q.get("multi_choice_QA") or {}

        ev = [json.loads(l) for l in open(ev_path, encoding="utf-8") if l.strip().startswith("{")]
        sid = next((e.get("sessionId") for e in ev if e.get("type") == "session"), None)
        if not sid or sid not in sid_map:
            print(f"[skip] {qid}: no persisted session")
            continue
        rounds, t0 = collect_rounds(read_session(sid_map[sid]))

        usage = {"inputTokens": 0, "outputTokens": 0, "cacheReadTokens": 0}
        tool_calls = 0
        for e in ev:
            if e.get("type") == "status" and isinstance(e.get("usage"), dict):
                for k in usage:
                    usage[k] += int(e["usage"].get(k) or 0)
            if e.get("type") == "tool_call":
                tool_calls += 1

        ans_path = os.path.join(HERE, "work", cluster, "answers", f"{qid}.json")
        answer = json.load(open(ans_path, encoding="utf-8")) if os.path.isfile(ans_path) else {}
        letters = "ABCD"
        gi = mc.get("multi_choice_QA_answer")
        gold_letter = letters[gi] if isinstance(gi, int) and gi < 4 else None
        pred = (answer.get("choice") or "").upper()[:1] or None
        predicted_calls = answer.get("calls") if q.get("category") == "Function_Call" else None
        if q.get("category") == "Function_Call":
            scored = True
            if fc_eval is not None and predicted_calls is not None:
                ok, _ = fc_eval.evaluate_function_call_response(predicted_calls, q.get("answer"))
                correct = bool(ok)
            else:
                correct = False
        else:
            scored = True
            correct = bool(pred and pred == gold_letter)

        assistant_msgs = [r for r in rounds if r["kind"] == "assistant"]
        model = next((r["model"] for r in assistant_msgs if r.get("model")), "")
        provider = next((r.get("provider") for r in assistant_msgs if r.get("provider")), "")
        rec = {
            "qid": qid, "cluster": cluster, "index": idx,
            "category": q.get("category"), "id": q.get("id"),
            "question": {"question": q.get("question"), "domain": q.get("domain")},
            "options": mc.get("multi_choice_QA_options") or [],
            "gold": {"letter": gold_letter, "answer": q.get("answer")},
            "predicted": pred, "correct": correct, "scored": scored,
            "predicted_calls": predicted_calls,
            "answer": answer,
            "rounds": len(assistant_msgs), "tool_calls": tool_calls,
            "runtime": round(sum(r.get("seconds") or 0 for r in []), 1) or 0.0,
            "usage": usage, "model": model, "provider": provider,
            "session_id": sid,
            "messages": [{"seq": i, **r} for i, r in enumerate(rounds)],
        }
        # wall clock from event timestamps
        times = [r["time"] for r in rounds if r.get("time")]
        if times:
            rec["start_time"] = min(times) / 1000
            rec["end_time"] = max(times) / 1000
            rec["runtime"] = round((max(times) - min(times)) / 1000, 1)

        os.makedirs(LOGS, exist_ok=True)
        with open(os.path.join(LOGS, f"{qid}.json"), "w", encoding="utf-8") as f:
            json.dump(rec, f, ensure_ascii=False, indent=1)
        with open(os.path.join(REPORTS, f"{qid}.md"), "w", encoding="utf-8") as f:
            f.write(render_md(rec, rounds, t0))
        done += 1
        print(f"[ok] {qid}: {rec['rounds']} rounds, {tool_calls} tools, {rec['runtime']}s")
    print(f"[done] {done} trajectories")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
