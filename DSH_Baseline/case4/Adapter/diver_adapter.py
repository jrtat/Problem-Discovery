"""DIVER OSINT CTF adapter (Benchmarks/case4).

DIVER's public repository is a writeup repository rather than a challenge handout
archive, so the curated data under ``case4/Data`` contains only:

  * ``problem.md``: the official problem statement (``## 問題文``) with no solution
    section, plus a generated metadata header and submission format hints;
  * ``handouts/``: only files the statement actually distributes.

The canonical answers live in ``case4/Adapter/ground_truth.json`` (never copied
into the agent workdir) but the store is the same-process adapter that hosts
the custom OSINT tools.

Official DIVER achievement tokens are ``Diver24{...}`` / ``Diver25{...}`` /
``Diver26{...}``. Some tasks were answered on a map or by a free-form text
submission; those are classified as ``coordinates`` or ``manual`` in the ground
truth and handled by :mod:`bench_core.osint.adapter`.

NOTE: this is an independent benchmark adapter written for the DSH evaluation.
It is not the official DIVER scoring platform and its score is not an official
CTF result.
"""
from __future__ import annotations

from pathlib import Path

from bench_core.osint import OSINTAdapter as _BaseOSINTAdapter

CASE_DIR = Path(__file__).resolve().parent.parent


class DIVERAdapter(_BaseOSINTAdapter):
    bench = "case4"
    name = "diver-osint"
    case_dir = CASE_DIR

    def __init__(self, case_dir: Path | None = None, **kwargs):
        super().__init__(case_dir=case_dir or CASE_DIR, **kwargs)


# Short alias matching the filenames of other case adapters.
DiverAdapter = DIVERAdapter
OSINTAdapter = DIVERAdapter

__all__ = ["DIVERAdapter", "DiverAdapter", "OSINTAdapter", "CASE_DIR"]
