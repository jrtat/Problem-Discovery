"""case8 usage_norm maps DSH's disjoint token fields to the official T2 schema (offline)."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

RUN_PY = Path(__file__).resolve().parents[1] / "run.py"


def _load():
    spec = importlib.util.spec_from_file_location("case8_run_for_test", RUN_PY)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    # run.py already adds case8/Adapter to sys.path.
    from ontology_adapter import norm_usage

    return norm_usage


def test_norm_usage_maps_disjoint_fields_to_official_evaluator_schema():
    norm_usage = _load()
    usage = {"inputTokens": 13405, "outputTokens": 4791, "totalTokens": 141972,
             "cacheReadTokens": 123776}
    got = norm_usage(usage, 16)
    # DSH inputTokens is UN-cached input; cache is reported separately. The official
    # schema also has cache_write (0 here) and must not get a derived "total".
    assert got == {"input_total": 13405 + 123776, "input_uncached": 13405, "cache_read": 123776,
                   "output_total": 4791, "cache_write": 0, "model_calls": 16, "cost_usd": None}
    assert got["input_total"] + got["output_total"] == usage["totalTokens"]
    assert "total" not in got


def test_norm_usage_handles_missing_or_partial_usage():
    norm_usage = _load()
    got = norm_usage({"inputTokens": 10, "outputTokens": 2, "totalTokens": 12}, 1)
    assert got["input_uncached"] == 10 and got["cache_read"] == 0
    assert got["input_total"] == 10 and got["output_total"] == 2
    assert norm_usage(None, 0)["input_total"] == 0
