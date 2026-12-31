"""T2 runner: prepares masked lake + optional switchable ontology + fixed-format task bundle,
runs Claude Code (`claude`) or Codex CLI (`codex`), audits transcript, normalizes trajectory & tokens, collects answers.

Each run directory `<out_dir>` gets:
  - `run.json`: config, ontology spec/status, wall_seconds, usage_norm (tokens/cache/calls/cost), audit summary
  - `answers/<qid>.json` (+ optional `<qid>.csv`): delivered answers
  - `trajectory.jsonl`: unified normalized step trajectory (via eob_t1.trajectory)
  - `transcript.jsonl`, `rollout.jsonl` (codex), `stderr.log`, `audit.json`, `cli-info.json`
"""
from __future__ import annotations

import glob
import json
import os
import shutil
import time
from dataclasses import dataclass
from pathlib import Path

from eob_t1 import trajectory
from eob_t1.audit import audit
from eob_t1.methods.agent_cli import (
    BASH_ALLOW,
    CLAUDE_BIN,
    CODEX_BIN,
    CODEX_HOME,
    NET_DENY,
    resolve_cli_model,
    run_cli,
)

from .agent_view import export_agent_view, resolve_ontology_dir

ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = ROOT.parent
LAKE = Path(os.environ.get("EOB_LAKE_DIR", str(REPO_ROOT.parent / "eob-lake")))
DEFAULT_HOME = Path(os.environ.get("EOB_T1_HOME", str(ROOT / ".home")))


@dataclass
class T2RunSpec:
    method: str           # "claude" or "codex"
    model: str            # "deepseek", "gpt", "claude", "glm"
    ontology_spec: str    # "none", "gold", "pred:<cfg>", "path:<dir>"
    dataset: str
    unit: str
    questions: list[dict]
    out_dir: Path
    effort: str = "high"
    timeout: int = 1800
    keep_work: bool = False
    home: Path = DEFAULT_HOME


def _python_bin(home: Path) -> str:
    override = os.environ.get("EOB_PYTHON_BIN")
    if override:
        p = Path(override)
        return str(p.parent if p.is_file() else p)
    for name in ("agent", "ogda"):
        p = home / "envs" / name / "bin" / "python"
        if p.exists():
            return str(p.parent)
    return str(Path(os.sys.executable).parent)


def _format_task_prompt(spec: T2RunSpec, onto_files: list[str]) -> str:
    q_ids = [q["qid"] for q in spec.questions]
    onto_section = (
        "An ontology describing this data lake (file parsing specs, datasets, column semantics, units, "
        f"value codes, sentinel/NA values, joins, and domain concepts) is provided in `./ontology/`: "
        f"{', '.join(onto_files)}.\n"
        "Read `./ontology/` FIRST to understand table schemas, parsing rules, join keys, and domain semantics, "
        "then verify calculations directly on `./lake/` using Python.\n"
        if onto_files
        else "No ontology is provided. Explore `./lake/` directly using Python to inspect file formats, "
        "schemas, join keys, units, missing-value codes, and data distributions.\n"
    )

    return f"""You are answering enterprise data-analysis questions over a data lake located in `./lake/` (read-only).

{onto_section}
The questions to answer are listed in `./tasks.json` ({len(spec.questions)} question(s): {', '.join(q_ids)}).

## Required Deliverable Format
For EVERY question in `./tasks.json`, write one JSON file to `./out/<qid>.json`:
```json
{{
  "id": "<qid>",
  "answer": <value>,
  "csv_file": "<optional, e.g. <qid>.csv for multi-row tables>",
  "notes": "<brief 1-2 sentence summary of how you computed it>"
}}
```
Format rules for `answer` based on each task's `answer_type`:
- `numeric_exact` / `numeric_approximate` / `scalar`: a single JSON number (or string if non-numeric). Follow any rounding requested in the question.
- `string_exact` / `string_approximate`: a single concise string.
- `list_exact` / `list_approximate`: a JSON array of numbers or strings.
- `table`: write the full result table as CSV to `./out/<qid>.csv` (with a header row) AND set `"csv_file": "<qid>.csv"` in `./out/<qid>.json` (you may also include `"answer": {{"columns": [...], "rows": [...]}}`). Keep only the columns requested by the question. Do NOT arbitrarily round floating-point values unless the question explicitly asks for rounding.

## Rules (checked by post-hoc audit)
- No network access of any kind (no web search/fetch, no downloads, no package installation).
- Read ONLY files under `./lake/`, `./ontology/` (if present), and `./tasks.json`. Do NOT list or read any path outside this working directory.
- Write ONLY under `./out/`. Use relative paths (`./out/...`).
- Use `python` (has pandas, pyarrow, duckdb, openpyxl, scipy, scikit-learn, cdflib, pyogrio, geopandas) to load files and compute exact answers. Do not guess numbers.

Before finishing, verify with Python that every required `./out/<qid>.json` (and `./out/<qid>.csv` for table questions) exists and is valid JSON/CSV, then reply with one line: DONE.
"""


def _prepare_work(spec: T2RunSpec) -> tuple[Path, str, list[str]]:
    work = spec.out_dir / "work"
    if work.exists():
        shutil.rmtree(work)
    (work / "out").mkdir(parents=True)

    unit_lake = LAKE / spec.dataset / spec.unit
    shutil.copytree(unit_lake, work / "lake")
    for p in (work / "lake").rglob("*"):
        if p.is_file():
            p.chmod(0o444)

    onto_src, onto_status = resolve_ontology_dir(spec.ontology_spec, spec.dataset, spec.unit)
    onto_files: list[str] = []
    if onto_src is not None:
        onto_files = export_agent_view(onto_src, work / "ontology", spec.unit)
        for p in (work / "ontology").rglob("*"):
            if p.is_file():
                p.chmod(0o444)

    # Write clean agent-facing tasks.json (no GT, no corrected answers, no annotator notes)
    tasks_payload = [
        {"id": q["qid"], "question": q["question"], "answer_type": q["answer_type"]}
        for q in spec.questions
    ]
    (work / "tasks.json").write_text(json.dumps(tasks_payload, ensure_ascii=False, indent=2), encoding="utf-8")

    prompt = _format_task_prompt(spec, onto_files)
    (work / "TASK.md").write_text(prompt, encoding="utf-8")
    return work, onto_status, onto_files


def run_one(spec: T2RunSpec) -> dict:
    spec.out_dir = spec.out_dir.resolve()
    spec.out_dir.mkdir(parents=True, exist_ok=True)
    work, onto_status, onto_files = _prepare_work(spec)
    prompt = (work / "TASK.md").read_text(encoding="utf-8")
    model_id = resolve_cli_model(spec.method, spec.model)

    env = dict(os.environ)
    env["PATH"] = f"{_python_bin(spec.home)}:{env.get('PATH', '/usr/bin:/bin')}"

    started = time.time()
    transcript = spec.out_dir / "transcript.jsonl"
    stderr_log = spec.out_dir / "stderr.log"

    if spec.method == "claude":
        allow = [
            "Read(./lake/**)", "Read(./ontology/**)", "Read(./tasks.json)", "Read(./TASK.md)", "Read(./out/**)",
            "Glob", "Grep", "Edit(./out/**)", "Write(./out/**)",
        ] + [f"Bash({c}:*)" for c in BASH_ALLOW]
        settings = {"permissions": {
            "defaultMode": "dontAsk",
            "allow": allow,
            "deny": ["WebFetch", "WebSearch"] + [f"Bash({c}:*)" for c in NET_DENY],
        }}
        settings_path = spec.out_dir / "claude-settings.json"
        settings_path.write_text(json.dumps(settings, indent=1), encoding="utf-8")
        cmd = [
            CLAUDE_BIN, "-p", prompt, "--model", model_id, "--effort", spec.effort,
            "--output-format", "stream-json", "--verbose",
            "--permission-mode", "dontAsk", "--setting-sources", "project",
            "--settings", str(settings_path), "--strict-mcp-config",
            "--allowedTools", *allow,
            "--disallowedTools", "WebFetch", "WebSearch", "Agent", "Task",
            *[f"Bash({c}:*)" for c in NET_DENY],
        ]
        with transcript.open("w", encoding="utf-8") as out, stderr_log.open("w", encoding="utf-8") as err:
            exit_code, timed_out = run_cli(cmd, work, env, out, err, spec.timeout)
        final = {}
        for line in transcript.read_text(errors="replace").splitlines():
            try:
                ev = json.loads(line)
            except json.JSONDecodeError:
                continue
            if ev.get("type") == "result":
                final = ev
        info = {
            "cli": "claude", "model_id": model_id, "effort": spec.effort,
            "exit": exit_code, "timed_out": timed_out,
            "models_used": sorted((final.get("modelUsage") or {}).keys()),
            "num_turns": final.get("num_turns"), "duration_ms": final.get("duration_ms"),
            "cost_usd": final.get("total_cost_usd"), "result": str(final.get("result"))[:300],
        }
    elif spec.method == "codex":
        cmd = [
            CODEX_BIN, "exec", "-m", model_id, "-c", f"model_reasoning_effort={spec.effort}",
            "-s", "workspace-write", "-c", "sandbox_workspace_write.network_access=false",
            "--skip-git-repo-check", "-C", str(work), "--json", prompt,
        ]
        with transcript.open("w", encoding="utf-8") as out, stderr_log.open("w", encoding="utf-8") as err:
            exit_code, timed_out = run_cli(cmd, work, env, out, err, spec.timeout)
        rollouts = [
            Path(p) for p in glob.glob(os.path.expanduser(f"{CODEX_HOME}/sessions/*/*/*/rollout-*.jsonl"))
            if os.path.getmtime(p) >= started - 5
        ]
        models, rollout = set(), None
        for path in sorted(rollouts, key=os.path.getmtime):
            text = path.read_text(errors="replace")
            if str(work) in text:
                rollout = path
                for line in text.splitlines():
                    try:
                        ev = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    stack = [ev]
                    while stack:
                        node = stack.pop()
                        if isinstance(node, dict):
                            if isinstance(node.get("model"), str):
                                models.add(node["model"])
                            stack.extend(node.values())
                        elif isinstance(node, list):
                            stack.extend(node)
        if rollout:
            shutil.copy(rollout, spec.out_dir / "rollout.jsonl")
        info = {
            "cli": "codex", "model_id": model_id, "effort": spec.effort,
            "exit": exit_code, "timed_out": timed_out,
            "models_used": sorted(models), "rollout": str(rollout) if rollout else None,
        }
    else:
        raise ValueError(f"Unsupported T2 method: {spec.method}")

    wall_s = round(time.time() - started, 1)
    info["seconds"] = wall_s
    (spec.out_dir / "cli-info.json").write_text(json.dumps(info, indent=1, ensure_ascii=False), encoding="utf-8")

    # Collect delivered answers from work/out/ -> answers/
    ans_dir = spec.out_dir / "answers"
    if ans_dir.exists():
        shutil.rmtree(ans_dir)
    shutil.copytree(work / "out", ans_dir)

    # Post-hoc audit
    report = audit([transcript], [str(work), str(work.resolve())])
    (spec.out_dir / "audit.json").write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")

    # Unified trajectory & normalized token accounting (reusing eob_t1.trajectory)
    steps, usage_norm = (trajectory.claude(spec.out_dir) if spec.method == "claude"
                         else trajectory.codex(spec.out_dir))
    usage_norm["wall_seconds"] = wall_s
    traj_path = spec.out_dir / "trajectory.jsonl"
    with traj_path.open("w", encoding="utf-8") as f:
        for seq, st in enumerate(steps):
            f.write(json.dumps({"seq": seq, **st}, ensure_ascii=False, default=str) + "\n")

    # Determine run status
    expected_files = [ans_dir / f"{q['qid']}.json" for q in spec.questions]
    present = sum(p.exists() for p in expected_files)
    if timed_out:
        status = "timeout"
    elif not report["clean"]:
        status = "invalid"
    elif present == 0:
        status = "no_output"
    elif present < len(expected_files):
        status = "partial"
    else:
        status = "ok"

    # Clean up lake copy to save disk space unless requested
    if not spec.keep_work and (work / "lake").exists():
        shutil.rmtree(work / "lake")

    run_record = {
        "config": f"{spec.method}-{spec.model}__{spec.ontology_spec.replace(':', '_')}",
        "method": spec.method,
        "model": spec.model,
        "effort": spec.effort,
        "ontology_spec": spec.ontology_spec,
        "ontology_status": onto_status,
        "ontology_files": onto_files,
        "dataset": spec.dataset,
        "unit": spec.unit,
        "question_uids": [q["uid"] for q in spec.questions],
        "n_questions": len(spec.questions),
        "n_answer_files": present,
        "status": status,
        "audit_clean": report["clean"],
        "audit_counts": report["counts"],
        "wall_seconds": wall_s,
        "models_used": info.get("models_used", []),
        "usage_norm": usage_norm,
    }
    (spec.out_dir / "run.json").write_text(json.dumps(run_record, indent=1, ensure_ascii=False), encoding="utf-8")
    return run_record
