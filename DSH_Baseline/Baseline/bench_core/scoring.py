# -*- coding: utf-8 -*-
"""Shared per-task result records and summary schema v2 for all benchmark runners.

Design goals
------------
* Distinguish a scored zero (``score=0.0, status="ok"``) from an unscored
  timeout/error (``score=None, status="timeout"|"infra_error"|...``).
* Every average carries its denominator.  There is no ambiguous
  ``mean_score`` field in schema v2.
* Per-task records are the source of truth.  A summary is rebuilt from all
  records under one ``run-id`` directory, so running another cluster/unit/task
  into the same run directory never overwrites earlier results.
* Legacy v1 summary/result files are left untouched as historical evidence.

This module is pure standard-library and benchmark-agnostic.
"""
from __future__ import annotations

import contextlib
import hashlib
import json
import os
import time
import uuid
from collections import defaultdict
from pathlib import Path
from typing import Any, Iterable

SCHEMA_VERSION = 2
STATUSES = ("ok", "timeout", "infra_error", "model_error", "skipped")


def _atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + "." + uuid.uuid4().hex[:8] + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    # Windows can reject a replace while another process/reader has the
    # destination open.  Retry briefly; the unique tmp preserves independent
    # writers and the final replacement is still a single atomic rename.
    for attempt in range(100):
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            if attempt == 99:
                try:
                    tmp.unlink(missing_ok=True)
                except OSError:
                    pass
                raise
            time.sleep(0.03 + (attempt % 5) * 0.02)


@contextlib.contextmanager
def _lock(run_root: Path, timeout_s: float = 20.0):
    """Small cross-process lock using exclusive creation on the run directory."""
    lock = run_root / ".records.lock"
    start = time.monotonic()
    fd = None
    while True:
        try:
            fd = os.open(str(lock), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, f"{os.getpid()} {time.time()}".encode("ascii"))
            break
        except FileExistsError:
            try:
                if time.time() - lock.stat().st_mtime > 120:
                    lock.unlink(missing_ok=True)
                    continue
            except OSError:
                pass
            if time.monotonic() - start > timeout_s:
                raise TimeoutError(f"timed out waiting for summary lock {lock}")
            time.sleep(0.05)
    try:
        yield
    finally:
        if fd is not None:
            try:
                os.close(fd)
            except OSError:
                pass
        try:
            lock.unlink(missing_ok=True)
        except OSError:
            pass


def record_dir(run_root: Path | str) -> Path:
    return Path(run_root) / "_records"


def _record_path(run_root: Path | str, task_id: str) -> Path:
    digest = hashlib.sha1(task_id.encode("utf-8")).hexdigest()
    return record_dir(run_root) / f"{digest}.json"


def _is_score(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def make_record(task_id: str, *, status: str, score: float | int | None = None,
                error: str | None = None, error_kind: str | None = None,
                duration_s: float | None = None, timeout_s: float | None = None,
                timeout_source: str | None = None, model: str | None = None,
                judge_model: str | None = None, user_model: str | None = None,
                groups: dict[str, str] | None = None, **extra: Any) -> dict:
    if status not in STATUSES:
        raise ValueError(f"unknown task status {status!r}")
    if status == "ok":
        if not _is_score(score):
            raise ValueError("status='ok' requires a numeric score")
        score = float(score)
    else:
        if score is not None:
            raise ValueError(f"status={status!r} must not carry a numeric score")
        score = None
    rec: dict[str, Any] = {
        "task_id": str(task_id),
        "status": status,
        "score": score,
        "graded": status == "ok",
        "error": error,
        "error_kind": error_kind,
        "duration_s": duration_s,
        "timeout_s": timeout_s,
        "timeout_source": timeout_source,
        "model": model,
        "judge_model": judge_model,
        "user_model": user_model,
        "groups": dict(groups or {}),
    }
    for k, v in extra.items():
        if k not in rec:
            rec[k] = v
    return rec


def classify_outcome(out: Any, grade: dict | None, *, no_grade: bool = False) -> tuple[str, str | None]:
    """Map (RunOutcome, adapter grade) to one of the shared statuses."""
    g = grade or {}
    score = g.get("score") if isinstance(g, dict) else None
    err = getattr(out, "error", None) or ""
    timed_out = bool(getattr(out, "timed_out", False)) or "timed out after" in str(err)
    if timed_out:
        return "timeout", None
    if _is_score(score):
        return "ok", None
    if no_grade:
        return "skipped", None
    if err:
        if any(x in str(err) for x in ("artifact_capture_failed", "docker ", "Docker",
                                       "SDK start failed", "initialize timed out",
                                       "relay", "No such image")):
            return "infra_error", "infrastructure"
        return "model_error", "agent_error"
    return "infra_error", "missing_grade"


def record_from_outcome(run_root: Path | str, task_id: str, out: Any, grade: dict | None, *,
                        no_grade: bool = False, groups: dict[str, str] | None = None,
                        timeout_s: float | None = None, timeout_source: str | None = None,
                        model: str | None = None, judge_model: str | None = None,
                        user_model: str | None = None, **extra: Any) -> dict:
    status, ekind = classify_outcome(out, grade, no_grade=no_grade)
    g = grade or {}
    score = g.get("score") if isinstance(g, dict) else None
    if status == "ok" and not _is_score(score):
        status, ekind = "infra_error", "missing_grade"
    err = getattr(out, "error", None)
    if status == "timeout":
        err = err or "timed out"
    rec = make_record(task_id, status=status, score=score if status == "ok" else None,
                      error=err, error_kind=ekind, duration_s=getattr(out, "duration_s", None),
                      timeout_s=timeout_s, timeout_source=timeout_source, model=model,
                      judge_model=judge_model, user_model=user_model, groups=groups, **extra)
    return upsert_record(run_root, rec)


def upsert_record(run_root: Path | str, rec: dict) -> dict:
    """Atomically write/update the record for one task_id (latest effective attempt)."""
    root = Path(run_root)
    root.mkdir(parents=True, exist_ok=True)
    if rec.get("status") not in STATUSES:
        raise ValueError(f"unknown status {rec.get('status')!r}")
    # Per-task record files are unique to one task_id and _atomic_write uses
    # os.replace, so no global directory lock is needed here.  The earlier
    # delete-creates lock could time out (or be unlinked by a waiter after its
    # mtime threshold) under several worker processes, causing the runner's
    # error handler to fail before writing result.json.  Removing it preserves
    # the same write/read contract without a critical section at all.
    _atomic_write(_record_path(root, str(rec["task_id"])),
                  json.dumps(rec, ensure_ascii=False, indent=1))
    return rec


def read_records(run_root: Path | str) -> list[dict]:
    root = Path(run_root)
    out: list[dict] = []
    if not record_dir(root).exists():
        return out
    for p in sorted(record_dir(root).glob("*.json")):
        try:
            rec = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        if isinstance(rec, dict) and rec.get("task_id") and rec.get("status") in STATUSES:
            out.append(rec)
    out.sort(key=lambda r: str(r.get("task_id")))
    return out


def _aggregate(records: Iterable[dict], expected_total: int | None = None,
               include_records: bool = False) -> dict:
    recs = list(records)
    counts = {s: 0 for s in STATUSES}
    for r in recs:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    n_observed = len(recs)
    n_graded = counts["ok"]
    n_timeout = counts["timeout"]
    n_infra = counts["infra_error"]
    n_model = counts["model_error"]
    n_skipped = counts["skipped"]
    n_attempted = n_graded + n_timeout + n_infra + n_model
    n_total = max(int(expected_total), n_observed) if expected_total is not None else n_observed
    n_pending = max(0, n_total - n_observed - n_skipped)
    sum_score = sum(float(r["score"]) for r in recs if r["status"] == "ok")
    mean_graded = (sum_score / n_graded) if n_graded else None
    mean_attempted = (sum_score / n_attempted) if n_attempted else None
    mean_total = (sum_score / n_total) if n_total else None
    if expected_total is None:
        completion = "unknown"
    elif n_observed >= n_total or (n_graded + n_timeout + n_infra + n_model + n_skipped >= n_total):
        completion = "complete"
    else:
        completion = "partial"
    summary: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "n_total": n_total,
        "n_observed": n_observed,
        "n_pending": n_pending,
        "n_graded": n_graded,
        "n_timeout": n_timeout,
        "n_infra_error": n_infra,
        "n_model_error": n_model,
        "n_skipped": n_skipped,
        "n_attempted": n_attempted,
        "sum_score": round(sum_score, 10),
        "mean_over_graded": mean_graded,
        "mean_over_attempted_zero": mean_attempted,
        "mean_over_total_zero": mean_total,
        "completion": completion,
    }
    if include_records:
        summary["records"] = recs
    return summary


def rebuild_summary(run_root: Path | str, *, scope: str = "", expected_total: int | None = None,
                    extra: dict | None = None, write: bool = True) -> dict:
    """Rebuild summary.json from all per-task records in ``run_root``."""
    root = Path(run_root)
    root.mkdir(parents=True, exist_ok=True)
    # Records are individually replaced atomically; a snapshot can safely read
    # them without a global file lock.  Concurrent summary writes each carry
    # their own temp filename and end with an atomic os.replace.
    records = read_records(root)
    summary = _aggregate(records, expected_total=expected_total, include_records=True)
    dims: set[str] = set()
    for r in records:
        dims.update((r.get("groups") or {}).keys())
    by_group: dict[str, dict[str, dict]] = {}
    for dim in sorted(dims):
        groups: dict[str, list[dict]] = defaultdict(list)
        for r in records:
            key = (r.get("groups") or {}).get(dim)
            if key is not None:
                groups[str(key)].append(r)
        by_group[dim] = {k: _aggregate(v) for k, v in sorted(groups.items())}
    summary["scope"] = scope
    summary["run_id"] = root.name
    if extra:
        for k, v in extra.items():
            if k not in summary:
                summary[k] = v
    if by_group:
        summary["by_group"] = by_group
    _atomic_write(root / "summary.json", json.dumps(summary, ensure_ascii=False, indent=1))
    return summary


__all__ = ["SCHEMA_VERSION", "STATUSES", "make_record", "classify_outcome",
           "record_from_outcome", "upsert_record", "read_records", "rebuild_summary"]
