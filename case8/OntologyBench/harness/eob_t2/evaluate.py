"""Unified automatic evaluator for EOB T2 downstream runs.

Reads each question's delivered answer file `<run_dir>/answers/<qid>.json` (and optional `.csv` referenced
inside or named `<qid>.csv`), compares against the verified ground truth in `questions.jsonl`:
- KramaBench: official answer_type tolerances (numeric_exact, numeric_approximate 1%, string_exact, list_exact,
  list_approximate, string_approximate / substring / token F1) + human corrected_answer support.
- BI-Bench & FDABench: multiset row/cell comparison with numeric tolerance, currency/percent/date normalization,
  and multi-GT-variant matching (reusing the verified compare.py logic).

Usage:
  python -m eob_t2.evaluate --runs-dir <dir> [--questions <jsonl>]
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import re
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = ROOT.parent
DEFAULT_DATA = Path(os.environ.get("EOB_DATA_DIR", str(REPO_ROOT.parent / "data")))
T2_DATA = Path(os.environ.get("EOB_T2_DATA_DIR", str(DEFAULT_DATA / "downstream")))

NUM_RE = re.compile(r"^[\s$€£(+-]*[\d,]*\.?\d+(?:[eE][-+]?\d+)?\s*%?\)?\s*$")
_EXCEL_TIME_RE = re.compile(r"^1899-12-3[01][ tT](\d{1,2}:\d{2}:\d{2})(?:\.\d+)?$")
_TIME_ONLY_RE = re.compile(r"^(\d{1,2}):(\d{2}):(\d{2})(?:\.\d+)?$")
_ISO_DATE_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})(?:[ tT]00:00:00(?:\.0+)?)?$")
_ISO_DATETIME_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})[ tT](\d{2}:\d{2}:\d{2})(?:\.\d+)?$")
_YEAR_MONTH_RE = re.compile(r"^(\d{4})-(\d{2})$")
_DATE_FMTS = ("%d %b %y", "%d %b %Y", "%b %d, %Y", "%B %d, %Y", "%Y/%m/%d")
_MONTH_NAMES = {
    1: "january", 2: "february", 3: "march", 4: "april", 5: "may", 6: "june",
    7: "july", 8: "august", 9: "september", 10: "october", 11: "november", 12: "december",
}
_MONTH_NAME_SET = set(_MONTH_NAMES.values())
_MONTH_ABBR = {v[:3]: v for v in _MONTH_NAMES.values()}


def _round_half_up_eq(rn: float, gn: float, d: int) -> bool:
    if d < 0 or d >= 12:
        return False
    try:
        q = Decimal("1") if d == 0 else Decimal("1." + "0" * d)
        return Decimal(str(rn)).quantize(q, rounding=ROUND_HALF_UP) == Decimal(str(gn)).quantize(q, rounding=ROUND_HALF_UP)
    except (InvalidOperation, ValueError):
        return False


def _norm_temporal(s: str | None) -> str | None:
    """Normalize common date/time representations (ISO dates, '3 Aug 18', Excel 1899-12-30 times)."""
    if not s:
        return None
    m = _EXCEL_TIME_RE.match(s)
    if m:
        hh, mm, ss = m.group(1).split(":")
        return f"TIME:{int(hh):02d}:{mm}:{ss}"
    m = _TIME_ONLY_RE.match(s)
    if m:
        return f"TIME:{int(m.group(1)):02d}:{m.group(2)}:{m.group(3)}"
    m = _ISO_DATE_RE.match(s)
    if m:
        return f"DATE:{m.group(1)}"
    m = _ISO_DATETIME_RE.match(s)
    if m:
        return f"DATE:{m.group(1)}"
    if len(s) <= 24:
        for fmt in _DATE_FMTS:
            try:
                dt = datetime.strptime(s, fmt)
                return f"DATE:{dt.strftime('%Y-%m-%d')}"
            except ValueError:
                continue
    return None


# ------------------------------------------------------------------ table / cell normalization (from gold compare.py)
def to_num(v: Any) -> float | None:
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return None if (isinstance(v, float) and math.isnan(v)) else float(v)
    if isinstance(v, str) and NUM_RE.match(v.strip()):
        s = v.strip()
        neg = (s.startswith("(") and s.endswith(")")) or s.startswith("-")
        s2 = re.sub(r"[^\d.eE+-]", "", s.replace("-", "", 1) if s.startswith("-") else s)
        try:
            x = float(s2)
        except ValueError:
            return None
        return -x if neg else x
    return None


def _decimals(v: Any) -> int | None:
    if isinstance(v, str):
        m = re.search(r"\.(\d+)", v)
        return len(m.group(1)) if m else 0
    if isinstance(v, float):
        s = repr(v)
        if "e" in s:
            return None
        return len(s.split(".")[1]) if "." in s else 0
    return 0


def norm_str(v: Any) -> str | None:
    if v is None:
        return None
    s = str(v).strip()
    if s.lower() in ("", "nan", "none", "null", "nat", "<na>"):
        return None
    return re.sub(r"\s+", " ", s).casefold()


def cell_eq(r: Any, g: Any, rel_tol: float = 1e-4) -> bool:
    gn, rn = to_num(g), to_num(r)
    if gn is not None and rn is not None:
        if abs(rn - gn) <= max(1e-6, rel_tol * max(1.0, abs(gn))):
            return True
        d = _decimals(g)
        if d is not None and d < 12 and (round(rn, d) == round(gn, d) or _round_half_up_eq(rn, gn, d)):
            return True
        # Handle percent vs fraction (e.g. 0.45 vs 45% or 45)
        if isinstance(g, str) and g.strip().endswith("%") and abs(rn * 100 - gn) <= max(1e-4, 1e-3 * abs(gn)):
            return True
        if isinstance(r, str) and r.strip().endswith("%") and abs(rn / 100 - gn) <= max(1e-4, 1e-3 * abs(gn)):
            return True
        return False
    rs, gs = norm_str(r), norm_str(g)
    if rs is None or gs is None:
        return rs is None and gs is None
    if rs == gs:
        return True
    rt, gt = _norm_temporal(rs), _norm_temporal(gs)
    if rt is not None and gt is not None:
        return rt == gt
    rd, gd = rs[:10], gs[:10]
    return bool(re.match(r"\d{4}-\d\d-\d\d", rd)) and rd == gd and len(gs) <= 19


def _norm_cell_sort_key(x: Any) -> str:
    s = norm_str(x)
    t = _norm_temporal(s)
    return str(t if t is not None else s)


def _normalize_single_year_month_cols(res: list[list[Any]], gt: list[list[Any]]) -> list[list[Any]]:
    """Normalize unambiguous month/year-month column formatting differences:
    1) GT has full month names (January..December) and pred has single-year YYYY-MM or Jan..Dec.
    2) GT has first-of-month dates (YYYY-MM-01[ 00:00:00]) and pred has YYYY-MM."""
    if not gt or not res:
        return res
    gc, rc = len(gt[0]), len(res[0])
    gt_has_month_col = any(
        all((norm_str(r[j]) in _MONTH_NAME_SET) for r in gt)
        for j in range(gc)
    )
    gt_has_ym_day1_col = any(
        all(
            (t := _norm_temporal(norm_str(r[j]))) is not None and t.startswith("DATE:") and t.endswith("-01")
            for r in gt
        )
        for j in range(gc)
    )
    if not gt_has_month_col and not gt_has_ym_day1_col:
        return res
    out = None
    for k in range(rc):
        vals = [norm_str(r[k]) for r in res]
        if all(v is not None and _YEAR_MONTH_RE.match(v) for v in vals):
            if gt_has_ym_day1_col:
                if out is None:
                    out = [list(r) for r in res]
                for i, v in enumerate(vals):
                    out[i][k] = f"{v}-01"
            elif gt_has_month_col:
                years = {v[:4] for v in vals if v}
                if len(years) == 1:
                    if out is None:
                        out = [list(r) for r in res]
                    for i, v in enumerate(vals):
                        mo = int(v[5:7])
                        if mo in _MONTH_NAMES:
                            out[i][k] = _MONTH_NAMES[mo]
        elif gt_has_month_col and all(v is not None and v in _MONTH_ABBR for v in vals):
            if out is None:
                out = [list(r) for r in res]
            for i, v in enumerate(vals):
                out[i][k] = _MONTH_ABBR[v]
    return out if out is not None else res


def rows_eq(res: list[list[Any]], gt: list[list[Any]]) -> bool:
    if len(res) != len(gt):
        return False
    if not gt:
        return True
    rc, gc = len(res[0]), len(gt[0])
    if rc < gc:
        return False
    res = _normalize_single_year_month_cols(res, gt)
    if rc > gc:
        # Match every GT column to a distinct predicted column with matching value multiset
        cols, used = [], set()
        for j in range(gc):
            g_sorted = sorted((r[j] for r in gt), key=_norm_cell_sort_key)
            for k in range(rc):
                if k in used:
                    continue
                r_sorted = sorted((r[k] for r in res), key=_norm_cell_sort_key)
                if all(cell_eq(a, b) for a, b in zip(r_sorted, g_sorted)):
                    cols.append(k)
                    used.add(k)
                    break
            else:
                return False
        res = [[r[k] for k in cols] for r in res]
    if len(gt) > 3000:
        def _k(row):
            vals = []
            for x in row:
                n = to_num(x)
                if n is not None:
                    vals.append(round(n, 4))
                else:
                    s = norm_str(x)
                    t = _norm_temporal(s)
                    vals.append(t if t is not None else s)
            return json.dumps(vals)
        return sorted(map(_k, res)) == sorted(map(_k, gt))

    # Try column alignment: first positional, then column-permutation match for small width
    if _multiset_rows_match(res, gt):
        return True
    if gc > 1 and gc <= 12:
        cols, used = [], set()
        for j in range(gc):
            g_sorted = sorted((r[j] for r in gt), key=_norm_cell_sort_key)
            for k in range(gc):
                if k in used:
                    continue
                r_sorted = sorted((r[k] for r in res), key=_norm_cell_sort_key)
                if all(cell_eq(a, b) for a, b in zip(r_sorted, g_sorted)):
                    cols.append(k)
                    used.add(k)
                    break
            else:
                return False
        return _multiset_rows_match([[r[k] for k in cols] for r in res], gt)
    return False


def _multiset_rows_match(res: list[list[Any]], gt: list[list[Any]]) -> bool:
    def bucket_key(row):
        out = []
        for x in row:
            n = to_num(x)
            if n is not None:
                out.append(round(n, 1))
            else:
                s = norm_str(x)
                t = _norm_temporal(s)
                out.append(t if t is not None else s)
        return tuple(out)
    buckets: dict[Any, list[int]] = defaultdict(list)
    for i, r in enumerate(res):
        buckets[bucket_key(r)].append(i)
    used: set[int] = set()
    unmatched_gt = []
    for g in gt:
        found = False
        for i in buckets.get(bucket_key(g), ()):
            if i not in used and all(cell_eq(a, b) for a, b in zip(res[i], g)):
                used.add(i)
                found = True
                break
        if not found:
            unmatched_gt.append(g)
    if not unmatched_gt:
        return True
    rem = [i for i in range(len(res)) if i not in used]
    for g in unmatched_gt:
        for i in list(rem):
            if all(cell_eq(a, b) for a, b in zip(res[i], g)):
                rem.remove(i)
                break
        else:
            return False
    return True


# ------------------------------------------------------------------ extracting predicted answers
def _load_csv_rows(path: Path) -> list[list[Any]]:
    with path.open("r", encoding="utf-8-sig", errors="replace", newline="") as f:
        rows = list(csv.reader(f))
    return rows[1:] if len(rows) > 1 else rows


def _extract_table(ans_obj: dict, answers_dir: Path, qid: str) -> list[list[Any]] | None:
    csv_ref = ans_obj.get("csv_file")
    if isinstance(csv_ref, str) and csv_ref.strip():
        p = answers_dir / Path(csv_ref).name
        if p.exists():
            return _load_csv_rows(p)
    fallback_csv = answers_dir / f"{qid}.csv"
    if fallback_csv.exists():
        return _load_csv_rows(fallback_csv)
    ans = ans_obj.get("answer")
    if ans is None:
        return None
    if isinstance(ans, dict) and isinstance(ans.get("rows"), list):
        return [r if isinstance(r, list) else [r] for r in ans["rows"]]
    if isinstance(ans, list):
        if not ans:
            return []
        if isinstance(ans[0], dict):
            cols = list(ans[0].keys())
            return [[r.get(c) for c in cols] for r in ans]
        if isinstance(ans[0], list):
            return ans
        return [[x] for x in ans]
    return [[ans]]


# ------------------------------------------------------------------ KramaBench scoring
def _kb_num_eq(pred: Any, gt: Any, approx: bool) -> bool:
    pn, gn = to_num(pred), to_num(gt)
    if pn is None or gn is None:
        return False
    tol = 0.01 if approx else 1e-4
    if abs(pn - gn) <= max(1e-6, tol * max(1.0, abs(gn))):
        return True
    d = _decimals(gt)
    if d is not None and d < 12 and (round(pn, d) == round(gn, d) or _round_half_up_eq(pn, gn, d)):
        return True
    return False


def _kb_list(v: Any) -> list[Any] | None:
    if isinstance(v, list):
        return v
    if isinstance(v, dict) and isinstance(v.get("rows"), list):
        flat = []
        for r in v["rows"]:
            flat.extend(r if isinstance(r, list) else [r])
        return flat
    if isinstance(v, str):
        s = v.strip()
        if s.startswith("["):
            try:
                parsed = json.loads(s)
                if isinstance(parsed, list):
                    return parsed
            except Exception:  # noqa: BLE001
                pass
        return [x.strip() for x in s.split(",") if x.strip()]
    return None


def _score_kramabench_single(pred_val: Any, gt: Any, atype: str, required_concepts: list[str] | None = None) -> tuple[float, bool, str]:
    if atype == "numeric_exact":
        ok = _kb_num_eq(pred_val, gt, approx=False)
        return (1.0 if ok else 0.0), ok, f"num_exact pred={pred_val!r} gt={gt!r}"

    if atype == "numeric_approximate":
        ok = _kb_num_eq(pred_val, gt, approx=True)
        return (1.0 if ok else 0.0), ok, f"num_approx pred={pred_val!r} gt={gt!r}"

    if atype in ("list_exact", "list_approximate"):
        pl, gl = _kb_list(pred_val), _kb_list(gt)
        if pl is None or gl is None:
            return 0.0, False, f"list_parse_fail pred={pred_val!r}"
        approx = atype == "list_approximate"
        matched = 0
        used = set()
        for p in pl:
            for j, g in enumerate(gl):
                if j in used:
                    continue
                if _kb_num_eq(p, g, approx=approx) or (norm_str(p) is not None and norm_str(p) == norm_str(g)):
                    used.add(j)
                    matched += 1
                    break
        if not pl and not gl:
            return 1.0, True, "empty_list_exact"
        prec = matched / len(pl) if pl else 0.0
        rec = matched / len(gl) if gl else 0.0
        f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) else 0.0
        ok = f1 >= 0.999 if not approx else f1 >= 0.99
        return round(f1, 4), ok, f"list_f1={f1:.3f} ({matched}/{len(pl)}/{len(gl)})"

    if atype == "string_exact":
        ok = norm_str(pred_val) == norm_str(gt)
        if not ok and to_num(pred_val) is not None and to_num(gt) is not None:
            ok = _kb_num_eq(pred_val, gt, approx=False)
        return (1.0 if ok else 0.0), ok, f"str_exact pred={str(pred_val)[:60]!r} gt={str(gt)[:60]!r}"

    # string_approximate / free text: required_concepts (if provided), exact containment, or token F1
    ps, gs = norm_str(pred_val) or "", norm_str(gt) or ""
    if not ps or not gs:
        return 0.0, False, "empty_str"
    if ps == gs or gs in ps:
        return 1.0, True, "str_approx_contain"
    if required_concepts:
        hits = sum(1 for pat in required_concepts if re.search(pat, ps, flags=re.I))
        if hits == len(required_concepts):
            return 1.0, True, f"str_concepts={hits}/{len(required_concepts)}"
    pt = Counter(re.findall(r"[a-z0-9]+", ps))
    gt_t = Counter(re.findall(r"[a-z0-9]+", gs))
    inter = sum((pt & gt_t).values())
    p = inter / sum(pt.values()) if pt else 0.0
    r = inter / sum(gt_t.values()) if gt_t else 0.0
    f1 = (2 * p * r / (p + r)) if (p + r) else 0.0
    return round(f1, 4), f1 >= 0.5, f"str_tok_f1={f1:.3f}"


def score_kramabench(pred_val: Any, q: dict) -> tuple[float, bool, str]:
    if pred_val is None:
        return 0.0, False, "missing_answer"
    atype = q.get("answer_type", "string_exact")

    # Unwrap 1x1 table or single-element list if scalar expected
    if atype.startswith("numeric") or atype.startswith("string"):
        if isinstance(pred_val, dict) and isinstance(pred_val.get("rows"), list) and len(pred_val["rows"]) == 1:
            r0 = pred_val["rows"][0]
            pred_val = r0[0] if isinstance(r0, list) and len(r0) == 1 else r0
        elif isinstance(pred_val, list) and len(pred_val) == 1:
            pred_val = pred_val[0]

    variants = q.get("gt_variants") or [q.get("gt")]
    req_concepts = q.get("required_concepts")
    best: tuple[float, bool, str] | None = None
    for v in variants:
        if isinstance(v, dict) and "gt" in v:
            sc, ok, detail = _score_kramabench_single(
                pred_val, v["gt"], v.get("answer_type", atype), v.get("required_concepts", req_concepts)
            )
        else:
            sc, ok, detail = _score_kramabench_single(pred_val, v, atype, req_concepts)
        if ok:
            return sc, True, detail
        if best is None or sc > best[0]:
            best = (sc, ok, detail)
    return best if best is not None else (0.0, False, "no_gt")


_TEXT_NUM_RE = re.compile(r"(?<![A-Za-z0-9_.])[-+]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?%?(?![A-Za-z0-9_])")


def _scalar_in_text_match(pred_rows: list[list[Any]], gt_rows: list[list[Any]]) -> bool:
    """When GT is a 1x1 non-integer numeric scalar (e.g. a percentage) and pred is a 1x1 prose cell,
    accept if the prose explicitly contains a numeric token matching GT to 1e-4 relative precision."""
    if len(gt_rows) != 1 or len(gt_rows[0]) != 1 or len(pred_rows) != 1 or len(pred_rows[0]) != 1:
        return False
    g_raw, p_raw = gt_rows[0][0], pred_rows[0][0]
    gn = to_num(g_raw)
    if gn is None or not isinstance(p_raw, str) or len(p_raw) < 4:
        return False
    # Restrict to non-trivial floating-point scalars (avoid false positives on small integers/years)
    if abs(gn - round(gn)) < 1e-9:
        return False
    for m in _TEXT_NUM_RE.finditer(p_raw):
        tok = m.group(0)
        pn = to_num(tok)
        if pn is None:
            continue
        if abs(pn - gn) <= max(1e-6, 1e-4 * max(1.0, abs(gn))):
            return True
        if tok.endswith("%") and abs(pn / 100.0 - gn) <= max(1e-6, 1e-4 * max(1.0, abs(gn))):
            return True
    return False


def _split_delimited_list_match(pred_rows: list[list[Any]], gt_rows: list[list[Any]]) -> bool:
    """When GT is a multi-row single-column list and pred is a 1x1 comma/semicolon-separated string
    (e.g. when a question was previously tagged scalar), split and compare as a 1-column table."""
    if len(gt_rows) <= 1 or len(gt_rows[0]) != 1:
        return False
    if len(pred_rows) != 1 or len(pred_rows[0]) != 1 or not isinstance(pred_rows[0][0], str):
        return False
    s = pred_rows[0][0].strip()
    for sep in (",", ";"):
        if sep in s:
            parts = [[p.strip()] for p in s.split(sep)]
            if rows_eq(parts, gt_rows):
                return True
            nonempty = [p for p in parts if p[0]]
            if len(nonempty) != len(parts) and rows_eq(nonempty, gt_rows):
                return True
    return False


def score_question(ans_obj: dict | None, answers_dir: Path, q: dict) -> dict:
    if not ans_obj:
        return {"uid": q["uid"], "dataset": q["dataset"], "unit": q["unit"], "qid": q["qid"],
                "answered": False, "passed": False, "score": 0.0, "detail": "no_answer_file"}
    if q["eval_kind"] == "kramabench":
        sc, ok, detail = score_kramabench(ans_obj.get("answer"), q)
        return {"uid": q["uid"], "dataset": q["dataset"], "unit": q["unit"], "qid": q["qid"],
                "answered": True, "passed": ok, "score": sc, "detail": detail}

    # Table / scalar evaluation (BI-Bench & FDABench)
    pred_rows = _extract_table(ans_obj, answers_dir, q["qid"])
    if pred_rows is None:
        return {"uid": q["uid"], "dataset": q["dataset"], "unit": q["unit"], "qid": q["qid"],
                "answered": False, "passed": False, "score": 0.0, "detail": "empty_answer"}
    for gt_t in q.get("gt_tables") or []:
        if (rows_eq(pred_rows, gt_t["rows"])
                or _scalar_in_text_match(pred_rows, gt_t["rows"])
                or _split_delimited_list_match(pred_rows, gt_t["rows"])):
            return {"uid": q["uid"], "dataset": q["dataset"], "unit": q["unit"], "qid": q["qid"],
                    "answered": True, "passed": True, "score": 1.0,
                    "detail": f"matched {gt_t.get('file', 'gt')} ({len(pred_rows)} rows)"}
    gt0 = (q.get("gt_tables") or [{}])[0].get("rows", [])
    return {"uid": q["uid"], "dataset": q["dataset"], "unit": q["unit"], "qid": q["qid"],
            "answered": True, "passed": False, "score": 0.0,
            "detail": f"mismatch pred_rows={len(pred_rows)} gt_rows={len(gt0)} pred0={pred_rows[:1]!r} gt0={gt0[:1]!r}"}


def evaluate_runs(runs_dir: Path, questions_path: Path = T2_DATA / "questions.jsonl") -> dict:
    q_by_uid = {}
    for line in questions_path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            q = json.loads(line)
            q_by_uid[q["uid"]] = q

    eval_rows = []
    run_summaries = []
    for run_json in sorted(runs_dir.rglob("run.json")):
        rdir = run_json.parent
        rj = json.loads(run_json.read_text(encoding="utf-8"))
        q_uids = rj.get("question_uids") or []
        ans_dir = rdir / "answers"
        per_q = []
        for uid in q_uids:
            q = q_by_uid.get(uid)
            if not q:
                continue
            af = ans_dir / f"{q['qid']}.json"
            ans_obj = None
            if af.exists():
                try:
                    ans_obj = json.loads(af.read_text(encoding="utf-8"))
                except Exception:  # noqa: BLE001
                    ans_obj = None
            res = score_question(ans_obj, ans_dir, q)
            res.update({
                "config": rj.get("config"),
                "method": rj.get("method"),
                "model": rj.get("model"),
                "ontology_spec": rj.get("ontology_spec"),
                "ontology_status": rj.get("ontology_status"),
                "run_status": rj.get("status"),
                "audit_clean": rj.get("audit_clean"),
            })
            eval_rows.append(res)
            per_q.append(res)
        u = rj.get("usage_norm") or {}
        run_summaries.append({
            "config": rj.get("config"),
            "method": rj.get("method"),
            "model": rj.get("model"),
            "ontology_spec": rj.get("ontology_spec"),
            "dataset": rj.get("dataset"),
            "unit": rj.get("unit"),
            "status": rj.get("status"),
            "audit_clean": rj.get("audit_clean"),
            "n_q": len(per_q),
            "answered": sum(x["answered"] for x in per_q),
            "passed": sum(x["passed"] for x in per_q),
            "mean_score": round(sum(x["score"] for x in per_q) / len(per_q), 4) if per_q else 0.0,
            "wall_s": rj.get("wall_seconds", 0.0),
            "input_total": u.get("input_total", 0),
            "input_uncached": u.get("input_uncached", 0),
            "cache_read": u.get("cache_read", 0),
            "output_total": u.get("output_total", 0),
            "model_calls": u.get("model_calls", 0),
            "cost_usd": u.get("cost_usd"),
        })

    (runs_dir / "eval.jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in eval_rows), encoding="utf-8"
    )

    # Aggregate by (method, model, ontology_spec)
    by_cfg: dict[tuple[str, str, str], list[dict]] = defaultdict(list)
    by_cfg_runs: dict[tuple[str, str, str], list[dict]] = defaultdict(list)
    for r in eval_rows:
        by_cfg[(r["method"], r["model"], r["ontology_spec"])].append(r)
    for r in run_summaries:
        by_cfg_runs[(r["method"], r["model"], r["ontology_spec"])].append(r)

    lines = [
        "# T2 Downstream Evaluation Summary",
        "",
        "| method | model | ontology | n_q | answered | pass | acc | score | bi-bench | fdabench | kramabench | wall_s | in_K | uncached_K | out_K | calls |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for key in sorted(by_cfg):
        method, model, onto = key
        qs = by_cfg[key]
        rs = by_cfg_runs[key]
        n = len(qs)
        ans = sum(x["answered"] for x in qs)
        pas = sum(x["passed"] for x in qs)
        acc = pas / n if n else 0.0
        sc = sum(x["score"] for x in qs) / n if n else 0.0

        def ds_acc(ds):
            sub = [x for x in qs if x["dataset"] == ds]
            return f"{sum(x['passed'] for x in sub)}/{len(sub)} ({sum(x['score'] for x in sub)/len(sub):.2f})" if sub else "-"

        wall = sum(r["wall_s"] for r in rs)
        in_k = sum(r["input_total"] for r in rs) / 1000.0
        unc_k = sum(r["input_uncached"] for r in rs) / 1000.0
        out_k = sum(r["output_total"] for r in rs) / 1000.0
        calls = sum(r["model_calls"] for r in rs)
        lines.append(
            f"| {method} | {model} | {onto} | {n} | {ans} | {pas} | {acc:.3f} | {sc:.3f} | "
            f"{ds_acc('bi-bench')} | {ds_acc('fdabench')} | {ds_acc('kramabench')} | "
            f"{wall:.0f} | {in_k:.1f} | {unc_k:.1f} | {out_k:.1f} | {calls} |"
        )
    md = "\n".join(lines) + "\n"
    (runs_dir / "summary.md").write_text(md, encoding="utf-8")
    return {"eval_rows": len(eval_rows), "runs": len(run_summaries), "summary_md": md}


def summarize_delivery(runs_dir: Path) -> dict:
    """Summarize completion, delivery rate, audit health, wall time, and token usage (no GT required)."""
    by_cfg: dict[tuple[str, str, str], list[dict]] = defaultdict(list)
    for run_json in sorted(runs_dir.rglob("run.json")):
        rj = json.loads(run_json.read_text(encoding="utf-8"))
        by_cfg[(rj.get("method", ""), rj.get("model", ""), rj.get("ontology_spec", ""))].append(rj)

    lines = [
        "# T2 Delivery Summary (Blind Mode — No GT)",
        "",
        "| method | model | ontology | runs | ok | inv | part | tout | no_out | n_q | ans | clean | wall_s | in_K | uncached_K | out_K | calls |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    total_runs = 0
    for key in sorted(by_cfg):
        method, model, onto = key
        rs = by_cfg[key]
        total_runs += len(rs)
        st = Counter(r.get("status", "") for r in rs)
        n_q = sum(r.get("n_questions", 0) for r in rs)
        ans = sum(r.get("n_answer_files", 0) for r in rs)
        clean = sum(1 for r in rs if r.get("audit_clean"))
        wall = sum(r.get("wall_seconds", 0.0) for r in rs)
        in_k = sum((r.get("usage_norm") or {}).get("input_total", 0) for r in rs) / 1000.0
        unc_k = sum((r.get("usage_norm") or {}).get("input_uncached", 0) for r in rs) / 1000.0
        out_k = sum((r.get("usage_norm") or {}).get("output_total", 0) for r in rs) / 1000.0
        calls = sum((r.get("usage_norm") or {}).get("model_calls", 0) for r in rs)
        lines.append(
            f"| {method} | {model} | {onto} | {len(rs)} | {st['ok']} | {st['invalid']} | {st['partial']} | "
            f"{st['timeout']} | {st['no_output']} | {n_q} | {ans} | {clean}/{len(rs)} | "
            f"{wall:.0f} | {in_k:.1f} | {unc_k:.1f} | {out_k:.1f} | {calls} |"
        )
    md = "\n".join(lines) + "\n"
    (runs_dir / "delivery_summary.md").write_text(md, encoding="utf-8")
    return {"runs": total_runs, "summary_md": md}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs-dir", required=True)
    ap.add_argument("--questions", default=str(T2_DATA / "questions.jsonl"))
    ap.add_argument("--blind", action="store_true", help="Only summarize delivery/tokens without GT scoring")
    a = ap.parse_args()
    if a.blind or not Path(a.questions).exists():
        res = summarize_delivery(Path(a.runs_dir))
    else:
        res = evaluate_runs(Path(a.runs_dir), Path(a.questions))
    print(res["summary_md"])


if __name__ == "__main__":
    main()
