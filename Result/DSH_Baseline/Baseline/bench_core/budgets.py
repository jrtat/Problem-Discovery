# -*- coding: utf-8 -*-
"""One explicit wall-clock budget registry for every benchmark runner.

``resolve_timeout(case, explicit)`` returns ``(seconds, source, basis)``:
* source = ``cli`` when --timeout was passed; otherwise ``registry_default``.
* basis distinguishes benchmarks with a verified official wall-clock cap from
  local panel budgets (never present a local budget as an official rule).
"""
from __future__ import annotations

from dataclasses import dataclass

# value seconds, basis, note
BUDGETS: dict[str, tuple[float, str, str]] = {
    "case1": (1800.0, "official_wall_clock", "DataSpace Workbench wall_time 1800s"),
    "case3": (600.0, "local", "local panel wall budget (official uses rounds/cost)"),
    "case4": (3600.0, "local", "local OSINT panel budget"),
    "case5": (3600.0, "local", "local OSINT panel budget"),
    "case11": (3600.0, "local", "local OSINT panel budget"),
    "case14": (3600.0, "local", "local OSINT panel budget"),
    "case7": (1200.0, "task_field", "DataClaw task.timeout_seconds=1200"),
    "case8": (1800.0, "official_wall_clock", "OntologyBench T2RunSpec.timeout=1800s"),
    "case9": (1800.0, "local", "local multi-turn DSH-KC budget"),
    "case10": (1800.0, "local", "local multimodal DSH budget (old default 300 replaced)"),
    "case12": (3600.0, "local", "local AgenticDataBench DSH budget"),
}


@dataclass(frozen=True)
class Budget:
    seconds: float
    source: str
    basis: str
    note: str


def resolve_timeout(case: str, explicit: float | None = None, *,
                    task_timeout_s: float | None = None) -> Budget:
    if case not in BUDGETS:
        raise KeyError(f"no budget registered for {case}")
    default_s, basis, note = BUDGETS[case]
    if explicit is not None:
        return Budget(float(explicit), "cli", basis, note)
    if basis == "task_field" and task_timeout_s is not None:
        return Budget(float(task_timeout_s), "task_field", basis, note)
    return Budget(float(default_s), "registry_default", basis, note)


def help_text(case: str) -> str:
    s, basis, _ = BUDGETS[case]
    return f"per-task wall-clock seconds; default {s:g}s ({basis}); explicit CLI overrides and is recorded"
