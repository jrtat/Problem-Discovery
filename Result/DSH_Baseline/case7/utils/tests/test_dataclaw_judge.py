"""Offline checks that the case7 judge delegates to DataClaw's official grading code.

Run from this directory or with pytest path from Benchmarks root (system python).
No network: urlopen is replaced by a tiny in-process fake.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASE7 = HERE.parent.parent
BENCH = CASE7.parent
sys.path.insert(0, str(BENCH / "Baseline"))
sys.path.insert(0, str(CASE7 / "Adapter"))
sys.path.insert(0, str(CASE7 / "DataClaw"))

import dataclaw_adapter as da  # noqa: E402
from dataclaw.lib_tasks import TaskLoader  # noqa: E402
from dataclaw.utils import grading as official  # noqa: E402

TASK_ID = "task_007_comprehensive_decision_hard_hard001"


def _official_task():
    path = CASE7 / "DataClaw" / "tasks" / f"{TASK_ID}.md"
    return TaskLoader(path.parent).load_task(path)


def test_adapter_gets_prompt_from_official_builder(monkeypatch):
    calls = []
    original = official._build_judge_prompt

    def spy(*args, **kwargs):
        calls.append((args, kwargs))
        return original(*args, **kwargs)

    monkeypatch.setattr(official, "_build_judge_prompt", spy)
    got = da.build_judge_prompt_for(TASK_ID, "final answer text")
    assert len(calls) == 1
    task = _official_task()
    rubric = task.llm_judge_rubric or official._format_grading_criteria(task.grading_criteria)
    expected = original(task.prompt, task.expected_behavior, "final answer text", rubric)
    assert got == expected


def test_adapter_reads_task_fields_with_official_loader():
    from types import SimpleNamespace

    task = _official_task()
    sentinel = SimpleNamespace(
        prompt=task.prompt + "\nSENTINEL",
        expected_behavior=task.expected_behavior,
        llm_judge_rubric=task.llm_judge_rubric,
        grading_criteria=task.grading_criteria,
    )

    class FakeLoader:
        def __init__(self, _path):
            pass

        def load_task(self, _path):
            return sentinel

    monkeypatch_import = __import__("dataclaw.lib_tasks", fromlist=["TaskLoader"])
    old = monkeypatch_import.TaskLoader
    monkeypatch_import.TaskLoader = FakeLoader
    try:
        got = da.build_judge_prompt_for(TASK_ID, "answer")
    finally:
        monkeypatch_import.TaskLoader = old
    expected = official._build_judge_prompt(sentinel.prompt, sentinel.expected_behavior, "answer",
                                             sentinel.llm_judge_rubric)
    assert got == expected


def test_parse_judge_reply_matches_official_behaviour():
    replies = [
        '{"scores": {"match": 1}, "total": 0.0, "notes": "n"}',
        'Here is the result:\n```json\n{"scores": {"a": 0.5}, "total": 0.5, "notes": "ok"}\n```',
        '{"criteria_scores": {"a": {"score": 0.25}}, "justification": "j"}',
        '{"score": 0.4, "reasoning": "r"}',
        'I think total: 0.63 is right',
        '{"scores": {"a": 1}}',
        'no json here',
    ]
    for raw in replies:
        parsed = official._normalize_judge_response(official._parse_json_from_text(raw))
        expected = parsed if official._has_total_field(parsed) else {}
        assert da.parse_judge_reply(raw) == expected, raw


def test_parse_judge_reply_uses_official_acceptance_check(monkeypatch):
    called = []
    monkeypatch.setattr(official, "_has_total_field", lambda parsed: called.append(parsed) or False)
    assert da.parse_judge_reply('{"total": 0.5}') == {}
    assert len(called) == 1


def test_judge_data_sends_official_prompt_and_format_retry_then_grades(monkeypatch):
    task = _official_task()
    base_prompt = official._build_judge_prompt(task.prompt, task.expected_behavior, "my answer",
                                               task.llm_judge_rubric)
    prompts = []

    class FakeResponse:
        def __init__(self, content):
            self._content = content

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

        def read(self):
            return json.dumps({"choices": [{"message": {"content": self._content}}],
                               "usage": {"prompt_tokens": 7, "completion_tokens": 3}}).encode()

    replies = iter(["not valid at all", '```json\n{"scores": {"match": 0.5}, "total": 0.5, "notes": "ok"}\n```'])

    def fake_urlopen(req, timeout=0):
        body = json.loads(req.data.decode())
        prompts.append(body["messages"][0]["content"])
        return FakeResponse(next(replies))

    monkeypatch.setattr("urllib.request.urlopen", fake_urlopen)
    monkeypatch.setattr(da.time, "sleep", lambda *_a: None)
    from bench_core import runtime
    monkeypatch.setattr(runtime, "credential_refs", lambda: {"ARK_AGENT_PLAN_API_KEY": "unit-test-placeholder"})

    out = da.judge_data(TASK_ID, "my answer", "test-judge", endpoint="ark")
    assert out["status"] == "graded", out
    assert out["score"] == 0.5 and out["attempts"] == 2
    assert out["scores"] == {"match": 0.5} and out["notes"] == "ok"
    assert len(prompts) == 2
    assert prompts[0] == base_prompt
    assert prompts[1] == base_prompt + da.FORMAT_RETRY_SUFFIX
    assert out["usage"] == {"prompt_tokens": 14, "completion_tokens": 6}


def test_judge_data_retries_at_most_official_attempt_limit(monkeypatch):
    calls = []

    class FakeResponse:
        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

        def read(self):
            return json.dumps({"choices": [{"message": {"content": "still not json"}}], "usage": {}}).encode()

    def fake_urlopen(req, timeout=0):
        calls.append(req)
        return FakeResponse()

    monkeypatch.setattr("urllib.request.urlopen", fake_urlopen)
    monkeypatch.setattr(da.time, "sleep", lambda *_a: None)
    from bench_core import runtime
    monkeypatch.setattr(runtime, "credential_refs", lambda: {"ARK_AGENT_PLAN_API_KEY": "unit-test-placeholder"})
    out = da.judge_data(TASK_ID, "my answer", "test-judge", endpoint="ark")
    assert out["status"] == "error"
    assert len(calls) == official.MAX_JUDGE_PARSE_ATTEMPTS
