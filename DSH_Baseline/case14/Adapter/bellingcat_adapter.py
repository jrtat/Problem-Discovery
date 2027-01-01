"""Bellingcat Open Source Challenge adapter — Benchmarks/case14.

This is a curated 50-task subset of the Bellingcat Challenge
(https://challenge.bellingcat.com/, numbered challenges #41..#117).  The
dataset is not from a git repository:

  * statements + materials come from the site's public static Vue SPA
    (records embedded in the public Challenge JS bundle; images/audio from the
    public DigitalOcean Spaces bucket);
  * official answers and per-challenge solution summaries come from the
    public monthly Bellingcat Challenge Newsletter (beehiiv), usually one
    month after the challenge batch was published;
  * every included answer was independently verified against the site's own
    browser-side AES ``answer_check`` ciphertext.

All 50 tasks use static, text answers (``mode: "flag"``).  The official
Bellingcat checker is more permissive than exact string comparison: it
lower-cases, strips diacritics (Unicode NFD combining marks) and removes all
whitespace before using the guess as an AES password.  ``grade`` below
reproduces that normalisation for submitted answers.  When there is no
``submit_answer`` call it does an exact/final-answer extraction fallback rather
than substring matching, because many Bellingcat answers are short numbers
(for example ``7`` or ``1450``) for which substring matching would be
unreliable.

Reference solution summaries live in ``Adapter/solutions/<task_id>.md`` and
are never copied into an agent workdir.  Our score is the harness's own
grading, not an official Bellingcat score.
"""
from __future__ import annotations

import re
import unicodedata
from pathlib import Path

from bench_core.osint import OSINTAdapter as _BaseOSINTAdapter

CASE_DIR = Path(__file__).resolve().parent.parent


def _clean_answer(s: str) -> str:
    """Tolerate only a surrounding backtick/code fence, then strip whitespace."""
    s = str(s or "").strip()
    if len(s) >= 2 and s[0] == "`" and s[-1] == "`":
        s = s[1:-1].strip()
    if s.startswith("```") and s.endswith("```") and len(s) >= 6:
        s = s[3:-3].strip()
        if s.lower().startswith("text\n"):
            s = s[5:].strip()
    return s


def bellingcat_normalize(s: str) -> str:
    """The site's JS normalisation: lower-case, strip diacritics, remove all spaces."""
    s = _clean_answer(s).lower()
    s = unicodedata.normalize("NFD", s)
    s = "".join(ch for ch in s if not unicodedata.category(ch).startswith("M"))
    return re.sub(r"\s+", "", s)


def _final_text_candidates(final_text: str) -> list[str]:
    """Conservative candidates when the model did not call submit_answer."""
    text = (final_text or "").strip()
    if not text:
        return []
    cands = [_clean_answer(text)]
    for m in re.finditer(r"```(?:text)?\s*(.*?)```", text, flags=re.S | re.I):
        cands.append(_clean_answer(m.group(1)))
    for m in re.finditer(r"(?im)^\s*(?:final\s+answer|answer)\s*[:：]\s*(.+?)\s*$", text):
        cands.append(_clean_answer(m.group(1)))
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    if lines and len(lines[-1]) <= 160:
        cands.append(_clean_answer(lines[-1]))
    return cands


def _candidate_forms(cand: str) -> list[str]:
    """Harmless cleanup for prose-formatted final answers only."""
    base = _clean_answer(cand)
    forms = [base]
    s = base.strip().rstrip(".。!;；").strip().strip(" *_`\"'“”‘’").rstrip(".。!;；").strip()
    if s and s not in forms:
        forms.append(s)
    s2 = base.strip().strip(" *_`\"'“”‘’").rstrip(".。!;；").strip()
    if s2 and s2 not in forms:
        forms.append(s2)
    return forms


class BellingcatAdapter(_BaseOSINTAdapter):
    bench = "case14"
    name = "bellingcat-osint"
    case_dir = CASE_DIR

    def __init__(self, case_dir: Path | None = None, **kwargs):
        super().__init__(case_dir=case_dir or CASE_DIR, **kwargs)

    def grade(self, task, submissions: list[dict] | None, final_text: str = "") -> dict:
        gt = self.ground_truth_for(task.task_id)
        mode = str(gt.get("mode") or "").lower()
        if mode != "flag":
            return super().grade(task, submissions, final_text)
        subs = list(submissions or [])
        base: dict = {"mode": "flag"}
        norm_tokens = {bellingcat_normalize(t.get("text", "")) for t in (gt.get("accept") or [])
                       if isinstance(t, dict) and t.get("text")}
        norm_tokens.discard("")
        if subs:
            answer = str(subs[-1].get("answer", ""))
            base["submission_source"] = "submit_answer"
            base["submitted_answer"] = answer[:500]
            ok = bellingcat_normalize(answer) in norm_tokens
            detail = "bellingcat_normalized_match" if ok else "no_match"
        else:
            answer = final_text or ""
            base["submission_source"] = "final_text" if answer.strip() else "none"
            if answer.strip():
                base["submitted_answer"] = answer[:1500]
            ok = False
            for cand in _final_text_candidates(answer):
                if any(bellingcat_normalize(form) in norm_tokens for form in _candidate_forms(cand)):
                    ok = True
                    break
            detail = "bellingcat_final_text_match" if ok else (
                "no_match_in_final_text" if answer.strip() else "empty final text"
            )
        return {"score": 1.0 if ok else 0.0, "status": "graded", "solved": bool(ok),
                "detail": detail, **base}


BellcatAdapter = BellingcatAdapter
OSINTAdapter = BellingcatAdapter

__all__ = ["BellingcatAdapter", "BellcatAdapter", "OSINTAdapter", "CASE_DIR", "bellingcat_normalize"]
