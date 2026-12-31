# -*- coding: utf-8 -*-
"""Deterministic tests for H8 retry, H9 scoring v2 and H12 media normalization."""
from __future__ import annotations

import json
import sys
import types
from pathlib import Path

import pytest

from bench_core import budgets, media, scoring
from bench_core.contract import TaskSpec


# --------------------------------------------------------------------------- H9 scoring

def test_scoring_v2_keeps_zero_distinct_from_unscored_and_names_denominators(tmp_path):
    root = tmp_path / "run"
    root.mkdir()
    rows = [
        ("a", "ok", 1.0), ("b", "ok", 0.75), ("c", "ok", 0.0),
        ("d", "timeout", None), ("e", "infra_error", None),
        ("f", "model_error", None), ("g", "skipped", None),
    ]
    for tid, status, score in rows:
        scoring.upsert_record(root, scoring.make_record(tid, status=status, score=score))
    s = scoring.rebuild_summary(root, scope="unit", expected_total=7)
    assert s["schema_version"] == 2
    assert s["n_total"] == 7 and s["n_observed"] == 7
    assert s["n_graded"] == 3 and s["n_timeout"] == 1
    assert s["n_infra_error"] == 1 and s["n_model_error"] == 1 and s["n_skipped"] == 1
    assert s["sum_score"] == pytest.approx(1.75)
    assert s["mean_over_graded"] == pytest.approx(1.75 / 3)
    assert s["mean_over_attempted_zero"] == pytest.approx(1.75 / 6)
    assert s["mean_over_total_zero"] == pytest.approx(1.75 / 7)
    assert "mean_score" not in s and "pass_rate" not in s
    assert s["completion"] == "complete"
    assert {r["task_id"] for r in s["records"]} == {r[0] for r in rows}


def test_scoring_v2_same_run_id_multiple_groups_no_overwrite_and_upsert(tmp_path):
    root = tmp_path / "run"
    root.mkdir()
    scoring.upsert_record(root, scoring.make_record("c1/q1", status="ok", score=1.0,
                                                    groups={"cluster": "c1", "category": "A"}))
    scoring.upsert_record(root, scoring.make_record("c2/q2", status="timeout", score=None,
                                                    groups={"cluster": "c2", "category": "B"}))
    s = scoring.rebuild_summary(root, expected_total=2)
    assert s["n_total"] == 2 and s["n_graded"] == 1 and s["n_timeout"] == 1
    assert set(s["by_group"]["cluster"]) == {"c1", "c2"}
    assert s["by_group"]["category"]["A"]["mean_over_graded"] == 1.0
    # re-running one task replaces its record and does not duplicate it
    scoring.upsert_record(root, scoring.make_record("c1/q1", status="ok", score=0.5,
                                                    groups={"cluster": "c1", "category": "A"}))
    s2 = scoring.rebuild_summary(root, expected_total=2)
    assert s2["n_observed"] == 2 and s2["sum_score"] == pytest.approx(0.5)
    assert s2["completion"] == "complete"


def test_scoring_partial_completion(tmp_path):
    root = tmp_path / "run"
    root.mkdir()
    scoring.upsert_record(root, scoring.make_record("t1", status="ok", score=1.0))
    s = scoring.rebuild_summary(root, expected_total=3)
    assert s["n_pending"] == 2 and s["completion"] == "partial"
    assert s["mean_over_total_zero"] == pytest.approx(1.0 / 3)


# --------------------------------------------------------------------------- budgets

def test_budget_registry_sources_and_cli_override():
    b = budgets.resolve_timeout("case1")
    assert (b.seconds, b.source, b.basis) == (1800.0, "registry_default", "official_wall_clock")
    assert budgets.resolve_timeout("case8").seconds == 1800.0
    assert budgets.resolve_timeout("case10").seconds == 1800.0
    cli = budgets.resolve_timeout("case10", 120.0)
    assert (cli.seconds, cli.source) == (120.0, "cli")
    c7 = budgets.resolve_timeout("case7", None, task_timeout_s=900.0)
    assert (c7.seconds, c7.source) == (900.0, "task_field")


# --------------------------------------------------------------------------- H8 retry

class _FakeSession:
    def __init__(self, sid="sess-ok"):
        self.id = sid


def _install_fake_sdk(monkeypatch, behaviours):
    """behaviours: list of 'ok'|'timeout'|'value_error' per new harness."""
    instances = []

    class FakeHarness:
        def __init__(self, cfg):
            self.cfg = cfg
            self.behaviour = behaviours[len(instances)] if len(instances) < len(behaviours) else "ok"
            self.closed = False
            self.started = False
            instances.append(self)

        def start(self):
            if self.behaviour == "timeout":
                raise TimeoutError("initialize timed out waiting for DeepSeek Harness runtime")
            if self.behaviour == "value_error":
                raise ValueError("bad config")
            self.started = True

        def start_session(self):
            if self.behaviour == "session_timeout":
                raise TimeoutError("start_session timed out")
            return _FakeSession()

        def close(self):
            self.closed = True

    mod = types.ModuleType("deepseek_harness")
    mod.DeepSeekHarness = FakeHarness
    api = types.ModuleType("deepseek_harness.api")
    api.DeepSeekHarnessConfig = lambda **kw: dict(kw)
    mod.api = api
    monkeypatch.setitem(sys.modules, "deepseek_harness", mod)
    monkeypatch.setitem(sys.modules, "deepseek_harness.api", api)
    return instances


def _driver(tmp_path, **kw):
    from bench_core.runtime import SessionDriver

    work = tmp_path / "work"
    work.mkdir(exist_ok=True)
    spec = TaskSpec(bench="probe", task_id="t1", workdir=work, prompt="hi")
    return SessionDriver(spec, tmp_path / "run", start_attempts=kw.get("attempts", 3),
                         initialize_timeout_s=kw.get("init", 120.0), start_backoff_s=(0, 0, 0))


def test_sessiondriver_retries_transient_start_timeout_with_fresh_harness(monkeypatch, tmp_path):
    instances = _install_fake_sdk(monkeypatch, ["timeout", "ok"])
    drv = _driver(tmp_path)
    drv.start()
    assert len(instances) == 2 and instances[0].closed and not instances[1].closed
    assert drv.session_id == "sess-ok"
    assert [r["outcome"] for r in drv.start_report] == ["error", "ok"]
    assert instances[1].cfg["initialize_timeout_seconds"] == 120.0
    lines = (tmp_path / "run" / "logs" / "sdk_start_attempts.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2
    drv.close()


def test_sessiondriver_waits_for_retry_budget_and_raises_after_all_attempts(monkeypatch, tmp_path):
    from bench_core.runtime import SessionDriverStartError

    instances = _install_fake_sdk(monkeypatch, ["timeout", "timeout", "timeout"])
    drv = _driver(tmp_path)
    with pytest.raises(SessionDriverStartError, match="after 3 attempt") as ei:
        drv.start()
    assert len(instances) == 3 and all(i.closed for i in instances)
    assert len(ei.value.attempts) == 3


def test_sessiondriver_does_not_retry_deterministic_error(monkeypatch, tmp_path):
    from bench_core.runtime import SessionDriverStartError

    instances = _install_fake_sdk(monkeypatch, ["value_error", "ok"])
    drv = _driver(tmp_path)
    with pytest.raises(SessionDriverStartError):
        drv.start()
    assert len(instances) == 1 and instances[0].closed


# --------------------------------------------------------------------------- H12 media

def test_media_renames_mismatched_jpeg_png_and_rewrites_json(tmp_path):
    from PIL import Image

    idir, jdir = tmp_path / "images", tmp_path / "data"
    idir.mkdir(); jdir.mkdir()
    # actual JPEG bytes stored with .png suffix
    Image.new("RGB", (4, 4), (200, 10, 10)).save(idir / "chart.png", format="JPEG")
    (jdir / "conv.json").write_text(json.dumps({"items": [
        {"image_path": "chart.png"}, {"image_path": "missing.png"}]}), encoding="utf-8")
    rep = media.normalize_image_workspace(idir, jdir)
    assert not (idir / "chart.png").exists()
    renamed = rep["renamed"]
    assert len(renamed) == 1 and renamed[0]["to"].endswith(".jpg")
    assert media.sniff_image_format(idir / renamed[0]["to"]) == "jpeg"
    doc = json.loads((jdir / "conv.json").read_text(encoding="utf-8"))
    assert doc["items"][0]["image_path"] == renamed[0]["to"]
    # missing ref remains a residual diagnostic, not silently accepted
    assert any(r["reason"] == "missing_file" for r in rep["residual_mismatches"])
    # extension now matches bytes; sniff equals suffix
    actual = media.sniff_image_format(idir / renamed[0]["to"])
    assert (idir / renamed[0]["to"]).suffix == ".jpg" and actual == "jpeg"


def test_media_transcodes_unknown_container_in_place(tmp_path):
    from PIL import Image

    idir, jdir = tmp_path / "images", tmp_path / "data"
    idir.mkdir(); jdir.mkdir()
    # PPM is decodable by Pillow but not one of the sniffed common web formats,
    # so it exercises the transcode-to-declared-suffix fallback.
    Image.new("RGB", (4, 4), (10, 200, 10)).save(idir / "icon.png", format="PPM")
    rep = media.normalize_image_workspace(idir, jdir)
    assert rep["transcoded"] and (idir / "icon.png").is_file()
    assert media.sniff_image_format(idir / "icon.png") == "png"
    assert rep["residual_mismatches"] == []


def test_media_rejects_undecodable_image(tmp_path):
    idir, jdir = tmp_path / "images", tmp_path / "data"
    idir.mkdir(); jdir.mkdir()
    (idir / "broken.png").write_bytes(b"not an image")
    with pytest.raises(media.ImageNormalizationError):
        media.normalize_image_workspace(idir, jdir)
