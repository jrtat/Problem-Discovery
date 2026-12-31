"""AgenticDataBench adapter (case12).

Adapts the public DevSet (246 tasks) of AgenticDataBench to the local DSH
benchmark base.  The benchmark's file-based deliverables and its official
evaluator are reused without modification:

* ``prepare`` copies the task's domain data tree (and the official plotting
  helper for image tasks) into a clean workspace.
* ``spec`` asks DSH to solve the task using its native shell/file tools inside
  the throw-away Docker sandbox.
* ``collect`` copies the task's declared output files (plus the ``.json`` and
  ``.npy`` sidecars produced by the plotting helper) into the grading root and
  writes the minimal ``dabench/result.json`` that the official evaluator reads.
* ``grade`` calls AgenticDataBench's official ``testbed/evaluate.py`` for the
  single task and returns its score with the official detail.

The 98-task private TestSet is not distributed; only the public DevSet can be
run locally.  The result is a local DSH-harness trial scored by the official
grader, not an official leaderboard submission.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

CASE = Path(__file__).resolve().parent.parent
OFFICIAL = CASE / "AgenticDataBench"
TESTBED = OFFICIAL / "testbed"
DATASETS = TESTBED / "datasets"
TASKS_JSONL = TESTBED / "tasks" / "dev.jsonl"
GOLD_DIR = TESTBED / "gold"
EVALUATOR = TESTBED / "evaluate.py"
IMAGE_HELPER = TESTBED / "da_agent" / "configs" / "scripts" / "image.py"

PERSONA = """\
# CONTEXT #
You are a data scientist proficient in analyzing data. You excel at using a
Linux shell, Bash commands, and Python code to solve data-related problems. You
are working in an environment with Python and common data-science libraries
available. If you need another package, you may install it with pip. Your
current working directory is the workspace root, which contains all the data
needed for this task. Work only inside the workspace. Do not try to look up
answers or grading files outside it.

# NOTICE #
1. Read the task carefully and understand every requirement before coding.
2. Inspect the workspace and the data files first; do not assume file names,
   columns, encodings, or formats without checking.
3. If an execution fails, read the error, adjust, and try again.
4. For challenging tasks such as modeling, verify the correctness of the method
   (for example with held-out metrics) and try to improve it when needed.
5. Before finishing, verify that every requested output file exists, is
   readable, and meets the format and column requirements in the task.

# DELIVERABLES #
Save every required output file in the workspace root using the exact file
name(s) requested by the task description. The files on disk are the graded
artifacts; your final message is only a summary.
"""


class AgenticDataAdapter:
    bench = "case12"
    name = "agenticdatabench"
    official = OFFICIAL
    testbed = TESTBED

    def __init__(self, testbed_dir: Path | None = None):
        if testbed_dir is not None:
            self.testbed = Path(testbed_dir)
        self.tasks_path = self.testbed / "tasks" / "dev.jsonl"
        self.datasets = self.testbed / "datasets"
        self.gold_dir = self.testbed / "gold"
        self.evaluator = self.testbed / "evaluate.py"
        self.image_helper = self.testbed / "da_agent" / "configs" / "scripts" / "image.py"
        self._tasks: dict[str, dict[str, Any]] | None = None
        self._order: list[str] | None = None

    # ---- task library ---------------------------------------------------------
    def _load(self) -> None:
        if self._tasks is not None:
            return
        if not self.tasks_path.is_file():
            raise FileNotFoundError(f"AgenticDataBench task list missing: {self.tasks_path}")
        tasks: dict[str, dict[str, Any]] = {}
        order: list[str] = []
        with self.tasks_path.open("r", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                item = json.loads(line)
                tid = str(item["id"])
                tasks[tid] = item
                order.append(tid)
        self._tasks = tasks
        self._order = order

    def task_ids(self) -> list[str]:
        self._load()
        assert self._order is not None
        return list(self._order)

    def task(self, task_id: str) -> dict[str, Any]:
        self._load()
        assert self._tasks is not None
        if task_id not in self._tasks:
            raise KeyError(f"unknown AgenticDataBench dev task: {task_id}")
        return self._tasks[task_id]

    @staticmethod
    def domain_group(task: dict[str, Any]) -> str:
        """Top-level benchmark domain (loan_risk/loan_risk_1 -> loan_risk)."""
        return str(task.get("domain", "")).split("/")[0]

    def output_names(self, task_id: str) -> list[str]:
        item = self.task(task_id)
        names = item.get("output_file_name", [])
        if isinstance(names, str):
            names = [names]
        return [str(n) for n in names]

    def _wants_image_helper(self, item: dict[str, Any]) -> bool:
        for fn in item.get("post_process_func") or []:
            if isinstance(fn, str) and fn.startswith("image_post_process"):
                return True
        names = item.get("output_file_name") or []
        if isinstance(names, str):
            names = [names]
        return any(str(n).lower().endswith(".png") for n in names)

    # ---- workspace preparation -------------------------------------------------
    def prepare(self, task_id: str, workdir: Path) -> Path:
        from bench_core.runtime import materialize_workspace, rmtree_force

        item = self.task(task_id)
        workdir = Path(workdir)
        if workdir.exists():
            rmtree_force(workdir)
        workdir.mkdir(parents=True)
        rel = str(item["domain"]).replace("\\", "/")
        src = (self.datasets / rel).resolve()
        datasets_root = self.datasets.resolve()
        if datasets_root not in src.parents and src != datasets_root:
            raise ValueError(f"task domain escapes datasets root: {rel!r}")
        if not src.exists():
            raise FileNotFoundError(
                f"AgenticDataBench domain data missing for {task_id}: {src} "
                "(run the dataset deployment/download first)"
            )
        if src.is_dir():
            materialize_workspace(src, workdir)
        elif src.is_file():
            shutil.copy2(src, workdir / src.name)
        if self._wants_image_helper(item):
            if not self.image_helper.is_file():
                raise FileNotFoundError(f"plot helper missing: {self.image_helper}")
            shutil.copy2(self.image_helper, workdir / "image.py")
        return workdir

    def prompt_and_persona(self, task_id: str) -> tuple[str, str]:
        item = self.task(task_id)
        prompt = str(item["question"]).rstrip()
        # Mirror the official Claude-Code/Codex prompt builder: the task
        # question, a statement of the working directory/data availability,
        # and (only for plot tasks) the official plotting helper instructions.
        # Do NOT append eval_func parameters, tolerances, expected columns or
        # gold filenames: those are grading metadata, not part of the official
        # solver prompt, and would be an adapter-side hint.
        prompt += (
            "\n\nYou are working in the directory: /workspace."
            " All required data files are available in this directory."
            " Complete the task and ensure all output files are saved in this directory."
        )
        image_names = [n for n in self.output_names(task_id) if n.lower().endswith(".png")]
        if image_names:
            first = image_names[0]
            prompt += (
                "\n\n### Plotting (REQUIRED)\n\n"
                "If you create a matplotlib plot, you MUST call:\n\n"
                "    from image import Plotprocess\n"
                "    Plotprocess.plot_process(fig, \"<image_file_name>\")\n\n"
                "Use ONLY these file names:\n"
                + ", ".join(image_names)
                + "\n\nRules:\n"
                "- Call AFTER plotting is complete\n"
                "- Call BEFORE saving the figure\n"
                "- Use: fig = plt.gcf()\n"
                "- Replace <image_file_name> with one from the list above\n\n"
                "Example:\n"
                "```python\n"
                "from image import Plotprocess\n"
                "import matplotlib.pyplot as plt\n\n"
                "# plotting code ...\n\n"
                "fig = plt.gcf()\n"
                f"Plotprocess.plot_process(fig, \"{first}\")\n"
                "```"
            )
        return prompt, PERSONA

    def spec(self, task_id: str, workdir: Path, *, timeout_s: float = 3600.0):
        from bench_core.contract import TaskSpec

        prompt, persona = self.prompt_and_persona(task_id)
        item = self.task(task_id)
        return TaskSpec(
            bench=self.bench,
            task_id=task_id,
            workdir=Path(workdir),
            prompt=prompt,
            system_prompt=persona,
            builtin_shell=True,
            builtin_fs=True,
            timeout_s=timeout_s,
            meta={"task_id": task_id, "domain": item.get("domain"),
                  "output_file_name": self.output_names(task_id)},
        )

    # ---- deliverables ----------------------------------------------------------
    def collect(self, task_id: str, workdir: Path, final_text: str,
                dest_dir: Path | None = None) -> dict[str, Any]:
        """Copy declared outputs into ``dest_dir`` (the per-task eval dir).

        AgenticDataBench's evaluator expects every output at the top of the
        task's output directory, using its basename.  For a PNG produced by the
        official Plotprocess helper the evaluator also reads the sibling
        ``<stem>.json`` and ``<stem>.npy`` files; those are copied when present.
        """
        workdir = Path(workdir)
        dest = Path(dest_dir) if dest_dir is not None else workdir
        dest.mkdir(parents=True, exist_ok=True)
        required = self.output_names(task_id)
        copied: list[str] = []
        missing: list[str] = []
        extras: list[str] = []
        wanted: list[tuple[str, str]] = [(n, n) for n in required]

        # Plot sidecars are not always listed in output_file_name.
        for name in required:
            base = Path(name).name
            if base.lower().endswith(".png"):
                stem = Path(base).stem
                for ext in (".json", ".npy"):
                    side = stem + ext
                    if not any(w[1] == side for w in wanted):
                        wanted.append((side, side))

        for name, target_name in wanted:
            src = workdir / name
            if not src.is_file():
                alt = workdir / Path(name).name
                if alt.is_file():
                    src = alt
            if src.is_file():
                target = dest / target_name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, target)
                copied.append(target_name)
                if target_name not in required and target_name not in extras:
                    extras.append(target_name)
            elif target_name in required or target_name not in extras:
                if target_name in required:
                    missing.append(target_name)
                elif Path(target_name).suffix in (".json", ".npy"):
                    # Sidecar is only required when a PNG was requested; a
                    # missing sidecar is recorded but not treated as a missing
                    # declared deliverable.
                    pass

        (dest / "answer.txt").write_text(final_text or "", encoding="utf-8")
        return {
            "dest_dir": str(dest),
            "outputs_required": required,
            "copied": copied,
            "missing": sorted(set(missing)),
            "sidecars": extras,
            "answer_path": str(dest / "answer.txt"),
        }

    def write_result_json(self, dest_dir: Path, task_id: str, out: Any,
                          final_text: str, deliverable: dict[str, Any]) -> Path:
        """Write the minimal ``dabench/result.json`` read by evaluate.py."""
        dest = Path(dest_dir)
        dab = dest / "dabench"
        dab.mkdir(parents=True, exist_ok=True)
        finished = bool((not getattr(out, "timed_out", False))
                        and getattr(out, "exit_code", None) == 0)
        payload = {
            "finished": finished,
            "steps": int(getattr(out, "steps", 0) or 0),
            "result": final_text or "",
            "trajectory": [],
            "result_files": {
                "added_files": list(deliverable.get("copied", [])),
                "changed_files": [],
            },
            "task_id": task_id,
            "timed_out": bool(getattr(out, "timed_out", False)),
            "exit_code": getattr(out, "exit_code", None),
        }
        path = dab / "result.json"
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
        return path

    # ---- official grading ------------------------------------------------------
    def _result_file(self, result_dir: Path, eval_root: Path) -> Path:
        return Path(result_dir) / (Path(eval_root).name + ".json")

    def grade(self, task_id: str, eval_root: Path, result_dir: Path | None = None,
              *, timeout_seconds: int = 300) -> dict[str, Any]:
        """Run official ``testbed/evaluate.py`` on the single task directory.

        ``eval_root`` must contain ``<task_id>/dabench/result.json`` and the
        task's declared output files directly under ``<task_id>/``.
        """
        eval_root = Path(eval_root)
        result_dir = Path(result_dir) if result_dir is not None else eval_root.parent / "eval_results"
        result_dir.mkdir(parents=True, exist_ok=True)
        task = self.task(task_id)
        # evaluate.py handles a .json list; passing one task avoids jsonlines
        # and makes the printed summary correspond to this task only.
        one_json = eval_root / "_eval_tasks.json"
        one_json.write_text(json.dumps([task], ensure_ascii=False), encoding="utf-8")
        out_file = self._result_file(result_dir, eval_root)
        if out_file.exists():
            try:
                out_file.unlink()
            except OSError:
                pass
        cmd = [
            sys.executable,
            str(self.evaluator),
            "--output_dir", str(eval_root),
            "--gold_dir", str(self.gold_dir),
            "--eval_json", str(one_json),
            "--result_dir", str(result_dir),
            "--timeout_seconds", str(int(timeout_seconds)),
        ]
        proc = subprocess.run(
            cmd,
            cwd=str(self.testbed),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=max(60, int(timeout_seconds) + 60),
        )
        (eval_root / "evaluate.stdout.txt").write_text(proc.stdout or "", encoding="utf-8")
        (eval_root / "evaluate.stderr.txt").write_text(proc.stderr or "", encoding="utf-8")
        if not out_file.exists():
            return {
                "score": None,
                "status": "error",
                "detail": {
                    "returncode": proc.returncode,
                    "stderr_tail": (proc.stderr or "")[-1200:],
                    "stdout_tail": (proc.stdout or "")[-600:],
                },
            }
        try:
            summary = json.loads(out_file.read_text(encoding="utf-8"))
        except Exception as exc:
            return {"score": None, "status": "error",
                    "detail": f"cannot parse evaluator summary: {type(exc).__name__}: {exc}"}
        entry = None
        for item in summary.get("results", []):
            if str(item.get("id")) == task_id:
                entry = item
                break
        if entry is None:
            return {"score": None, "status": "error",
                    "detail": {"missing_task_in_summary": task_id,
                               "summary_keys": list(summary.keys()),
                               "stdout_tail": (proc.stdout or "")[-600:]}}
        return {
            "score": entry.get("total_score"),
            "status": "graded",
            "detail": entry,
            "summary_path": str(out_file),
            "returncode": proc.returncode,
        }

    def task_manifest(self) -> list[dict[str, Any]]:
        self._load()
        assert self._order is not None and self._tasks is not None
        return [
            {
                "id": tid,
                "domain": self._tasks[tid].get("domain"),
                "domain_group": self.domain_group(self._tasks[tid]),
                "outputs": self.output_names(tid),
            }
            for tid in self._order
        ]
