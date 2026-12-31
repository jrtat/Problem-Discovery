# -*- coding: utf-8 -*-
"""Runtime integration tests for deterministic post-run audit writing."""
from __future__ import annotations

import json
import types

from bench_core import runtime
from bench_core.contract import TaskSpec
from bench_core.sandbox import profile_for


def _spec():
    return TaskSpec(bench="case1", task_id="t", workdir=Path("."), prompt="p",
                    sandbox_profile=profile_for("case1"))


from pathlib import Path


def _paths(tmp_path):
    p = types.SimpleNamespace(root=tmp_path, logs=tmp_path / "logs", artifacts=tmp_path / "artifacts")
    p.logs.mkdir()
    p.artifacts.mkdir()
    return p


def _clean_events(path):
    rows = [
        {"type": "session", "sessionId": "s"},
        {"type": "tool_call", "callId": "c1", "tool": "bash", "input": {"command": "echo hi"}},
        {"type": "tool_result", "callId": "c1", "status": "completed", "result": "hi"},
        {"type": "status", "phase": "turn_end", "reason": {"kind": "completed"}},
        {"type": "final", "sessionId": "s", "text": "DONE", "reason": {"kind": "completed"}},
    ]
    path.write_text("\n".join(json.dumps(x) for x in rows) + "\n", encoding="utf-8")


def test_audit_after_run_clean_writes_json(tmp_path):
    paths = _paths(tmp_path)
    _clean_events(paths.logs / "events.jsonl")
    res = runtime._audit_after_run(_spec(), paths)
    assert res["audit_status"] == "clean" and res["audit_clean"] is True
    disk = json.loads((paths.artifacts / "audit.json").read_text(encoding="utf-8"))
    assert disk["audit_clean"] is True and disk["policy"] == "case1_dataspace_readonly_v1"


def test_audit_after_run_missing_or_corrupt_is_unknown_not_clean(tmp_path):
    paths = _paths(tmp_path)
    res = runtime._audit_after_run(_spec(), paths)
    assert res["audit_status"] == "error" and res["audit_clean"] is None
    assert json.loads((paths.artifacts / "audit.json").read_text(encoding="utf-8"))["audit_clean"] is None
    (paths.logs / "events.jsonl").write_text('{"type":"session"}\nnot-json\n', encoding="utf-8")
    res = runtime._audit_after_run(_spec(), paths)
    assert res["audit_status"] == "error" and res["audit_clean"] is None


def test_audit_after_run_checker_exception_is_unknown(monkeypatch, tmp_path):
    paths = _paths(tmp_path)
    _clean_events(paths.logs / "events.jsonl")
    import bench_core.audit as audit_mod

    def boom(*a, **k):
        raise RuntimeError("checker exploded")
    monkeypatch.setattr(audit_mod, "audit_run", boom)
    res = runtime._audit_after_run(_spec(), paths)
    assert res["audit_status"] == "error" and res["audit_clean"] is None
    assert "audit_engine_error" in res["error"]
    disk = json.loads((paths.artifacts / "audit.json").read_text(encoding="utf-8"))
    assert disk["audit_clean"] is None


def test_audit_disabled_or_no_profile_returns_none(tmp_path):
    paths = _paths(tmp_path)
    _clean_events(paths.logs / "events.jsonl")
    assert runtime._audit_after_run(TaskSpec(bench="case1", task_id="t", workdir=tmp_path, prompt="p"), paths) is None
