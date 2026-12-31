#!/usr/bin/env python3
"""Render DSH runs into case3-style `logs/*.json` + `reports/*.md`.

Inputs
  --runs      a run tree: <runs>/<dataset>-<unit>/run.json   (t1, or t2/<condition>)
  --sessions  plain JSONL dumps from dsh_traj/dump_sessions.mjs, one per session id
  --questions OntologyBench questions.jsonl (optional; used to grade T2 answers)
  --eval      eob_t2 eval.jsonl (optional; graded rows)

For every run it writes
  logs/<key>.json    case3-like record: args, messages[[ts, {role, content}]], rounds, usage, timing
  reports/<key>.md   readable trajectory: meta table, task, per-step tool calls (folded), final answer
The logs keep every tool result in full; the reports clip long ones so they stay readable.
"""
from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path

CLIP = 1500


def iso(ms: int | None) -> str:
    if not ms:
        return ""
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).astimezone().strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3]


def load_events(sessions: Path, session_id: str) -> list[dict]:
    p = sessions / f"{session_id}.jsonl"
    if not p.exists():
        return []
    out = []
    for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.strip():
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return out


def norm(events: list[dict]) -> dict:
    """Turn raw session events into a conversation: [(ts, message)] plus per-step usage."""
    messages: list[tuple[int, dict]] = []
    usage: list[dict] = []
    start = end = None
    for ev in events:
        t, ts = ev.get("type"), ev.get("time")
        if t in ("step/start", "session"):
            start = start or ts
        if ts:
            end = ts
        data = ev.get("data") or {}
        if t == "system/message":
            msg = data.get("message") or data
            messages.append((ts, {"role": "system", "content": text_of(msg)}))
        elif t == "user/message":
            msg = data.get("message") or data
            messages.append((ts, {"role": "user", "content": text_of(msg)}))
        elif t == "assistant/message":
            msg = data.get("message") or {}
            calls, texts, thoughts = [], [], []
            for block in msg.get("content") or []:
                kind = block.get("type")
                if kind == "text":
                    texts.append(block.get("text") or "")
                elif kind == "reasoning":
                    thoughts.append(block.get("text") or "")
                elif kind == "tool-call":
                    args = block.get("arguments")
                    try:
                        args = json.loads(args) if isinstance(args, str) else args
                    except json.JSONDecodeError:
                        pass
                    calls.append({"id": block.get("id"), "name": block.get("name"), "input": args})
            messages.append((ts, {"role": "assistant", "content": "\n".join(x for x in texts if x),
                                  "reasoning": "\n".join(x for x in thoughts if x),
                                  "tool_calls": calls, "step": data.get("step")}))
            u = data.get("usage") or {}
            if u:
                usage.append({"step": data.get("step"), **u})
        elif t == "tool/result":
            msg = data.get("message") or {}
            messages.append((ts, {"role": "tool", "tool_call_id": msg.get("toolCallId"),
                                  "name": (msg.get("source") or {}).get("name"),
                                  "content": text_of(msg)}))
    totals = {k: sum(int(x.get(k) or 0) for x in usage)
              for k in ("inputTokens", "outputTokens", "cacheReadTokens", "reasoningTokens", "totalTokens")}
    return {"messages": messages, "usage_steps": usage, "usage": totals,
            "start": start, "end": end, "steps": len(usage)}


def text_of(msg: dict) -> str:
    parts = []
    content = msg.get("content")
    if isinstance(content, str):
        return content
    for block in content or []:
        if isinstance(block, dict):
            if block.get("type") == "text":
                parts.append(block.get("text") or "")
            elif block.get("type") == "reasoning":
                parts.append(block.get("text") or "")
            elif block.get("type") == "tool-call":
                parts.append(f"[tool-call {block.get('name')}]")
            else:
                parts.append(json.dumps(block, ensure_ascii=False))
        else:
            parts.append(str(block))
    return "\n".join(p for p in parts if p)


def clip(s: str, n: int = CLIP) -> str:
    if s is None:
        return ""
    if len(s) <= n:
        return s
    return s[:n] + f"\n…（此处截断，共 {len(s)} 字符；完整内容见同名 logs JSON）"


def fmt_args(a) -> str:
    if isinstance(a, str):
        return a
    return json.dumps(a, ensure_ascii=False, indent=1)


def gold_of(q: dict):
    """Gold answer: KramaBench keeps it in `gt`, FDABench/BI-Bench in `gt_tables`."""
    if q.get("gt") is not None:
        return q["gt"]
    tables = q.get("gt_tables") or []
    if tables:
        first = tables[0]
        rows = first.get("rows")
        return rows if rows else first
    return None


def grade_map(eval_path: Path | None, dataset: str, unit: str, spec: str) -> dict:
    if not eval_path or not eval_path.exists():
        return {}
    out = {}
    for line in eval_path.read_text(encoding="utf-8-sig").splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        if r.get("dataset") == dataset and r.get("unit") == unit and r.get("ontology_spec") == spec:
            out[r["qid"]] = r
    return out


def render_report(run: dict, traj: dict, answers: dict, graded: dict, questions: dict, label: str) -> str:
    args = run
    wall = run.get("wall_seconds") or 0
    lines = [f"# 轨迹：{args.get('dataset')}/{args.get('unit')}（{label}）", ""]
    lines += [
        f"- 运行目录：`{run['run_dir']}`",
        f"- 单元：`{args.get('dataset')}/{args.get('unit')}`",
        f"- 本体条件：`{args.get('ontology_spec')}`（{args.get('ontology_status')}）",
        f"- 模型：`{args.get('model')}`（provider `{args.get('provider')}`，effort `{args.get('effort')}`）",
        (f"- 结果：**{run.get('status')}**，题数 {run.get('n_questions')}，交付 {run.get('n_answer_files')}"
         if run.get("n_questions") else f"- 结果：**{run.get('status')}**（本体构造，无下答题）"),
        f"- 用时 {wall/60:.1f} min，轮数 {traj['steps']}，工具调用 {sum(len(m.get('tool_calls') or []) for _, m in traj['messages'])}",
        f"- token：输入 {traj['usage'].get('inputTokens',0):,} / 输出 {traj['usage'].get('outputTokens',0):,} / cache 读 {traj['usage'].get('cacheReadTokens',0):,}",
        "",
    ]
    if run.get("problem"):
        lines += ["## 任务", "", run["problem"].strip()[:4000], ""]

    if answers:
        lines += ["## 交付答案", "", "| 题号 | 答案摘要 |", "|---|---|"]
        for qid in sorted(answers):
            a = answers[qid]
            body = a.get("answer")
            summary = json.dumps(body, ensure_ascii=False) if not isinstance(body, str) else body
            lines.append(f"| `{qid}` | {clip(summary, 160).replace('|', '/')} |")
        lines.append("")

    if graded:
        ok = sum(1 for r in graded.values() if r.get("passed"))
        lines += ["## 判分", "", f"通过 **{ok}/{len(graded)}**。", "",
                  "| 题号 | 通过 | 得分 | 参考答案 | 交付 | 判分说明 |", "|---|---|---|---|---|---|"]
        for qid in sorted(graded):
            r = graded[qid]
            q = questions.get(qid) or {}
            ans = answers.get(qid) or {}
            gt = clip(json.dumps(gold_of(q), ensure_ascii=False), 120).replace("|", "/")
            pred = clip(json.dumps(ans.get("answer"), ensure_ascii=False), 120).replace("|", "/")
            why = clip(str(r.get("detail") or ""), 120).replace("|", "/")
            lines.append(f"| `{qid}` | {'✅' if r.get('passed') else '❌'} | {r.get('score')} | {gt} | {pred} | {why} |")
        lines.append("")

    lines += ["## 完整过程", ""]
    idx = 0
    for ts, m in traj["messages"]:
        role = m["role"]
        idx += 1
        when = iso(ts)
        if role == "system":
            lines += [f"### {idx}. 系统提示 · `{when}`", "",
                      "<details><summary>展开系统提示</summary>", "", "```markdown",
                      clip(m["content"], 4000), "```", "", "</details>", ""]
        elif role == "user":
            lines += [f"### {idx}. 任务提示 · `{when}`", "", clip(m["content"], 6000), ""]
        elif role == "assistant":
            head = f"### {idx}. 助手 · `{when}`"
            lines += [head, ""]
            if m.get("content"):
                lines += ["思考/说明：", "", "```text", clip(m["content"], 3000), "```", ""]
            for call in m.get("tool_calls") or []:
                lines += [f"**→ `{call['name']}`**", "", "```json", clip(fmt_args(call.get("input")), 2500), "```", ""]
        elif role == "tool":
            lines += ["**↳ 工具返回**", "", "```text", clip(m.get("content")), "```", ""]
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs", required=True, help="run tree (t1, or t2/<condition>)")
    ap.add_argument("--sessions", required=True, help="plain session JSONL dump dir")
    ap.add_argument("--out-logs", required=True)
    ap.add_argument("--out-reports", required=True)
    ap.add_argument("--questions", default="")
    ap.add_argument("--eval", default="")
    ap.add_argument("--label", default="")
    a = ap.parse_args()

    runs, sessions = Path(a.runs), Path(a.sessions)
    logs_dir, reports_dir = Path(a.out_logs), Path(a.out_reports)
    logs_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    questions = {}
    if a.questions:
        for line in Path(a.questions).read_text(encoding="utf-8-sig").splitlines():
            if line.strip():
                q = json.loads(line)
                questions[q["qid"]] = q
    eval_path = Path(a.eval) if a.eval else None

    made = []
    for run_json in sorted(runs.rglob("run.json")):
        run = json.loads(run_json.read_text(encoding="utf-8"))
        rdir = run_json.parent
        # The T1 driver writes spec/result nested; the T2 driver writes a flat record.
        spec_block = run.get("spec") or {}
        result_block = run.get("result") or {}
        dataset = run.get("dataset") or spec_block.get("dataset") or ""
        unit = run.get("unit") or spec_block.get("unit") or ""
        spec = run.get("ontology_spec") or "build"
        model = run.get("model") or spec_block.get("model") or ""
        status = run.get("status") or result_block.get("status") or ""
        wall = run.get("wall_seconds") or result_block.get("seconds") or 0
        session_id = run.get("session_id") or ""
        info = {}
        info_path = rdir / "cli-info.json"
        if info_path.exists():
            info = json.loads(info_path.read_text(encoding="utf-8"))
        if not session_id:
            session_id = info.get("session_id") or ""
        events = load_events(sessions, session_id) if session_id else []
        if not events:
            print(f"skip {rdir.name}: no session {session_id!r}")
            continue
        traj = norm(events)

        task = rdir / "TASK.md"
        problem = task.read_text(encoding="utf-8", errors="replace") if task.exists() else ""

        answers = {}
        ans_dir = rdir / "answers"
        if ans_dir.is_dir():
            for f in sorted(ans_dir.glob("*.json")):
                try:
                    answers[f.stem] = json.loads(f.read_text(encoding="utf-8"))
                except json.JSONDecodeError:
                    pass
        graded = grade_map(eval_path, dataset, unit, spec)

        key = f"{dataset}-{unit}" + ("" if spec == "build" else f"__{spec.replace(':', '_')}")
        start, end = traj["start"], traj["end"]
        record = {
            "args": {
                "dataset": dataset, "unit": unit, "ontology_spec": spec,
                "ontology_status": run.get("ontology_status"),
                "model": model or info.get("model_id") or "", "provider": (run.get("dsh") or {}).get("provider") or "commandcode",
                "effort": run.get("effort") or info.get("effort"), "status": status,
                "wall_seconds": wall, "n_questions": run.get("n_questions"),
                "n_answer_files": run.get("n_answer_files"), "session_id": session_id,
                "run_dir": str(rdir),
            },
            "messages": [[iso(ts), m] for ts, m in traj["messages"]],
            "rounds": traj["steps"],
            "usage": traj["usage"],
            "usage_steps": traj["usage_steps"],
            "start_time": iso(start), "end_time": iso(end),
            "runtime": round((end - start) / 1000, 1) if start and end else wall,
            "finish_reason": status,
            "problem": problem,
            "answers": answers,
            "graded": graded,
        }
        (logs_dir / f"{key}.json").write_text(json.dumps(record, ensure_ascii=False, indent=1), encoding="utf-8")
        label = a.label or spec
        (reports_dir / f"{key}.md").write_text(
            render_report({**record["args"], "run_dir": rdir, "status": status,
                           "n_questions": run.get("n_questions"), "n_answer_files": run.get("n_answer_files"),
                           "wall_seconds": wall, "problem": problem},
                          traj, answers, graded, questions, label),
            encoding="utf-8")
        made.append(key)
        print(f"  {key}: {traj['steps']} steps, {len(answers)} answers")

    print(json.dumps({"runs": len(made), "logs": str(logs_dir), "reports": str(reports_dir)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
