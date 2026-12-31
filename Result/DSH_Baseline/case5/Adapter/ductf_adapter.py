"""DownUnderCTF (OSINT category only) adapter — Benchmarks/case5.

Curated from the official public challenge repositories
``DownUnderCTF/Challenges_<year>_public`` for 2020–2025.  Only the OSINT
category is included (40 tasks).  Handouts are exactly the official challenge
files listed in metadata/READMEs; solutions, writeups, metadata flags and
``challenge/flag.txt`` are never copied into the agent workspace.

Ground truth is in ``case5/Adapter/ground_truth.json``.  It preserves all
accepted static variants from the 2021–2025 challenge metadata (including
bare flags without the ``DUCTF{}`` wrapper and case-insensitive rules) and
the regex variants used by 2023 ``bridgetsback``.  2020 has no YAML metadata,
so its flags come from the official writeups.  ``fat_donke_diss`` is marked
``manual`` because its official metadata flag is a known placeholder and the
real flag leaked only in an external video.

The grader in this adapter is our own; DownUnderCTF did not publish an offline
scorer.  This score must not be reported as an official CTF score.
"""
from __future__ import annotations

from pathlib import Path

from bench_core.osint import OSINTAdapter as _BaseOSINTAdapter

CASE_DIR = Path(__file__).resolve().parent.parent


class DownUnderCTFAdapter(_BaseOSINTAdapter):
    bench = "case5"
    name = "downunderctf-osint"
    case_dir = CASE_DIR

    def __init__(self, case_dir: Path | None = None, **kwargs):
        super().__init__(case_dir=case_dir or CASE_DIR, **kwargs)


DUCTFAdapter = DownUnderCTFAdapter
OSINTAdapter = DownUnderCTFAdapter

__all__ = ["DownUnderCTFAdapter", "DUCTFAdapter", "OSINTAdapter", "CASE_DIR"]
