"""Export a readable record of each run's conversation from DSH's durable log.

DSH already saves every event in home/sessions/.../session.v4.jsonl (zstd
compressed). That is the source of truth, but it contains transport detail
(streamed chunks, replay state, tool metadata) nobody needs to read.

artifacts/conversation.json keeps the actual dialogue in order: system prompt,
every user input, every assistant message (reasoning, visible text, tool calls)
and every tool result. Each assistant message keeps the token usage DSH
reported for that call; the run-level usage is their sum. Images stay in
home/attachments and are referenced here by attachment metadata. The raw log is
never modified.
"""
from __future__ import annotations

import io
import json
import os
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from .usage import aggregate_usages


def _long_path(path):
    """Windows extended-length path so deep run directories remain readable."""
    p = os.path.abspath(os.fspath(path))
    if os.name == "nt" and not p.startswith("\\\\?\\"):
        p = "\\\\?\\" + p
    return p


def _display_path(path):
    return path[4:] if path.startswith("\\\\?\\") else path


def find_session_log(home, session_id=None):
    """Newest durable session log under home/sessions (optionally one session)."""
    root = os.path.join(_long_path(home), "sessions")
    if not os.path.isdir(root):
        return None
    candidates = []
    for dirpath, _dirs, files in os.walk(root):
        for name in files:
            if not name.startswith("session.v"):
                continue
            full = os.path.join(dirpath, name)
            if session_id and session_id not in full:
                continue
            try:
                mtime = os.stat(full).st_mtime
            except OSError:
                continue
            candidates.append((mtime, _display_path(full)))
    return max(candidates)[1] if candidates else None


def decode_session_file(path):
    """Decode a plain or zstd (possibly multi-frame) session JSONL file."""
    with open(_long_path(path), "rb") as fh:
        raw = fh.read()
    if raw[:4] == b"\x28\xb5\x2f\xfd":  # zstd magic
        import zstandard as zstd
        raw = zstd.ZstdDecompressor().stream_reader(io.BytesIO(raw), read_across_frames=True).read()
    return raw.decode("utf-8", "replace")


def read_session_events(home, session_id=None):
    """Return (events, log_path) from that session's durable log."""
    log = find_session_log(home, session_id)
    if not log:
        return [], None
    events = []
    for line in decode_session_file(log).splitlines():
        try:
            event = json.loads(line)
        except (json.JSONDecodeError, ValueError):
            continue
        if isinstance(event, dict) and "type" in event:
            events.append(event)
    return events, log


def _clean_block(block):
    if not isinstance(block, dict):
        return block
    kind = block.get("type")
    if kind in ("text", "reasoning"):
        return {"type": kind, "text": str(block.get("text") or "")}
    if kind == "tool-call":
        arguments = block.get("arguments")
        if isinstance(arguments, str):
            try:
                arguments = json.loads(arguments) if arguments.strip() else {}
            except json.JSONDecodeError:
                pass
        return {"type": "tool-call", "id": block.get("id"), "name": block.get("name"), "arguments": arguments}
    if kind == "image":
        attachment = block.get("attachment") if isinstance(block.get("attachment"), dict) else {}
        out = {"type": "image"}
        for key in ("attachmentId", "mediaType", "bytes", "width", "height", "name"):
            if key in attachment:
                out[key] = attachment[key]
        return out
    # Unknown blocks are preserved verbatim. Current DSH logs emit only
    # text / reasoning / tool-call / image here.
    return block


def _content(value):
    if isinstance(value, list):
        return [_clean_block(block) for block in value]
    return value


def conversation_messages(events):
    """Fold durable DSH events into ordered role messages (no transport logs)."""
    messages = []
    call_names = {}
    for event in events:
        if not isinstance(event, dict):
            continue
        kind = event.get("type")
        data = event.get("data") if isinstance(event.get("data"), dict) else {}
        row = {}
        if "seq" in event:
            row["seq"] = event["seq"]
        if "time" in event:
            row["time"] = event["time"]
        if kind == "system/message":
            message = data.get("message") if isinstance(data.get("message"), dict) else {}
            messages.append({**row, "role": "system", "content": _content(message.get("content"))})
            continue
        if kind == "user/message":
            source = data.get("source") if isinstance(data.get("source"), dict) else {}
            row.update(role="user", content=_content(data.get("content")))
            if source.get("kind"):
                row["source"] = source.get("kind")
            messages.append(row)
            continue
        if kind == "assistant/message":
            message = data.get("message") if isinstance(data.get("message"), dict) else {}
            row.update(role="assistant", content=_content(message.get("content")))
            for key in ("turn", "step"):
                if key in data:
                    row[key] = data[key]
            if message.get("id"):
                row["message_id"] = message.get("id")
            if isinstance(data.get("usage"), dict) and data.get("usage"):
                row["usage"] = data.get("usage")
            for block in message.get("content") or []:
                if isinstance(block, dict) and block.get("type") == "tool-call":
                    call_names[str(block.get("id"))] = str(block.get("name") or "")
            messages.append(row)
            continue
        if kind == "tool/result":
            message = data.get("message") if isinstance(data.get("message"), dict) else {}
            call_id = message.get("toolCallId") or data.get("callId")
            row.update(role="tool", tool_call_id=call_id, content=_content(message.get("content")))
            if call_id is not None and str(call_id) in call_names:
                row["name"] = call_names[str(call_id)]
            if "isError" in message:
                row["is_error"] = bool(message.get("isError"))
            for key in ("turn", "step"):
                if key in data:
                    row[key] = data[key]
            messages.append(row)
            continue
        # Everything else (step/*, request/*, stream internals, ...) is transport
        # or bookkeeping, not conversation.
    return messages


def build_conversation(events, session_id=None):
    """Build the exported document from durable session events."""
    messages = conversation_messages(events)
    usage = aggregate_usages(message.get("usage") for message in messages if message.get("role") == "assistant")
    model_calls = sum(1 for message in messages
                      if message.get("role") == "assistant" and isinstance(message.get("usage"), dict) and message.get("usage"))
    offload_events = [e for e in events if e.get("type") == "image/offload"]
    images_offloaded = 0
    for event in offload_events:
        data = event.get("data") or {}
        for target in data.get("targets") or []:
            if isinstance(target, dict) and isinstance(target.get("imageIndexes"), list):
                images_offloaded += len(target["imageIndexes"])
    return {"session_id": session_id, "message_count": len(messages), "model_calls": model_calls,
            "usage": usage, "messages": messages,
            "image_offload_events": len(offload_events), "images_offloaded": images_offloaded}


def export_conversation(home, session_id, out_path):
    """Read the durable log and atomically write out_path; return the document."""
    events, log = read_session_events(home, session_id)
    doc = build_conversation(events, session_id=session_id)
    if log:
        doc["source_log"] = str(log)
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(out.name + ".tmp")
    tmp.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, out)
    return doc
