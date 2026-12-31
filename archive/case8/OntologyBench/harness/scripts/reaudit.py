"""Re-run the transcript audit on finished CLI runs (after an audit fix) and update run.json / cli-info.json status."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eob_t1.audit import audit  # noqa: E402

for run in sorted((ROOT / "runs" / sys.argv[1]).glob("*/*/run.json")):
    d = run.parent
    if not (d / "cli-info.json").exists():
        continue
    info = json.loads((d / "cli-info.json").read_text())
    work = d / "work"
    rep = audit([d / "transcript.jsonl"], [str(work), str(work.resolve())])
    (d / "audit.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False))
    info["audit"] = {"clean": rep["clean"], "counts": rep["counts"]}
    record = json.loads(run.read_text())
    if record["result"]["status"] == "stopped":
        continue
    unit = record["spec"]["unit"]
    produced = all((d / "eob" / f"{unit}.{k}.yaml").exists() for k in ("semantic_model", "ontology", "mapping"))
    fmt_ok = produced and all(v == "PASSED" for v in (info.get("ossie") or {}).values()) and \
        str(info.get("check_eob", "")).endswith(" 0 errors")
    status = ("invalid" if not rep["clean"] else "timeout" if info.get("timed_out") else
              "no_output" if not produced else "ok" if fmt_ok else "format_error")
    old = record["result"]["status"]
    record["result"]["status"] = status
    run.write_text(json.dumps(record, indent=1, ensure_ascii=False))
    (d / "cli-info.json").write_text(json.dumps(info, indent=1, ensure_ascii=False))
    print(d.parent.name, d.name, old, "->", status, rep["counts"])
