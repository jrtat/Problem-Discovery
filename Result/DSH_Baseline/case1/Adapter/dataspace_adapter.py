"""DataSpace adapter (case1).

Quick mode (implemented here): workdir contains ``input/task_N/context`` as
``context/`` plus TASK.md carrying the official relation-prompt contract. The
model works with DSH's built-in shell/files and must write
``predictions/prediction.csv`` itself. Only that exact file is submitted to the
official ``evaluation/evaluate.py``; chat prose is archived as ``answer.txt``
for diagnosis but is never converted into a prediction.

Alignment mode (``--aligned``): would mount the same context in the official
Docker Workbench and expose the benchmark's own ToolExecutor through the bridge;
not enabled in this initial validation because the official Workbench image is
not built here. See README for the deviation list.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

CASE = Path(__file__).resolve().parent.parent
REPO = CASE / "DataSpace"
RELEASE = REPO / "release" / "DataSpace-Benchmark"
EVALUATOR = REPO / "evaluation" / "evaluate.py"

PERSONA = (
    "You are a careful financial data analyst working inside a file-only workspace. The current working "
    "directory contains a 'context/' folder with the only data you may use (CSV, SQLite, JSON, Markdown, "
    "PDF, and other documents) and TASK.md. Never read files outside the current directory; do not use the "
    "network. Use python (pandas, sqlite3, csv) and the available shell/file tools to inspect tables and "
    "compute answers. The answer is the complete rectangular CSV file specified in the task; a prose final "
    "message is not a submission."
)


def _relation_task_prompt(task_id: str, question: str) -> str:
    """Official DataSpace native-harness output contract.

    Mirrors ``dataspace_baselines.core.prompt.relation_task_prompt`` (the
    benchmark's own released prompt contract).  Only the workspace/output paths
    are adapted to the DSH mount; no task-specific column names or answers are
    added.  In particular, prose/markdown is NOT a submission: the model must
    write ``predictions/prediction.csv`` exactly as in the official harness.
    """
    return f"""Task ID: {task_id}

Question:
{question}

All task input artifacts are located under:
context

Solve the task using only those artifacts. Internet access is unavailable.
Package installation is unavailable.
Write the complete requested relation to:
predictions/prediction.csv

The answer must be a rectangular UTF-8 CSV with one header row. A header-only
CSV is valid when the requested result is empty. Return all requested rows and
columns; do not replace the CSV with a prose answer.

Do not finish the task until the exact file path above exists. Before ending,
verify that its filename is exactly prediction.csv, that it is readable as a
rectangular CSV, and that it contains the complete final relation. A prose
response or a differently named file does not count as submission. Once the
verified prediction.csv is ready, terminate the session."""


class DataSpaceAdapter:
    bench = "case1"
    name = "dataspace"
    release = RELEASE

    def __init__(self, release_dir: Path | None = None):
        if release_dir:
            self.release = Path(release_dir)

    # ---- task library ---------------------------------------------------------
    def task_ids(self) -> list[str]:
        return sorted(p.name for p in (self.release / "input").iterdir() if p.is_dir() and p.name.startswith("task_"))

    def task_json(self, task_id: str) -> dict:
        p = self.release / "input" / task_id / "task.json"
        return json.loads(p.read_text(encoding="utf-8"))

    def config(self, task_id: str) -> dict:
        p = self.release / "evaluation" / "configs" / f"{task_id}.json"
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}

    # ---- workspace preparation ------------------------------------------------
    def prepare(self, task_id: str, workdir: Path) -> Path:
        from bench_core.runtime import materialize_workspace, rmtree_force

        workdir = Path(workdir)
        if workdir.exists():
            rmtree_force(workdir)
        workdir.mkdir(parents=True)
        src = self.release / "input" / task_id / "context"
        if not src.is_dir():
            raise FileNotFoundError(f"DataSpace context missing: {src}")
        materialize_workspace(src, workdir / "context")
        (workdir / "predictions").mkdir(exist_ok=True)
        tj = self.task_json(task_id)
        # The benchmark's own output contract; do not add task-specific hints
        # from evaluation configs (those are grading metadata).
        (workdir / "TASK.md").write_text(_relation_task_prompt(task_id, tj["question"]), encoding="utf-8")
        return workdir

    def prompt_and_persona(self, task_id: str) -> tuple[str, str]:
        q = self.task_json(task_id)["question"]
        return _relation_task_prompt(task_id, q), PERSONA

    def spec(self, task_id: str, workdir: Path, *, timeout_s: float = 900.0):
        from bench_core.contract import TaskSpec
        from bench_core.sandbox import profile_for

        prompt, persona = self.prompt_and_persona(task_id)
        return TaskSpec(bench=self.bench, task_id=task_id, workdir=Path(workdir), prompt=prompt,
                        system_prompt=persona, builtin_shell=True, builtin_fs=True,
                        timeout_s=timeout_s, isolate_network=True,
                        sandbox_profile=profile_for("case1"), meta={"task_id": task_id})

    # ---- deliverables ----------------------------------------------------------
    def collect(self, task_id: str, workdir: Path, final_text: str) -> dict:
        """Collect only the official file deliverable (no prose-to-CSV synthesis).

        The official prompt explicitly says a prose response or a differently
        named file is not a submission.  Earlier versions heuristically turned
        markdown tables or the last answer line into a CSV, which graded text
        that the official harness would never submit and caused false zeros.
        """
        workdir = Path(workdir)
        answer = final_text or ""
        pdir = workdir / "predictions" / task_id
        pdir.mkdir(parents=True, exist_ok=True)
        # Only the exact file requested by the contract.  Never synthesize a
        # prediction from the model's chat message.
        src = workdir / "predictions" / "prediction.csv"
        if src.is_file():
            shutil.copy2(src, pdir / "prediction.csv")
        (pdir / "answer.txt").write_text(answer, encoding="utf-8")
        return {"answer_path": str(pdir / "answer.txt"),
                "prediction_csv": str(pdir / "prediction.csv") if (pdir / "prediction.csv").exists() else None}

    # ---- official grading ----------------------------------------------------------
    def grade(self, task_id: str, pred_root: Path, out_path: Path | None = None) -> dict:
        """Invoke the official DataSpace evaluator and extract this task's verdict."""
        pred_root = Path(pred_root)
        out_path = Path(out_path or pred_root.parent / "evaluation_summary.json")
        cmd = [sys.executable, str(EVALUATOR), "--prediction-root", str(pred_root),
               "--gold-root", str(self.release / "output"), "--config-root", str(self.release / "evaluation" / "configs"),
               "--output", str(out_path)]
        p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
        (out_path.parent / "evaluate.stderr.txt").write_text(p.stderr[-4000:], encoding="utf-8")
        if not out_path.exists():
            return {"score": None, "status": "error", "detail": f"evaluator exited {p.returncode}: {p.stderr[-500:]}"}
        summary = json.loads(out_path.read_text(encoding="utf-8"))
        detail = _extract_task_detail(summary, task_id)
        return {"score": detail.get("score"), "status": "graded", "detail": detail, "summary_path": str(out_path)}


def _extract_task_detail(summary: dict, task_id: str) -> dict:
    """Normalise whatever shape ``evaluate.py`` returns into a per-task detail."""
    if not isinstance(summary, dict):
        return {"raw": str(summary)[:500]}
    # common shapes: {"tasks": {...}} / {"results": [...]} / {"per_task": ...}
    for key in ("tasks", "results", "per_task", "details", "predictions"):
        node = summary.get(key)
        if isinstance(node, dict) and task_id in node:
            v = node[task_id]
            return v if isinstance(v, dict) else {"value": v}
        if isinstance(node, list):
            for item in node:
                if isinstance(item, dict) and str(item.get("task_id") or item.get("id")) == task_id:
                    return item
    return {"raw_keys": list(summary.keys()), "raw": json.dumps(summary, ensure_ascii=False)[:800]}
