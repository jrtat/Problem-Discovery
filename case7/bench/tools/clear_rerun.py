"""Delete the empty/truncated results listed in bench/state/rerun.json so --resume redoes them."""
import json
import shutil
from pathlib import Path

BENCH = Path(r"D:\DSH\final_task_find_problem\case7\bench")
targets = json.loads((BENCH / "state" / "rerun.json").read_text(encoding="utf-8"))
removed = 0
for tid in targets:
    out = BENCH / "output" / tid
    if out.is_dir():
        shutil.rmtree(out)
        removed += 1
    for suffix in (".jsonl", ".stderr.txt"):
        p = BENCH / "logs" / f"{tid}{suffix}"
        if p.is_file():
            p.unlink()
print(f"cleared {removed} output dirs and their logs")
print("score.json left:", len(list((BENCH / 'output').glob('*/score.json'))) if (BENCH / 'output').is_dir() else 0)