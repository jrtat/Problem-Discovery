"""Verify that the full public AgenticDataBench DevSet is ready for case12.

Checks:
* 246 unique task ids in testbed/tasks/dev.jsonl;
* every task's domain data directory exists and is non-empty;
* every declared output file is a basename (collect can copy it);
* every task's gold files are present;
* image tasks have the official image.py helper;
* the 342 Hugging Face dataset files match the expected sizes.

Usage: python case12/utils/verify_tasks.py
"""
from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASE = HERE.parent
sys.path.insert(0, str(CASE / "Adapter"))
sys.path.insert(0, str(HERE))

from agenticdata_adapter import AgenticDataAdapter  # noqa: E402
from prepare_data import check_complete  # noqa: E402


def main() -> int:
    adapter = AgenticDataAdapter()
    ids = adapter.task_ids()
    errors: list[str] = []
    if len(ids) != 246 or len(set(ids)) != 246:
        errors.append(f"expected 246 unique tasks, got {len(ids)} / {len(set(ids))}")
    groups = Counter()
    for tid in ids:
        task = adapter.task(tid)
        rel = str(task.get("domain", "")).replace("\\", "/")
        groups[adapter.domain_group(task)] += 1
        src = adapter.datasets / rel
        if not (src.is_dir() and any(src.iterdir())):
            errors.append(f"{tid}: missing/empty data dir {src}")
        for name in adapter.output_names(tid):
            if not name or "/" in name or "\\" in name:
                errors.append(f"{tid}: non-basename output name {name!r}")
        gold_names = task.get("gold_file_name", [])
        if isinstance(gold_names, str):
            gold_names = [gold_names]
        for gold_name in gold_names:
            if not (adapter.gold_dir / tid / Path(str(gold_name)).name).is_file():
                errors.append(f"{tid}: missing gold {gold_name}")
        if adapter._wants_image_helper(task) and not adapter.image_helper.is_file():
            errors.append(f"{tid}: image helper missing at {adapter.image_helper}")
    bad_files = check_complete()
    print("tasks:", len(ids), "domain groups:", dict(sorted(groups.items())))
    print("data/gold/output errors:", len(errors))
    for e in errors[:30]:
        print("  ERROR:", e)
    print("dataset file errors:", len(bad_files))
    return 1 if (errors or bad_files) else 0


if __name__ == "__main__":
    raise SystemExit(main())
