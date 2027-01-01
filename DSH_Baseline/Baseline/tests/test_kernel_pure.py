"""Contracts and pure helpers for bench_core: patch building, event normalisation, tool bridge."""
import json

import pytest
import yaml


# --------------------------------------------------------------------------- events

def test_normalize_headless_pairs_tool_calls_and_sums_usage():
    from bench_core.events import normalize_headless

    lines = [
        {"type": "session", "sessionId": "s-1", "cwd": "X"},
        {"type": "status", "phase": "turn_start", "turn": 1},
        {"type": "status", "phase": "step_start", "turn": 1, "step": 1},
        {"type": "thinking", "text": "hmm"},
        {"type": "text", "text": "Let me check."},
        {"type": "tool_call", "callId": "c1", "tool": "get_current_weather", "input": {"location": "Paris"}},
        {"type": "tool_result", "callId": "c1", "status": "completed", "result": "sunny"},
        {"type": "status", "phase": "step_end", "turn": 1, "step": 1,
         "usage": {"inputTokens": 100, "outputTokens": 20, "totalTokens": 120}},
        {"type": "status", "phase": "step_start", "turn": 1, "step": 2},
        {"type": "tool_call", "callId": "c2", "tool": "get_current_weather", "input": {"location": "Nowhere"}},
        {"type": "tool_result", "callId": "c2", "status": "error", "result": "boom"},
        {"type": "status", "phase": "step_end", "turn": 1, "step": 2,
         "usage": {"inputTokens": 130, "outputTokens": 5, "totalTokens": 135}},
        {"type": "status", "phase": "turn_end", "turn": 1, "reason": {"kind": "completed"}},
        {"type": "final", "sessionId": "s-1", "reason": {"kind": "completed"}, "text": "It is sunny."},
    ]
    out = normalize_headless(lines)
    assert out.session_id == "s-1"
    assert out.final_text == "It is sunny."
    assert out.steps == 2
    assert out.usage["inputTokens"] == 230 and out.usage["outputTokens"] == 25
    # Only fundamental additive counters are stored. totalTokens is the full total
    # of one call (here 120 + 135), so it is derived: uncached input + output.
    assert "totalTokens" not in out.usage
    assert sum(out.usage.values()) == 120 + 135
    assert [t.name for t in out.tool_calls] == ["get_current_weather", "get_current_weather"]
    assert out.tool_calls[0].arguments == {"location": "Paris"}
    assert out.tool_calls[0].result == "sunny" and out.tool_calls[0].status == "completed"
    assert out.tool_calls[1].status == "error"


def test_normalize_headless_leaves_unpaired_call_pending_and_uses_text_when_no_final():
    from bench_core.events import normalize_headless

    lines = [
        {"type": "text", "text": "part1"},
        {"type": "text", "text": " part2"},
        {"type": "tool_call", "callId": "c9", "tool": "x", "input": {}},
    ]
    out = normalize_headless(lines)
    assert out.final_text == "part1 part2"
    assert out.tool_calls[0].status == "pending"
    assert out.session_id is None


def test_normalize_headless_fallback_prefers_answer_step_without_tool_calls():
    """A preamble text in a tool-calling step must not become the 'final answer'
    when the process was killed before writing its terminal `final` line."""
    from bench_core.events import normalize_headless

    lines = [
        {"type": "status", "phase": "step_start", "turn": 1, "step": 1},
        {"type": "text", "text": "I'll start by exploring."},
        {"type": "tool_call", "callId": "c1", "tool": "pwsh", "input": {"command": "ls"}},
        {"type": "tool_result", "callId": "c1", "status": "completed", "result": "a.txt"},
        {"type": "status", "phase": "step_end", "turn": 1, "step": 1},
        {"type": "status", "phase": "step_start", "turn": 1, "step": 2},
        {"type": "tool_call", "callId": "c2", "tool": "pwsh", "input": {"command": "cat a.txt"}},
        {"type": "tool_result", "callId": "c2", "status": "completed", "result": "hi"},
        {"type": "status", "phase": "step_end", "turn": 1, "step": 2},
        {"type": "status", "phase": "step_start", "turn": 1, "step": 3},
        {"type": "text", "text": "The answer is 42."},
        {"type": "status", "phase": "step_end", "turn": 1, "step": 3},
    ]
    out = normalize_headless(lines)
    assert out.final_text == "The answer is 42."
    # all-failure case: every step used tools -> no false "answer" from preambles
    only_tools = [x for x in lines if x.get("text") != "The answer is 42."]
    out2 = normalize_headless(only_tools)
    assert out2.final_text == ""


def test_normalize_headless_explicit_final_wins_over_step_candidate():
    from bench_core.events import normalize_headless

    lines = [
        {"type": "status", "phase": "step_start", "turn": 1, "step": 1},
        {"type": "text", "text": "answer"},
        {"type": "status", "phase": "step_end", "turn": 1, "step": 1},
        {"type": "final", "text": "the durable final", "reason": {"kind": "completed"}},
    ]
    assert normalize_headless(lines).final_text == "the durable final"


def test_normalize_sdk_events_reads_session_log_shapes():
    from bench_core.events import normalize_sdk

    events = [
        {"type": "turn/start", "data": {"turn": 1}},
        {"type": "step/start", "data": {"turn": 1, "step": 1}},
        {"type": "assistant/message", "data": {"message": {"role": "assistant", "content": [
            {"type": "reasoning", "text": "think"}, {"type": "text", "text": "hi"},
        ]}, "usage": {"inputTokens": 10, "outputTokens": 2}}},
        {"type": "tool/call", "data": {"callId": "c1", "name": "get_weather", "arguments": "{\"city\": \"Paris\"}"}},
        {"type": "tool/result", "data": {"message": {"role": "tool", "toolCallId": "c1", "isError": False,
                                                       "content": [{"type": "text", "text": "sunny"}]}}},
        {"type": "step/end", "data": {"turn": 1, "step": 1}},
        {"type": "turn/end", "data": {"turn": 1, "reason": {"kind": "completed"}}},
    ]
    out = normalize_sdk(events, session_id="s-2")
    assert out.session_id == "s-2"
    assert out.final_text == "hi"
    assert out.steps == 1
    assert out.usage["inputTokens"] == 10
    assert out.tool_calls[0].name == "get_weather"
    assert out.tool_calls[0].arguments == {"city": "Paris"}
    assert out.tool_calls[0].result == "sunny"
    assert out.tool_calls[0].status == "completed"
    assert out.reason == {"kind": "completed"}


# --------------------------------------------------------------------------- patches

def test_task_patch_has_model_persona_disable_list_and_no_secrets(tmp_path):
    from bench_core.patches import render_task_patch

    entries = render_task_patch(
        system_prompt="Follow the policy.\nNo more.",
        builtin_shell=False,
        builtin_fs=False,
        bridge={"path": r"C:\x\bridge.mjs", "url": "http://127.0.0.1:9999", "token": "tok"},
        profile="sdk",
        max_tokens=4096,
    )
    text = "\n".join("---\n" + yaml.safe_dump(e, sort_keys=False) for e in entries)
    doc = yaml.safe_load_all(text)
    parsed = [d for d in doc if d]
    flat = {e["id"]: e for e in parsed if "id" in e and "disabled" in e}
    # builtin tools are disabled by default; bridge row is inserted last
    for rid in ("tool-pwsh", "tool-fs", "tool-fs-search", "tool-bash", "tool-todo", "tool-goal",
                "tool-web", "subagent", "skill", "session-title-llm", "agent-instructions"):
        assert flat.get(rid, {}).get("disabled") is True, rid
    inserted = [r for e in parsed for r in e.get("insert", [])]
    assert inserted[-1]["id"] == "bench-tool-bridge"
    assert inserted[-1]["config"]["url"] == "http://127.0.0.1:9999"
    assert inserted[-1]["config"]["token"] == "tok"
    assert inserted[-1]["name"] == r"C:\x\bridge.mjs"
    persona = [e for e in parsed if e.get("id") == "system-prompt"][0]["config"]
    assert persona["personaPrefix"] == "Follow the policy.\nNo more."
    assert persona["includeHarnessIdentity"] is False and persona["includeRuntimeContext"] is False
    # only the env var NAME is in the patch; a sentinel secret must never appear
    from bench_core.patches import DEFAULT_PROVIDER
    assert DEFAULT_PROVIDER.api_key_env in text
    assert DEFAULT_PROVIDER.model in text
    assert "sk-sentinel-do-not-write" not in text


def test_task_patch_keeps_builtin_shell_and_fs_when_requested():
    from bench_core.patches import render_task_patch

    entries = render_task_patch(system_prompt="s", builtin_shell=True, builtin_fs=True,
                                bridge=None, max_tokens=None)
    flat = {e["id"]: e for e in entries if "id" in e}
    assert "tool-pwsh" not in flat
    assert "tool-bash" not in flat
    assert "tool-fs" not in flat
    assert flat["sandbox-policy"]["config"]["mode"] == "danger-full-access"
    assert flat["approval"]["config"]["policy"] == "never"


def test_image_offload_is_not_globally_disabled():
    from bench_core.patches import render_task_patch

    entries = render_task_patch(system_prompt="s", builtin_shell=True, builtin_fs=True)
    flat = {e["id"]: e for e in entries if "id" in e}
    assert flat.get("image-offload", {}).get("disabled") is not True
    assert "image-offload" not in flat


# --------------------------------------------------------------------------- bridge

def _post(url, payload, token=None):
    import urllib.request

    req = urllib.request.Request(url, data=json.dumps(payload).encode(), method="POST",
                                 headers={"Content-Type": "application/json",
                                          **({"X-Bridge-Token": token} if token else {})})
    with urllib.request.urlopen(req, timeout=10) as r:
        return r.status, json.loads(r.read().decode())


def _get(url, token=None):
    import urllib.request

    headers = {"X-Bridge-Token": token} if token else {}
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=10) as r:
        return r.status, json.loads(r.read().decode())


def test_tool_bridge_manifest_call_and_conclude_turn():
    from bench_core.bridge import ToolBridge
    from bench_core.contract import ToolSpec

    bridge = ToolBridge()
    bridge.register(ToolSpec("get_weather", "Get weather for a city", {
        "type": "object", "properties": {"city": {"type": "string"}}, "required": ["city"]},
        lambda a: {"content": "sunny in " + a["city"], "conclude_turn": True}))
    bridge.register(ToolSpec("echo", "Echo text", {"type": "object", "properties": {"text": {"type": "string"}}},
                             lambda a: a.get("text", "")))
    bridge.start()
    try:
        assert bridge.url.startswith("http://127.0.0.1:")
        status, doc = _get(bridge.url + "/manifest")
        assert status == 200
        by_name = {t["name"]: t for t in doc["tools"]}
        assert set(by_name) == {"get_weather", "echo"}
        assert by_name["get_weather"]["inputSchema"]["required"] == ["city"]

        status, out = _post(bridge.url + "/call", {"callId": "c1", "name": "get_weather", "arguments": {"city": "Paris"}})
        assert out == {"ok": True, "content": "sunny in Paris", "conclude_turn": True}
        status, out = _post(bridge.url + "/call", {"callId": "c2", "name": "echo", "arguments": {"text": "hola"}})
        assert out == {"ok": True, "content": "hola", "conclude_turn": False}
        assert [c.name for c in bridge.calls] == ["get_weather", "echo"]
        assert bridge.calls[0].status == "completed"
    finally:
        bridge.close()


def test_tool_bridge_reports_handler_error_as_tool_error_and_unknown_tool():
    from bench_core.bridge import ToolBridge
    from bench_core.contract import ToolSpec

    def boom(args):
        raise ValueError("bad city")

    bridge = ToolBridge()
    bridge.register(ToolSpec("boom", "fails", {"type": "object"}, boom))
    bridge.start()
    try:
        _, out = _post(bridge.url + "/call", {"callId": "c1", "name": "boom", "arguments": {}})
        assert out["ok"] is False and "bad city" in out["content"]
        assert bridge.calls[-1].status == "error"
        _, out = _post(bridge.url + "/call", {"callId": "c2", "name": "nope", "arguments": {}})
        assert out["ok"] is False and "nope" in out["content"]
    finally:
        bridge.close()


def test_tool_bridge_rejects_wrong_token_when_set():
    from bench_core.bridge import ToolBridge
    from bench_core.contract import ToolSpec
    import urllib.error

    bridge = ToolBridge(token="sekrit")
    bridge.register(ToolSpec("echo", "e", {"type": "object"}, lambda a: "x"))
    bridge.start()
    try:
        with pytest.raises(urllib.error.HTTPError) as ei:
            _get(bridge.url + "/manifest")
        assert ei.value.code == 403
        status, _ = _get(bridge.url + "/manifest", "sekrit")
        assert status == 200
    finally:
        bridge.close()
