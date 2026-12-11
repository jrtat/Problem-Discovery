"""List score.json entries that were produced by a failed/empty run and must be redone."""
import json
from pathlib import Path

B = Path(r"D:\DSH\final_task_find_problem\case7\bench\output")
bad, ok = [], []
for f in sorted(B.glob("*/score.json")):
    r = json.loads(f.read_text(encoding="utf-8"))
    a = (r.get("answer") or "").strip()
    if not a or a.lower().startswith("i'll start by") or r.get("timed_out"):
        bad.append(r["id"])
    else:
        ok.append((r["id"], r.get("score")))

print("valid:", len(ok), "correct:", int(sum(1 for _, s in ok if s == 1.0)))
print("need rerun:", len(bad))
for i in bad:
    print(" ", i)

with open(Path(r"D:\DSH\final_task_find_problem\case7\bench\state\rerun.json"), "w", encoding="utf-8") as fh:
    json.dump(bad, fh, ensure_ascii=False, indent=1)