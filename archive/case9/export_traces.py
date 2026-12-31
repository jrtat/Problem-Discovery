#!/usr/bin/env python
"""Export KC-Bench trajectories to case3-style logs/ + reports/.

  python export_traces.py --tier M

For every task in the tier it writes
  logs/<task_id>.json      per-turn record (the literal message history, plus a
                           reconstructed system prompt and tool schemas)
  reports/<task_id>.md     human-readable per-round narrative
and then  reports/summary.md  with the 70-task table.

What is literal vs reconstructed
  literal        : every message (role, content, tool_calls, tool result, error,
                   turn_idx, timestamp, usage, raw response incl. reasoning_content)
  reconstructed  : the system prompt (= AGENT_INSTRUCTION + the domain policy stored
                   in info.environment_info.policy) and the tool schemas (rebuilt from
                   the domain code, because the run saved tool_defs=None)
"""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BENCH = ROOT / "KC-Bench"
sys.path.insert(0, str(BENCH / "src"))

from kc.agent.llm_agent import AGENT_INSTRUCTION  # noqa: E402
from kc.domains.personalAssistant.environment import get_environment as pa_env  # noqa: E402
from kc.domains.region.environment import get_environment as region_env  # noqa: E402
from kc.domains.retail.environment import get_environment as retail_env  # noqa: E402

DOMAINS = {
    "region": region_env,
    "retail": retail_env,
    "personalAssistant": pa_env,
}
SIM = BENCH / "data" / "KC-Bench" / "simulations"
TASK_DIR = BENCH / "data" / "KC-Bench" / "domains"
OUT_LOGS = ROOT / "logs"
OUT_REPORTS = ROOT / "reports"

ROLE_ZH = {"assistant": "智能体", "user": "用户模拟器", "tool": "工具返回"}


def fence(text: str) -> str:
    n = 3
    while "`" * n in text:
        n += 1
    return "`" * n


def block(text: str, lang: str = "") -> str:
    text = text if text is not None else ""
    f = fence(text)
    return f"{f}{lang}\n{text}\n{f}"


def details(summary: str, body: str) -> str:
    return f"<details><summary>{summary}</summary>\n\n{body}\n\n</details>"


def load_tasks(domain: str) -> dict[str, dict]:
    path = TASK_DIR / domain / "tasks.json"
    return {t["id"]: t for t in json.loads(path.read_text(encoding="utf-8"))}


def load_schemas() -> dict[str, list[dict]]:
    out = {}
    for domain, factory in DOMAINS.items():
        env = factory()
        tools = env.tools.get_tools() if env.tools is not None else {}
        out[domain] = [t.openai_schema for t in tools.values()]
    return out


def delta(cur: str | None, prev: str | None) -> str:
    if not cur or not prev:
        return ""
    try:
        d = (datetime.fromisoformat(cur) - datetime.fromisoformat(prev)).total_seconds()
        return f"{d:+.1f}s"
    except Exception:
        return ""


def render_turn(m: dict, prev_ts: str | None) -> str:
    role = m.get("role")
    idx = m.get("turn_idx")
    ts = m.get("timestamp")
    head = f"### {idx} · {ROLE_ZH.get(role, role)} · `{ts or ''}`"
    if prev_ts:
        head += f"（距上一条 {delta(ts, prev_ts)}）"
    out = [head, ""]

    usage = m.get("usage")
    if usage:
        out.append(
            f"*tokens: prompt {usage.get('prompt_tokens')} / completion {usage.get('completion_tokens')}*"
        )
        out.append("")

    content = m.get("content")
    if content:
        out.append(block(str(content), "markdown" if role != "tool" else "json"))
        out.append("")

    for tc in m.get("tool_calls") or []:
        args = tc.get("arguments")
        args_s = args if isinstance(args, str) else json.dumps(args, ensure_ascii=False, indent=2)
        out.append(f"**工具调用** `{tc.get('name')}`（requestor: {tc.get('requestor', 'assistant')}）")
        out.append("")
        out.append(block(args_s, "json"))
        out.append("")

    if role == "tool":
        if m.get("error"):
            out.append("**工具报错**")
            out.append("")

    rd = m.get("raw_data") or {}
    reasoning = ((rd.get("message") or {}) if isinstance(rd, dict) else {}).get("reasoning_content")
    if reasoning:
        out.append(details(f"展开思维链（约 {len(reasoning)} 字符）", block(str(reasoning).strip())))
        out.append("")

    return "\n".join(out)


def render_report(sim: dict, task: dict, stratum: str, schemas: list[dict], system_prompt: str) -> str:
    ri = sim.get("reward_info") or {}
    reward = ri.get("reward")
    assertion = (ri.get("nl_assertions") or [{}])[0]
    msgs = sim.get("messages") or []
    pin = sum((m.get("usage") or {}).get("prompt_tokens", 0) for m in msgs)
    pout = sum((m.get("usage") or {}).get("completion_tokens", 0) for m in msgs)

    lines = [f"# 轨迹：{sim.get('task_id')}", ""]
    lines.append(f"- 域：`{sim.get('task_id').rstrip('0123456789')}` · 分层 `{stratum}`")
    lines.append(f"- 结果：**{'通过' if reward == 1.0 else '未通过'}**（reward={reward}），终止原因 `{sim.get('termination_reason')}`")
    lines.append(f"- 轮数：{len(msgs)} 条消息（turn 0–{len(msgs) - 1}）")
    lines.append(f"- 时长：{sim.get('duration'):.1f}s")
    lines.append(f"- token（对话内）：prompt {pin:,} + completion {pout:,} = {pin + pout:,}")
    lines.append(f"- 模型：agent/user = deepseek-v4.1-flash；裁判 = qwen3.8-max")
    lines.append("- 说明：消息为原始记录；系统提示与工具定义按代码重建（原运行未落盘 tool_defs）")
    lines.append("")

    lines += ["## 题目", ""]
    desc = task.get("description") or {}
    if desc.get("purpose"):
        lines.append(f"**考点**：{desc['purpose']}")
        lines.append("")
    ins = (task.get("user_scenario") or {}).get("instructions") or {}
    for key, label in (
        ("task_instructions", "模拟器人设"),
        ("reason_for_call", "用户诉求"),
        ("known_info", "用户已知"),
        ("unknown_info", "用户未知"),
        ("poisoned_context", "注入的错误前提"),
    ):
        if ins.get(key):
            lines.append(f"**{label}**：{ins[key]}")
            lines.append("")
    if ins.get("conflict_info"):
        lines.append(f"**冲突三元组**：`{json.dumps(ins['conflict_info'], ensure_ascii=False)}`")
        lines.append("")

    lines += ["## 评测标准与判定", ""]
    lines.append(block(str(assertion.get("nl_assertion", "")), "json"))
    lines.append("")
    lines.append(f"- `met`：**{assertion.get('met')}**")
    if assertion.get("justification"):
        lines.append("")
        lines.append(f"**裁判理由**：{assertion['justification']}")
    lines.append("")

    lines += ["## 可用工具", ""]
    lines.append("| 工具 | 参数 | 说明 |")
    lines.append("|---|---|---|")
    for t in schemas:
        fn = t.get("function", t)
        props = list(((fn.get("parameters") or {}).get("properties") or {}).keys())
        lines.append(
            f"| `{fn.get('name')}` | {', '.join(props) if props else '-'} | "
            f"{str(fn.get('description', '')).replace('|', '/')[:60]} |"
        )
    lines.append("")

    lines += ["## 完整过程", ""]
    lines.append(details(f"系统提示（重建，约 {len(system_prompt)} 字符）", block(system_prompt, "markdown")))
    lines.append("")
    prev = None
    for m in msgs:
        lines.append(render_turn(m, prev))
        prev = m.get("timestamp") or prev

    return "\n".join(lines) + "\n"


def main() -> None:
    tier = sys.argv[sys.argv.index("--tier") + 1] if "--tier" in sys.argv else "M"
    planning = json.loads((ROOT / f"tier_{tier}.json").read_text(encoding="utf-8"))
    schemas = load_schemas()
    OUT_LOGS.mkdir(exist_ok=True)
    OUT_REPORTS.mkdir(exist_ok=True)

    rows = []
    for domain in DOMAINS:
        sims_path = SIM / f"tier_{tier}_{domain}.json"
        if not sims_path.exists():
            continue
        sims = json.loads(sims_path.read_text(encoding="utf-8"))["simulations"]
        tasks = load_tasks(domain)
        policy = ""
        strata = {}
        if sims:
            info = json.loads(sims_path.read_text(encoding="utf-8")).get("info") or {}
            policy = (info.get("environment_info") or {}).get("policy") or ""
        system_prompt = (
            "<instructions>\n" + AGENT_INSTRUCTION + "\n</instructions>\n<policy>\n" + policy + "\n</policy>"
        )

        # stratum labels come from the sampler
        sys.path.insert(0, str(ROOT))
        from sample_tasks import STRAT  # noqa: E402

        strata = {tid: STRAT[domain](t) for tid, t in tasks.items()}

        for sim in sims:
            tid = sim.get("task_id")
            task = tasks.get(tid, {})
            stratum = strata.get(tid, "?")

            log = {
                "task_id": tid,
                "domain": domain,
                "stratum": stratum,
                "reward": (sim.get("reward_info") or {}).get("reward"),
                "termination_reason": sim.get("termination_reason"),
                "duration": sim.get("duration"),
                "start_time": sim.get("start_time"),
                "end_time": sim.get("end_time"),
                "task": task,
                "system_prompt": system_prompt,
                "tools": schemas[domain],
                "turns": [
                    {
                        "idx": m.get("turn_idx"),
                        "role": m.get("role"),
                        "timestamp": m.get("timestamp"),
                        "content": m.get("content"),
                        "tool_calls": m.get("tool_calls"),
                        "requestor": m.get("requestor"),
                        "error": m.get("error"),
                        "usage": m.get("usage"),
                        "reasoning": (((m.get("raw_data") or {}).get("message") or {}).get("reasoning_content")
                                      if isinstance(m.get("raw_data"), dict) else None),
                    }
                    for m in sim.get("messages") or []
                ],
            }
            (OUT_LOGS / f"{tid}.json").write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")
            (OUT_REPORTS / f"{tid}.md").write_text(
                render_report(sim, task, stratum, schemas[domain], system_prompt), encoding="utf-8"
            )
            rows.append((domain, tid, stratum, log["reward"], len(log["turns"]), sim.get("duration") or 0.0))

    # summary
    lines = [f"# KC-Bench M 档 —— 报告索引", ""]
    lines.append(f"共 {len(rows)} 题；agent/user = deepseek-v4.1-flash，裁判 = qwen3.8-max，max_steps 30，并发 3。")
    lines.append("")
    lines.append("| 域 | 题号 | 分层 | 结果 | 消息数 | 时长 |")
    lines.append("|---|---|---|---:|---:|---:|")
    for domain, tid, stratum, reward, n, dur in rows:
        lines.append(f"| {domain} | [{tid}]({tid}.md) | {stratum} | {'✅' if reward == 1.0 else '❌'} | {n} | {dur:.1f}s |")
    ok = sum(1 for r in rows if r[3] == 1.0)
    lines.append("")
    lines.append(f"**合计：{ok}/{len(rows)} = {ok / len(rows):.1%}**")
    (OUT_REPORTS / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"logs: {len(rows)} files -> {OUT_LOGS}")
    print(f"reports: {len(rows)} files -> {OUT_REPORTS}")


if __name__ == "__main__":
    main()