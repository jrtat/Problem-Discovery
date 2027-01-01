"""DSH token accounting in one place (correct, minimal, additive).

DSH reports a TokenUsage for each model call, not cumulative across the run:

* inputTokens - uncached prompt input only;
* cacheReadTokens / cacheWriteTokens - cached prompt input, reported separately
  and NOT included in inputTokens;
* outputTokens - generated output, including reasoning tokens;
* totalTokens - the full total of that one call (uncached input + cache read +
  cache write + output), so it is derived by total_tokens() instead of stored
  again as another field that could disagree;
* reasoningTokens - a subset of outputTokens, also omitted from stored totals.

The stored run-level usage keeps only the fundamental counters that can be
added up without double counting: inputTokens, outputTokens and (when the
provider reported them) cacheReadTokens / cacheWriteTokens. Only reported,
finite, non-negative integer counts are kept. Raw per-call records stay
untouched in the DSH durable log and in artifacts/conversation.json.
"""
from __future__ import annotations

import math
from collections.abc import Iterable, Mapping
from typing import Any

TOKEN_FIELDS = ("inputTokens", "outputTokens", "cacheReadTokens", "cacheWriteTokens")


def _count(value: Any) -> int | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    if not math.isfinite(value) or value < 0 or int(value) != value:
        return None
    return int(value)


def clean_call_usage(raw: Any) -> dict[str, int]:
    """Return the fundamental token counters of one model call."""
    if not isinstance(raw, Mapping):
        return {}
    out: dict[str, int] = {}
    for key in TOKEN_FIELDS:
        if key in raw:
            count = _count(raw[key])
            if count is not None:
                out[key] = count
    return out


def add_call_usage(total: dict[str, int], raw: Any) -> None:
    """Add one model call's usage to a run aggregate, in place."""
    for key, value in clean_call_usage(raw).items():
        total[key] = int(total.get(key, 0)) + value


def aggregate_usages(usages: Iterable[Any]) -> dict[str, int]:
    """Sum per-call usage records into one run-level usage dictionary."""
    total: dict[str, int] = {}
    for raw in usages:
        add_call_usage(total, raw)
    return total


def total_tokens(usage: Mapping[str, Any]) -> int:
    """Full total of a stored usage record (input + output, cache included)."""
    return sum(int(usage.get(key, 0) or 0) for key in TOKEN_FIELDS)


def t2_usage_norm(usage: Mapping[str, Any] | None, model_calls: int = 0) -> dict:
    """Derived view for the official OntologyBench T2 evaluator's token table.

    It expects ``input_total`` = uncached + cache read + cache write,
    ``input_uncached`` = uncached only, and separate cache/output counters.
    Token figures do not affect the official T2 score.
    """
    u = usage or {}
    uncached = max(int(u.get("inputTokens") or 0), 0)
    cache_read = max(int(u.get("cacheReadTokens") or 0), 0)
    cache_write = max(int(u.get("cacheWriteTokens") or 0), 0)
    output = max(int(u.get("outputTokens") or 0), 0)
    return {"input_total": uncached + cache_read + cache_write, "input_uncached": uncached,
            "cache_read": cache_read, "cache_write": cache_write, "output_total": output,
            "model_calls": int(model_calls), "cost_usd": None}
