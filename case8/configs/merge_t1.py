#!/usr/bin/env python3
"""Merge T1 run trees from several tiers into one scoring tree.

  python merge_t1.py <out_dir> <src_dir> [<src_dir> ...] [--exclude dataset/unit ...]

Each source keeps `runs/<config>/<dataset>-<unit>/` and a `summary.csv`; a unit that appears
in more than one source is taken from the first source that has it.
"""
import csv
import shutil
import sys
from pathlib import Path


def main() -> int:
    argv = sys.argv[1:]
    exclude = set()
    if "--exclude" in argv:
        i = argv.index("--exclude")
        exclude = set(argv[i + 1:])
        argv = argv[:i]
    out, srcs = Path(argv[0]), [Path(p) for p in argv[1:]]
    if out.exists():
        shutil.rmtree(out)
    (out / "runs").mkdir(parents=True)

    rows, header, seen = [], None, set()
    for src in srcs:
        runs = src / "runs"
        if runs.is_dir():
            for cfg in runs.iterdir():
                for unit_dir in cfg.iterdir():
                    ds, _, unit = unit_dir.name.partition("-")
                    if f"{ds}/{unit}" in exclude or unit_dir.name in exclude:
                        continue
                    dst = out / "runs" / cfg.name / unit_dir.name
                    if dst.exists():
                        continue
                    shutil.copytree(unit_dir, dst)
        with open(src / "summary.csv", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if header is None:
                    header = list(r.keys())
                key = (r["dataset"], r["unit"])
                if key in seen or f"{r['dataset']}/{r['unit']}" in exclude:
                    continue
                seen.add(key)
                rows.append(r)
    with open(out / "summary.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=header)
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} units -> {out}")
    for r in rows:
        print(" ", r["dataset"], r["unit"], r["status"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
