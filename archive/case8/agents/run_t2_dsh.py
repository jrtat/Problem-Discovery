#!/usr/bin/env python3
"""T2 runner driven by `dsh --profile headless` instead of claude/codex CLIs.

Reuses the official harness for everything that defines the benchmark:
  * `eob_t2.runner._prepare_work`  -> identical work dir (lake/, ontology/, tasks.json, TASK.md)
  * `eob_t2.evaluate`              -> identical scoring of answers/
Only the agent invocation differs: one headless DSH process per unit, cwd = work dir.

Example
  python run_t2_dsh.py --lake ..\\eob-lake --gold ..\\OntologyBench-Data\\gold-ontology ^
      --units fdabench:superstore --ontologies none --out-dir runs/t2-dsh
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HARNESS = Path(__file__).resolve().parents[1] / "OntologyBench" / "harness"
sys.path.insert(0, str(HARNESS))

NODE = os.environ.get("DSH_NODE_EXECUTABLE", r"C:\JRTAT\Environment\Nodejs\node.exe")
DSH_BIN = os.environ.get(
    "DSH_BIN_JS", r"C:\JRTAT\Application\DSH\deepseek-harness\apps\cli\lib\bin.js")
PROFILE = os.environ.get("DSH_HEADLESS_PROFILE", "headless")
MODEL = os.environ.get("DSH_MODEL", "deepseek-v4.1-flash")
PROVIDER = os.environ.get("DSH_PROVIDER", "commandcode")
NET_TOOLS = {"web_search", "web_fetch"}


def rmtree_force(p: Path) -> None:
    """shutil.rmtree that survives the read-only lake copy `_prepare_work` makes."""
    for root, _dirs, files in os.walk(p):
        for f in files:
            try:
                os.chmod(os.path.join(root, f), 0o666)
            except OSError:
                pass
    for _ in range(6):                 # a killed child can still hold the directory briefly
        try:
            shutil.rmtree(p)
            return
        except FileNotFoundError:
            return
        except OSError:
            time.sleep(1.0)
    shutil.rmtree(p, ignore_errors=True)


def load_questions(path: Path) -> list[dict]:
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def parse_units(specs: list[str], qs: list[dict]) -> list[tuple[str, str]]:
    """--units bi-bench:101102807 fdabench:superstore kramabench:*"""
    all_units = sorted({(q["dataset"], q["unit"]) for q in qs})
    if not specs:
        return all_units
    out: list[tuple[str, str]] = []
    for s in specs:
        ds, _, unit = s.partition(":")
        if not unit or unit == "*":
            out += [u for u in all_units if u[0] == ds]
        else:
            out += [(ds, unit)]
    seen, uniq = set(), []
    for u in out:
        if u not in seen:
            seen.add(u)
            uniq.append(u)
    return uniq


def run_one(spec, work: Path, out_dir: Path, timeout: int, extra_env: dict) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    prompt = (work / "TASK.md").read_text(encoding="utf-8")
    env = dict(os.environ)
    env.update(extra_env)
    cmd = [
        NODE, DSH_BIN, "--profile", PROFILE,
        "--permission-mode", "workspace-write",
        "--approval-policy", "never",
        "--json", prompt,
    ]
    started = time.time()
    transcript = out_dir / "transcript.jsonl"
    stderr_log = out_dir / "stderr.log"
    timed_out = False
    with transcript.open("w", encoding="utf-8") as out, stderr_log.open("w", encoding="utf-8") as err:
        try:
            p = subprocess.run(cmd, cwd=str(work), env=env, stdout=out, stderr=err, timeout=timeout)
            exit_code = p.returncode
        except subprocess.TimeoutExpired:
            timed_out, exit_code = True, -1
    wall = round(time.time() - started, 1)

    session_id, tools, n_text = None, [], 0
    for line in transcript.read_text(errors="replace").splitlines():
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        t = ev.get("type")
        if t == "session":
            session_id = ev.get("sessionId")
        elif t == "tool_call":
            tools.append(ev.get("tool") or ev.get("name"))
        elif t == "text":
            n_text += 1

    ans_dir = out_dir / "answers"
    if ans_dir.exists():
        rmtree_force(ans_dir)
    shutil.copytree(work / "out", ans_dir)
    expected = [ans_dir / f"{q['qid']}.json" for q in spec.questions]
    present = sum(p.exists() for p in expected)
    audit_clean = not any(t in NET_TOOLS for t in tools)
    status = ("timeout" if timed_out else
              "invalid" if not audit_clean else
              "no_output" if present == 0 else
              "partial" if present < len(expected) else "ok")
    return {
        "config": f"dsh-{MODEL.replace('.', '')}__{spec.ontology_spec.replace(':', '_')}",
        "method": "dsh",
        "model": MODEL,
        "effort": "max",
        "ontology_spec": spec.ontology_spec,
        "ontology_status": getattr(spec, "ontology_status", ""),
        "ontology_files": getattr(spec, "ontology_files", []),
        "dataset": spec.dataset,
        "unit": spec.unit,
        "question_uids": [q["uid"] for q in spec.questions],
        "n_questions": len(spec.questions),
        "n_answer_files": present,
        "status": status,
        "audit_clean": audit_clean,
        "audit_counts": {"net_tools": sum(t in NET_TOOLS for t in tools), "tool_calls": len(tools)},
        "wall_seconds": wall,
        "exit_code": exit_code,
        "session_id": session_id,
        "tool_calls": tools,
        "usage_norm": {"wall_seconds": wall, "model_calls": len([t for t in tools if t])},
        "dsh": {"node": NODE, "bin": DSH_BIN, "profile": PROFILE, "provider": PROVIDER},
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--questions", default=os.environ.get("EOB_T2_DATA_DIR", "") + r"\questions.jsonl")
    ap.add_argument("--lake", required=True)
    ap.add_argument("--gold", default="")
    ap.add_argument("--t1-dir", default="")
    ap.add_argument("--ontologies", nargs="+", default=["none"])
    ap.add_argument("--units", nargs="*", default=[])
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--work-base", default=r"C:\Users\jrtat\ob-work",
                    help="staging root for the per-run work dir (must be NTFS with usable ACLs; "
                         "D:\\DSH paths fail the dsh sandbox workspace grant)")
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--timeout", type=int, default=3600)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--keep-work", action="store_true")
    a = ap.parse_args()

    qs = load_questions(Path(a.questions))
    units = parse_units(a.units, qs)
    by_unit: dict[tuple[str, str], list[dict]] = {}
    for q in qs:
        by_unit.setdefault((q["dataset"], q["unit"]), []).append(q)

    out_root = Path(a.out_dir).resolve()
    plan = []
    for onto in a.ontologies:
        for ds, unit in units:
            qlist = by_unit.get((ds, unit), [])
            if not qlist:
                print(f"skip {ds}/{unit}: no questions")
                continue
            plan.append((onto, ds, unit, qlist))

    print(f"{len(plan)} T2 runs: {len(units)} units x {len(a.ontologies)} ontology conditions")
    print(f"  units: {', '.join(f'{d}/{u}' for d, u in units)}")
    print(f"  questions per unit: " + ", ".join(f"{d}/{u}={len(by_unit[(d, u)])}" for d, u in units))
    total_q = sum(len(q) for _, _, _, q in plan)
    print(f"  total question-answers to produce: {total_q}")
    if a.dry_run:
        return 0

    os.environ["EOB_LAKE_DIR"] = str(Path(a.lake).resolve())
    if a.gold:
        os.environ["EOB_GOLD_DIR"] = str(Path(a.gold).resolve())
    if a.t1_dir:
        os.environ["EOB_T1_DIR"] = str(Path(a.t1_dir).resolve())
    from eob_t2.runner import T2RunSpec, _prepare_work  # noqa: E402  (env must be set first)

    extra_env = {}
    out_root.mkdir(parents=True, exist_ok=True)

    def job(item):
        onto, ds, unit, qlist = item
        key = onto.replace(":", "_")
        staging = Path(a.work_base).resolve() / "case8-t2" / key / f"{ds}-{unit}"
        final = out_root / key / f"{ds}-{unit}"
        if staging.exists():          # a killed run leaves a read-only lake copy behind
            rmtree_force(staging)
        staging.mkdir(parents=True, exist_ok=True)
        spec = T2RunSpec(method="dsh", model=MODEL, ontology_spec=onto,
                         dataset=ds, unit=unit, questions=qlist,
                         out_dir=staging,
                         effort="max", timeout=a.timeout, keep_work=a.keep_work)
        work, onto_status, onto_files = _prepare_work(spec)
        spec.ontology_status, spec.ontology_files = onto_status, onto_files
        rec = run_one(spec, work, spec.out_dir, a.timeout, extra_env)
        (spec.out_dir / "run.json").write_text(json.dumps(rec, indent=1, ensure_ascii=False), encoding="utf-8")
        # copy the small run artifacts to the durable output tree, then drop the staging copy
        final.mkdir(parents=True, exist_ok=True)
        for name in ("run.json", "transcript.jsonl", "stderr.log", "answers"):
            src = spec.out_dir / name
            if src.is_dir():
                rmtree_force(final / name) if (final / name).exists() else None
                shutil.copytree(src, final / name)
            elif src.exists():
                shutil.copy2(src, final / name)
        if not a.keep_work and (work / "lake").exists():
            rmtree_force(work / "lake")
        if not a.keep_work:
            rmtree_force(staging)
        print(f"[{rec['status']:9s}] {onto} {ds}/{unit}: {rec['n_answer_files']}/{rec['n_questions']} "
              f"answers, {rec['wall_seconds']}s", flush=True)
        return rec

    with ThreadPoolExecutor(a.jobs) as ex:
        recs = list(ex.map(job, plan))
    print(json.dumps({"runs": len(recs), "ok": sum(r["status"] == "ok" for r in recs),
                      "wall_s": round(sum(r["wall_seconds"] for r in recs), 1)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
