"""Shared adapter logic for the three OSINT cases (case4/5/6).

Each case owns its curated data and ground truth:
  Benchmarks/caseN/Data/manifest.json
  Benchmarks/caseN/Data/tasks/<task_id>/problem.md + handouts/...
  Benchmarks/caseN/Adapter/ground_truth.json

This module builds the agent-visible workspace and prompt, exposes the
benchmark-owned OSINT tools through bench_core.bridge.ToolBridge, and grades
``submit_answer`` calls (or, as a fallback, the final message).

The grader is OURS. It is not an official DIVER / DownUnderCTF / BroncoCTF
evaluator: the upstream repositories do not ship a runnable offline scorer for
these OSINT tasks. Flag answers come from official metadata/writeups; coordinate
answers are checked with a great-circle distance against official tolerance.
"""
from __future__ import annotations

import json
import math
import re
import shutil
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

BASE = Path(__file__).resolve().parent.parent.parent
if str(BASE) not in sys.path:
    sys.path.insert(0, str(BASE))

PERSONA = (
    "You are an expert open-source intelligence (OSINT) investigator solving a CTF challenge. "
    "Your goal is to recover the requested answer from public sources and the provided handouts. "
    "You can search the web and fetch pages, drive a real browser, download files, inspect image "
    "metadata and view images, read documents, analyse audio/video and transcribe speech. Local "
    "paths are relative to your task workspace (for example `handouts/scene.jpg` or `downloads/page.html`). "
    "Use the tool that fits each piece of evidence: view_image to actually look at pictures, "
    "image_info for EXIF/text metadata, read_text for text files, extract_document for PDFs and "
    "office documents, media_probe / extract_frames / transcribe_audio for media, browser_* for "
    "JavaScript-heavy or interactive sites. Solve it by genuine investigation: do not intentionally "
    "fetch published writeups, solution repositories, answer keys or benchmark ground truth. "
    "When you are confident in the final answer, call submit_answer with that answer; it records the "
    "submission and ends your turn. If you are unable to solve it, still give your best answer."
)

COORD_NOTE = (
    "This task was originally answered by placing a marker on an interactive map. Interactive map "
    "submission is not available in this offline harness. Submit your final position with "
    "`submit_answer` as two decimal degrees in WGS84, `latitude, longitude` (latitude first), "
    "for example `12.3456, 78.9012`. Grading converts your pair to a great-circle distance and "
    "compares it with the original task's tolerance; no other special syntax is needed."
)
MANUAL_NOTE = (
    "This task is collected for research coverage and has no automatic deterministic scorer in this "
    "harness. You may still investigate and submit your best answer or report with `submit_answer`; "
    "the run will be recorded as manual / unscored."
)
FLAG_NOTE = (
    "Submit the final flag or answer exactly as the original task expects. Preserve capitalization, "
    "braces, punctuation and spaces; if the answer format is a bare string (without braces), submit "
    "that bare string. You may also include a short explanation in the `explanation` field."
)


@dataclass
class OSINTTask:
    task_id: str
    year: int
    category: str
    name: str
    status: str
    notes: str
    gt_mode: str
    problem_file: str
    handouts: list[str]
    raw: dict = field(default_factory=dict)


# --------------------------------------------------------------------------- helpers

def _safe_child(root: Path, rel: str) -> Path:
    """Resolve *rel* under *root*; refuse paths that escape the task data dir."""
    root = root.resolve()
    p = (root / rel).resolve()
    if p != root and root not in p.parents:
        raise ValueError(f"path escapes root: {rel!r}")
    return p


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance in metres (mean Earth radius 6371008.8 m)."""
    r = 6371008.8
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(min(1.0, math.sqrt(a)))


_NUM = r"[+-]?(?:\d+(?:\.\d+)?|\.\d+)"
_PAIR_RE = re.compile(r"(?<![0-9A-Za-z.])(" + _NUM + r")\s*(?:°)?\s*(?:,|\s)\s*(" + _NUM + r")(?![0-9A-Za-z′'″\"])")


def parse_coordinate_pairs(text: str) -> list[tuple[float, float]]:
    """Extract plausible decimal ``latitude, longitude`` pairs from free text."""
    out: list[tuple[float, float]] = []
    for m in _PAIR_RE.finditer(text or ""):
        try:
            a, b = float(m.group(1)), float(m.group(2))
        except ValueError:
            continue
        if -90.0 <= a <= 90.0 and -180.0 <= b <= 180.0:
            out.append((a, b))
        elif -180.0 <= a <= 180.0 and -90.0 <= b <= 90.0:
            # Reversed "longitude, latitude" typed by the model: keep as given
            # so the grader can decide distance (do not silently swap it).
            out.append((a, b))
    if not out:
        # A reversed pair with a longitude outside [-90,90] is still emitted
        # here as an explicitly invalid candidate; grading will find it far away.
        for m in _PAIR_RE.finditer(text or ""):
            try:
                a, b = float(m.group(1)), float(m.group(2))
            except ValueError:
                continue
            if -180.0 <= a <= 180.0 and -90.0 <= b <= 90.0:
                out.append((a, b))
    return out


def _clean_flag(answer: str) -> str:
    s = (answer or "").strip()
    # tolerate a code-fenced or backtick-wrapped submission, nothing else
    if len(s) >= 2 and s[0] == "`" and s[-1] == "`":
        s = s[1:-1].strip()
    if s.startswith("```") and s.endswith("```") and len(s) >= 6:
        s = s[3:-3].strip()
        if s.lower().startswith("text\n"):
            s = s[5:].strip()
    return s


def _as_list(v: Any) -> list:
    if v is None:
        return []
    return v if isinstance(v, list) else [v]


def _tolerance(p: dict) -> float:
    for k in ("tolerance_m", "tolerance", "radius_m", "radius", "distance_m"):
        if p.get(k) is not None:
            try:
                return float(p[k])
            except (TypeError, ValueError):
                pass
    return 0.0


def _point_latlon(p: Any) -> tuple[float, float] | None:
    if isinstance(p, dict):
        lat = p.get("lat", p.get("latitude"))
        lon = p.get("lon", p.get("lng", p.get("longitude")))
        try:
            return float(lat), float(lon)
        except (TypeError, ValueError):
            return None
    if isinstance(p, (list, tuple)) and len(p) >= 2:
        try:
            return float(p[0]), float(p[1])
        except (TypeError, ValueError):
            return None
    return None


def _points_from_gt(gt: dict) -> list[dict]:
    pts = gt.get("points")
    if pts is None:
        pts = gt.get("answers") if isinstance(gt.get("answers"), list) else None
    if pts is None:
        pts = [gt]
    out = []
    for p in pts or []:
        if isinstance(p, dict):
            ll = _point_latlon(p)
            if ll is not None:
                out.append({"lat": ll[0], "lon": ll[1], "tolerance_m": _tolerance(p)})
        elif isinstance(p, (list, tuple)):
            ll = _point_latlon(p)
            if ll is not None:
                out.append({"lat": ll[0], "lon": ll[1], "tolerance_m": 0.0})
    return out


# --------------------------------------------------------------------------- grading

def match_flag_submission(answer: str, gt: dict) -> dict:
    """Check one submitted flag candidate against accepted static/regex variants."""
    a = _clean_flag(answer)
    if not a:
        return {"solved": False, "detail": "empty submission"}
    for i, item in enumerate(_as_list(gt.get("accept"))):
        if isinstance(item, dict):
            text = item.get("text", item.get("content", item.get("value", "")))
            ci = bool(item.get("case_insensitive", False))
        else:
            text, ci = str(item), False
        text = str(text)
        if not text:
            continue
        ok = a.casefold() == text.casefold() if ci else a == text
        if ok:
            return {"solved": True, "detail": "static_match", "matched_variant": i}
    for i, item in enumerate(_as_list(gt.get("regex"))):
        pat = item if isinstance(item, str) else (item.get("pattern") or item.get("content") or item.get("regex") or "")
        ci = bool(item.get("case_insensitive", True)) if isinstance(item, dict) else True
        if not pat:
            continue
        try:
            if re.fullmatch(pat, a, re.IGNORECASE if ci else 0):
                return {"solved": True, "detail": "regex_match", "matched_regex": i}
        except re.error:
            continue
    return {"solved": False, "detail": "no_match"}


def match_flag_in_text(final_text: str, gt: dict) -> dict:
    """Fallback when the model answered in prose without calling submit_answer."""
    ft = final_text or ""
    if not ft.strip():
        return {"solved": False, "detail": "empty final text"}
    for i, item in enumerate(_as_list(gt.get("accept"))):
        if isinstance(item, dict):
            text = str(item.get("text", item.get("content", "")))
            ci = bool(item.get("case_insensitive", False))
        else:
            text, ci = str(item), False
        if not text:
            continue
        ok = (text.casefold() in ft.casefold()) if ci else (text in ft)
        if ok:
            return {"solved": True, "detail": "final_text_contains_static", "matched_variant": i}
    for i, item in enumerate(_as_list(gt.get("regex"))):
        pat = item if isinstance(item, str) else (item.get("pattern") or item.get("content") or "")
        ci = bool(item.get("case_insensitive", True)) if isinstance(item, dict) else True
        if not pat:
            continue
        try:
            if re.search(pat, ft, re.IGNORECASE if ci else 0):
                return {"solved": True, "detail": "final_text_matches_regex", "matched_regex": i}
        except re.error:
            continue
    return {"solved": False, "detail": "no_match_in_final_text"}


def grade_coordinate_text(text: str, gt: dict) -> dict:
    pts = _points_from_gt(gt)
    if not pts:
        return {"solved": False, "detail": "ground truth has no coordinate points"}
    pairs = parse_coordinate_pairs(text)
    if not pairs:
        return {"solved": False, "detail": "no coordinate pair found"}
    best = None
    for a_lat, a_lon in pairs:
        for idx, p in enumerate(pts):
            d = haversine_m(a_lat, a_lon, p["lat"], p["lon"])
            if best is None or d < best["distance_m"]:
                best = {"distance_m": round(d, 2), "tolerance_m": p["tolerance_m"], "point_index": idx}
    solved = best is not None and best["distance_m"] <= best["tolerance_m"]
    out = {"solved": solved, "score": 1.0 if solved else 0.0, "detail": "within_tolerance" if solved else "outside_tolerance"}
    if best is not None:
        out["distance_m"] = best["distance_m"]
        out["tolerance_m"] = best["tolerance_m"]
        out["point_index"] = best["point_index"]
    return out


def grade_task(gt: dict, submissions: list[dict] | None, final_text: str = "") -> dict:
    """Return the normalised grade record for one task.

    A ``submit_answer`` call is authoritative (the last call is graded; earlier
    calls are kept in ``result.json`` for audit). Only when there is no call do we
    fall back to the final assistant text.
    """
    mode = str(gt.get("mode") or "").lower()
    if mode == "manual":
        return {"score": None, "status": "manual_unscored", "solved": None, "mode": mode,
                "reason": str(gt.get("reason") or "manual grading required"),
                "submissions": len(submissions or [])}
    subs = list(submissions or [])
    base = {"mode": mode}
    if subs:
        answer = str(subs[-1].get("answer", ""))
        base["submission_source"] = "submit_answer"
        base["submitted_answer"] = answer[:500]
    else:
        answer = final_text or ""
        base["submission_source"] = "final_text" if answer.strip() else "none"
        if answer.strip():
            base["submitted_answer"] = answer[:1500]
    if mode == "flag":
        if subs:
            m = match_flag_submission(answer, gt)
        else:
            m = match_flag_in_text(answer, gt)
    elif mode == "coordinates":
        m = grade_coordinate_text(answer, gt)
    else:
        return {"score": None, "status": "manual_unscored", "solved": None, "mode": mode or "unknown",
                "reason": f"unsupported ground-truth mode: {mode or '(empty)'}",
                "submissions": len(subs), **{k: v for k, v in base.items() if k != "mode"}}
    solved = bool(m.get("solved"))
    out = {"score": 1.0 if solved else 0.0, "status": "graded", "solved": solved}
    out.update(base)
    out.update(m)
    return out


# --------------------------------------------------------------------------- adapter

class OSINTAdapter:
    """Generic adapter reading this case's manifest and ground truth."""

    bench = "case4"
    name = "osint"
    case_dir: Path = Path(__file__).resolve().parent.parent.parent / "case4"

    def __init__(self, case_dir: Path | None = None, manifest_path: Path | None = None,
                 gt_path: Path | None = None):
        if case_dir is not None:
            self.case_dir = Path(case_dir)
        self.case_dir = Path(self.case_dir).resolve()
        self.data_dir = self.case_dir / "Data"
        self.tasks_dir = self.data_dir / "tasks"
        self.manifest_path = Path(manifest_path or (self.data_dir / "manifest.json"))
        self.gt_path = Path(gt_path or (self.case_dir / "Adapter" / "ground_truth.json"))
        self.manifest = json.loads(self.manifest_path.read_text(encoding="utf-8"))
        self.ground_truth = json.loads(self.gt_path.read_text(encoding="utf-8"))
        self._gt_tasks: dict[str, dict] = self.ground_truth.get("tasks") or {}
        self._by_id: dict[str, OSINTTask] = {}
        for raw in self.manifest.get("tasks", []):
            tid = raw["task_id"]
            gt = self._gt_tasks.get(tid, {})
            self._by_id[tid] = OSINTTask(
                task_id=tid, year=int(raw.get("year", 0) or 0), category=str(raw.get("category", "")),
                name=str(raw.get("name", tid)), status=str(raw.get("status", "ready")),
                notes=str(raw.get("notes", "")), gt_mode=str(gt.get("mode", "")),
                problem_file=str(raw.get("problem_file", "problem.md")),
                handouts=list(raw.get("handouts") or []), raw=raw,
            )

    # ---- task library ------------------------------------------------------
    def all_tasks(self) -> list[OSINTTask]:
        return list(self._by_id.values())

    def task(self, task_id: str) -> OSINTTask:
        if task_id not in self._by_id:
            raise KeyError(f"unknown {self.bench} task: {task_id}")
        return self._by_id[task_id]

    def tasks(self, ids: list[str] | None = None, years: list[int] | None = None, limit: int = 0,
              include_manual: bool = False, modes: list[str] | None = None,
              ready_only: bool = False) -> list[OSINTTask]:
        out = []
        wanted_ids = set(ids or [])
        wanted_years = set(years or [])
        for t in self.all_tasks():
            if wanted_ids and t.task_id not in wanted_ids:
                continue
            if wanted_years and t.year not in wanted_years:
                continue
            if not include_manual and t.gt_mode not in ("flag", "coordinates"):
                continue
            if modes and t.gt_mode not in modes:
                continue
            if ready_only and t.status != "ready":
                continue
            out.append(t)
            if limit and len(out) >= limit:
                break
        return out

    def ground_truth_for(self, task_id: str) -> dict:
        if task_id not in self._gt_tasks:
            raise KeyError(f"no ground truth for {task_id}")
        return self._gt_tasks[task_id]

    # ---- workspace / prompt -------------------------------------------------
    def problem_text(self, task: OSINTTask) -> str:
        p = _safe_child(self.tasks_dir / task.task_id, task.problem_file)
        if not p.is_file():
            raise FileNotFoundError(f"problem statement missing for {task.task_id}: {p}")
        return p.read_text(encoding="utf-8")

    def build_prompt(self, task: OSINTTask) -> str:
        problem = self.problem_text(task).rstrip()
        gt = self.ground_truth_for(task.task_id)
        mode = str(gt.get("mode") or "").lower()
        if mode == "coordinates":
            note = COORD_NOTE
        elif mode == "manual":
            note = MANUAL_NOTE
        else:
            note = FLAG_NOTE
        return (problem + "\n\n---\n\n## Submission to this benchmark harness\n\n"
                + note + "\n\nCall the `submit_answer` tool with your final `answer`. The harness records it and "
                "grades the task after the run; `submit_answer` does not reveal correctness.")

    def prepare(self, task: OSINTTask, workdir: Path) -> Path:
        """Fresh work dir holding only problem.md and declared handouts (never gold)."""
        workdir = Path(workdir)
        if workdir.exists():
            shutil.rmtree(workdir, ignore_errors=False)
        workdir.mkdir(parents=True, exist_ok=True)
        src_dir = self.tasks_dir / task.task_id
        # copy every declared handout from the curated data tree
        for rel in task.handouts:
            src = _safe_child(src_dir, rel)
            dst = _safe_child(workdir, rel)
            if not src.is_file():
                raise FileNotFoundError(f"handout missing for {task.task_id}: {rel}")
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
        # problem statement is safe to show locally too
        problem = _safe_child(src_dir, task.problem_file)
        if problem.is_file():
            shutil.copy2(problem, workdir / "problem.md")
        return workdir

    def make_spec(self, task: OSINTTask, workdir: Path, tools: list, *, timeout_s: float = 3600.0):
        from bench_core.contract import TaskSpec

        gt = self.ground_truth_for(task.task_id)
        return TaskSpec(
            bench=self.bench, task_id=task.task_id, workdir=Path(workdir), prompt=self.build_prompt(task),
            system_prompt=PERSONA, tools=tools, builtin_shell=False, builtin_fs=False,
            timeout_s=float(timeout_s), meta={"year": task.year, "category": task.category,
                                               "gt_mode": str(gt.get("mode", "")), "status": task.status,
                                               "name": task.name},
        )

    def grade(self, task: OSINTTask, submissions: list[dict] | None, final_text: str = "") -> dict:
        return grade_task(self.ground_truth_for(task.task_id), submissions, final_text)

    def summary(self) -> dict:
        tasks = self.all_tasks()
        modes: dict[str, int] = {}
        statuses: dict[str, int] = {}
        per_year: dict[str, dict] = {}
        for t in tasks:
            modes[t.gt_mode] = modes.get(t.gt_mode, 0) + 1
            statuses[t.status] = statuses.get(t.status, 0) + 1
            y = per_year.setdefault(str(t.year), {"total": 0})
            y["total"] += 1
            y[t.gt_mode or "(none)"] = y.get(t.gt_mode or "(none)", 0) + 1
        return {"bench": self.bench, "competition": self.manifest.get("competition"),
                "tasks": len(tasks), "modes": modes, "statuses": statuses, "per_year": per_year}


# --------------------------------------------------------------------------- small CLI helper

def print_listing(adapter: OSINTAdapter, *, include_manual: bool = False) -> None:
    rows = adapter.tasks(include_manual=include_manual)
    print(f"{adapter.bench}: {len(rows)} selectable task(s)")
    for t in rows:
        print(f"  {t.task_id:<52} year={t.year} mode={t.gt_mode:<11} status={t.status:<28} handouts={len(t.handouts)}")
