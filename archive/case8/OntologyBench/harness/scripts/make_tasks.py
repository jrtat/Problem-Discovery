"""Write the T1 assignment table: every configuration x every lake unit.

  python scripts/make_tasks.py --lake <lake dir> [--shards N] [--done <runs dir> ...] [--out tasks]
  # Dedicated builders (OGDA and auto-ontology across all 4 datasets)
  python scripts/make_tasks.py --lake <lake dir> --methods ogda auto_ontology --name ogda-ao.csv

--shards N   split across workers: all configurations of a unit go to the same shard (one lake copy per unit), shards
             balanced by run count, with lake size as a secondary weight (greedy, largest units first). Writes
             tasks/assignment.csv (all rows, assignee = shard-XX) and tasks/shard-XX.csv per shard.
--done DIR   runs directories already finished (layout <DIR>/<method>-<model>/<dataset>-<unit>/run.json); tasks with
             a final status there are marked status=done so run_batch.py skips them.
"""
import argparse
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIGS = [("claude", "claude", "claude-opus-5.5"), ("claude", "glm", "glm-5.3-flash"),
           ("claude", "deepseek", "deepseek-v4.1-flash"), ("codex", "gpt", "gpt-6.1-sol"),
           ("codex", "glm", "glm-5.3-flash"), ("codex", "deepseek", "deepseek-v4.1-flash")]
LIB_CONFIGS = [("ogda", "gpt", "gpt-6.1-sol"), ("ogda", "glm", "glm-5.3-flash"), ("ogda", "deepseek", "deepseek-v4.1-flash"),
               ("auto_ontology", "gpt", "gpt-6.1-sol"), ("auto_ontology", "glm", "glm-5.3-flash"),
               ("auto_ontology", "deepseek", "deepseek-v4.1-flash")]
NOT_RUN: set[tuple[str, str]] = set()
FINAL = {"ok", "format_error", "invalid", "no_output", "timeout"}
FIELDS = ["task_id", "method", "model", "model_id", "effort", "dataset", "unit", "lake_files", "lake_mb", "assignee",
          "status", "note"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lake", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=ROOT / "tasks")
    ap.add_argument("--shards", type=int, default=0)
    ap.add_argument("--done", type=Path, nargs="*", default=[])
    ap.add_argument("--methods", nargs="*", default=["claude", "codex"],
                    choices=["claude", "codex", "ogda", "auto_ontology"])
    ap.add_argument("--name", default="assignment.csv", help="file name of the full table under --out")
    a = ap.parse_args()
    configs = [c for c in CONFIGS + LIB_CONFIGS if c[0] in a.methods]
    units = []
    for ds in ("bi-bench", "fdabench", "relbench", "kramabench"):
        if not (a.lake / ds).is_dir():
            continue
        for u in sorted(p for p in (a.lake / ds).iterdir() if p.is_dir()):
            files = [f for f in u.rglob("*") if f.is_file()]
            units.append({"dataset": ds, "unit": u.name, "lake_files": len(files),
                          "lake_mb": round(sum(f.stat().st_size for f in files) / 1e6, 1)})
    shard_of = {}
    if a.shards:
        # run time is driven by the number of runs, not by file size (agents sample large files): weight a unit as
        # 1 plus its lake size in GB, so a 5 GB unit counts like about 6 small ones and also spreads the disk use
        load = [0.0] * a.shards
        for u in sorted(units, key=lambda u: -u["lake_mb"]):
            i = min(range(a.shards), key=lambda k: load[k])
            shard_of[(u["dataset"], u["unit"])] = f"shard-{i + 1:02d}"
            load[i] += 1 + u["lake_mb"] / 1000
    rows, n = [], 0
    for method, model, mid in configs:
        for u in units:
            if (method, u["dataset"]) in NOT_RUN:
                continue
            n += 1
            row = {"task_id": f"T{n:04d}", "method": method, "model": model, "model_id": mid, "effort": "high" if method in ("claude", "codex") else "",
                   **u, "assignee": shard_of.get((u["dataset"], u["unit"]), ""), "status": "", "note": ""}
            for d in a.done:
                rj = d / f"{method}-{model}" / f"{u['dataset']}-{u['unit']}" / "run.json"
                if rj.exists():
                    st = json.loads(rj.read_text())["result"]["status"]
                    if st in FINAL:
                        row["status"], row["note"] = "done", f"finished earlier ({st}) in {d.name}"
            rows.append(row)
    a.out.mkdir(parents=True, exist_ok=True)

    def write(path, rs):
        with open(path, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS)
            w.writeheader()
            w.writerows(rs)

    write(a.out / a.name, rows)
    print(f"{len(rows)} tasks ({len(configs)} configurations x {len(units)} units), "
          f"{sum(r['status'] == 'done' for r in rows)} already done -> {a.out / a.name}")
    if a.shards:
        for s in sorted({r["assignee"] for r in rows}):
            rs = [r for r in rows if r["assignee"] == s]
            write(a.out / f"{s}.csv", rs)
            todo = [r for r in rs if r["status"] != "done"]
            mb = sum(r["lake_mb"] for r in rs) / len(configs)
            print(f"  {s}: {len({(r['dataset'], r['unit']) for r in rs})} units, {len(todo)} runs to do, "
                  f"lake {mb:.0f} MB, largest unit {max(r['lake_mb'] for r in rs):.0f} MB")


if __name__ == "__main__":
    main()
