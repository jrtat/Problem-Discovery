"""T3 v2 per-dataset ontology refinement runner (unlimited timeout by default, zero held-out leakage).

Each run gives the refiner agent one dataset's full read-only raw data (`./lake/<unit>/`),
initial T1 ontologies (`./ontology/<unit>/`, read-only), pre-seeded writable outputs
(`./out/ontology/<unit>/`), structured training failure feedback (`./feedback/`), and
the official Ossie + EOB validator (`./guide/`).

The agent decides how to inspect failures, diagnose systematic defects across units,
validate fixes against the raw lake, and write refined 3-layer YAML files to `./out/ontology/<unit>/`.
"""
from __future__ import annotations

import glob
import json
import os
import re
import shutil
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path

from eob_t1 import trajectory
from eob_t1.audit import audit
from eob_t1.methods.agent_cli import (
    BASH_ALLOW,
    CLAUDE_BIN,
    CODEX_BIN,
    CODEX_HOME,
    NET_DENY,
    OSSIE_FILES,
    resolve_cli_model,
    run_cli,
)

HARNESS_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_GUIDE_DIR = HARNESS_ROOT / "guide"


@dataclass
class T3V2Spec:
    label: str                  # e.g. "codex-deepseek-self"
    method: str                 # "claude" or "codex"
    model: str                  # "claude", "gpt", "deepseek", "glm"
    dataset: str                # "bi-bench", "fdabench", "kramabench"
    base_ontology_ds_dir: Path  # <bundle>/data/base_ontologies/<base_cfg>/<dataset>
    feedback_ds_dir: Path       # <bundle>/data/feedback/<label>/<dataset>
    lake_ds_dir: Path           # <EOB_LAKE_DIR>/<dataset>
    out_dir: Path               # output directory for this (label, dataset) run
    units: list[str]            # units in this dataset to mount (all units or smoke subset)
    effort: str = "high"
    timeout: int | None = None  # None or <=0 means unlimited
    keep_work: bool = False
    guide_dir: Path = DEFAULT_GUIDE_DIR
    python_exe: str | None = None
    model_id: str | None = None
    extra_meta: dict = field(default_factory=dict)


def _resolve_python(explicit: str | None = None) -> str:
    if explicit:
        return explicit
    for env_var in ("EOB_AGENT_PYTHON", "EOB_PYTHON_BIN"):
        val = os.environ.get(env_var)
        if val:
            p = Path(val)
            if p.is_dir():
                cand = p / "python"
                if cand.exists():
                    return str(cand)
            elif p.is_file():
                return str(p)
    return os.sys.executable


def _link_or_copy_tree(src: Path, dst: Path) -> None:
    """Copy directory tree using hardlinks when on same filesystem (fast, zero extra space, sandbox-safe)."""
    dst.mkdir(parents=True, exist_ok=True)
    for root, dirs, files in os.walk(src):
        rel = Path(root).relative_to(src)
        target_dir = dst / rel
        target_dir.mkdir(parents=True, exist_ok=True)
        for d in dirs:
            (target_dir / d).mkdir(exist_ok=True)
        for fn in files:
            s = Path(root) / fn
            t = target_dir / fn
            try:
                os.link(s, t)
            except OSError:
                shutil.copy2(s, t)


def format_refiner_prompt(
    dataset: str,
    units: list[str],
    feedback_summary: dict,
    missing_base_units: list[str],
) -> str:
    """Build the clean, leakage-controlled, per-dataset T3 v2 refinement prompt."""
    failed_units = feedback_summary.get("failed_units", [])
    n_fail = feedback_summary.get("n_train_failures", 0)
    n_pass = feedback_summary.get("n_train_passed", 0)

    fail_lines = []
    for item in failed_units:
        fail_lines.append(
            f"  - `{item['unit']}`: {item['n_failed']} failed train question(s) "
            f"(see `./feedback/units/{item['unit']}.json`)"
        )
    if not fail_lines:
        fail_lines = ["  - (No failed training questions in this slice; audit the ontologies directly against `./lake/`.)"]

    missing_note = ""
    if missing_base_units:
        missing_note = (
            f"\nNote: {len(missing_base_units)} unit(s) had no initial T1 ontology "
            f"({', '.join(missing_base_units[:10])}{'...' if len(missing_base_units) > 10 else ''}). "
            "You may either leave them absent or construct valid 3-layer ontologies for them under `./out/ontology/<unit>/`.\n"
        )

    return f"""You are refining enterprise data ontologies for the **{dataset}** dataset based on downstream analytical task failures and direct inspection of the raw data lake.

## Workspace Layout
- `./lake/<unit>/` (read-only): Raw data files for each unit in **{dataset}** ({len(units)} unit(s) total).
- `./ontology/<unit>/` (read-only): Original initial 3-layer Apache Ossie + EOB ontology for each unit (`<unit>.semantic_model.yaml`, `<unit>.ontology.yaml`, `<unit>.mapping.yaml`). Keep this as your untouched reference.
- `./out/ontology/<unit>/` (writable, **pre-seeded** with copies of `./ontology/<unit>/`): Write all your refined ontology YAML files here.
- `./feedback/` (read-only): Training-split failure diagnostics:
  - `./feedback/summary.json`: Overview of training failures across units ({n_fail} failed, {n_pass} passed on the training split).
  - `./feedback/units/<unit>.json`: Per-unit failed training questions, including the question text, the downstream solver's submitted answer and reasoning notes (`solver_answer`, `solver_notes`), the verified expected answer (`expected_answer`), and the evaluator mismatch detail (`eval_detail`).
  - `./feedback/tables/`: Full CSV files for large table answers (referenced when inline previews are truncated).
- `./guide/` (read-only): Format specification (`README.md`), examples (`examples/`), custom EOB validator (`check_eob.py`), and official Ossie validator (`ossie/validation/validate.py`).
{missing_note}
## Units with Training Failures ({len(failed_units)} unit(s), {n_fail} failed question(s))
{chr(10).join(fail_lines)}

## All Units in This Dataset ({len(units)} unit(s))
{', '.join(f'`{u}`' for u in units)}

## Your Task
You decide how to organize your workflow across units (e.g., unit-by-unit inspection, scripted data verification, and cross-unit generalization). Specifically:
1. **Diagnose root causes on failed units**: Read `./feedback/units/<unit>.json`, inspect the solver's `solver_answer` and `solver_notes`, compare against `expected_answer`, and verify directly against `./lake/<unit>/` and `./ontology/<unit>/` using Python/DuckDB to identify the **underlying ontology defects**:
   - Missing or wrong physical joins, composite keys, join types, or cardinalities (S layer)
   - Missing or broken file parse rules, reshaping transforms, primary keys, or table grains (S layer)
   - Missing or inaccurate units, coded value labels, sentinel values (`na_values`), source column spellings, or derived metric formulas (S layer)
   - Missing, wrong, or polysemous column-to-concept bindings and conditional mappings (M layer)
   - Missing domain entities, relationships, hierarchies, or executable `ValueType.requires` constraints (O layer)
   - Misleading or over-broad `description` / `ai_context` notes that steered the solver to the wrong table, scope, or column
2. **Generalize beyond the failed training questions**:
   - Within each unit with failures, check whether the same defect pattern affects other tables, columns, joins, or metrics in `./lake/<unit>/`.
   - Across **all** units in `./ontology/` (including units without training failures in `./feedback/`), proactively check for and fix recurring structural or semantic defect patterns you discovered.
3. **Verify against raw data and validate syntax**:
   - Verify structural edits (keys, joins, parse rules, value codes, constraints) directly on `./lake/<unit>/`.
   - Validate every modified unit directory `./out/ontology/<unit>/` using:
     ```bash
     python ./guide/check_eob.py ./out/ontology/<unit> <unit>
     python ./guide/ossie/validation/validate.py ./out/ontology/<unit>/<unit>.semantic_model.yaml
     python ./guide/ossie/validation/validate.py --schema ./guide/ossie/ontology/ontology.json ./out/ontology/<unit>/<unit>.ontology.yaml
     python ./guide/ossie/validation/validate.py --schema ./guide/ossie/ontology/mapping.json ./out/ontology/<unit>/<unit>.mapping.yaml
     ```

## Strict Anti-Overfitting and Formatting Rules
1. **NO question-specific shortcuts or answer memorization**: Your refined ontologies will be evaluated on **unseen held-out questions** (both in the same units and in completely unseen units) and against **structural gold ontologies**. You MUST NOT copy training questions, training reference answers, expected numeric/table outputs, or question-specific answering recipes into `description`, `ai_context`, or any other field. Every edit must express genuine, reusable, data-verified domain/schema semantics.
2. **Preserve unit-relative data paths**: Inside `./out/ontology/<unit>/<unit>.semantic_model.yaml`, raw file paths MUST remain relative to that single unit's own lake root (`lake/<filename>`, NOT `lake/<unit>/<filename>` or `lake/{dataset}/<unit>/<filename>`). When testing SQL expressions that reference `lake/<filename>` for unit `<unit>`, rewrite `lake/` to `./lake/<unit>/` inside your ad-hoc Python/DuckDB test script — do NOT write `lake/<unit>/` into any output YAML and do NOT create symlinks outside `./out/`.
3. **Preserve clean YAML & Ossie compatibility**: Do not delete valid existing declarations unless they are factually wrong or unsupported by `./lake/<unit>/`. Keep `./out/ontology/<unit>/` passing both `check_eob.py` (0 errors) and Ossie `validate.py` (`Validation PASSED`).
4. **No network access; write only inside `./out/`**. Optionally write a concise summary of diagnosed patterns and modified units to `./out/refinement_notes.md`.

Begin by inspecting `./feedback/summary.json` and planning your unit-by-unit diagnosis and refinement.
"""


def _validate_unit_dir(python_exe: str, guide_dir: Path, unit_dir: Path, unit: str) -> dict:
    """Run check_eob.py and official Ossie validate.py on one unit directory."""
    expected = [unit_dir / f"{unit}.{k}.yaml" for k in ("semantic_model", "ontology", "mapping")]
    if not all(p.exists() for p in expected):
        return {
            "ok": False,
            "check_eob": "missing files",
            "ossie": {},
            "missing": [p.name for p in expected if not p.exists()],
        }
    check = subprocess.run(
        [python_exe, str(guide_dir / "check_eob.py"), str(unit_dir), unit],
        capture_output=True, text=True,
    )
    check_line = (check.stdout.strip().splitlines() or [check.stderr.strip()[:200] or "no output"])[-1]
    ossie_dir = guide_dir / "ossie"
    ossie = {}
    for kind, schema in (
        ("semantic_model", None),
        ("ontology", "ontology/ontology.json"),
        ("mapping", "ontology/mapping.json"),
    ):
        argv = [python_exe, str(ossie_dir / "validation" / "validate.py")]
        if schema:
            argv += ["--schema", str(ossie_dir / schema)]
        argv.append(str(unit_dir / f"{unit}.{kind}.yaml"))
        done = subprocess.run(argv, capture_output=True, text=True)
        ossie[kind] = (
            "PASSED"
            if "Validation PASSED" in done.stdout
            else [l for l in (done.stdout + "\n" + done.stderr).splitlines() if l.strip()][:5]
        )
    ok = check_line.endswith(" 0 errors") and all(v == "PASSED" for v in ossie.values())
    return {"ok": ok, "check_eob": check_line, "ossie": ossie}


def _diff_summary(base_dir: Path, refined_dir: Path, dataset: str, units: list[str]) -> dict:
    modified_units = []
    added_units = []
    path_leak_units = []
    lake_pat = re.compile(rf"lake/(?:{re.escape(dataset)}/)?[A-Za-z0-9_-]+/")
    for u in units:
        b_u = base_dir / u
        r_u = refined_dir / u
        if not r_u.is_dir():
            continue
        if not b_u.is_dir():
            added_units.append(u)
            continue
        changed = False
        leaked = False
        for kind in ("semantic_model", "ontology", "mapping"):
            bp = b_u / f"{u}.{kind}.yaml"
            rp = r_u / f"{u}.{kind}.yaml"
            btxt = bp.read_text(errors="replace") if bp.exists() else ""
            rtxt = rp.read_text(errors="replace") if rp.exists() else ""
            if btxt != rtxt:
                changed = True
            if kind == "semantic_model" and lake_pat.search(rtxt):
                # Check specifically for lake/<unit>/ or lake/<dataset>/<unit>/
                if f"lake/{u}/" in rtxt or f"lake/{dataset}/{u}/" in rtxt:
                    leaked = True
        if changed:
            modified_units.append(u)
        if leaked:
            path_leak_units.append(u)
    return {
        "n_units_total": len(units),
        "n_modified_units": len(modified_units),
        "modified_units": modified_units,
        "added_units": added_units,
        "path_leak_units": path_leak_units,
    }


def _prepare_feedback_subset(src_fb: Path, dst_fb: Path, units_set: set[str]) -> dict:
    """Copy feedback dir into work/feedback, filtering to units_set if subsetting (e.g. smoke)."""
    dst_fb.mkdir(parents=True, exist_ok=True)
    summary = json.loads((src_fb / "summary.json").read_text(encoding="utf-8"))
    filtered_failed = [x for x in summary.get("failed_units", []) if x["unit"] in units_set]
    filtered_units = [x for x in summary.get("units", []) if x["unit"] in units_set]
    sub_summary = dict(summary)
    sub_summary["units"] = filtered_units
    sub_summary["failed_units"] = filtered_failed
    sub_summary["n_units"] = len(filtered_units)
    sub_summary["n_train_failures"] = sum(x["n_failed"] for x in filtered_failed)
    sub_summary["n_train_passed"] = sum(x.get("n_train_passed", 0) for x in filtered_units)
    (dst_fb / "summary.json").write_text(json.dumps(sub_summary, indent=2, ensure_ascii=False), encoding="utf-8")

    (dst_fb / "units").mkdir(exist_ok=True)
    needed_tables: set[str] = set()
    for item in filtered_failed:
        u = item["unit"]
        src_u = src_fb / "units" / f"{u}.json"
        if src_u.exists():
            shutil.copy2(src_u, dst_fb / "units" / f"{u}.json")
            data = json.loads(src_u.read_text(encoding="utf-8"))
            for f in data.get("failures", []):
                for key in ("solver_answer", "expected_answer"):
                    v = f.get(key)
                    if isinstance(v, dict) and v.get("full_csv_file"):
                        needed_tables.add(Path(v["full_csv_file"]).name)

    if needed_tables and (src_fb / "tables").is_dir():
        (dst_fb / "tables").mkdir(exist_ok=True)
        for fn in sorted(needed_tables):
            sp = src_fb / "tables" / fn
            if sp.exists():
                shutil.copy2(sp, dst_fb / "tables" / fn)

    return sub_summary


def run_t3_v2(spec: T3V2Spec) -> dict:
    """Execute one T3 v2 per-dataset refinement run."""
    spec.out_dir.mkdir(parents=True, exist_ok=True)
    work = spec.out_dir / "work"
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)

    units = sorted(spec.units)
    units_set = set(units)

    # 1. Mount lake/<unit>/ (hardlink-or-copy, read-only)
    for u in units:
        src_lake_u = spec.lake_ds_dir / u
        if not src_lake_u.is_dir():
            raise FileNotFoundError(f"Missing lake directory for {spec.dataset}/{u}: {src_lake_u}")
        _link_or_copy_tree(src_lake_u, work / "lake" / u)

    # 2. Mount base ontology/<unit>/ (read-only) & pre-seed out/ontology/<unit>/ (writable)
    (work / "ontology").mkdir()
    (work / "out" / "ontology").mkdir(parents=True)
    missing_base_units = []
    for u in units:
        src_onto_u = spec.base_ontology_ds_dir / u
        if src_onto_u.is_dir() and any(src_onto_u.glob("*.yaml")):
            shutil.copytree(src_onto_u, work / "ontology" / u)
            shutil.copytree(src_onto_u, work / "out" / "ontology" / u)
        else:
            missing_base_units.append(u)

    # 3. Mount feedback/ (read-only, zero held-out leakage)
    fb_summary = _prepare_feedback_subset(spec.feedback_ds_dir, work / "feedback", units_set)

    # 4. Mount guide/ (README, check_eob.py, examples, official ossie validator)
    guide = work / "guide"
    (guide / "examples").mkdir(parents=True)
    shutil.copy2(spec.guide_dir / "README.md", guide / "README.md")
    shutil.copy2(spec.guide_dir / "check_eob.py", guide / "check_eob.py")
    for path in sorted((spec.guide_dir / "examples").glob("*.yaml")):
        shutil.copy2(path, guide / "examples" / path.name)
    for rel in OSSIE_FILES:
        (guide / "ossie" / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(spec.guide_dir / "ossie" / rel, guide / "ossie" / rel)

    # 5. Build prompt & write TASK.md
    prompt = format_refiner_prompt(spec.dataset, units, fb_summary, missing_base_units)
    (work / "TASK.md").write_text(prompt, encoding="utf-8")
    (spec.out_dir / "TASK.md").write_text(prompt, encoding="utf-8")

    # Lock read-only dirs (files 0444)
    for ro_name in ("lake", "ontology", "feedback", "guide"):
        for p in (work / ro_name).rglob("*"):
            if p.is_file():
                try:
                    p.chmod(0o444)
                except OSError:
                    pass

    # 6. Build CLI command & env
    python_exe = _resolve_python(spec.python_exe)
    env = dict(os.environ)
    env["PATH"] = f"{Path(python_exe).parent}:{env.get('PATH', '/usr/bin:/bin')}"

    model_id = spec.model_id or resolve_cli_model(spec.method, spec.model)
    if not model_id:
        raise ValueError(f"Unsupported method/model: {spec.method}/{spec.model}")

    eff_timeout = spec.timeout if (spec.timeout is not None and spec.timeout > 0) else None
    transcript = spec.out_dir / "transcript.jsonl"
    stderr_path = spec.out_dir / "stderr.log"
    started = time.time()

    if spec.method == "claude":
        settings = {
            "permissions": {
                "defaultMode": "dontAsk",
                "allow": [
                    "Read(./lake/**)",
                    "Read(./ontology/**)",
                    "Read(./feedback/**)",
                    "Read(./guide/**)",
                    "Read(./out/**)",
                    "Read(./TASK.md)",
                    "Glob",
                    "Grep",
                    "Edit(./out/**)",
                    "Write(./out/**)",
                ] + [f"Bash({c}:*)" for c in BASH_ALLOW],
                "deny": ["WebFetch", "WebSearch"] + [f"Bash({c}:*)" for c in NET_DENY],
            }
        }
        settings_path = spec.out_dir / "claude-settings.json"
        settings_path.write_text(json.dumps(settings, indent=1), encoding="utf-8")
        command = [
            CLAUDE_BIN, "-p", prompt,
            "--model", model_id,
            "--effort", spec.effort,
            "--output-format", "stream-json",
            "--verbose",
            "--permission-mode", "dontAsk",
            "--setting-sources", "project",
            "--settings", str(settings_path),
            "--strict-mcp-config",
            "--allowedTools", *settings["permissions"]["allow"],
            "--disallowedTools", "WebFetch", "WebSearch", "Agent", "Task",
            *[f"Bash({c}:*)" for c in NET_DENY],
        ]
    elif spec.method == "codex":
        command = [
            CODEX_BIN, "exec",
            "-m", model_id,
            "-c", f"model_reasoning_effort={spec.effort}",
            "-s", "workspace-write",
            "-c", "sandbox_workspace_write.network_access=false",
            "--skip-git-repo-check",
            "-C", str(work),
            "--json",
            prompt,
        ]
    else:
        raise ValueError(f"Unknown method: {spec.method}")

    with open(transcript, "w", encoding="utf-8") as out_f, open(stderr_path, "w", encoding="utf-8") as err_f:
        exit_code, timed_out = run_cli(command, work, env, out_f, err_f, eff_timeout)
    wall_seconds = round(time.time() - started, 1)

    # 7. Collect rollout (codex) & normalize trajectory
    transcripts_for_audit = [transcript]
    models_used: list[str] = []
    if spec.method == "codex":
        rollouts = [
            Path(p)
            for p in glob.glob(os.path.expanduser(f"{CODEX_HOME}/sessions/*/*/*/rollout-*.jsonl"))
            if os.path.getmtime(p) >= started - 5
        ]
        models_set = set()
        for path in sorted(rollouts, key=os.path.getmtime):
            txt = path.read_text(errors="replace")
            if str(work) in txt:
                dst_roll = spec.out_dir / "rollout.jsonl"
                shutil.copy2(path, dst_roll)
                transcripts_for_audit.append(dst_roll)
                for line in txt.splitlines():
                    try:
                        ev = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    if isinstance(ev.get("payload"), dict) and ev["payload"].get("model"):
                        models_set.add(ev["payload"]["model"])
                break
        models_used = sorted(models_set)
        steps, usage_norm = trajectory.codex(spec.out_dir)
    else:
        final_ev = {}
        for line in transcript.read_text(errors="replace").splitlines():
            try:
                ev = json.loads(line)
            except json.JSONDecodeError:
                continue
            if ev.get("type") == "result":
                final_ev = ev
        models_used = sorted((final_ev.get("modelUsage") or {}).keys())
        steps, usage_norm = trajectory.claude(spec.out_dir)

    traj_path = spec.out_dir / "trajectory.jsonl"
    with open(traj_path, "w", encoding="utf-8") as tf:
        for step in steps:
            tf.write(json.dumps(step, ensure_ascii=False) + "\n")

    # 8. Post-hoc audit (full raw transcript + tool-call-only audit without system-state/stdout noise)
    audit_report = audit(transcripts_for_audit, [str(work), str(work.resolve())])
    (spec.out_dir / "audit.json").write_text(json.dumps(audit_report, indent=2, ensure_ascii=False), encoding="utf-8")

    tc_only_path = spec.out_dir / "_tool_calls_audit.jsonl"
    with open(tc_only_path, "w", encoding="utf-8") as tcf:
        for step in steps:
            if step.get("kind") == "tool_call":
                tcf.write(json.dumps({"tool": step.get("tool"), "input": step.get("input")}, ensure_ascii=False) + "\n")
    tc_audit = audit([tc_only_path], [str(work), str(work.resolve())])
    tc_only_path.unlink(missing_ok=True)

    # 9. Copy refined ontologies & notes out of work/
    out_onto_dst = spec.out_dir / "ontology"
    if out_onto_dst.exists():
        shutil.rmtree(out_onto_dst)
    if (work / "out" / "ontology").is_dir():
        shutil.copytree(work / "out" / "ontology", out_onto_dst)
    else:
        out_onto_dst.mkdir(parents=True)

    notes_src = work / "out" / "refinement_notes.md"
    if notes_src.exists():
        shutil.copy2(notes_src, spec.out_dir / "refinement_notes.md")

    # 10. Validate all present units & compute diff summary
    val_by_unit = {}
    for u in units:
        u_dir = out_onto_dst / u
        if u_dir.is_dir() and any(u_dir.glob("*.yaml")):
            val_by_unit[u] = _validate_unit_dir(python_exe, spec.guide_dir, u_dir, u)
    n_valid = sum(1 for v in val_by_unit.values() if v["ok"])
    diff_info = _diff_summary(spec.base_ontology_ds_dir, out_onto_dst, spec.dataset, units)

    status = "timeout" if timed_out else ("ok" if exit_code == 0 else "failed")
    run_meta = {
        "version": "eob-t3-v2",
        "label": spec.label,
        "method": spec.method,
        "model": spec.model,
        "model_id": model_id,
        "models_used": models_used,
        "effort": spec.effort,
        "dataset": spec.dataset,
        "n_units": len(units),
        "units": units,
        "n_train_failures": fb_summary.get("n_train_failures", 0),
        "timeout": eff_timeout,
        "status": status,
        "exit_code": exit_code,
        "timed_out": timed_out,
        "wall_seconds": wall_seconds,
        "audit": {
            "clean": audit_report.get("clean", False),
            "counts": audit_report.get("counts", {}),
        },
        "tool_call_audit": {
            "clean": tc_audit.get("clean", False),
            "counts": tc_audit.get("counts", {}),
            "flags": tc_audit.get("flags", [])[:20],
        },
        "validation": {
            "n_present": len(val_by_unit),
            "n_valid": n_valid,
            "invalid_units": [u for u, v in val_by_unit.items() if not v["ok"]],
            "details": val_by_unit,
        },
        "diff": diff_info,
        "usage_norm": usage_norm,
        **spec.extra_meta,
    }
    (spec.out_dir / "run.json").write_text(json.dumps(run_meta, indent=2, ensure_ascii=False), encoding="utf-8")

    if not spec.keep_work:
        # Restore write perms on work/ so rmtree succeeds cleanly
        for p in work.rglob("*"):
            if p.is_file():
                try:
                    p.chmod(0o644)
                except OSError:
                    pass
        shutil.rmtree(work)

    return run_meta
