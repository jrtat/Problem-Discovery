#!/usr/bin/env python3
"""Merge T2 run trees from two tier dirs into one for a combined evaluation.

  python merge_t2.py <out_dir> <src_dir> [<src_dir> ...]

Each source keeps its `<condition>/<dataset>-<unit>/` layout; a unit that appears in
more than one source is taken from the first source that has it.
"""
import shutil
import sys
from pathlib import Path


def main() -> int:
    out, srcs = Path(sys.argv[1]), [Path(p) for p in sys.argv[2:]]
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True, exist_ok=True)
    copied, skipped = 0, []
    for src in srcs:
        for cond in sorted(p for p in src.iterdir() if p.is_dir()):
            for run in sorted(p for p in cond.iterdir() if p.is_dir()):
                dst = out / cond.name / run.name
                if dst.exists():
                    skipped.append(str(dst.relative_to(out)))
                    continue
                shutil.copytree(run, dst)
                copied += 1
    print(f"copied {copied} runs, skipped {len(skipped)} duplicates")
    for s in skipped:
        print("  dup:", s)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
