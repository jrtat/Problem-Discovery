# -*- coding: utf-8 -*-
"""A5 tests: real DSH tool calls/results must appear in official KC simulation.messages.

Run with the KC virtualenv (kcb-venv), which has kc + pytest:
    python -m pytest case9/utils/tests/test_kc_trajectory_tools.py -q
No model or network calls: uses historical pilot traces and a fake SimulationRun.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASE9 = HERE.parents[1]
BASE = CASE9.parent / "Baseline"
for p in (str(CASE9 / "Adapter"), str(BASE)):
    if p not in sys.path:
        sys.path.insert(0, p)

import pytest

pytest.importorskip("kc")
from kc.data_model.message import AssistantMessage, ToolMessage, UserMessage  # noqa: E402

from kc_adapter import KCAdapter, load_kc_env  # noqa: E402

load_kc_env(CASE9 / "KC-Bench")
PILOT = CASE9 / "utils" / "runs" / "pilot"


def _turns(name):
    return json.loads((PILOT / name / "dsh_turns.json").read_text(encoding="utf-8"))


def _example_messages(turns):
    """Minimal official-shaped outer dialogue: greeting, then each DSH answer."""
    from kc.data_model.message import UserMessage
    msgs = [AssistantMessage(role="assistant", content="Hi! How can I help you today?")]
    for t in turns:
        msgs.append(UserMessage(role="user", content="user message placeholder"))
        msgs.append(AssistantMessage(role="assistant", content=(t.get("kc_content") or (t.get("final_text") or "").strip() or "(no response)")))
    return msgs


def test_tool_trajectory_has_official_shape_for_each_round():
    turns = _turns("retail1")
    groups = KCAdapter.expand_turns(turns)
    assert len(groups) == len(turns) == 3
    assert groups[0] == []
    g = groups[1]
    assert len(g) == 7
    call_msg, *tool_msgs = g
    assert call_msg["role"] == "assistant"
    assert "find_user_id_by_email" in call_msg["content"]  # readable projection for content-only official judge
    assert [c["id"] for c in call_msg["tool_calls"]] == [f"dshtool-{i}" for i in range(6)]
    assert [c["name"] for c in call_msg["tool_calls"]] == ["find_user_id_by_email", "get_user_details"] + ["get_order_details"] * 4
    assert all(t["role"] == "tool" and t["requestor"] == "assistant" and not t["error"] for t in tool_msgs)
    assert [t["id"] for t in tool_msgs] == [c["id"] for c in call_msg["tool_calls"]]
    assert tool_msgs[0]["content"] == "mia_jackson_2250"
    assert "order" in tool_msgs[2]["content"].lower()
    g3 = groups[2]
    assert len(g3) == 3
    assert [c["name"] for c in g3[0]["tool_calls"]] == ["cancel_pending_order"] * 2
    assert "cancelled_orders" in (turns[2].get("kc_content") or turns[2]["final_text"])


def test_error_tool_and_non_string_arguments_are_handled():
    turns = [{"final_text": "done", "kc_content": "done", "tool_calls": [
        {"call_id": "dshtool-0", "name": "bad_tool", "arguments": {"a": 1}, "content": {"x": [1, 2]}, "error": True}]}]
    g = KCAdapter.expand_turns(turns)[0]
    assert g[0]["tool_calls"][0]["id"] == "dshtool-0"
    assert json.loads(g[1]["content"]) == {"x": [1, 2]}
    assert g[1]["error"] is True and g[1]["requestor"] == "assistant"


def test_augment_inserts_tools_before_matching_answer_and_preserves_outer_dialogue():
    turns = _turns("retail1")
    sim = type("Sim", (), {})()
    sim.messages = _example_messages(turns)
    before = [m.content for m in sim.messages]
    before_answers = [m.content for m in sim.messages if isinstance(m, AssistantMessage)]
    stats = KCAdapter.augment_simulation_messages(sim, turns)
    assert stats["matched_answers"] == 3
    assert stats["matched_rounds"] == 2  # only rounds with tool calls get a synthetic call message
    assert stats["inserted_tool_messages"] == 8
    assert len(sim.messages) == len(before) + 2 + 8
    assert stats["unmatched_rounds"] == 0
    outer = [m.content for m in sim.messages if isinstance(m, AssistantMessage) and m.tool_calls is None]
    assert outer == before_answers
    assert [m.content for m in sim.messages if isinstance(m, UserMessage)] == ["user message placeholder"] * 3
    for i, m in enumerate(sim.messages):
        if isinstance(m, AssistantMessage) and m.tool_calls is not None:
            ids = [c.id for c in m.tool_calls]
            following = []
            for n in sim.messages[i + 1:]:
                if isinstance(n, ToolMessage):
                    following.append(n.id)
                else:
                    break
            assert following == ids
            assert all(n.requestor == "assistant" for n in sim.messages[i + 1:i + 1 + len(ids)])
            ans = sim.messages[i + 1 + len(ids)]
            assert isinstance(ans, AssistantMessage) and ans.tool_calls is None and ans.content
    from kc.data_model.simulation import SimulationRun
    dumped = {
        "id": "x", "task_id": "region1", "start_time": "20260101_000000", "end_time": "20260101_000001",
        "duration": 1.0, "termination_reason": "user_stop",
        "messages": [m.model_dump(mode="json") for m in sim.messages],
    }
    sim2 = SimulationRun.model_validate(dumped)
    assert any(isinstance(m, ToolMessage) for m in sim2.messages)
    assert sum(1 for m in sim2.messages if isinstance(m, AssistantMessage) and m.tool_calls is not None) == 2
    assert json.loads(sim2.model_dump_json())["messages"]
    # KC's own history validator accepts the augmented dialogue (tool calls paired with results).
    from kc.orchestrator.orchestrator import Orchestrator
    Orchestrator.validate_message_history(sim.messages)


def test_official_judge_prompt_receives_tool_names_and_results(monkeypatch):
    """Call the official evaluate_nl_assertions with a fake LLM and inspect its input."""
    from kc.evaluator import evaluator_nl_assertions as ev
    turns = _turns("region1")
    sim = type("Sim", (), {})()
    sim.messages = _example_messages(turns)
    KCAdapter.augment_simulation_messages(sim, turns)
    seen = {}

    class Out:
        content = '{"results":[{"expectedOutcome":"x","metExpectation":true,"reasoning":"ok"}]}'

    def fake_generate(*a, **kw):
        seen["messages"] = a[0] if a else kw.get("messages")
        return Out()

    monkeypatch.setattr(ev, "generate", fake_generate)
    task = type("Task", (), {"evaluation_criteria": None})()
    checks, _, _ = ev.NLAssertionsEvaluator.evaluate_nl_assertions(sim.messages, ["say the right thing"], task)
    user_prompt = seen["messages"][-1].content
    assert "get_current_weather" in user_prompt
    assert "Paris" in user_prompt
    assert "33C" in user_prompt
    assert "Cloudy" in user_prompt
    assert "Just to clarify" in user_prompt
    assert "tool:" in user_prompt
    assert checks[0].met is True


def test_unmatched_answer_is_reported_not_silently_claimed():
    turns = [{"final_text": "changed text", "kc_content": "changed text", "tool_calls": [
        {"call_id": "dshtool-0", "name": "t", "arguments": {}, "content": "x", "error": False}]}]
    sim = type("Sim", (), {})()
    sim.messages = [AssistantMessage(role="assistant", content="something else")]
    stats = KCAdapter.augment_simulation_messages(sim, turns)
    assert stats["matched_answers"] == 0 and stats["inserted_tool_messages"] == 0
    assert stats["unmatched_rounds"] == 1
