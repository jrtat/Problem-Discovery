"""Token accounting and the exported per-run conversation (offline tests, no model)."""
from __future__ import annotations

import json


def test_aggregate_usages_sums_per_call_fields_and_ignores_junk():
    from bench_core.usage import aggregate_usages, clean_call_usage

    calls = [
        {"inputTokens": 2878, "outputTokens": 79, "totalTokens": 2957},
        {"inputTokens": 967, "outputTokens": 100, "totalTokens": 3883,
         "cacheReadTokens": 2816, "cacheWriteTokens": 0, "reasoningTokens": 40,
         "bogus": 999, "calls": 300},
    ]
    total = aggregate_usages(calls)
    # Only the fundamental, additive counters are kept. totalTokens (= input+output+
    # cache here) and reasoningTokens (a subset of output) are derived/duplicated
    # figures and are deliberately not stored as run totals.
    assert total == {
        "inputTokens": 2878 + 967,
        "outputTokens": 79 + 100,
        "cacheReadTokens": 2816,
        "cacheWriteTokens": 0,
    }
    from bench_core.usage import total_tokens
    assert total_tokens(total) == 2957 + 3883
    assert total_tokens(total) == total_tokens(calls[0]) + total_tokens(calls[1])
    assert clean_call_usage({"inputTokens": -1, "outputTokens": float("nan"),
                             "totalTokens": True, "cacheReadTokens": 1.5}) == {}
    assert aggregate_usages([{}, None, "nope"]) == {}


def test_normalize_sdk_sums_usage_from_assistant_messages_once():
    from bench_core.events import normalize_sdk

    events = [
        {"type": "assistant/message", "data": {"turn": 1, "step": 1, "usage": {
            "inputTokens": 10, "outputTokens": 2, "totalTokens": 12}}},
        {"type": "step/end", "data": {"turn": 1, "step": 1}},
        # A stream that repeats usage on step/end must not be counted twice.
        {"type": "assistant/message", "data": {"turn": 1, "step": 2, "usage": {
            "inputTokens": 5, "outputTokens": 3, "totalTokens": 12, "cacheReadTokens": 4}}},
        {"type": "step/end", "data": {"turn": 1, "step": 2, "usage": {
            "inputTokens": 5, "outputTokens": 3, "totalTokens": 12, "cacheReadTokens": 4}}},
    ]
    out = normalize_sdk(events, session_id="s-usage")
    assert out.steps == 2
    assert out.usage == {"inputTokens": 15, "outputTokens": 5, "cacheReadTokens": 4}


def test_normalize_sdk_uses_step_end_usage_only_as_fallback():
    from bench_core.events import normalize_sdk

    events = [
        {"type": "assistant/message", "data": {"turn": 1, "step": 1, "message": {
            "role": "assistant", "content": [{"type": "text", "text": "done"}]}}},
        {"type": "step/end", "data": {"turn": 1, "step": 1, "usage": {
            "inputTokens": 7, "outputTokens": 1, "totalTokens": 8}}},
    ]
    out = normalize_sdk(events, session_id="s-fallback")
    assert out.steps == 1 and out.usage == {"inputTokens": 7, "outputTokens": 1}
    assert out.final_text == "done"


def _sample_events():
    return [
        {"type": "session", "seq": 0, "time": 1, "id": "session-abc"},
        {"type": "system/message", "seq": 1, "time": 100, "data": {"message": {
            "role": "system", "content": [{"type": "text", "text": "You are a careful analyst."}]}}},
        {"type": "user/message", "seq": 2, "time": 101, "data": {
            "content": [{"type": "text", "text": "What is in TASK.md?"}], "source": {"kind": "user"}}},
        {"type": "user/message", "seq": 3, "time": 102, "data": {
            "content": [{"type": "text", "text": "<system-reminder>cwd</system-reminder>"}],
            "source": {"kind": "runtime-context"}}},
        {"type": "step/start", "seq": 4, "data": {"turn": 1, "step": 1}},
        {"type": "assistant/message", "seq": 5, "time": 104, "data": {
            "turn": 1, "step": 1,
            "message": {
                "role": "assistant", "id": "msg-1",
                "source": {"kind": "model", "provider": "ark-agent-plan", "model": "deepseek-v4.1-flash",
                           "replayState": {"blocks": [{"type": "tool-call"}], "huge": "TRANSPORT-ONLY"}},
                "content": [
                    {"type": "reasoning", "text": "Let me read the file."},
                    {"type": "text", "text": "I will check TASK.md."},
                    {"type": "tool-call", "id": "c1", "name": "read", "arguments": "{\"file_path\":\"TASK.md\"}"},
                ]},
            "usage": {"inputTokens": 100, "outputTokens": 20, "totalTokens": 120},
            "stream": [{"type": "chunk", "chunk": {"text": "STREAM-ONLY"}}],
        }},
        {"type": "tool/call", "seq": 6, "data": {"turn": 1, "step": 1, "callId": "c1", "name": "read",
                                                  "arguments": "{\"file_path\":\"TASK.md\"}"}},
        {"type": "tool/result", "seq": 7, "time": 105, "data": {
            "turn": 1, "step": 1,
            "meta": {"lines": [{"number": 1, "text": "META-ONLY"}]},
            "message": {"role": "tool", "toolCallId": "c1", "isError": False, "content": [
                {"type": "text", "text": "The file says 42."},
                {"type": "image", "attachment": {"attachmentId": "sha256:abc", "mediaType": "image/png",
                                                  "bytes": 123, "width": 10, "height": 20, "name": "x.png"}},
            ]}}},
        {"type": "step/end", "seq": 8, "data": {"turn": 1, "step": 1}},
        {"type": "assistant/message", "seq": 9, "time": 106, "data": {
            "turn": 1, "step": 2,
            "message": {"role": "assistant", "id": "msg-2", "content": [{"type": "text", "text": "The answer is 42."}]},
            "usage": {"inputTokens": 10, "outputTokens": 5, "totalTokens": 21, "cacheReadTokens": 6},
        }},
        {"type": "step/end", "seq": 10, "data": {"turn": 1, "step": 2}},
        {"type": "turn/end", "seq": 11, "data": {"turn": 1, "reason": {"kind": "completed"}}},
    ]


def test_conversation_keeps_ordered_input_output_and_drops_transport_bags():
    from bench_core.conversation import build_conversation

    doc = build_conversation(_sample_events(), session_id="session-abc")
    msgs = doc["messages"]
    assert [m["role"] for m in msgs] == ["system", "user", "user", "assistant", "tool", "assistant"]
    assert msgs[1]["content"] == [{"type": "text", "text": "What is in TASK.md?"}]
    assert msgs[1]["source"] == "user" and msgs[2]["source"] == "runtime-context"

    first = msgs[3]
    assert first["turn"] == 1 and first["step"] == 1 and first["message_id"] == "msg-1"
    assert [b["type"] for b in first["content"]] == ["reasoning", "text", "tool-call"]
    assert first["content"][0]["text"] == "Let me read the file."
    assert first["content"][2] == {"type": "tool-call", "id": "c1", "name": "read",
                                   "arguments": {"file_path": "TASK.md"}}
    # Per-message usage stays exactly as DSH reported it (raw evidence).
    assert first["usage"] == {"inputTokens": 100, "outputTokens": 20, "totalTokens": 120}

    tool = msgs[4]
    assert tool["role"] == "tool" and tool["tool_call_id"] == "c1" and tool["name"] == "read"
    assert tool["is_error"] is False
    assert tool["content"][0] == {"type": "text", "text": "The file says 42."}
    assert tool["content"][1] == {"type": "image", "attachmentId": "sha256:abc", "mediaType": "image/png",
                                   "bytes": 123, "width": 10, "height": 20, "name": "x.png"}
    assert msgs[5]["content"] == [{"type": "text", "text": "The answer is 42."}]
    # Run total: minimal additive counters only (no derived totalTokens/cache duplicates).
    assert doc["usage"] == {"inputTokens": 110, "outputTokens": 25, "cacheReadTokens": 6}
    assert doc["message_count"] == 6 and doc["session_id"] == "session-abc"
    assert doc["model_calls"] == 2

    dumped = json.dumps(doc, ensure_ascii=False)
    for transport_only in ("TRANSPORT-ONLY", "STREAM-ONLY", "META-ONLY", "replayState", '"stream"'):
        assert transport_only not in dumped, transport_only


def test_export_conversation_reads_plain_and_zstd_logs(tmp_path):
    import pytest

    from bench_core.conversation import export_conversation, read_session_events

    home = tmp_path / "home"
    sdir = home / "sessions" / "cwd-key" / "session-abc"
    sdir.mkdir(parents=True)
    text = "\n".join(json.dumps(e, ensure_ascii=False) for e in _sample_events()) + "\n"
    plain = sdir / "session.v4.jsonl"
    plain.write_text(text, encoding="utf-8")

    events, log = read_session_events(home, "session-abc")
    assert len(events) == len(_sample_events()) and log == str(plain)
    out = tmp_path / "artifacts" / "conversation.json"
    doc = export_conversation(home, "session-abc", out)
    assert json.loads(out.read_text(encoding="utf-8")) == doc
    assert doc["usage"]["inputTokens"] == 110 and doc["usage"]["cacheReadTokens"] == 6
    assert doc["source_log"] == str(plain)

    zstd = pytest.importorskip("zstandard")
    plain.unlink()
    compressed = sdir / "session.v4.jsonl.zstd"
    compressed.write_bytes(zstd.ZstdCompressor().compress(text.encode("utf-8")))
    events2, log2 = read_session_events(home, "session-abc")
    assert len(events2) == len(events) and log2 == str(compressed)
    assert export_conversation(home, "session-abc", out)["message_count"] == 6

