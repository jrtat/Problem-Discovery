"""UMDCTF (OSINT category only) adapter — Benchmarks/case11.

Curated from the official public repository ``UMD-CSEC/UMDCTF-Public-Challenges``
at commit ``149e2c9425049255a02397c13db6730bb2ecf48d``.  The repository only has
an OSINT category in 2021, 2022, 2023, 2024 and 2026 (34 official challenges;
2023 has seven challenges held in two source directories).  2017–2020 and 2025
have no OSINT category at the pinned commit and contribute zero tasks.

Only official statement text and genuine downloadable challenge files are copied
into ``case11/Data/tasks``.  Upstream README flag lines, ``challenge.yaml`` files,
``author-solve/`` directories, ``flag.html`` and challenge-server source are
answer-bearing and never enter the agent workspace.

Ground truth is in ``case11/Adapter/ground_truth.json``.  It uses UMDCTF's
``UMDCTF-{...}`` prefix for 2021 and ``UMDCTF{...}`` from 2022 onward, matched
exactly and case-sensitively.  2021 plaintext flags were recovered from public
writeups and each is verified against the SHA-256 hash printed in the official
README.  2023 TCC 1/3/4 flags come from two independent public writeups because
the official repository only preserves TCC2's final ``flag.html``.

The grader is our own submit_answer adapter; UMDCTF did not publish an offline
scorer and this score must not be reported as an official UMDCTF result.
"""
from __future__ import annotations

from pathlib import Path

from bench_core.osint import OSINTAdapter as _BaseOSINTAdapter

CASE_DIR = Path(__file__).resolve().parent.parent


class UMDCTFAdapter(_BaseOSINTAdapter):
    bench = "case11"
    name = "umdctf-osint"
    case_dir = CASE_DIR

    def __init__(self, case_dir: Path | None = None, **kwargs):
        super().__init__(case_dir=case_dir or CASE_DIR, **kwargs)


UmdctfAdapter = UMDCTFAdapter
OSINTAdapter = UMDCTFAdapter

__all__ = ["UMDCTFAdapter", "UmdctfAdapter", "OSINTAdapter", "CASE_DIR"]
