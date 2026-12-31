"""Unified trajectory and token accounting for Claude Code (`claude`) and Codex CLI (`codex`) runs.

Native logs kept in full in every run dir: Claude Code `transcript.jsonl` (stream-json: every assistant block incl.
thinking, tool calls with arguments, tool results), Codex CLI `transcript.jsonl` (exec --json events) and
`rollout.jsonl` (Codex session: reasoning, messages, function calls and outputs, per-call token records).

This module writes `trajectory.jsonl` (one line per step: seq, ts, role, type, tool, args, text, result,
result_chars, tokens) without truncating anything, and returns `usage_norm`, one token scheme for both CLIs
(Claude's input_tokens exclude cache, Codex's include it):
  input_total (incl. cache), input_uncached, cache_read, cache_write, output_total, reasoning_or_thinking, turns
  (model calls), tool_calls (count per tool), wall_seconds, cost_usd (Claude Code only).
"""
from __future__ import annotations

import collections
import json
from pathlib import Path


def _lines(path: Path):
    if not path.exists():
        return
    for line in path.read_text(errors="replace").splitlines():
        try:
            yield json.loads(line)
        except json.JSONDecodeError:
            continue


def _text_of(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        out = []
        for c in content:
            if isinstance(c, dict):
                out.append(c.get("text") or c.get("thinking") or json.dumps(c, ensure_ascii=False))
            else:
                out.append(str(c))
        return "\n".join(out)
    return json.dumps(content, ensure_ascii=False) if content is not None else None


def claude(run: Path) -> tuple[list, dict]:
    steps, names, seen_msg = [], {}, set()
    usage_by_msg, thinking_est, final = {}, 0, {}
    tools = collections.Counter()
    last_ts = None
    for e in _lines(run / "transcript.jsonl"):
        t = e.get("type")
        if t == "system" and e.get("subtype") == "thinking_tokens":
            thinking_est += int(e.get("estimated_tokens_delta") or 0)
            continue
        if t == "result":
            final = e
            continue
        last_ts = e.get("timestamp") or last_ts
        msg = e.get("message") if isinstance(e.get("message"), dict) else None
        if t == "assistant" and msg:
            mid = msg.get("id")
            if msg.get("usage"):
                usage_by_msg[mid] = msg["usage"]
            for b in msg.get("content") or []:
                if not isinstance(b, dict):
                    continue
                step = {"role": "assistant", "type": b.get("type"), "message_id": mid, "ts": e.get("timestamp")}
                if b.get("type") == "tool_use":
                    names[b.get("id")] = b.get("name")
                    tools[b.get("name")] += 1
                    step.update(tool=b.get("name"), tool_use_id=b.get("id"), args=b.get("input"))
                elif b.get("type") == "thinking":
                    step.update(text=b.get("thinking"), signature_only=not b.get("thinking"))
                else:
                    step.update(text=b.get("text"))
                if mid not in seen_msg:  # a model call's usage is attached to its first block
                    seen_msg.add(mid)
                    step["tokens"] = msg.get("usage")
                steps.append(step)
        elif t == "user" and msg:
            for b in msg.get("content") or []:
                if isinstance(b, dict) and b.get("type") == "tool_result":
                    res = _text_of(b.get("content"))
                    steps.append({"role": "tool", "type": "tool_result", "tool": names.get(b.get("tool_use_id")),
                                  "tool_use_id": b.get("tool_use_id"), "is_error": b.get("is_error"),
                                  "result": res, "result_chars": len(res or ""), "ts": e.get("timestamp")})
        elif t == "system":
            steps.append({"role": "system", "type": e.get("subtype"), "text": e.get("message") or e.get("text"),
                          "tool": e.get("tool_name"), "ts": e.get("timestamp")})
    for st in steps:  # stream-json repeats a call's usage on each block, growing as it streams: use the last one
        if st.get("tokens") is not None and st.get("message_id") in usage_by_msg:
            st["tokens"] = usage_by_msg[st["message_id"]]
    u = final.get("usage") or {}
    if not u:  # no result event (e.g. timeout): sum per model call
        u = collections.Counter()
        for x in usage_by_msg.values():
            for k, v in x.items():
                if isinstance(v, (int, float)):
                    u[k] += v
    unc, cr, cw = u.get("input_tokens", 0) or 0, u.get("cache_read_input_tokens", 0) or 0, \
        u.get("cache_creation_input_tokens", 0) or 0
    thinking = ((u.get("output_tokens_details") or {}).get("thinking_tokens") if isinstance(u, dict) else None)
    norm = {"input_total": unc + cr + cw, "input_uncached": unc, "cache_read": cr, "cache_write": cw,
            "output_total": u.get("output_tokens", 0) or 0,
            "reasoning_or_thinking": thinking if thinking is not None else thinking_est,
            "reasoning_source": "result.output_tokens_details" if thinking is not None else "estimated thinking events",
            "turns": final.get("num_turns") or len(usage_by_msg), "model_calls": len(usage_by_msg),
            "tool_calls": dict(tools), "tool_calls_total": sum(tools.values()),
            "cost_usd": final.get("total_cost_usd"), "api_seconds": round((final.get("duration_api_ms") or 0) / 1000, 1)}
    return steps, norm


def codex(run: Path) -> tuple[list, dict]:
    steps, tools, calls = [], collections.Counter(), 0
    total = {}
    pending_model_step = None
    src = run / "rollout.jsonl"
    for e in _lines(src):
        t, p = e.get("type"), e.get("payload") or {}
        ts = e.get("timestamp")
        if t == "response_item":
            k = p.get("type")
            step = {"ts": ts, "type": k}
            if k == "message":
                step.update(role=p.get("role"), text=_text_of(p.get("content")))
            elif k == "reasoning":
                step.update(role="assistant", text=_text_of(p.get("content")) or _text_of(p.get("summary")))
            elif k in ("function_call", "custom_tool_call"):
                args = p.get("arguments") if k == "function_call" else p.get("input")
                try:
                    args = json.loads(args) if isinstance(args, str) and k == "function_call" else args
                except json.JSONDecodeError:
                    pass
                tools[p.get("name")] += 1
                step.update(role="assistant", tool=p.get("name"), call_id=p.get("call_id"), args=args)
            elif k in ("function_call_output", "custom_tool_call_output"):
                res = p.get("output") if isinstance(p.get("output"), str) else _text_of(p.get("output"))
                step.update(role="tool", call_id=p.get("call_id"), result=res, result_chars=len(res or ""))
            else:
                step.update(role="other", raw=p)
            steps.append(step)
            if step["role"] == "assistant" and pending_model_step is None:
                pending_model_step = step
        elif t == "token_usage_record":
            calls += 1
            if pending_model_step is not None:
                pending_model_step["tokens"] = p.get("usage")
            else:
                steps.append({"ts": ts, "role": "system", "type": "token_usage", "tokens": p.get("usage")})
            pending_model_step = None
        elif t == "event_msg" and p.get("type") == "token_count":
            total = ((p.get("info") or {}).get("total_token_usage")) or total
    if not total:  # fall back to the exec --json stream
        for e in _lines(run / "transcript.jsonl"):
            if e.get("type") == "turn.completed" and isinstance(e.get("usage"), dict):
                for k, v in e["usage"].items():
                    if isinstance(v, (int, float)):
                        total[k] = total.get(k, 0) + v
    inp, cr = total.get("input_tokens", 0) or 0, total.get("cached_input_tokens", 0) or 0
    norm = {"input_total": inp, "input_uncached": inp - cr, "cache_read": cr,
            "cache_write": total.get("cache_write_input_tokens", 0) or 0, "output_total": total.get("output_tokens", 0) or 0,
            "reasoning_or_thinking": total.get("reasoning_output_tokens", 0) or 0,
            "reasoning_source": "rollout total_token_usage.reasoning_output_tokens",
            "turns": calls, "model_calls": calls, "tool_calls": dict(tools), "tool_calls_total": sum(tools.values()),
            "cost_usd": None}
    return steps, norm


def write(run: Path, cli: str, wall_seconds: float | None) -> dict:
    steps, norm = (claude if cli == "claude" else codex)(run)
    norm["wall_seconds"] = wall_seconds
    norm["cache_hit_rate"] = round(norm["cache_read"] / norm["input_total"], 3) if norm["input_total"] else None
    with open(run / "trajectory.jsonl", "w") as f:
        for i, s in enumerate(steps):
            f.write(json.dumps({"seq": i, **s}, ensure_ascii=False, default=str) + "\n")
    norm["steps"] = len(steps)
    return norm
