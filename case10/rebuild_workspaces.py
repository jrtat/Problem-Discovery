"""Rebuild every cluster workspace from scratch (no gold inside, images refreshed).

Run this before a scored run: prep_cluster.py deletes and recreates each
workspace, so stale answers and any earlier leak are gone.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SAMPLES = os.path.join(HERE, "SMMBench-main", "Dataset", "Samples")


def main() -> int:
    clusters = sorted(d for d in os.listdir(SAMPLES) if d.startswith("cluster_")
                      and os.path.isdir(os.path.join(SAMPLES, d)))
    print(f"clusters: {len(clusters)}", flush=True)
    for i, c in enumerate(clusters, 1):
        r = subprocess.run([sys.executable, os.path.join(HERE, "prep_cluster.py"),
                            "--cluster", c], capture_output=True, text=True)
        if r.returncode != 0:
            print(f"FAIL {c}: {r.stderr[-300:]}", flush=True)
            continue
        try:
            man = json.loads(r.stdout[r.stdout.index("{"):])
            print(f"[{i:2d}/{len(clusters)}] {c}: {man['n_questions']} q, "
                  f"{man['images_copied']} img", flush=True)
        except Exception:
            print(f"[{i:2d}/{len(clusters)}] {c}: done", flush=True)

    # leak check: no gold field may exist anywhere under work/
    bad = []
    for root, _dirs, files in os.walk(os.path.join(HERE, "work")):
        for name in files:
            if not name.endswith(".json"):
                continue
            path = os.path.join(root, name)
            try:
                txt = open(path, encoding="utf-8").read(4000)
            except Exception:
                continue
            if '"gold' in txt or "multi_choice_QA_answer" in txt:
                bad.append(path)
    print(f"LEAK_CHECK files_with_gold={len(bad)}", flush=True)
    for p in bad[:10]:
        print("  ", p, flush=True)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())