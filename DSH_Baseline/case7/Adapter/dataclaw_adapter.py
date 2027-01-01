"""DataClawBench adapter (case7).

Once-style: one headless DSH run per task over a fresh workspace containing only
the task's declared ``workspace_files``. Grading is **host-side transport of the
official DataClaw judge**: task fields come from the official ``TaskLoader``;
the judge prompt builder, response parser, normaliser and ``total`` format check
are the official functions in ``DataClaw/dataclaw/utils/grading.py`` and are
imported from there rather than copied. Only the transport differs: the message
is sent to an OpenAI-compatible HTTP endpoint instead of through a judge agent
inside the task container. The retry loop mirrors ``grade_task`` (at most
``MAX_JUDGE_PARSE_ATTEMPTS`` attempts; a format retry appends the same suffix
text as official lines 106-113).

Layout::

    case7/Adapter/dataclaw_adapter.py   this file (prepare / tool specs / grading wrapper)
    case7/utils/                        runner CLI, ref manifest+gold
"""
from __future__ import annotations

import json
import os
import re
import shutil
import sys
import time
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

CASE = Path(__file__).resolve().parent.parent
UTILS = CASE / "utils"
REPO = CASE / "DataClaw"
if str(UTILS) not in sys.path:
    sys.path.insert(0, str(UTILS))
if str(REPO) not in sys.path:  # import the official dataclaw package
    sys.path.insert(0, str(REPO))

DEFAULT_WORKSPACE_FILES = None

PERSONA = (
    "You are a data analyst inside a benchmark harness. Every user message is one analysis task to finish. "
    "Do not chat and do not narrate a plan. Use only files under ./database/ or ./; never read parent "
    "directories or any other path; never use network or search tools. Work alone: no subagents, no "
    "background jobs, no todo lists, no goals. Compute with python/pandas; inspect a file's columns and a "
    "few rows first, then load only the columns you need. Finish with a clear final answer that states every "
    "number and conclusion the task asks for."
)


@dataclass
class TaskInfo:
    id: str
    name: str
    category: str
    level: str
    grading_type: str
    timeout_seconds: int
    prompt: str
    workspace_files: list[str]
    gold_file: str = ""


class DataClawAdapter:
    bench = "case7"
    name = "dataclaw"

    def __init__(self, manifest_path: Path | None = None, database_dir: Path | None = None, gold_dir: Path | None = None):
        self.manifest_path = Path(manifest_path or UTILS / "ref" / "manifest.json")
        self.database_dir = Path(database_dir or REPO / "assets" / "database")
        self.gold_dir = Path(gold_dir or UTILS / "ref" / "gold")
        self._manifest = json.loads(self.manifest_path.read_text(encoding="utf-8"))

    # ---- task library ---------------------------------------------------------
    def tasks(self, ids: list[str] | None = None, limit: int = 0) -> list[TaskInfo]:
        out: list[TaskInfo] = []
        for t in self._manifest["tasks"]:
            if ids and t["id"] not in ids:
                continue
            out.append(TaskInfo(id=t["id"], name=t.get("name", ""), category=t.get("category", ""),
                                level=t.get("level", ""), grading_type=t.get("grading_type", ""),
                                timeout_seconds=int(t.get("timeout_seconds") or 1200), prompt=t["prompt"],
                                workspace_files=list(t["workspace_files"]), gold_file=t.get("gold_file", "")))
            if limit and len(out) >= limit:
                break
        return out

    def task_by_id(self, task_id: str) -> TaskInfo:
        found = self.tasks([task_id])
        if not found:
            raise KeyError(f"unknown DataClaw task: {task_id}")
        return found[0]

    # ---- workspace preparation ------------------------------------------------
    def source_for(self, rel: str) -> Path:
        """Map a manifest workspace path (``database/...``) to a file under the Benchmarks assets."""
        p = Path(rel)
        parts = p.parts
        if parts and parts[0] == "database":
            parts = parts[1:]
        return self.database_dir.joinpath(*parts)

    def prepare(self, task: TaskInfo, workdir: Path) -> Path:
        """Fresh workdir holding exactly the declared ``workspace_files`` (no gold, no answers)."""
        workdir = Path(workdir)
        if workdir.exists():
            shutil.rmtree(workdir, ignore_errors=True)
        (workdir / "database").mkdir(parents=True, exist_ok=True)
        for rel in task.workspace_files:
            src = self.source_for(rel)
            if not src.is_file():
                raise FileNotFoundError(f"workspace file missing for {task.id}: {src}")
            dst = workdir / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
        return workdir

    def spec(self, task: TaskInfo, workdir: Path, *, timeout_s: float | None = None):
        from bench_core.contract import TaskSpec
        from bench_core.sandbox import profile_for

        return TaskSpec(
            bench=self.bench, task_id=task.id, workdir=Path(workdir), prompt=task.prompt,
            system_prompt=PERSONA, builtin_shell=True, builtin_fs=True,
            timeout_s=float(timeout_s or task.timeout_seconds), isolate_network=True,
            sandbox_profile=profile_for("case7"),
            meta={"category": task.category, "level": task.level, "grading_type": task.grading_type},
        )

    def gold(self, task_id: str) -> dict:
        p = self.gold_dir / f"{task_id}.json"
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


# ---- judge: official DataClaw helpers, host-side transport ----------------------

def _grading():
    """The official grading module (prompt builder, parser, normaliser, total check)."""
    from dataclaw.utils import grading

    return grading


def _official_task(task_id: str):
    """Load one official DataClaw ``Task`` (same loader the benchmark uses)."""
    from dataclaw.lib_tasks import TaskLoader

    path = REPO / "tasks" / f"{task_id}.md"
    if not path.is_file():
        raise KeyError(f"unknown DataClaw task: {task_id}")
    return TaskLoader(REPO / "tasks").load_task(path)


def build_judge_prompt_for(task_id: str, answer_text: str) -> str:
    """Official prompt built from the official task fields and official rubric."""
    g = _grading()
    task = _official_task(task_id)
    rubric = task.llm_judge_rubric or g._format_grading_criteria(task.grading_criteria)
    return g._build_judge_prompt(task.prompt, task.expected_behavior, answer_text.strip(), rubric)


def parse_judge_reply(raw: str) -> dict:
    """Parse + normalise a judge reply exactly as official grading does.

    Returns the normalised ``{scores, total, notes}`` only when the official
    format check (``_has_total_field``) accepts it; otherwise ``{}``.
    """
    g = _grading()
    parsed = g._normalize_judge_response(g._parse_json_from_text(raw or ""))
    return parsed if g._has_total_field(parsed) else {}


# Mirrors the retry suffix literal in official ``grade_task`` (grading.py lines
# 106-113); the official module keeps it inline, not as an exported constant.
FORMAT_RETRY_SUFFIX = (
    "\n\n---\nYour previous reply was not a valid scoring JSON with a numeric "
    "`total`. Reply with ONLY a single JSON object, no markdown fences, no other "
    "text, exactly this shape:\n"
    '{"scores": {"criterion_name": 0.0}, "total": 0.0, "notes": "brief justification"}\n'
)


def judge_data(task_id: str, answer_text: str, judge_model: str, endpoint: str = "opencode", max_attempts: int | None = None) -> dict:
    """Score one answer with the official DataClaw judge logic over an HTTP endpoint.

    Faithful parts: task fields (official ``TaskLoader``), prompt (official
    ``_build_judge_prompt``), parsing (official ``_parse_json_from_text``),
    normalisation (official ``_normalize_judge_response``), total check
    (official ``_has_total_field``), attempt count (official
    ``MAX_JUDGE_PARSE_ATTEMPTS``). Differences: transport is HTTP rather than a
    judge agent in the task container, and the judge model/endpoint are ours.
    """
    from bench_core.runtime import credential_refs

    g = _grading()
    endpoints = {
        "ark": ("https://ark.cn-beijing.volces.com/api/plan/v3/chat/completions", "ARK_AGENT_PLAN_API_KEY"),
        "modelscope": ("https://api-inference.modelscope.cn/v1/chat/completions", "MODELSCOPE_API_KEY"),
        "opencode": ("https://opencode.ai/inference/go/openai/v1/chat/completions", "OPENCODE_GO_API_KEY"),
        # 2026-12-25 learning 轮新增：与 agent/DEFAULT_PROVIDER 同一 ZenMux 网关，
        # 密钥仍只从 DSH 凭据库 refs 或环境变量读取，不写进 benchmark 数据。
        "zenmux": ("https://zenmux.ai/api/v1/chat/completions", "ZENMUX_API_KEY"),
    }
    url, env_name = endpoints[endpoint]
    gateway = os.environ.get("BENCH_RATE_GATEWAY", "").strip().rstrip("/")
    if gateway:
        url = gateway + "/chat/completions"
        key = "local-gateway-only"
    else:
        key = credential_refs().get(env_name) or os.environ.get(env_name, "")
    if not key:
        return {"score": None, "status": "error", "detail": f"missing judge key env {env_name}"}
    if not answer_text.strip():
        return {"score": None, "status": "error", "detail": "empty answer"}
    base_prompt = build_judge_prompt_for(task_id, answer_text)
    import urllib.request

    if max_attempts is None:
        max_attempts = int(g.MAX_JUDGE_PARSE_ATTEMPTS)
    last_err = None
    usage = {"prompt_tokens": 0, "completion_tokens": 0}
    for attempt in range(1, max_attempts + 1):
        prompt = base_prompt + (FORMAT_RETRY_SUFFIX if attempt > 1 and (last_err or "").startswith("format") else "")
        body = json.dumps({"model": judge_model, "messages": [{"role": "user", "content": prompt}],
                           "max_tokens": 8192 if endpoint in ("opencode", "zenmux") else 2000,
                           "temperature": 0}).encode("utf-8")
        headers = {"Content-Type": "application/json", "Authorization": "Bearer " + key}
        if endpoint == "opencode":
            # OpenCode Go requires a session routing header and a browser-like
            # User-Agent (otherwise its edge returns 1010/400).
            headers.update({
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                              "AppleWebKit/537.36 Chrome/131.0 Safari/537.36",
                "x-opencode-session": "ses_" + uuid.uuid4().hex,
            })
        req = urllib.request.Request(url, data=body, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                doc = json.loads(r.read().decode("utf-8"))
            raw = (doc.get("choices", [{}])[0].get("message", {}).get("content") or "")
            u = doc.get("usage") or {}
            usage["prompt_tokens"] += int(u.get("prompt_tokens") or 0)
            usage["completion_tokens"] += int(u.get("completion_tokens") or 0)
            parsed = parse_judge_reply(raw)
            if parsed:
                return {"score": float(parsed["total"]), "status": "graded",
                        "scores": g._normalize_score_dict(parsed.get("scores", {})),
                        "notes": str(parsed.get("notes", "")), "judge_model": judge_model,
                        "attempts": attempt, "usage": usage, "raw": raw[:2000]}
            last_err = "format: missing or non-numeric total field"
        except Exception as exc:  # network / HTTP / malformed response
            last_err = f"runtime: {exc}"
        time.sleep(1.5 * attempt)
    return {"score": None, "status": "error", "detail": last_err, "usage": usage, "judge_model": judge_model}
