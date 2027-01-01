"""Shared kernel for running DeepSeek Harness (DSH) against agent benchmarks.

The kernel owns only what is common to every benchmark: launching DSH, building
profile overlay patches, bridging benchmark-owned tools into DSH, normalising
event streams, and recording results. Benchmark semantics live in each
``caseN/Adapter`` package.
"""

from .contract import Grade, Limits, RunOutcome, Submission, TaskSpec, ToolOutcome, ToolSpec

__all__ = [
    "Grade",
    "Limits",
    "RunOutcome",
    "Submission",
    "TaskSpec",
    "ToolOutcome",
    "ToolSpec",
]
__version__ = "0.1.0"
