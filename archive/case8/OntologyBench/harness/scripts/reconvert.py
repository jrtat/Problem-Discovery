"""Re-run the Ossie -> EOB conversion offline on finished OGDA / auto-ontology runs, without rerunning the method.

  python scripts/reconvert.py runs/ogda-full-v3 runs/ogda-ao-full --methods ogda auto_ontology --dest eob-v2

For every run with status ok or format_error the method's own output (OGDA raw/ontology/, auto-ontology raw/ossie/)
is converted again into <run>/<dest>/ (eob/ is left as it is), validated with Ossie and check_eob, and the result is
written to <run>/<dest>/_status.json. A table of old vs new status goes to <first runs dir>/reconvert-<dest>.csv.
"""
import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eob_t1.convert.ossie_to_eob import convert  # noqa: E402
from eob_t1.methods.agent_cli import valid, validate  # noqa: E402
from eob_t1.methods.base import RunSpec  # noqa: E402


def documents(method: str, run: Path):
    if method == "ogda":
        store = run / "raw" / "ontology"
        return [store / f"{k}.yaml" for k in ("semantic_model", "ontology", "mapping")], None
    ossie = run / "raw" / "ossie"
    docs = [next(iter(sorted(ossie.glob(f"*{k}*.yaml"))), None) for k in ("semantic", "ontology", "mapping")]
    imported = json.loads((run / "input_tables.json").read_text())
    sources = {table: {"source_kind": "table", "raw": {"path": rel, "table": table},
                       "parse": {"loader": "duckdb default (naive import)"}}
               for rel, table in imported["tables"].items()}
    return docs, sources


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("runs", type=Path, nargs="+")
    ap.add_argument("--methods", nargs="+", default=["ogda", "auto_ontology"])
    ap.add_argument("--dest", default="eob-v2")
    a = ap.parse_args()
    rows = []
    for runs in a.runs:
        for rj in sorted(runs.glob("*/*/run.json")):
            run = rj.parent
            rec = json.loads(rj.read_text())
            method, status = rec["spec"]["method"], rec["result"]["status"]
            if method not in a.methods or status not in ("ok", "format_error"):
                continue
            spec = RunSpec(method, rec["spec"]["model"], rec["spec"]["dataset"], rec["spec"]["unit"], Path("."), run)
            docs, sources = documents(method, run)
            out = run / a.dest
            convert(*docs, out, spec.prefix, spec.dataset, spec.unit, f"{method}:{rec['model']['model']}",
                    vendor="OGDA" if method == "ogda" else None, sources=sources)
            check, ossie = validate(spec, out)
            new = "ok" if valid(check, ossie) else "format_error"
            (out / "_status.json").write_text(json.dumps({"status": new, "check_eob": check, "ossie": ossie}, indent=1))
            rows.append({"run": str(run.relative_to(runs.parent)), "method": method, "model": spec.model,
                         "old": status, "new": new, "check_eob": check})
            print(f"{rows[-1]['run']:60} {status:12} -> {new:12} {check}", flush=True)
    path = a.runs[0] / f"reconvert-{a.dest}.csv"
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    for m in a.methods:
        for model in sorted({r["model"] for r in rows if r["method"] == m}):
            rs = [r for r in rows if r["method"] == m and r["model"] == model]
            print(f"{m} {model}: format_error {sum(r['old'] == 'format_error' for r in rs)} -> "
                  f"{sum(r['new'] == 'format_error' for r in rs)}; ok -> format_error "
                  f"{sum(r['old'] == 'ok' and r['new'] == 'format_error' for r in rs)} (of {len(rs)})")
    print("table:", path)


if __name__ == "__main__":
    main()
