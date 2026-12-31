"""Normalise DSH event streams into one kernel-level trajectory shape.

Two wire shapes exist:

* ``headless --json`` lines (the projection written by dsh-bundle-headless), and
* SDK ``session.event`` payloads (the durable ``SessionEvent`` envelope: ``{type, data}``).

Both become a :class:`RunOutcome` whose ``tool_calls`` pair each ``tool/call`` with
its result *by call id*. ``usage`` sums DSH's per-model-call token counters
(see :mod:`bench_core.usage`) and ``steps`` counts finished steps.
"""
from __future__ import annotations

import json
from typing import Any, Iterable

from .contract import RunOutcome, ToolOutcome
from .usage import add_call_usage, aggregate_usages


class _Acc:
    """Shared accumulator for both wire dialects."""

    def __init__(self, session_id: str | None = None):
        self.out = RunOutcome(session_id=session_id)
        self._by_call: dict[str, ToolOutcome] = {}
        self._texts: list[str] = []
        # Text of the most recent step that ended WITHOUT any tool call: that is the
        # user-facing answer when the stream carries no explicit terminal event.
        self._step_texts: list[str] = []
        self._step_had_tools: bool = False
        self._answer_candidate: str = ""

    def text(self, t: Any) -> None:
        if isinstance(t, str) and t:
            self._texts.append(t)
            self._step_texts.append(t)

    def tool_call(self, call_id: str, name: str, arguments: Any) -> None:
        if call_id in self._by_call:
            # A repeated call id in the same turn would be ambiguous; keep the first.
            return
        if isinstance(arguments, str):
            try:
                arguments = json.loads(arguments) if arguments.strip() else {}
            except json.JSONDecodeError:
                pass
        tc = ToolOutcome(call_id=str(call_id), name=str(name), arguments=arguments)
        self._by_call[tc.call_id] = tc
        self.out.tool_calls.append(tc)

    def tool_result(self, call_id: str, status: str, result: Any, error: Any = None) -> None:
        tc = self._by_call.get(str(call_id))
        if tc is None:
            tc = ToolOutcome(call_id=str(call_id), name="?", status=status, result=result)
            self._by_call[tc.call_id] = tc
            self.out.tool_calls.append(tc)
        tc.status = "error" if status == "error" else ("completed" if status == "completed" else str(status))
        tc.result = result
        tc.raw_error = error

    def step_end(self, step_no: int, usage: dict | None) -> None:
        self.out.steps += 1
        add_call_usage(self.out.usage, usage)
        if self._step_texts and not self._step_had_tools:
            self._answer_candidate = "".join(self._step_texts)
        self._step_texts = []
        self._step_had_tools = False

    def finish(self) -> RunOutcome:
        if not self.out.final_text:
            if self.out.steps == 0:
                # No step lifecycle was emitted at all (truncated stream / stub
                # transport): fall back to all text seen.
                self.out.final_text = "".join(self._texts)
            else:
                # Only a step that finished without tool calls carries an answer;
                # text inside a tool-calling step is usually just a preamble.
                self.out.final_text = self._answer_candidate
        return self.out


def normalize_headless(lines: Iterable[dict | str]) -> RunOutcome:
    """Fold the NDJSON emitted by ``dsh --profile headless --json`` into one outcome."""
    acc = _Acc()
    for item in lines:
        if isinstance(item, str):
            if not item.strip():
                continue
            item = json.loads(item)
        out = acc.out
        out.events.append(item)
        t = item.get("type")
        if t == "session":
            acc.out.session_id = item.get("sessionId")
        elif t == "text":
            acc.text(item.get("text"))
        elif t == "tool_call":
            # A step with tool calls may carry a preamble ("Let me check...") that is
            # not the answer; never let it become the fallback final text.
            acc._step_had_tools = True
            acc.tool_call(item.get("callId"), item.get("tool") or item.get("name"), item.get("input"))
        elif t == "tool_result":
            acc.tool_result(item.get("callId"), item.get("status", "completed"), item.get("result"), item.get("error"))
        elif t == "status":
            phase = item.get("phase")
            if phase == "step_end":
                acc.step_end(item.get("step", 0), item.get("usage"))
            elif phase == "turn_end":
                acc.out.reason = item.get("reason")
        elif t == "final":
            acc.out.session_id = item.get("sessionId") or acc.out.session_id
            if isinstance(item.get("text"), str):
                acc.out.final_text = item["text"]
            acc.out.reason = item.get("reason")
        elif t == "error":
            acc.out.error = str(item.get("message") or item.get("error") or item)[:2000]
    # The explicit terminal `final` event (when the process wrote one) wins; the
    # text-only fallback in `finish` matters when the stream was cut by timeout.
    return acc.finish()


def sdk_final_text(events: Iterable[dict]) -> str:
    """The last committed root-session assistant text (text blocks only, concatenated)."""
    for event in reversed(list(events)):
        if event.get("type") != "assistant/message":
            continue
        data = event.get("data") or {}
        msg = data.get("message") if isinstance(data.get("message"), dict) else data
        content = msg.get("content")
        if not isinstance(content, list):
            continue
        return "".join(str(b.get("text") or "") for b in content if isinstance(b, dict) and b.get("type") == "text")
    return ""


def _sdk_usage(events: list[dict]) -> dict:
    """One model call's usage is authoritative on its assistant/message.

    Some SDK streams repeat the same usage on step/end. Prefer all assistant
    messages; use a step/end record only when no assistant message with usage
    reported that (turn, step). The comparison is done over the whole stream so
    event order cannot make a duplicated call count twice.
    """
    primary: list[dict] = []
    primary_keys: set[tuple] = set()
    fallback: list[tuple[tuple, dict]] = []
    for event in events:
        if not isinstance(event, dict):
            continue
        kind = event.get("type")
        data = event.get("data") if isinstance(event.get("data"), dict) else {}
        usage = data.get("usage")
        if not isinstance(usage, dict) or not usage:
            continue
        if kind == "assistant/message":
            primary.append(usage)
            primary_keys.add((data.get("turn"), data.get("step")))
        elif kind == "step/end":
            fallback.append(((data.get("turn"), data.get("step")), usage))
    chosen = primary + [usage for key, usage in fallback if key not in primary_keys]
    return aggregate_usages(chosen)


def normalize_sdk(events: Iterable[dict], *, session_id: str | None = None, final_text: str | None = None) -> RunOutcome:
    """Fold SDK ``session.event`` envelopes (``{type, data}``) into one outcome."""
    acc = _Acc(session_id)
    out = acc.out
    events = list(events)
    for event in events:
        if not isinstance(event, dict):
            continue
        out.events.append(event)
        t = event.get("type")
        data = event.get("data") or {}
        if t == "tool/call":
            acc.tool_call(data.get("callId"), data.get("name"), data.get("arguments"))
        elif t == "tool/result":
            msg = data.get("message") or {}
            result = msg.get("content")
            if isinstance(result, list):
                result = "".join(str(b.get("text") or "") for b in result if isinstance(b, dict) and b.get("type") == "text")
            acc.tool_result(msg.get("toolCallId", data.get("callId")), "error" if msg.get("isError") else "completed",
                            result, data.get("error"))
        elif t == "step/end":
            out.steps += 1
        elif t == "turn/end":
            out.reason = data.get("reason")
        elif t in ("error", "turn/error"):
            out.error = str(data)[:2000]
    # Real SDK logs carry usage on assistant/message; step/end is only a fallback
    # for streams that do not (never both for the same model call).
    out.usage = _sdk_usage(events)
    out.final_text = final_text if final_text is not None else sdk_final_text(events)
    return acc.finish()


def event_text(event: dict) -> str:
    """Best-effort rendered text of one SDK event's message content."""
    data = event.get("data") or {}
    msg = data.get("message") if isinstance(data.get("message"), dict) else data
    content = msg.get("content")
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(str(b.get("text") or "") for b in content if isinstance(b, dict) and b.get("type") == "text")
    return ""
