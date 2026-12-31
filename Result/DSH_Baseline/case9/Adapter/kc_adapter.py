"""KC-Bench adapter (case9) — interactive driver, split A.

Outer loop stays KC's own ``Orchestrator`` (user simulator <-> agent <-> environment).
The inner loop is one DSH SDK session:

    Orchestrator.step() -> KC user message -> DSHAgent.generate_next_message
        -> SessionDriver.send(user text)      # DSH runs model -> tool -> model ...
        -> final assistant text taken from the SDK result
    Orchestrator.step() -> AssistantMessage(text) -> UserSimulator -> next user turn

Design choices (and why):

* DSH is the *agent runtime*, not KC's "LLM". The agent inherits KC ``LLMAgent``
  only for its state/system prompt; ``generate_next_message`` is replaced.
* One DSH session per task; one model-facing user turn per KC user message.
* Domain tools are exposed with their original names/schemas via the kernel
  bridge; every call executes synchronously against the KC ``Environment``.
  **The env response is returned to DSH as the tool output** — there is no extra
  user-visible message in KC's trajectory per tool call; the full tool trace is
  kept in ``self.trace`` for the report / judge.
* ``system_prompt`` = the official ``LLMAgent.system_prompt`` (KC instructions +
  policy). Verified equal to DSH's first system/message text in the kernel probe.
* Communication protocol: KC allows one message per turn (text OR tool call).
  Inside DSH both may share a step, and DSH's max step budget is independent of
  KC's ``max_steps``. The adapter therefore sets its own DSH turn cap and records
  protocol deviations in ``turn_trace``.
* Tool trace in the official trajectory (A5): while KC's orchestrator keeps
  running its own user <-> assistant loop, the real DSH tool calls and their
  KC environment results are also recorded as native KC messages
  (``AssistantMessage(tool_calls=[ToolCall...])`` followed by one
  ``ToolMessage(...)`` each). They are inserted into ``sim.messages`` when the
  run finishes (see ``augment_simulation_messages``) and are NOT fed back into
  DSH or KC's step loop, so the environment executes each tool call exactly
  once. The official evaluator builds its prompt from ``simulation.messages``,
  so the judge sees the answer and the calls the agent made to get there.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any, Optional


def _default_paths():
    case = Path(__file__).resolve().parent.parent
    repo = case / "KC-Bench"
    return case, repo


CASE, REPO = _default_paths()


def load_kc_env(repo: Path | None = None):
    """Put the benchmark's ``src`` and ``data/KC-Bench`` on the path for the KC process."""
    repo = Path(repo or REPO)
    src = str(repo / "src")
    if src not in sys.path:
        sys.path.insert(0, src)
    data = repo / "data" / "KC-Bench"
    os.environ.setdefault("TAU2_DATA_DIR", str(data))
    return repo


class KCAdapter:
    bench = "case9"
    name = "kcbench"

    def __init__(self, repo: Path | None = None, domain: str = "region", *, max_steps: int = 30,
                 max_errors: int = 10, max_dsh_steps: int = 12, seed: int = 300,
                 judge_model: str | None = None, user_model: str | None = None,
                 repo_env: Path | None = None):
        if judge_model is None or user_model is None:
            from bench_core.patches import DEFAULT_PROVIDER
            judge_model = judge_model or DEFAULT_PROVIDER.model
            user_model = user_model or DEFAULT_PROVIDER.model
        self.repo = load_kc_env(repo)
        self.domain = domain
        self.max_steps = max_steps
        self.max_errors = max_errors
        self.max_dsh_steps = max_dsh_steps
        self.seed = seed
        self.judge_model = judge_model
        self.user_model = user_model
        # Which Python interpreter will run this adapter is the caller's choice.
        # The litellm/kc packages live in the kcb venv (3.11).

    # ---- task library -----------------------------------------------------------
    def tasks(self, task_ids: list[str] | None = None) -> list:
        from kc.registry import registry

        tasks = registry.get_tasks_loader(self.domain)()
        # guard against duplicate ids in the shipped data (region9 appears twice)
        seen, out = set(), []
        for t in tasks:
            if t.id in seen:
                continue
            seen.add(t.id)
            if task_ids and t.id not in task_ids:
                continue
            out.append(t)
        return out

    def task(self, task_id: str):
        for t in self.tasks([task_id]):
            return t
        raise KeyError(f"KC task not found: {self.domain}/{task_id}")

    def environment(self):
        from kc.registry import registry

        env = registry.get_env_constructor(self.domain)()
        return env

    def instructions(self) -> str:
        from kc.agent.llm_agent import AGENT_INSTRUCTION

        return AGENT_INSTRUCTION

    def system_prompt(self, env) -> str:
        from kc.agent.llm_agent import SYSTEM_PROMPT

        return SYSTEM_PROMPT.format(agent_instruction=self.instructions(), domain_policy=env.get_policy())

    # ---- tool bridge specs -------------------------------------------------------
    def tool_specs(self, env, trace: list[dict]) -> list:
        """Original-name wrappers over ``Environment.get_response``.

        Each call constructs a KC ToolCall with the DSH call id, executes it in
        the official environment, and returns the ToolMessage content (or the
        JSON-serialised error text) as the tool output. State lives in ``env``.
        """
        from bench_core.contract import ToolSpec
        from kc.data_model.message import ToolCall

        specs = []
        for tool in env.get_tools():
            schema = tool.openai_schema
            fn = schema.get("function", schema)
            name = fn["name"]
            desc = fn.get("description") or getattr(tool, "short_desc", "") or name
            params = fn.get("parameters") or {"type": "object", "properties": {}}

            def handler(args: dict, _name=name):
                return self._invoke(env, _name, args, trace)

            specs.append(ToolSpec(name=name, description=desc, input_schema=params, handler=handler))
        return specs

    def _invoke(self, env, name: str, args: dict, trace: list[dict]) -> dict:
        from kc.data_model.message import ToolCall

        call_id = "dshtool-" + str(len(trace))
        tc = ToolCall(id=call_id, name=name, arguments=dict(args or {}), requestor="assistant")
        msg = env.get_response(tc)
        trace.append({
            "call_id": call_id, "name": name, "arguments": dict(args or {}),
            "content": msg.content, "error": bool(msg.error),
        })
        # Tool outcome reaches DSH either way; a KC env error is a model-visible tool error.
        if msg.error:
            raise RuntimeError(str(msg.content))
        return {"content": msg.content, "conclude_turn": False}

    # ---- the DSH-backed agent -----------------------------------------------------
    def make_agent(self, driver, env, trace: list[dict], *, stats: dict | None = None):
        """Build a KC ``LLMAgent`` subclass instance whose model calls go to ``driver`` (SessionDriver)."""
        from kc.agent.llm_agent import LLMAgent, LLMAgentState
        from kc.data_model.message import AssistantMessage, MultiToolMessage

        outer = self

        class DSHAgent(LLMAgent):
            """KC LLMAgent facade; generate_next_message drives one persistent DSH session."""

            def __init__(self):
                super().__init__(tools=env.get_tools(), domain_policy=env.get_policy(), llm=None, llm_args={})
                self.stats = stats if stats is not None else {}

            def generate_next_message(self, message, state):
                # --- book-keeping of KC state with the incoming message -----------
                if isinstance(message, MultiToolMessage):
                    state.messages.extend(message.tool_messages)
                    pending_inputs = list(message.tool_messages)
                else:
                    state.messages.append(message)
                    pending_inputs = [message]
                # In the standard protocol the message delivered here is always a UserMessage
                # (tool execution happens inside our bridge handler, not through KC step()).
                if len(pending_inputs) == 1 and getattr(pending_inputs[0], "role", None) == "user":
                    text = pending_inputs[0].content or ""
                else:
                    # history-replay robustness: render the incoming message(s) as text
                    text = "\n".join(f"{m.role}: {getattr(m, 'content', '') or ''}" for m in pending_inputs)
                before = len(trace)
                out = driver.send(text)
                new_calls = trace[before:]
                self.stats["calls"] = self.stats.get("calls", 0) + 1
                self.stats.setdefault("turns", []).append({
                    "kc_in": text[:4000], "final_text": out.final_text, "steps": out.steps,
                    "reason": out.reason, "usage": out.usage, "tool_calls": new_calls,
                    "error": out.error,
                })
                self.stats["turns"][-1]["kc_content"] = None
                content = (out.final_text or "").strip()
                if not content:
                    # KC messages must carry text or tool calls; a tool-only DSH turn produced no
                    # user-visible text. Keep the model turn valid without inventing dialogue.
                    content = ""
                if not content:
                    # No user-facing content: KC's validate() requires text OR tool_calls. A
                    # completed-but-silent turn happens when the tool ended the turn; the
                    # assistant message to the user is then empty and the simulator will
                    # continue. We record it explicitly as a protocol deviation.
                    self.stats.setdefault("empty_turns", 0)
                    self.stats["empty_turns"] += 1
                    content = "(no response)"
                assistant = AssistantMessage(role="assistant", content=content)
                self.stats["turns"][-1]["kc_content"] = content
                state.messages.append(assistant)
                return assistant, state

            def set_seed(self, seed: int):
                return None

        return DSHAgent()

    # ---- official trajectory: real tool calls/results (A5) -------------------------
    @staticmethod
    def _tool_content(raw) -> str:
        """Tool output as text, the shape KC's ToolMessage.content expects."""
        if isinstance(raw, str):
            return raw
        try:
            return json.dumps(raw, ensure_ascii=False, default=str)
        except Exception:
            return str(raw)
    @staticmethod
    def _tool_content(raw) -> str:
        """Tool output as text, the shape KC's ToolMessage.content expects."""
        if isinstance(raw, str):
            return raw
        try:
            return json.dumps(raw, ensure_ascii=False, default=str)
        except Exception:
            return str(raw)

    @staticmethod
    def _tool_error(trace_item: dict) -> bool:
        if "error" in trace_item:
            return bool(trace_item["error"])
        return trace_item.get("status") in ("error", "failed")

    @staticmethod
    def expand_turns(turns: list[dict]) -> list[list[dict]]:
        """Build native KC tool messages for each DSH round that called tools.

        Returns one group per DSH round: the tool-call assistant message, its
        matching ToolMessage objects, then the user-visible assistant answer.
        A round without tool calls has an empty group (its existing answer is kept).
        """
        from kc.data_model.message import AssistantMessage, ToolCall, ToolMessage

        groups: list[list[dict]] = []
        for ti, turn in enumerate(turns):
            calls = turn.get("tool_calls") or []
            group: list[dict] = []
            if calls:
                kc_calls = []
                for c in calls:
                    args = c.get("arguments") or {}
                    if not isinstance(args, dict):
                        args = {"value": args}
                    kc_calls.append(ToolCall(id=str(c["call_id"]), name=c["name"], arguments=dict(args),
                                             requestor="assistant"))
                # Human/LLM-readable rendering of the calls, so KC's official
                # evaluator (which renders only message.content) can see names
                # and arguments. tool_calls stays the authoritative call list.
                call_view = [{"id": str(c["call_id"]), "name": c["name"],
                              "arguments": (c.get("arguments") if isinstance(c.get("arguments"), dict) else {"value": c.get("arguments")})}
                             for c in calls]
                group.append(AssistantMessage(
                    role="assistant", content=json.dumps({"calling_tools": call_view}, ensure_ascii=False),
                    tool_calls=kc_calls,
                    raw_data={"dsh_turn": ti, "source": "dsh-tool-bridge"}).model_dump(mode="json"))
                for c in calls:
                    tm = ToolMessage(
                        id=str(c["call_id"]), role="tool",
                        content=KCAdapter._tool_content(c.get("content")),
                        requestor="assistant", error=KCAdapter._tool_error(c))
                    group.append(tm.model_dump(mode="json"))
            groups.append(group)
        return groups

    @classmethod
    def augment_simulation_messages(cls, sim, turns: list[dict]) -> dict:
        """Insert real DSH tool calls/results into ``sim.messages`` (the judge's input).

        For each outer assistant message produced by DSH, its tool calls and
        results are placed immediately before the user-visible answer of that
        same round. The outer dialogue is otherwise unchanged. Each inserted
        message is a real KC pydantic message, so ``sim.model_dump_json()`` and
        the official evaluator can use the augmented simulation directly.
        """
        # Identify the outer assistant messages in order (same content the
        # DSHAgent returned as its final answer for each KC user-visible turn).
        answer_contents = []
        for t in turns:
            c = t.get("kc_content")
            if c is None:
                c = (t.get("final_text") or "").strip() or "(no response)"
            answer_contents.append(c)
        ai = 0
        new_messages = []
        groups = cls.expand_turns(turns)
        inserted_assistant = inserted_tools = 0
        for m in sim.messages:
            is_answer = (getattr(m, "role", None) == "assistant" and getattr(m, "tool_calls", None) is None
                         and ai < len(answer_contents)
                         and (getattr(m, "content", None) or "").strip() == answer_contents[ai].strip())
            if is_answer:
                group = groups[ai]
                for raw in group:
                    obj = _message_from_dict(raw)
                    new_messages.append(obj)
                    if getattr(obj, "role", None) == "assistant":
                        inserted_assistant += 1
                    else:
                        inserted_tools += 1
                ai += 1
            new_messages.append(m)
        sim.messages = new_messages
        # Validate with KC's own message rules (tool messages must follow their
        # requestor's tool-call message; content XOR tool_calls).
        from kc.data_model.message import AssistantMessage as _AM
        for k, m in enumerate(new_messages):
            if isinstance(m, _AM):
                m.validate()
        return {"matched_answers": ai, "matched_rounds": inserted_assistant, "inserted_tool_messages": inserted_tools,
                "inserted_messages": inserted_assistant + inserted_tools,
                "total_messages": len(new_messages), "unmatched_rounds": len(turns) - ai}

    # ---- running -------------------------------------------------------------------
    def build_turn_spec(self, task_id: str, workdir: Path, *, timeout_s: float = 900.0):
        from bench_core.contract import TaskSpec

        return TaskSpec(bench="case9", task_id=task_id, workdir=Path(workdir), prompt="",
                        system_prompt="", builtin_shell=False, builtin_fs=False,
                        timeout_s=timeout_s, meta={"domain": self.domain})


def _message_from_dict(raw: dict):
    """Rebuild the concrete KC message class from its dumped JSON (keeps timestamps)."""
    from kc.data_model.message import AssistantMessage, ToolMessage

    if raw.get("role") == "assistant":
        return AssistantMessage.model_validate(raw)
    return ToolMessage.model_validate(raw)
