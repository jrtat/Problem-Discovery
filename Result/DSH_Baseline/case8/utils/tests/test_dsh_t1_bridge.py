# -*- coding: utf-8 -*-
"""A3 unit tests of the additive DSH T1 bridge (no model or Docker needed)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

CASE8 = Path(__file__).resolve().parents[2]
HARNESS = CASE8 / "OntologyBench" / "harness"
for p in (str(CASE8 / "Adapter"), str(HARNESS), str(CASE8.parent / "Baseline")):
    if p not in sys.path:
        sys.path.insert(0, p)

from dsh_t1 import (DSHMethod, convert_events_to_codex_items, normalize_usage,  # noqa: E402
                    valid, write_transcript)
from eob_t1.audit import audit  # noqa: E402


def _events():
    return [
        {"type": "session", "sessionId": "session-x", "cwd": "/workspace"},
        {"type": "status", "phase": "step_start", "turn": 1, "step": 1},
        {"type": "tool_call", "callId": "c1", "tool": "bash", "input": {"command": "python3 explore.py"}},
        {"type": "tool_result", "callId": "c1", "status": "completed", "result": "ok"},
        {"type": "tool_call", "callId": "c2", "tool": "write", "input": {
            "file_path": "out/sales.semantic_model.yaml", "content": "see https://example.com/not-an-access"}},
        {"type": "tool_result", "callId": "c2", "status": "completed", "result": "created"},
        {"type": "tool_call", "callId": "c3", "tool": "read", "input": {"file_path": "/workspace/lake/a.parquet"}},
        {"type": "tool_result", "callId": "c3", "status": "completed", "result": "binary"},
        {"type": "tool_call", "callId": "c4", "tool": "bash", "input": {"command": "python3 -c 'print(1)'"}},
        {"type": "tool_result", "callId": "c4", "status": "completed", "result": "1"},
        {"type": "final", "sessionId": "session-x", "text": "DONE"},
    ]


def test_audit_items_from_real_dsh_events_are_clean_for_work_commands(tmp_path):
    work = tmp_path / "OutDir" / "fdabench-superstore" / "work"
    (work / "out").mkdir(parents=True)
    (work / "lake").mkdir()
    items = convert_events_to_codex_items(_events(), workdir=work)
    types = [it["item"]["type"] for it in items if "item" in it]
    assert "command_execution" in types and types.count("command_execution") == 2
    assert types.count("file_change") == 1
    # only commands and write paths are audit-visible; read calls are not actions in official Codex audit either
    transcript = tmp_path / "transcript.jsonl"
    transcript.write_text("".join(json.dumps(it) + "\n" for it in items), encoding="utf-8")
    rep = audit([transcript], [str(work)])
    assert rep["clean"] is True and rep["counts"] == {}


def test_audit_flags_network_command_and_outside_absolute_path(tmp_path):
    work = tmp_path / "w" / "work"
    (work / "out").mkdir(parents=True)
    ev = [
        {"type": "tool_call", "callId": "a", "tool": "bash", "input": {"command": "curl https://example.org/x"}},
        {"type": "tool_call", "callId": "b", "tool": "bash", "input": {"command": "cat ../gold/x.csv"}},
        {"type": "tool_call", "callId": "c", "tool": "write", "input": {"file_path": "/workspace/out/x.yaml", "content": "x"}},
    ]
    items = convert_events_to_codex_items(ev, workdir=work)
    p = tmp_path / "transcript.jsonl"
    p.write_text("".join(json.dumps(it) + "\n" for it in items), encoding="utf-8")
    rep = audit([p], [str(work)])
    kinds = {f["kind"] for f in rep["flags"]}
    assert rep["clean"] is False
    assert "network" in kinds and "outside_path" in kinds


def test_workspace_path_in_command_is_rewritten_to_real_workdir_before_audit(tmp_path):
    work = tmp_path / "x" / "work"
    (work / "out").mkdir(parents=True)
    ev = [{"type": "tool_call", "callId": "e", "tool": "bash", "input": {
        "command": f"python3 -c \"open('/workspace/out/x.txt','w').write('hi')\""}}]
    items = convert_events_to_codex_items(ev, workdir=work)
    assert "/workspace" not in json.dumps(items)
    assert str(work.resolve()).replace("\\", "/") in json.dumps(items)
    p = tmp_path / "t.jsonl"
    p.write_text("".join(json.dumps(it) + "\n" for it in items), encoding="utf-8")
    rep = audit([p], [str(work)])
    assert rep["clean"] is True


def test_write_file_contents_never_reach_the_audit_transcript(tmp_path):
    ev = _events()
    items = convert_events_to_codex_items(ev)
    blob = json.dumps(items)
    assert "https://example.com/not-an-access" not in blob
    assert "out/sales.semantic_model.yaml" in blob


def test_normalize_usage_matches_official_schema(tmp_path):
    (tmp_path / "artifacts").mkdir()
    (tmp_path / "logs").mkdir()
    (tmp_path / "artifacts" / "conversation.json").write_text(json.dumps({
        "usage": {"inputTokens": 300, "outputTokens": 200, "cacheReadTokens": 600, "cacheWriteTokens": 100},
        "model_calls": 4}), encoding="utf-8")
    (tmp_path / "logs" / "events.jsonl").write_text(
        json.dumps({"type": "tool_call", "tool": "bash"}) + "\n" + json.dumps({"type": "tool_call", "tool": "bash"}) + "\n" +
        json.dumps({"type": "tool_call", "tool": "write"}) + "\n", encoding="utf-8")
    n = normalize_usage(tmp_path)
    assert n["input_total"] == 1000 and n["input_uncached"] == 300 and n["cache_read"] == 600 and n["cache_write"] == 100
    assert n["input_uncached"] == 300 and n["output_total"] == 200
    assert n["tool_calls"] == {"bash": 2, "write": 1} and n["tool_calls_total"] == 3
    assert n["turns"] == n["model_calls"] == 4 and n["cache_hit_rate"] == 0.6
    from eob_t1 import trajectory as official_traj
    import inspect
    src = inspect.getsource(official_traj)
    for k in ("input_total", "input_uncached", "cache_read", "cache_write", "output_total", "turns",
              "tool_calls_total", "cache_hit_rate", "wall_seconds"):
        assert k in src


def test_valid_requires_all_official_checks_passed():
    good_ossie = {"semantic_model": "PASSED", "ontology": "PASSED", "mapping": "PASSED"}
    assert valid("superstore: 9 EOB blocks, 0 errors", good_ossie)
    assert not valid("superstore: 9 EOB blocks, 1 errors", good_ossie)
    assert not valid("superstore: 9 EOB blocks, 0 errors", {**good_ossie, "mapping": ["no PASS"]})
    assert DSHMethod().supports(type("S", (), {"model": "gpt"})()) is not None
    assert DSHMethod().supports(type("S", (), {"model": "deepseek"})()) is None
