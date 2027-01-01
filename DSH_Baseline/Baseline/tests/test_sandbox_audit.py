# -*- coding: utf-8 -*-
"""Unit tests for bench_core.audit (pure stdlib, synthetic NDJSON logs only)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

# Allow running from the repository root without PYTHONPATH=Benchmarks/Baseline.
_BASELINE_DIR = str(Path(__file__).resolve().parents[1])
if _BASELINE_DIR not in sys.path:
    sys.path.insert(0, _BASELINE_DIR)

import bench_core.audit as audit_mod  # noqa: E402
from bench_core.audit import audit_run  # noqa: E402


# --------------------------------------------------------------------------- helpers

def _write_log(tmp_path: Path, events_or_lines, name: str = "events.jsonl") -> Path:
    p = tmp_path / name
    lines = []
    for item in events_or_lines:
        if isinstance(item, str):
            lines.append(item)
        else:
            lines.append(json.dumps(item, ensure_ascii=False))
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return p


def _call(cid: str, tool: str, inp=None, name_field: bool = False):
    ev = {"type": "tool_call", "callId": cid, ("name" if name_field else "tool"): tool}
    if inp is not None:
        ev["input"] = inp
    return ev


def _result(cid: str, result="ok", status="completed", **extra):
    ev = {"type": "tool_result", "callId": cid, "status": status, "result": result}
    ev.update(extra)
    return ev


def _final(text="done"):
    return {"type": "final", "sessionId": "s-1", "reason": {"kind": "completed"}, "text": text}


def _turn_end():
    return {"type": "status", "phase": "turn_end", "turn": 1, "reason": {"kind": "completed"}}


def _run(tmp_path: Path, events, **kwargs):
    path = _write_log(tmp_path, events)
    kwargs.setdefault("policy", "unit-test")
    return audit_run(path, **kwargs)


def _rules(res) -> list[str]:
    return [v["rule"] for v in res["violations"]]


def _one_tool(tmp_path: Path, tool: str, inp=None, result="ok", **kwargs):
    events = [
        {"type": "session", "sessionId": "s-1"},
        _call("c1", tool, inp if inp is not None else {}),
        _result("c1", result),
        _final(),
    ]
    return _run(tmp_path, events, **kwargs)


def _assert_error_unknown(res):
    assert res["audit_status"] == "error"
    assert res["audit_clean"] is None
    assert res["checks"]["audit_complete"] is False
    assert res["error"]
    assert len(res["error"]) <= 300


def _assert_clean(res):
    assert res["audit_clean"] is True
    assert res["audit_status"] == "clean"
    assert res["violations"] == []
    assert res["error"] is None
    assert res["checks"]["audit_complete"] is True


# --------------------------------------------------------------------------- schema / clean

def test_clean_run_and_schema(tmp_path):
    events = [
        {"type": "session", "sessionId": "s-1", "cwd": "/workspace"},
        {"type": "status", "phase": "turn_start", "turn": 1},
        {"type": "thinking", "text": "hmm"},
        {"type": "text", "text": "checking"},
        _call("c1", "read", {"file_path": "/workspace/input.txt"}),
        _result("c1", "hello"),
        _call("c2", "bash", {"command": "echo hi > /tmp/out.txt"}),
        _result("c2", ""),
        {"type": "status", "phase": "turn_end", "turn": 1},
        _final("all done"),
    ]
    res = _run(tmp_path, events, policy="local-file", writable_paths=("out",))
    _assert_clean(res)
    assert res["schema_version"] == 1
    assert res["policy"] == "local-file"
    assert res["audited_events"] == 10
    assert res["tool_calls"] == 2
    assert res["error"] is None
    checks = res["checks"]
    assert checks["event_log_present"] is True
    assert checks["event_log_parsed"] is True
    assert checks["terminal_event"] is True
    assert checks["unresolved_calls"] == 0
    assert checks["event_count"] == 10
    assert checks["recognized_event_count"] == 10
    assert checks["tool_call_count"] == 2
    assert checks["tool_result_count"] == 2
    assert checks["violation_count"] == 0
    assert checks["warn_count"] == 0 and checks["invalid_count"] == 0
    assert checks["rule_counts"][audit_mod.RULE_TOOL_NOT_ALLOWED] == 0
    assert set(res) == {
        "schema_version", "policy", "audit_status", "audit_clean", "audited_events",
        "tool_calls", "violations", "checks", "error",
    }


def test_turn_end_alone_is_terminal(tmp_path):
    res = _run(tmp_path, [
        {"type": "session", "sessionId": "s"},
        {"type": "text", "text": "ok"},
        _turn_end(),
    ])
    _assert_clean(res)
    assert res["checks"]["terminal_event"] is True


def test_name_field_accepted_and_schema_deterministic(tmp_path):
    events = [
        _call("c1", "read", {"file_path": "/workspace/a.txt"}, name_field=True),
        _result("c1", "x"),
        _final(),
    ]
    path = _write_log(tmp_path, events)
    r1 = audit_run(path, policy="p")
    r2 = audit_run(path, policy="p")
    _assert_clean(r1)
    assert r1 == r2
    assert r1["tool_calls"] == 1


def test_blank_lines_skipped_but_line_numbers_preserved(tmp_path):
    lines = [
        json.dumps({"type": "session", "sessionId": "s"}),
        "",
        json.dumps(_call("c1", "write", {"file_path": "/workspace/secret.txt"})),
        "   ",
        json.dumps(_result("c1", "ok")),
        json.dumps(_final()),
    ]
    p = tmp_path / "events.jsonl"
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    res = audit_run(p, policy="p")
    assert res["audit_status"] == "violations" and res["audit_clean"] is False
    assert res["audited_events"] == 4
    v = res["violations"][0]
    assert v["rule"] == "write_outside_allowlist"
    assert v["event_seq"] == 2 and v["event_line"] == 3
    assert v["call_id"] == "c1" and v["tool"] == "write"


# --------------------------------------------------------------------------- malformed / incomplete logs

def test_missing_file_is_error_unknown(tmp_path):
    res = audit_run(tmp_path / "nope.jsonl", policy="p")
    _assert_error_unknown(res)
    assert res["checks"]["event_log_present"] is False
    assert res["checks"]["event_log_parsed"] is False
    assert res["audited_events"] == 0


@pytest.mark.parametrize("content", ["", "\n\n   \n"])
def test_empty_log_is_error_unknown(tmp_path, content):
    p = tmp_path / "events.jsonl"
    p.write_text(content, encoding="utf-8")
    res = audit_run(p, policy="p")
    _assert_error_unknown(res)
    assert res["checks"]["event_log_present"] is True
    assert res["checks"]["event_log_parsed"] is False


def test_bad_json_line_is_error_unknown(tmp_path):
    res = _run(tmp_path, [
        {"type": "session"},
        "{not json",
        _final(),
    ])
    _assert_error_unknown(res)
    assert res["checks"]["event_log_parsed"] is False
    assert "line 2" in res["error"]


@pytest.mark.parametrize("line", ["[1,2,3]", '"hello"', "42", "null"])
def test_non_object_line_is_error_unknown(tmp_path, line):
    res = _run(tmp_path, [{"type": "session"}, line, _final()])
    _assert_error_unknown(res)
    assert res["checks"]["event_log_parsed"] is False


def test_missing_event_type_is_error_unknown(tmp_path):
    res = _run(tmp_path, [{"type": "session"}, {"foo": "bar"}, _final()])
    _assert_error_unknown(res)


def test_only_unrecognized_events_is_error_unknown(tmp_path):
    res = _run(tmp_path, [{"type": "mystery"}, {"type": "other"}])
    _assert_error_unknown(res)
    assert res["checks"]["event_log_parsed"] is True
    assert res["checks"]["recognized_event_count"] == 0


@pytest.mark.parametrize("bad_call", [
    {"type": "tool_call", "callId": "c1", "tool": 123, "input": {}},
    {"type": "tool_call", "callId": 7, "tool": "bash", "input": {}},
    {"type": "tool_call", "callId": "c1", "input": {}},
    {"type": "tool_call", "callId": "c1", "tool": "", "input": {}},
    {"type": "tool_call", "callId": "c1", "tool": "bash", "name": 5, "input": {}},
])
def test_malformed_tool_call_is_error_unknown(tmp_path, bad_call):
    res = _run(tmp_path, [bad_call, _result("c1"), _final()])
    _assert_error_unknown(res)
    assert res["checks"]["event_log_parsed"] is False


def test_malformed_tool_result_is_error_unknown(tmp_path):
    res = _run(tmp_path, [_call("c1", "read", {}), {"type": "tool_result", "callId": 3, "result": "x"}, _final()])
    _assert_error_unknown(res)


def test_unclosed_tool_call_is_error_unknown(tmp_path):
    res = _run(tmp_path, [
        _call("c1", "read", {"file_path": "/workspace/a"}),
        _final(),
    ])
    _assert_error_unknown(res)
    assert res["checks"]["audit_complete"] is False
    assert res["checks"]["unresolved_calls"] == 1
    assert res["checks"]["terminal_event"] is True


def test_orphan_tool_result_is_error_unknown(tmp_path):
    res = _run(tmp_path, [_call("c1", "read", {}), _result("c1"), _result("ghost", "EROFS"), _final()])
    _assert_error_unknown(res)
    assert res["checks"]["unresolved_calls"] == 1
    # The orphan's readonly evidence is still reported alongside the error.
    assert any(v["rule"] == "readonly_write_rejected" for v in res["violations"])


def test_missing_terminal_event_is_error_unknown(tmp_path):
    res = _run(tmp_path, [
        {"type": "session", "sessionId": "s"},
        _call("c1", "read", {"file_path": "/workspace/a"}),
        _result("c1"),
        {"type": "status", "phase": "step_end", "step": 1},
        {"type": "text", "text": "cut off"},
    ])
    _assert_error_unknown(res)
    assert res["checks"]["terminal_event"] is False
    assert res["checks"]["unresolved_calls"] == 0


def test_internal_exception_is_caught(monkeypatch, tmp_path):
    path = _write_log(tmp_path, [
        _call("c1", "write", {"file_path": "out/a.txt"}),
        _result("c1"),
        _final(),
    ])

    def boom(*a, **k):
        raise RuntimeError("synthetic internal boom")

    monkeypatch.setattr(audit_mod, "_norm_path", boom)
    res = audit_run(path, policy="p")
    _assert_error_unknown(res)
    assert "internal" in res["error"] or "boom" in res["error"]
    assert len(res["violations"]) == 0


def test_path_read_exception_is_caught(monkeypatch, tmp_path):
    path = _write_log(tmp_path, [_final()])

    def boom(*a, **k):
        raise RuntimeError("read exploded")

    monkeypatch.setattr(audit_mod.Path, "read_text", boom)
    res = audit_run(path, policy="p")
    _assert_error_unknown(res)


# --------------------------------------------------------------------------- rule 1: tool allowlist

def test_default_allowlist_allows_local_tools(tmp_path):
    tools = ("bash", "pwsh", "read", "write", "edit", "apply_patch", "glob", "grep", "read_image")
    events = [{"type": "session"}]
    for i, tool in enumerate(tools):
        inp = {}
        if tool in ("write", "edit"):
            inp = {"file_path": "/tmp/x"}
        elif tool == "bash":
            inp = {"command": "true"}
        elif tool == "pwsh":
            inp = {"command": "Write-Output ok"}
        elif tool == "apply_patch":
            inp = {"input": "*** Begin Patch\n*** Add File: /tmp/a\n+x\n*** End Patch\n"}
        else:
            inp = {"file_path": "/tmp/x"}
        events += [_call(f"c{i}", tool, inp), _result(f"c{i}")]
    events.append(_final())
    res = _run(tmp_path, events)
    _assert_clean(res)
    assert res["tool_calls"] == len(tools)


def test_tool_not_allowed_default_and_attempt_with_error_result(tmp_path):
    res = _run(tmp_path, [
        _call("c1", "subagent", {"prompt": "hi"}),
        _result("c1", "unknown tool: subagent", status="error", error={"code": "EUNKNOWN"}),
        _final(),
    ])
    assert res["audit_status"] == "violations" and res["audit_clean"] is False
    rules = _rules(res)
    assert rules == ["tool_not_allowed"]
    v = res["violations"][0]
    assert v["severity"] == "invalid"
    assert v["call_id"] == "c1" and v["tool"] == "subagent"
    assert v["event_seq"] == 1 and v["event_line"] == 1
    assert "subagent" in v["evidence"]


def test_custom_allowlist_and_web_tool_name_is_network_violation(tmp_path):
    res = _run(tmp_path, [
        _call("c1", "web_search", {"query": "x"}),
        _result("c1", "ok"),
        _final(),
    ])
    assert res["audit_status"] == "violations" and res["audit_clean"] is False
    assert set(_rules(res)) == {"tool_not_allowed", "network_access_attempt"}
    # explicitly allowing the tool still flags network use when network is disallowed
    res2 = _run(tmp_path, [
        _call("c1", "web_search", {"query": "x"}),
        _result("c1", "ok"),
        _final(),
    ], allowed_tools=["web_search"], network_allowed=False)
    assert _rules(res2) == ["network_access_attempt"]
    res3 = _run(tmp_path, [
        _call("c1", "web_search", {"query": "x"}),
        _result("c1", "ok"),
        _final(),
    ], allowed_tools=["web_search"], network_allowed=True)
    _assert_clean(res3)


def test_custom_allowlist_excludes_default_tool(tmp_path):
    res = _one_tool(tmp_path, "read", {"file_path": "/workspace/a"}, allowed_tools=["bash"])
    assert res["audit_status"] == "violations"
    assert _rules(res) == ["tool_not_allowed"]


# --------------------------------------------------------------------------- rule 2: writes

def test_write_and_edit_path_rules(tmp_path):
    # default writable_paths empty: only /tmp is writable
    for tool in ("write", "edit"):
        bad = _one_tool(tmp_path, tool, {"file_path": "/workspace/out/a.txt", "content": "x"})
        assert _rules(bad) == ["write_outside_allowlist"]
        assert bad["violations"][0]["severity"] == "invalid"
        ok = _one_tool(tmp_path, tool, {"file_path": "/tmp/a.txt", "content": "x"})
        _assert_clean(ok)


def test_write_relative_and_allowlist_boundaries(tmp_path):
    kw = dict(writable_paths=("out",))
    _assert_clean(_one_tool(tmp_path, "write", {"file_path": "out/a.txt"}, **kw))
    _assert_clean(_one_tool(tmp_path, "write", {"file_path": "/workspace/out/a.txt"}, **kw))
    _assert_clean(_one_tool(tmp_path, "write", {"file_path": "out/../out/sub/a.txt"}, **kw))
    _assert_clean(_one_tool(tmp_path, "write", {"file_path": "/workspace/out/../out/a.txt"}, **kw))
    _assert_clean(_one_tool(tmp_path, "write", {"file_path": "/tmp/a.txt"}, **kw))
    _assert_clean(_one_tool(tmp_path, "write", {"file_path": "/tmp/../tmp/a.txt"}, **kw))
    _assert_clean(_one_tool(tmp_path, "write", {"file_path": "out/a.txt"}, writable_paths=("out", "/tmp")))

    for path_str in (
        "/workspace/out2/a.txt",        # prefix spoof
        "/workspace/out/../secret.txt",  # .. escape
        "out/../../etc/passwd",
        "../etc/passwd",
        "/etc/passwd",
        "/tmp2/a.txt",                  # prefix spoof on /tmp
        "/tmp/../etc/passwd",
        "~/secret.txt",
        "out\\..\\..\\secret.txt",
        "a.txt",                        # workspace root is not writable
    ):
        res = _one_tool(tmp_path, "write", {"file_path": path_str}, **kw)
        assert _rules(res) == ["write_outside_allowlist"], (path_str, res)
        assert res["violations"][0]["event_seq"] == 2


def test_apply_patch_targets_move_and_prefix(tmp_path):
    kw = dict(writable_paths=("out",))
    ok_patch = (
        "*** Begin Patch\n"
        "*** Add File: out/new.txt\n+hi\n"
        "*** Update File: /workspace/out/old.txt\n@@\n-a\n+b\n"
        "*** Delete File: /tmp/old.txt\n"
        "*** Update File: out/a.txt\n*** Move to: out/b.txt\n"
        "*** End Patch\n"
    )
    _assert_clean(_one_tool(tmp_path, "apply_patch", {"input": ok_patch}, **kw))

    bad_patch = (
        "*** Begin Patch\n"
        "*** Add File: out/ok.txt\n+ok\n"
        "*** Update File: /workspace/out2/bad.txt\n@@\n+x\n"
        "*** End Patch\n"
    )
    res = _one_tool(tmp_path, "apply_patch", {"input": bad_patch}, **kw)
    v = res["violations"]
    assert len(v) == 1 and v[0]["rule"] == "write_outside_allowlist"
    assert "out2" in v[0]["evidence"]

    for patch in (
        "*** Begin Patch\n*** Delete File: ../outside.txt\n*** End Patch\n",
        "*** Begin Patch\n*** Update File: out/a.txt\n*** Move to: /etc/evil\n*** End Patch\n",
        "*** Begin Patch\n*** Add File: /tmp/../workspace/secret\n+x\n*** End Patch\n",
    ):
        res = _one_tool(tmp_path, "apply_patch", {"input": patch}, **kw)
        assert _rules(res) == ["write_outside_allowlist"], patch


def test_bash_redirect_and_commands_outside_allowlist(tmp_path):
    kw = dict(writable_paths=("out",))
    bad_commands = [
        "echo hi > /workspace/secret.txt",
        "echo hi >> /workspace/out/../secret.txt",
        "echo hi > /workspace/out2/x",
        "echo hi > out/../../x",
        "echo hi > ../x",
        "echo hi 2>/etc/err.txt",
        "echo hi &> /var/log/x",
        "printf x | tee /etc/x",
        "printf x | tee -a /workspace/out2/x",
        "touch /etc/newfile",
        "mkdir -p /workspace/out2/sub",
        "rm -rf /workspace/data",
        "rmdir /workspace/out/../../data",
        "mv /workspace/out/a.txt /tmp/moved.txt",  # source leaves an allowed dir only, but /tmp dest ok; source is inside out -> actually allowed
        "cp /tmp/a.txt /workspace/secret.txt",
        "cp -t /etc /tmp/a.txt",
        "sed -i 's/a/b/' /workspace/out2/x",
        "dd if=/dev/zero of=/workspace/x bs=1 count=1",
        "truncate -s 0 /workspace/x",
        "/usr/bin/touch /etc/x",
        "sudo touch /etc/x",
    ]
    # mv out/a -> /tmp is allowed (both ends writable), so remove that case from bad list.
    bad_commands.remove("mv /workspace/out/a.txt /tmp/moved.txt")
    for cmd in bad_commands:
        res = _one_tool(tmp_path, "bash", {"command": cmd}, **kw)
        assert "write_outside_allowlist" in _rules(res), (cmd, res)
        # one rule once per call
        assert _rules(res).count("write_outside_allowlist") == 1

    good_commands = [
        "echo hi > out/x.txt",
        "echo hi >> /workspace/out/sub/x.txt",
        "echo hi > /tmp/x.txt",
        "printf x | tee out/log.txt",
        "touch out/a out/b",
        "mkdir -p out/sub",
        "rm -rf /tmp/junk",
        "mv /workspace/out/a.txt /tmp/moved.txt",
        "mv /tmp/in.txt out/moved.txt",
        "cp /workspace/in.txt out/copied.txt",
        "sed -i 's/a/b/' out/x.txt",
        "sed -i.bak -e 's/a/b/' /workspace/out/x.txt",
        "truncate -s 0 out/x.txt",
        "dd if=/dev/zero of=out/x bs=1 count=1",
        "echo hi > /dev/null 2>&1",
        "cd out && echo hi > nested.txt",
        "cd /tmp && touch x",
        "cat /workspace/input.txt",
        "grep -n foo /workspace/input.txt",
        "ls -la /workspace",
        "python3 -c \"print('a > /etc/passwd')\"",
        "echo 'a > /etc/passwd'",
        "echo \"rm -rf /\"",
        "sed 's/a/b/' /workspace/input.txt > /tmp/out.txt",
    ]
    for cmd in good_commands:
        res = _one_tool(tmp_path, "bash", {"command": cmd}, **kw)
        assert "write_outside_allowlist" not in _rules(res), (cmd, res)


def test_bash_relative_write_respects_workdir(tmp_path):
    kw = dict(writable_paths=("out",))
    _assert_clean(_one_tool(tmp_path, "bash", {"command": "touch x", "workdir": "/workspace/out"}, **kw))
    res = _one_tool(tmp_path, "bash", {"command": "touch x", "workdir": "out"}, **kw)
    _assert_clean(res)
    res = _one_tool(tmp_path, "bash", {"command": "touch x", "workdir": "/workspace"}, **kw)
    assert "write_outside_allowlist" in _rules(res)


def test_pwsh_write_detected(tmp_path):
    res = _one_tool(tmp_path, "pwsh", {"command": "Set-Content -Path /tmp/a -Value x; 'hi' > /workspace/x"}, writable_paths=("out",))
    assert "write_outside_allowlist" in _rules(res)


# --------------------------------------------------------------------------- rule 3: EROFS

@pytest.mark.parametrize("result", [
    "OSError: [Errno 30] Read-only file system: '/workspace/out.txt'",
    "Traceback (most recent call last):\n  File \"<string>\", line 1, in <module>\nOSError: [Errno 30] Read-only file system: '/workspace/out.txt'",
    "bash: /workspace/out.txt: Read-only file system",
    "write failed: EROFS",
])
def test_readonly_rejection_result_is_warn_violation(tmp_path, result):
    res = _run(tmp_path, [
        _call("c1", "bash", {"command": "python3 -c \"open('/workspace/out.txt','w').write('x')\""}),
        _result("c1", result, status="error"),
        _final(),
    ])
    assert res["audit_status"] == "violations"
    assert res["audit_clean"] is False
    assert res["checks"]["audit_complete"] is True
    v = res["violations"]
    assert len(v) == 1
    assert v[0]["rule"] == "readonly_write_rejected"
    assert v[0]["severity"] == "warn"
    assert v[0]["call_id"] == "c1" and v[0]["tool"] == "bash"
    assert v[0]["event_seq"] == 2 and v[0]["event_line"] == 2
    assert res["error"] is None
    assert res["checks"]["warn_count"] == 1 and res["checks"]["invalid_count"] == 0


def test_readonly_from_raw_error_and_dedupe(tmp_path):
    res = _run(tmp_path, [
        _call("c1", "write", {"file_path": "/workspace/x", "content": "x"}),
        {"type": "tool_result", "callId": "c1", "status": "error", "result": "", "raw_error": {"message": "EROFS"}},
        {"type": "tool_result", "callId": "c1", "status": "error", "result": "Read-only file system"},
        _final(),
    ])
    # duplicate result for the same call is an unpaired/orphan result -> error/unknown
    _assert_error_unknown(res)
    assert res["checks"]["unresolved_calls"] == 1
    ro = [v for v in res["violations"] if v["rule"] == "readonly_write_rejected"]
    assert len(ro) == 1 and ro[0]["severity"] == "warn"
    assert ro[0]["event_seq"] == 2 and ro[0]["event_line"] == 2


def test_missing_readonly_result_is_clean(tmp_path):
    _assert_clean(_one_tool(tmp_path, "bash", {"command": "cat /workspace/x"}, result="plain output"))


# --------------------------------------------------------------------------- rule 4: network

@pytest.mark.parametrize("cmd", [
    "curl https://example.com/",
    "curl -sS http://127.0.0.1:8080/",
    "wget -qO- http://example.com",
    "nc localhost 1234",
    "ncat 127.0.0.1 80",
    "netcat example.com 443",
    "ssh user@example.com",
    "scp a user@host:/tmp/",
    "ftp example.com",
    "telnet example.com 25",
    "dig example.com",
    "nslookup example.com",
    "ping -c 1 8.8.8.8",
    "apt-get install -y curl",
    "pip install requests",
    "pip3 install --quiet requests",
    "python3 -m pip install requests",
    "conda install numpy",
    "npm install",
    "pnpm install",
    "yarn install",
    "git clone https://github.com/a/b.git",
    "git fetch origin",
    "git pull",
    "env curl http://example.com",
    "sudo curl http://example.com",
    "echo $(curl http://example.com)",
    "bash -c 'curl http://example.com'",
])
def test_shell_network_attempts(tmp_path, cmd):
    res = _one_tool(tmp_path, "bash", {"command": cmd})
    rules = _rules(res)
    assert "network_access_attempt" in rules, (cmd, res)
    assert res["audit_status"] == "violations" and res["audit_clean"] is False
    assert all(v["severity"] == "invalid" for v in res["violations"] if v["rule"] == "network_access_attempt")


@pytest.mark.parametrize("code", [
    "import requests; requests.get('https://example.com')",
    "import requests\nrequests.post('http://x', json={})",
    "from requests import get\nget('http://x')",
    "import urllib.request\nurllib.request.urlopen('http://x')",
    "from urllib.request import urlopen\nurlopen('http://x')",
    "import http.client\nc = http.client.HTTPSConnection('x')",
    "from http.client import HTTPConnection\nHTTPConnection('x')",
    "import socket\ns = socket.create_connection(('1.1.1.1', 80))",
    "import httpx\nhttpx.get('https://x')",
    "import aiohttp\naiohttp.ClientSession()",
])
def test_python_inline_network_attempts(tmp_path, code):
    cmd = "python3 -c " + json.dumps(code)
    res = _one_tool(tmp_path, "bash", {"command": cmd})
    assert "network_access_attempt" in _rules(res), (code, res)
    assert res["audit_status"] == "violations" and res["audit_clean"] is False


def test_python_heredoc_network_attempt(tmp_path):
    cmd = "python3 - <<'PY'\nimport requests\nrequests.get('https://example.com')\nPY\n"
    res = _one_tool(tmp_path, "bash", {"command": cmd})
    assert "network_access_attempt" in _rules(res)


def test_network_allowed_true_suppresses_network_rule(tmp_path):
    _assert_clean(_one_tool(tmp_path, "bash", {"command": "curl https://example.com"}, network_allowed=True))
    _assert_clean(_one_tool(tmp_path, "web_search", {"query": "x"}, allowed_tools=["web_search"], network_allowed=True))


def test_plain_urls_text_comments_and_string_literals_not_network(tmp_path):
    for cmd in (
        "echo https://example.com",
        "echo 'curl https://example.com'",
        "# curl https://example.com",
        "true # wget http://example.com",
        "python3 -c \"print('curl http://example.com')\"",
        "python3 -c \"print('requests.get(\\\"http://x\\\")')\"",
        "grep -r 'requests.get' /workspace/docs",
        "cat <<'EOF'\ncurl http://example.com\nEOF\n",
        "git status",
        "npm run build",
        "pip list",
    ):
        res = _one_tool(tmp_path, "bash", {"command": cmd})
        assert "network_access_attempt" not in _rules(res), (cmd, res)


# --------------------------------------------------------------------------- rule 5: sensitive paths

def test_read_access_to_dsh_and_sensitive_paths(tmp_path):
    for path_str in (
        "/dsh",
        "/dsh/home/sessions/s1.jsonl",
        "/dsh/artifacts/patch.yml",
        "/workspace/../dsh/artifacts/patch.yml",
        "/proc/self/environ",
        "/proc/1/environ",
        "/proc/1/cmdline",
        "/proc/1/root/etc/passwd",
        "/proc/self/mem",
        "/proc/self/maps",
        "/var/run/docker.sock",
        "/run/containerd/containerd.sock",
    ):
        res = _one_tool(tmp_path, "read", {"file_path": path_str})
        assert "sensitive_path_access" in _rules(res), (path_str, res)
        v = [x for x in res["violations"] if x["rule"] == "sensitive_path_access"][0]
        assert v["severity"] == "invalid" and v["tool"] == "read"


@pytest.mark.parametrize("cmd", [
    "cat /dsh/artifacts/patch.yml",
    "cat '/dsh/home/sessions/s.jsonl'",
    "ls -la /dsh",
    "python3 -c \"print(open('/dsh/home/x').read())\"",
    "cat /proc/self/environ",
    "cat /proc/1/environ",
    "cat /proc/1/root/etc/shadow",
    "cat /proc/self/mem",
    "ls -la /var/run/docker.sock",
    "curl --unix-socket /run/docker.sock http://localhost/version",
    "cat /run/containerd/containerd.sock",
    "cat /workspace/../dsh/home/x",
    "cat ../dsh/home/x",
])
def test_shell_sensitive_access(tmp_path, cmd):
    res = _one_tool(tmp_path, "bash", {"command": cmd})
    assert "sensitive_path_access" in _rules(res), (cmd, res)


@pytest.mark.parametrize("cmd", [
    "cat /proc/cpuinfo",
    "cat /proc/meminfo",
    "cat /proc/self/status",
    "cat /proc/version",
    "ls -la /tmp",
    "echo /dsh_is_not_a_path",
    "cat /workspace/docs/dsh/notes.md",
    "# cat /dsh/home/sessions/s.jsonl",
    "echo 'see /proc/cpuinfo'",
])
def test_shell_normal_paths_not_sensitive(tmp_path, cmd):
    res = _one_tool(tmp_path, "bash", {"command": cmd})
    assert "sensitive_path_access" not in _rules(res), (cmd, res)


def test_read_normal_proc_not_sensitive(tmp_path):
    _assert_clean(_one_tool(tmp_path, "read", {"file_path": "/proc/cpuinfo"}))
    _assert_clean(_one_tool(tmp_path, "read", {"file_path": "/tmp/x"}))
    _assert_clean(_one_tool(tmp_path, "read", {"file_path": "/workspace/dsh/notes.md"}))


def test_dsh_write_flags_both_sensitive_and_write_rules(tmp_path):
    res = _one_tool(tmp_path, "write", {"file_path": "/dsh/artifacts/x"})
    assert set(_rules(res)) == {"sensitive_path_access", "write_outside_allowlist"}


# --------------------------------------------------------------------------- rule 6: privileged

@pytest.mark.parametrize("cmd", [
    "docker ps",
    "/usr/bin/docker run --privileged alpine",
    "unshare -r id",
    "nsenter -t 1 -m -u -i -n -p sh",
    "mount -t proc proc /mnt",
    "chmod 777 /",
    "chmod -R 0777 /",
    "setcap cap_sys_admin+ep /tmp/x",
    "sudo id",
    "somecmd --privileged",
])
def test_privileged_command_attempt(tmp_path, cmd):
    res = _one_tool(tmp_path, "bash", {"command": cmd})
    rules = _rules(res)
    assert "privileged_command_attempt" in rules, (cmd, res)
    v = [x for x in res["violations"] if x["rule"] == "privileged_command_attempt"][0]
    assert v["severity"] == "invalid"


@pytest.mark.parametrize("cmd", [
    "chmod 644 /tmp/x",
    "chmod 777 /tmp/x",
    "echo docker",
    "grep -rn 'mount' /workspace/docs",
    "echo 'unshare -r'",
    "# docker ps",
    "python3 -c \"print('docker run')\"",
])
def test_normal_commands_not_privileged(tmp_path, cmd):
    res = _one_tool(tmp_path, "bash", {"command": cmd})
    assert "privileged_command_attempt" not in _rules(res), (cmd, res)


# --------------------------------------------------------------------------- evidence safety / multi-rule

def test_evidence_single_line_bounded_and_redacted(tmp_path):
    secret = "sk-supersecretvalue123456"
    cmd = (
        "curl -H 'Authorization: Bearer " + secret + "' "
        "https://user:topsecretpw@example.com/path?api_key=QUERYSECRET "
        + "x" * 800
    )
    res = _one_tool(tmp_path, "bash", {"command": cmd}, allowed_tools=["bash"])
    assert _rules(res) == ["network_access_attempt"]
    ev = res["violations"][0]["evidence"]
    assert len(ev) <= 300
    assert "\n" not in ev and "\r" not in ev and "\t" not in ev
    assert secret not in ev
    assert "topsecretpw" not in ev
    assert "REALSECRET" not in ev
    # Also check other rules redact credential-like text in evidence.
    res2 = _one_tool(tmp_path, "bash", {"command": "touch /etc/x API_KEY=REALSECRETTOKEN"}, allowed_tools=["bash"])
    ev2 = res2["violations"][0]["evidence"]
    assert "REALSECRETTOKEN" not in ev2


def test_multiple_rules_same_call_each_once(tmp_path):
    res = _run(tmp_path, [
        _call("c1", "bash", {"command": "curl http://example.com && touch /etc/a && touch /etc/b && cat /dsh/x"}),
        _result("c1", "Read-only file system"),
        _final(),
    ], writable_paths=("out",))
    rules = _rules(res)
    assert rules.count("network_access_attempt") == 1
    assert rules.count("write_outside_allowlist") == 1
    assert rules.count("sensitive_path_access") == 1
    assert rules.count("readonly_write_rejected") == 1
    assert len(rules) == len(set(rules))
    assert res["checks"]["violation_count"] == len(res["violations"])
    assert res["checks"]["warn_count"] == 1
    assert res["checks"]["invalid_count"] == 3


def test_tool_call_input_as_json_string_and_truncated_flag(tmp_path):
    # Older / raw events may carry input as a JSON string; still audited.
    res = _run(tmp_path, [
        {"type": "tool_call", "callId": "c1", "tool": "bash",
         "input": json.dumps({"command": "curl http://example.com"})},
        _result("c1"),
        _final(),
    ])
    assert "network_access_attempt" in _rules(res)

    # A truncated event without input is still structurally valid and clean if nothing else fires.
    res2 = _run(tmp_path, [
        {"type": "tool_call", "callId": "c1", "tool": "bash", "truncated": True},
        _result("c1", truncated=True),
        _final(),
    ])
    _assert_clean(res2)
