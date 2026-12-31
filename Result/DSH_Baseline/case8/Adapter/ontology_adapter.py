"""OntologyBench adapter (case8) — T2 downstream protocol.

Workdir layout (mirrors official ``eob_t2.runner._prepare_work``):
    lake/      copy of ``eob-lake/<dataset>/<unit>/`` (read-only)
    ontology/  optional cleaned ontology (gold or predicted)
    tasks.json clean question list (id, question, answer_type — no ground truth)
    TASK.md    the official prompt from ``_format_task_prompt``
    out/       answers: ``out/<qid>.json`` (and optional ``<qid>.csv`` for table answers)

After the DSH run the adapter collects ``out/*`` into the ``answers/`` layout the
official ``eob_t2.evaluate.evaluate_runs`` reads (it looks for ``answers/<qid>.json``
next to a ``run.json`` carrying ``question_uids``), then invokes that evaluator.

No audit claims: the official harness audits Claude/Codex CLI transcripts; DSH
does not emit that format, so this adapter reports the official numeric score
and records the deterministic post-run sandbox audit result as
``audit_clean``/``audit_status`` (null when the audit could not complete).
"""
from __future__ import annotations

import json
import os
import shutil
import sys
from pathlib import Path

CASE = Path(__file__).resolve().parent.parent
HARNESS = CASE / "OntologyBench" / "harness"
DATA = CASE / "OntologyBench-Data"
LAKE = CASE / "eob-lake"
BASELINE = CASE.parent / "Baseline"

if str(HARNESS) not in sys.path:
    sys.path.insert(0, str(HARNESS))
if str(BASELINE) not in sys.path:
    sys.path.insert(0, str(BASELINE))


def _default_model() -> str:
    from bench_core.patches import DEFAULT_PROVIDER
    return DEFAULT_PROVIDER.model

PERSONA = (
    "You are answering enterprise data-analysis questions over a data lake in ./lake/ (read-only). "
    "Use Python to inspect the files (pandas, pyarrow, duckdb, sqlite3, csv, json, openpyxl are installed), "
    "join tables where needed, and compute exact answers. Follow TASK.md exactly: write one JSON file "
    "per question to ./out/<qid>.json. Verify every output file exists and is valid before replying DONE."
)


def norm_usage(usage: dict | None, model_calls: int = 0) -> dict:
    """Official T2 evaluator view (derived, not a second source of truth).

    DSH inputTokens is uncached input; cacheReadTokens/cacheWriteTokens are
    disjoint. See bench_core.usage.t2_usage_norm. Token figures do not affect
    the official T2 score.
    """
    from bench_core.usage import t2_usage_norm

    return t2_usage_norm(usage, model_calls)


class OntologyAdapter:
    bench = "case8"
    name = "ontologybench"

    def __init__(self, data_dir: Path | None = None, lake_dir: Path | None = None, harness_dir: Path | None = None):
        global DATA, LAKE, HARNESS
        self.data_dir = Path(data_dir or DATA)
        self.lake_dir = Path(lake_dir or LAKE)
        self.harness = Path(harness_dir or HARNESS)
        if str(self.harness) not in sys.path:
            sys.path.insert(0, str(self.harness))
        os.environ.setdefault("EOB_DATA_DIR", str(self.data_dir))
        os.environ.setdefault("EOB_GOLD_DIR", str(self.data_dir / "gold-ontology"))
        os.environ.setdefault("EOB_T2_DATA_DIR", str(self.data_dir / "downstream"))
        self._last_audit: dict | None = None

    # ---- task library -----------------------------------------------------------
    def questions(self) -> list[dict]:
        p = self.data_dir / "downstream" / "questions.jsonl"
        return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]

    def units(self) -> list[tuple[str, str]]:
        seen, out = set(), []
        for q in self.questions():
            k = (q["dataset"], q["unit"])
            if k not in seen and (self.lake_dir / k[0] / k[1]).is_dir():
                seen.add(k)
                out.append(k)
        return out

    def unit_questions(self, dataset: str, unit: str, qids: list[str] | None = None) -> list[dict]:
        qs = [q for q in self.questions() if q["dataset"] == dataset and q["unit"] == unit and (not qids or q["qid"] in qids)]
        return qs

    # ---- workdir ------------------------------------------------------------------
    def prepare(self, dataset: str, unit: str, questions: list[dict], workdir: Path, ontology_spec: str = "none") -> dict:
        """Build the agent-visible workdir. Returns metadata used for grading."""
        from bench_core.runtime import materialize_workspace, rmtree_force
        from eob_t2.runner import T2RunSpec, _format_task_prompt
        from eob_t2.agent_view import export_agent_view, resolve_ontology_dir

        workdir = Path(workdir)
        if workdir.exists():
            rmtree_force(workdir)
        (workdir / "out").mkdir(parents=True)
        unit_lake = self.lake_dir / dataset / unit
        materialize_workspace(unit_lake, workdir / "lake")
        for p in (workdir / "lake").rglob("*"):
            if p.is_file():
                try:
                    p.chmod(0o444)
                except OSError:
                    pass
        onto_src, onto_status = resolve_ontology_dir(ontology_spec, dataset, unit)
        onto_files: list[str] = []
        if onto_src is not None:
            onto_files = export_agent_view(onto_src, workdir / "ontology", unit)
            for p in (workdir / "ontology").rglob("*"):
                if p.is_file():
                    try:
                        p.chmod(0o444)
                    except OSError:
                        pass
        tasks_payload = [{"id": q["qid"], "question": q["question"], "answer_type": q["answer_type"]} for q in questions]
        (workdir / "tasks.json").write_text(json.dumps(tasks_payload, ensure_ascii=False, indent=2), encoding="utf-8")
        spec = T2RunSpec(method="dsh", model=_default_model(), ontology_spec=ontology_spec, dataset=dataset,
                         unit=unit, questions=questions, out_dir=workdir.parent)
        prompt = _format_task_prompt(spec, onto_files)
        (workdir / "TASK.md").write_text(prompt, encoding="utf-8")
        return {"ontology_status": onto_status, "ontology_files": onto_files, "prompt_in_task_md": True,
                "n_questions": len(questions), "qids": [q["qid"] for q in questions]}

    def spec(self, dataset: str, unit: str, questions: list[dict], workdir: Path, *, timeout_s: float = 1800.0):
        from bench_core.contract import TaskSpec
        from bench_core.sandbox import profile_for

        return TaskSpec(
            bench=self.bench, task_id=f"{dataset}/{unit}", workdir=Path(workdir),
            prompt=("Read ./TASK.md and ./tasks.json. Answer every question in ./tasks.json using ./lake/ and write "
                    "each answer to ./out/<qid>.json as TASK.md requires. Then reply DONE."),
        system_prompt=PERSONA, builtin_shell=True, builtin_fs=True, timeout_s=timeout_s,
        isolate_network=True,
        sandbox_profile=profile_for("case8"),
        meta={"dataset": dataset, "unit": unit, "qids": [q["qid"] for q in questions]},
    )

    # ---- grading ------------------------------------------------------------------
    def collect(self, questions: list[dict], workdir: Path, out_dir: Path, model: str | None = None,
                *, usage: dict | None = None, steps: int = 0) -> Path:
        """Turn the DSH outputs into the layout ``evaluate_runs`` reads."""
        model = model or _default_model()
        workdir = Path(workdir)
        out_dir = Path(out_dir)
        answers = out_dir / "answers"
        answers.mkdir(parents=True, exist_ok=True)
        found = []
        for q in questions:
            for ext in (".json", ".csv"):
                src = workdir / "out" / f"{q['qid']}{ext}"
                if src.is_file():
                    shutil.copy2(src, answers / src.name)
                    if ext == ".json":
                        found.append(q["qid"])
        # The official T2 evaluator only knows its own usage schema (derived view).
        # It deliberately does NOT affect the score (summary.md shows token columns).
        usage_norm = norm_usage(usage, steps)
        audit = getattr(self, "_last_audit", None) or {}
        run_json = {
            "config": f"dsh-{model}", "method": "dsh", "model": model, "dataset": questions[0]["dataset"] if questions else "",
            "unit": questions[0]["unit"] if questions else "", "ontology_spec": self._last_ontology_spec,
            "ontology_status": self._last_ontology_status, "status": "ok",
            "audit_clean": audit.get("audit_clean"), "audit_status": audit.get("audit_status") or "missing",
            "question_uids": [q["uid"] for q in questions],
            "wall_seconds": self._last_wall, "usage_norm": usage_norm,
        }
        (out_dir / "run.json").write_text(json.dumps(run_json, ensure_ascii=False, indent=1), encoding="utf-8")
        return out_dir

    def grade(self, runs_dir: Path) -> dict:
        """Invoke the official ``eob_t2.evaluate.evaluate_runs`` on the collected runs."""
        from eob_t2.evaluate import evaluate_runs

        res = evaluate_runs(Path(runs_dir), self.data_dir / "downstream" / "questions.jsonl")
        rows = []
        ej = Path(runs_dir) / "eval.jsonl"
        if ej.exists():
            rows = [json.loads(l) for l in ej.read_text(encoding="utf-8").splitlines() if l.strip()]
        n = len(rows)
        passed = sum(1 for r in rows if r.get("passed"))
        score = sum(float(r.get("score") or 0.0) for r in rows) / n if n else None
        return {"score": score, "status": "graded", "passed": passed, "n": n,
                "mean_score": score, "summary_md": res.get("summary_md", ""), "rows": rows}

    # attributes filled by the runner just before collect()
    _last_ontology_spec = "none"
    _last_ontology_status = "none"
    _last_wall = 0.0
