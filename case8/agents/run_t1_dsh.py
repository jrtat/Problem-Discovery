#!/usr/bin/env python3
"""T1 (from-scratch ontology construction) driven by `dsh --profile headless`.

The work directory, the task prompt, the guide/validator bundle and the result layout
(`runs/<method>-<model>/<dataset>-<unit>/eob/`) follow the official `agent_cli` method,
so `scripts/score_t1.py` can score the output unchanged. Only the agent invocation differs.

  python run_t1_dsh.py --lake ..\\eob-lake --units fdabench:superstore --out-dir ..\\runs\\t1
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HARNESS = Path(__file__).resolve().parents[1] / "OntologyBench" / "harness"
sys.path.insert(0, str(HARNESS))

NODE = os.environ.get("DSH_NODE_EXECUTABLE", r"C:\JRTAT\Environment\Nodejs\node.exe")
DSH_BIN = os.environ.get("DSH_BIN_JS", r"C:\JRTAT\Application\DSH\deepseek-harness\apps\cli\lib\bin.js")
PROFILE = os.environ.get("DSH_HEADLESS_PROFILE", "headless")
MODEL = os.environ.get("DSH_MODEL", "deepseek-v4.1-flash")
NET_TOOLS = {"web_search", "web_fetch"}
KINDS = ("semantic_model", "ontology", "mapping")


def rmtree_force(p: Path) -> None:
    for root, _dirs, files in os.walk(p):
        for f in files:
            try:
                os.chmod(os.path.join(root, f), 0o666)
            except OSError:
                pass
    for _ in range(6):
        try:
            shutil.rmtree(p)
            return
        except FileNotFoundError:
            return
        except OSError:
            time.sleep(1.0)
    shutil.rmtree(p, ignore_errors=True)


def parse_units(specs, lake: Path):
    if specs:
        out = []
        for s in specs:
            ds, _, unit = s.partition(":")
            out.append((ds, unit))
        return out
    return [(ds, u.name) for ds in ("bi-bench", "fdabench", "relbench", "kramabench")
            if (lake / ds).is_dir() for u in sorted((lake / ds).iterdir()) if u.is_dir()]


def check_eob(unit: str, eob: Path) -> tuple[str, dict]:
    from eob_t1.methods.agent_cli import FORMAT_DIR, OSSIE_DIR
    py = sys.executable
    res = subprocess.run([py, str(FORMAT_DIR / "check_eob.py"), str(eob), unit],
                         capture_output=True, text=True)
    last = (res.stdout.strip().splitlines() or [""])[-1]
    ossie = {}
    for kind, schema in (("semantic_model", None), ("ontology", "ontology/ontology.json"),
                         ("mapping", "ontology/mapping.json")):
        argv = [py, str(OSSIE_DIR / "validation" / "validate.py")]
        argv += (["--schema", str(OSSIE_DIR / schema)] if schema else []) + [str(eob / f"{unit}.{kind}.yaml")]
        d = subprocess.run(argv, capture_output=True, text=True)
        ossie[kind] = "PASSED" if "Validation PASSED" in d.stdout else \
            [l for l in d.stdout.splitlines() if l.strip().startswith("[")][:5]
    return last, ossie


def run_one(ds, unit, a, out_root: Path) -> dict:
    from eob_t1.methods.base import RunSpec
    from eob_t1.methods.agent_cli import prepare_workdir

    staging = Path(a.work_base).resolve() / "case8-t1" / f"{ds}-{unit}"
    if staging.exists():              # a killed run leaves a read-only lake copy behind
        rmtree_force(staging)
    staging.mkdir(parents=True, exist_ok=True)
    spec = RunSpec(method="dsh", model="deepseek", dataset=ds, unit=unit,
                   lake=Path(a.lake).resolve(), out=staging)
    spec.out.mkdir(parents=True, exist_ok=True)
    work = prepare_workdir(spec)
    prompt = (work / "TASK.md").read_text(encoding="utf-8")
    env = dict(os.environ)
    cmd = [NODE, DSH_BIN, "--profile", PROFILE, "--permission-mode", "workspace-write",
           "--approval-policy", "never", "--json", prompt]
    started = time.time()
    timed_out = False
    transcript = spec.out / "transcript.jsonl"
    with transcript.open("w", encoding="utf-8") as out, (spec.out / "stderr.log").open("w", encoding="utf-8") as err:
        try:
            p = subprocess.run(cmd, cwd=str(work), env=env, stdout=out, stderr=err, timeout=a.timeout)
            exit_code = p.returncode
        except subprocess.TimeoutExpired:
            timed_out, exit_code = True, -1
    wall = round(time.time() - started, 1)

    tools, session_id = [], None
    for line in transcript.read_text(errors="replace").splitlines():
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if ev.get("type") == "tool_call":
            tools.append(ev.get("tool") or ev.get("name"))
        elif ev.get("type") == "session":
            session_id = ev.get("sessionId")

    eob = spec.out / "eob"
    eob.mkdir(exist_ok=True)
    produced = [work / "out" / f"{unit}.{k}.yaml" for k in KINDS]
    for p in produced:
        if p.exists():
            shutil.copy(p, eob / p.name)
    have_all = all(p.exists() for p in produced)
    if have_all:
        summary_line, ossie = check_eob(unit, eob)
    else:
        summary_line, ossie = "missing files", {}
    ok = have_all and all(v == "PASSED" for v in ossie.values()) and summary_line.endswith(" 0 errors")
    net_hits = sum(t in NET_TOOLS for t in tools)
    audit_clean = net_hits == 0
    status = ("timeout" if timed_out else "invalid" if not audit_clean else
              "no_output" if not have_all else "ok" if ok else "format_error")

    info = {"cli": "dsh", "model_id": MODEL, "effort": "max", "exit": exit_code,
            "timed_out": timed_out, "session_id": session_id, "tool_calls": len(tools),
            "net_tool_calls": net_hits, "check_eob": summary_line, "ossie": ossie,
            "audit": {"clean": audit_clean, "counts": {"tool_calls": len(tools), "net_tools": net_hits}},
            "seconds": wall}
    (spec.out / "cli-info.json").write_text(json.dumps(info, indent=1, ensure_ascii=False), encoding="utf-8")
    record = {"spec": {"method": "dsh", "model": MODEL, "dataset": ds, "unit": unit, "lake": str(a.lake)},
              "result": {"status": status, "detail": summary_line[:400], "seconds": wall, "usage": {}},
              "usage_norm": {"wall_seconds": wall, "tool_calls_total": len(tools)}}
    (spec.out / "run.json").write_text(json.dumps(record, indent=1, ensure_ascii=False), encoding="utf-8")
    final = out_root / "runs" / "dsh-deepseek" / f"{ds}-{unit}"
    final.mkdir(parents=True, exist_ok=True)
    for name in ("eob", "cli-info.json", "run.json", "transcript.jsonl", "stderr.log"):
        src = spec.out / name
        if src.is_dir():
            if (final / name).exists():
                rmtree_force(final / name)
            shutil.copytree(src, final / name)
        elif src.exists():
            shutil.copy2(src, final / name)
    if not a.keep_work and (work / "lake").exists():
        rmtree_force(work / "lake")
    if not a.keep_work:
        rmtree_force(staging)
    print(f"[{status:12s}] {ds}/{unit} {wall}s tools={len(tools)} {summary_line}", flush=True)
    return {"config": "dsh-deepseek", "method": "dsh", "model": "deepseek", "dataset": ds, "unit": unit,
            "status": status, "audit_clean": audit_clean, "eob_dir": "eob",
            "wall_min": round(wall / 60, 1), "tool_calls": len(tools), "check_eob": summary_line,
            "ossie": all(v == "PASSED" for v in ossie.values()) if ossie else False}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lake", required=True)
    ap.add_argument("--units", nargs="*", default=[])
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--work-base", default=r"C:\Users\jrtat\ob-work",
                    help="staging root for the work dir (D:\\DSH paths fail the dsh sandbox workspace grant)")
    ap.add_argument("--jobs", type=int, default=2)
    ap.add_argument("--timeout", type=int, default=3 * 3600)
    ap.add_argument("--keep-work", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    lake = Path(a.lake)
    units = [(d, u) for d, u in parse_units(a.units, lake) if (lake / d / u).is_dir()]
    print(f"{len(units)} T1 units: " + ", ".join(f"{d}/{u}" for d, u in units))
    if a.dry_run:
        return 0
    out_root = Path(a.out_dir).resolve()
    out_root.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(a.jobs) as ex:
        rows = list(ex.map(lambda du: run_one(du[0], du[1], a, out_root), units))
    import csv
    summary = out_root / "summary.csv"
    keys = list(rows[0].keys()) if rows else []
    with summary.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    print(f"summary -> {summary}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
