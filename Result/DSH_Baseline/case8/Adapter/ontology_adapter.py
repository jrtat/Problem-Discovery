"""OntologyBench adapter (case8) — T1 ontology construction and T2 downstream QA.

T1 (``--stage t1``) workspace::

    lake/      copy of ``eob-lake/<dataset>/<unit>/`` (read-only)
    guide/     official format guide subset: README, check_eob.py, examples, Ossie validator
    TASK.md    official ``harness/prompts/t1_build.md`` with {unit} filled in
    out/       ``<unit>.semantic_model.yaml``, ``<unit>.ontology.yaml``, ``<unit>.mapping.yaml``

After a T1 run the three YAMLs are copied to ``eob/`` and scored with the
official ``eob_t1`` 11-metric objective scorer (parse/grain/joins/mapping/...);
the independent subjective-v2 judge is a separate official script and is not
part of this adapter.

T2 workdir layout (mirrors official ``eob_t2.runner._prepare_work``)::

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
import subprocess
import sys
from pathlib import Path

CASE = Path(__file__).resolve().parent.parent
HARNESS = CASE / "OntologyBench" / "harness"
DATA = CASE / "OntologyBench-Data"
LAKE = CASE / "eob-lake"
BASELINE = CASE.parent / "Baseline"
T1_KINDS = ("semantic_model", "ontology", "mapping")
# The exact guide subset that official eob_t1.methods.agent_cli.prepare_workdir copies.
T1_OSSIE_FILES = (
    "validation/validate.py",
    "core-spec/ossie-schema.json",
    "ontology/ontology.json",
    "ontology/mapping.json",
)
T1_PERSONA = "You are a careful data-platform engineer. Follow TASK.md exactly."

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

    def t1_units(self) -> list[tuple[str, str]]:
        """(dataset, unit) pairs with a frozen gold ontology and a data lake."""
        root = self.data_dir / "gold-ontology"
        if not root.is_dir():
            return []
        out: list[tuple[str, str]] = []
        for ds in sorted(root.iterdir()):
            if not ds.is_dir():
                continue
            for u in sorted(ds.iterdir()):
                if u.is_dir() and (self.lake_dir / ds.name / u.name).is_dir():
                    out.append((ds.name, u.name))
        return out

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

    # ---- T1 (from-scratch ontology construction) ---------------------------------
    def prepare_t1(self, dataset: str, unit: str, workdir: Path) -> dict:
        """Build the official T1 workspace: lake/ + guide/ read-only, out/ writable.

        Mirrors ``eob_t1.methods.agent_cli.prepare_workdir``: the guide carries
        only README.md, check_eob.py, examples/*.yaml and the four Ossie files.
        No gold ontology, questions, evaluation metadata or scores are attached.
        """
        from bench_core.runtime import materialize_workspace, rmtree_force

        workdir = Path(workdir)
        unit_lake = self.lake_dir / dataset / unit
        if not unit_lake.is_dir():
            raise FileNotFoundError(f"T1 lake unit not found: {unit_lake}")
        if workdir.exists():
            rmtree_force(workdir)
        (workdir / "out").mkdir(parents=True)
        materialize_workspace(unit_lake, workdir / "lake")
        guide_src = self.harness / "guide"
        guide = workdir / "guide"
        (guide / "examples").mkdir(parents=True)
        shutil.copyfile(guide_src / "README.md", guide / "README.md")
        shutil.copyfile(guide_src / "check_eob.py", guide / "check_eob.py")
        for src in sorted((guide_src / "examples").glob("*.yaml")):
            shutil.copyfile(src, guide / "examples" / src.name)
        for rel in T1_OSSIE_FILES:
            dst = guide / "ossie" / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(guide_src / "ossie" / rel, dst)
        prompt = (self.harness / "prompts" / "t1_build.md").read_text(encoding="utf-8").replace("{unit}", unit)
        (workdir / "TASK.md").write_text(prompt, encoding="utf-8")
        for p in (workdir / "lake").rglob("*"):
            if p.is_file():
                try:
                    p.chmod(0o444)
                except OSError:
                    pass
        lake_files = sorted(p.relative_to(workdir).as_posix() for p in (workdir / "lake").rglob("*") if p.is_file())
        guide_files = sorted(p.relative_to(workdir).as_posix() for p in guide.rglob("*") if p.is_file())
        return {"tier": "t1", "dataset": dataset, "unit": unit, "lake_files": lake_files,
                "guide_files": guide_files, "n_lake_files": len(lake_files), "task_md": "TASK.md"}

    def t1_spec(self, dataset: str, unit: str, workdir: Path, *, timeout_s: float = 1800.0):
        from bench_core.contract import TaskSpec
        from bench_core.sandbox import profile_for

        prompt = (Path(workdir) / "TASK.md").read_text(encoding="utf-8")
        return TaskSpec(
            bench=self.bench, task_id=f"t1/{dataset}/{unit}", workdir=Path(workdir), prompt=prompt,
            system_prompt=T1_PERSONA, builtin_shell=True, builtin_fs=True, timeout_s=timeout_s,
            isolate_network=True, sandbox_profile=profile_for("case8"),
            meta={"tier": "t1", "dataset": dataset, "unit": unit},
        )

    def collect_t1(self, dataset: str, unit: str, workdir: Path, out_dir: Path) -> dict:
        """Copy the three T1 YAMLs to eob/ and run the official format checks."""
        workdir, out_dir = Path(workdir), Path(out_dir)
        eob = out_dir / "eob"
        eob.mkdir(parents=True, exist_ok=True)
        missing: list[str] = []
        for kind in T1_KINDS:
            src = workdir / "out" / f"{unit}.{kind}.yaml"
            if src.is_file():
                shutil.copy2(src, eob / src.name)
            else:
                missing.append(f"{unit}.{kind}.yaml")
        if missing:
            validation: dict = {"valid": False, "check_eob": "missing files", "ossie": {}, "missing": missing}
        else:
            validation = self._validate_t1(unit, eob)
        validation["n_files"] = len(T1_KINDS) - len(missing)
        (out_dir / "t1_validation.json").write_text(
            json.dumps(validation, ensure_ascii=False, indent=1), encoding="utf-8")
        return validation

    def _validate_t1(self, unit: str, eob: Path) -> dict:
        """Run the same four checks the T1 prompt tells the agent to run."""
        py = sys.executable
        guide = self.harness / "guide"
        chk = subprocess.run([py, str(guide / "check_eob.py"), str(eob), unit],
                             capture_output=True, text=True, encoding="utf-8", errors="replace")
        line = (chk.stdout.strip().splitlines() or [""])[-1]
        ossie: dict[str, object] = {}
        for kind, schema in (("semantic_model", None), ("ontology", "ontology/ontology.json"),
                             ("mapping", "ontology/mapping.json")):
            argv = [py, str(guide / "ossie" / "validation" / "validate.py")]
            if schema:
                argv += ["--schema", str(guide / "ossie" / schema)]
            argv.append(str(eob / f"{unit}.{kind}.yaml"))
            done = subprocess.run(argv, capture_output=True, text=True, encoding="utf-8", errors="replace")
            if "Validation PASSED" in done.stdout:
                ossie[kind] = "PASSED"
            else:
                ossie[kind] = ([l for l in done.stdout.splitlines() if l.strip().startswith("[")][:5]
                               or [done.stderr.strip()[-500:]])
        return {"valid": all(v == "PASSED" for v in ossie.values()) and line.endswith(" 0 errors"),
                "check_eob": line, "ossie": ossie}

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

    def grade_t1(self, dataset: str, unit: str, pred_dir: Path, out_dir: Path | None = None) -> dict:
        """Run the official T1 11-metric objective scorer on ``eob/<unit>.*.yaml``.

        This mirrors the scoring body of official ``scripts/score_t1.py``
        (build_model / score / build_layers / score_layers / parsecheck) and
        applies the official ``score_report_11metrics.extract_metrics`` formula
        (layer mean S/M/O, objective = mean of the three layers).  The separate
        subjective-v2 judge needs a judge API and is not part of this adapter.
        """
        pred_dir = Path(pred_dir)
        out_dir = Path(out_dir) if out_dir is not None else pred_dir.parent
        missing = [f"{unit}.{kind}.yaml" for kind in T1_KINDS
                   if not (pred_dir / f"{unit}.{kind}.yaml").is_file()]
        if missing:
            return {"score": None, "status": "no_output",
                    "detail": "missing T1 output in eob/: " + ", ".join(missing)}
        try:
            from eob_t1.score.core import (LakeIndex, build_model, gold_lake_map,
                                           load_gt_defects, load_unscored, score)
            from eob_t1.score.layers import build_layers, score_layers
            from eob_t1.score.parsecheck import check as parse_check

            scripts = str(self.harness / "scripts")
            if scripts not in sys.path:
                sys.path.insert(0, scripts)
            from score_report_11metrics import extract_metrics

            gold_root = self.data_dir / "gold-ontology"
            gold_dir = gold_root / dataset / unit
            meta_dir = self.data_dir / "evaluation"
            unit_lake = self.lake_dir / dataset / unit
            lake = LakeIndex(unit_lake)
            gmap = gold_lake_map(meta_dir, dataset, unit)
            gold = build_model(gold_dir, unit, lake, gmap)
            load_unscored(gold_root, dataset, unit, gold)
            load_gt_defects(gold_root, dataset, unit, gold)
            pred = build_model(pred_dir, unit, lake, None)
            raw = score(gold, pred, lake)
            gold_layers = build_layers(gold_dir, gold)
            pred_layers = build_layers(pred_dir, pred)
            cache = out_dir / "score_cache"
            raw["layers"] = score_layers(gold, pred, gold_layers, pred_layers, raw["concepts"]["pairs"],
                                         unit_lake, cache / "grain", cache / "constraints")
            raw["concepts"].pop("pairs", None)
            raw["parse"] = parse_check(gold, pred, gold_dir, pred_dir, dataset, unit,
                                       self.lake_dir, meta_dir, pred_uses_gold_paths=False,
                                       gold_cache_dir=cache / "parse_gold_cache")
            metrics = extract_metrics(raw)
            objective = metrics.get("objective")
            if objective is None:
                return {"score": None, "status": "error", "metrics": metrics,
                        "detail": "official T1 scorer produced no objective score"}
            score_path = out_dir / "t1_score.json"
            score_path.write_text(json.dumps({"metrics": metrics, "raw": raw},
                                              ensure_ascii=False, default=str, indent=1), encoding="utf-8")
            layers = {k: metrics.get(k) for k in ("S", "M", "O")}
            detail = " ".join(f"{k}={metrics[k]:.3f}" for k in ("S", "M", "O")
                              if isinstance(metrics.get(k), (int, float)))
            return {"score": float(objective), "status": "graded", "objective": float(objective),
                    "layers": layers, "metrics": metrics, "score_path": str(score_path),
                    "detail": f"T1 11-metric objective={objective:.4f} ({detail})"}
        except Exception as exc:  # noqa: BLE001 - a failed scorer is an unscored run, not a crash
            return {"score": None, "status": "error", "detail": f"{type(exc).__name__}: {exc}"}

    # attributes filled by the runner just before collect()
    _last_ontology_spec = "none"
    _last_ontology_status = "none"
    _last_wall = 0.0
