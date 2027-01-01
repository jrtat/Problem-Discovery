# -*- coding: utf-8 -*-
"""T1 (from-scratch ontology construction) adapter checks — no model or Docker required."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

CASE8 = Path(__file__).resolve().parents[2]
for p in (str(CASE8 / "Adapter"), str(CASE8.parent / "Baseline")):
    if p not in sys.path:
        sys.path.insert(0, p)

from ontology_adapter import OntologyAdapter  # noqa: E402

SMOKE = CASE8 / "utils" / "runs" / "t1_smoke" / "fdabench-superstore"


def test_t1_units_are_gold_units_with_a_lake():
    a = OntologyAdapter()
    units = a.t1_units()
    assert len(units) == 109
    assert ("fdabench", "superstore") in units
    assert all((a.lake_dir / dataset / unit).is_dir() for dataset, unit in units)


def test_prepare_t1_gives_only_the_official_lake_guide_and_out(tmp_path):
    a = OntologyAdapter()
    work = tmp_path / "work"
    meta = a.prepare_t1("fdabench", "superstore", work)
    assert sorted(p.name for p in work.iterdir()) == ["TASK.md", "guide", "lake", "out"]
    assert not any((work / "out").iterdir())
    assert (work / "lake" / "central_superstore.parquet").is_file()
    assert (work / "lake" / "people.parquet").is_file()
    assert meta["n_lake_files"] >= 6
    # Same restricted guide subset as official agent_cli.prepare_workdir.
    assert (work / "guide" / "README.md").is_file()
    assert (work / "guide" / "check_eob.py").is_file()
    assert (work / "guide" / "examples" / "sales_bi.mapping.yaml").is_file()
    assert (work / "guide" / "ossie" / "validation" / "validate.py").is_file()
    assert not (work / "guide" / "SOURCE.md").exists()
    assert not (work / "guide" / "ossie" / "LICENSE").exists()
    # The prompt is the official template with the unit filled in; no answers leak in.
    prompt = (work / "TASK.md").read_text(encoding="utf-8")
    assert prompt == (a.harness / "prompts" / "t1_build.md").read_text(encoding="utf-8").replace("{unit}", "superstore")
    assert "superstore.semantic_model.yaml" in prompt and "{unit}" not in prompt
    assert not (work / "tasks.json").exists() and not (work / "ontology").exists()
    assert "gold-ontology" not in prompt and "questions.jsonl" not in prompt


def test_t1_spec_uses_the_same_sandbox_as_t2_and_the_task_md_prompt(tmp_path):
    a = OntologyAdapter()
    work = tmp_path / "work"
    a.prepare_t1("fdabench", "superstore", work)
    spec = a.t1_spec("fdabench", "superstore", work, timeout_s=123.0)
    assert spec.bench == "case8" and spec.task_id == "t1/fdabench/superstore"
    assert spec.workdir == work and spec.timeout_s == 123.0
    assert spec.builtin_shell and spec.builtin_fs and spec.isolate_network
    assert spec.prompt == (work / "TASK.md").read_text(encoding="utf-8")
    assert spec.sandbox_profile.writable_paths == ("out",)
    assert spec.sandbox_profile.input_readonly and spec.sandbox_profile.root_readonly
    assert spec.meta == {"tier": "t1", "dataset": "fdabench", "unit": "superstore"}


def test_grade_t1_missing_output_is_unscored(tmp_path):
    a = OntologyAdapter()
    (tmp_path / "eob").mkdir()
    g = a.grade_t1("fdabench", "superstore", tmp_path / "eob", tmp_path)
    assert g["status"] == "no_output" and g["score"] is None


@pytest.mark.skipif(not SMOKE.is_dir(), reason="local T1 smoke artifacts are not present")
def test_collect_and_grade_t1_smoke_with_official_scorer(tmp_path):
    a = OntologyAdapter()
    validation = a.collect_t1("fdabench", "superstore", SMOKE / "work", tmp_path)
    assert validation["valid"] is True
    assert validation["check_eob"].endswith(" 0 errors")
    assert validation["ossie"] == {"semantic_model": "PASSED", "ontology": "PASSED", "mapping": "PASSED"}
    for kind in ("semantic_model", "ontology", "mapping"):
        assert (tmp_path / "eob" / f"superstore.{kind}.yaml").is_file()

    g = a.grade_t1("fdabench", "superstore", tmp_path / "eob", tmp_path)
    assert g["status"] == "graded"
    assert 0.5 < g["score"] < 0.8
    assert g["objective"] == g["score"] == g["metrics"]["objective"]
    assert set(g["layers"]) == {"S", "M", "O"}
    assert "grain_lenient" in g["metrics"] and "relations" in g["metrics"]
    raw = __import__("json").loads((tmp_path / "t1_score.json").read_text(encoding="utf-8"))
    assert {"metrics", "raw"} <= set(raw)
    assert "layers" in raw["raw"] and "parse" in raw["raw"]
