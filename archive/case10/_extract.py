"""Targeted extraction from the SMMBench tarball (single pass over the gz).

Usage:
    python _extract.py                       # Samples + evaluation only
    python _extract.py --images cluster_1    # ... plus images referenced by that cluster
    python _extract.py --all-images          # ... plus every image (slow on Windows)
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import tarfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
TAR = os.path.join(HERE, "repo.tar.gz")
if not os.path.isfile(TAR):
    # the download may still live next to the earlier scratch dir
    _fallback = os.path.join(os.path.dirname(HERE), "smmbench", "repo.tar.gz")
    if os.path.isfile(_fallback):
        TAR = _fallback
DEST = os.path.join(HERE, "SMMBench-main")
ROOT = "SMMBench-main/"


def wanted_images_for_cluster(prefix: str) -> set[str]:
    """Image names referenced by a cluster's sources (streams the cluster JSONs from tar)."""
    names: set[str] = set()
    with tarfile.open(TAR, "r:gz") as tf:
        for m in tf:
            if not m.isfile():
                continue
            p = m.name[len(ROOT):]
            if not p.startswith(f"Dataset/Samples/{prefix}/") or not p.endswith(".json"):
                continue
            if p.endswith("QA_sample.json"):
                continue
            data = json.loads(tf.extractfile(m).read().decode("utf-8"))
            for turn in data.get("conversation") or []:
                ip = turn.get("image_path")
                if isinstance(ip, str) and ip.strip():
                    names.add(os.path.basename(ip.strip()))
    return names


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--images", action="append", default=[], help="cluster dir, e.g. cluster_1")
    ap.add_argument("--all-images", action="store_true")
    args = ap.parse_args()

    img = set()
    for c in args.images:
        got = wanted_images_for_cluster(c)
        print(f"[scan] {c}: {len(got)} image(s) referenced", flush=True)
        img |= got

    keep_prefixes = ("Dataset/Samples/", "evaluation/", "Dataset/")
    t0 = time.time()
    n_samples = n_eval = n_img = 0
    with tarfile.open(TAR, "r:gz") as tf:
        for m in tf:
            if not m.isfile():
                continue
            rel = m.name[len(ROOT):]
            if rel.startswith("Dataset/Samples/"):
                target = True
            elif rel.startswith("evaluation/"):
                target = True
            elif rel.startswith("Dataset/Images/"):
                base = os.path.basename(rel)
                target = args.all_images or base in img
            else:
                target = False
            if not target:
                continue
            out = os.path.join(DEST, rel.replace("/", os.sep))
            os.makedirs(os.path.dirname(out), exist_ok=True)
            with tf.extractfile(m) as src, open(out, "wb") as dst:
                dst.write(src.read())
            if rel.startswith("Dataset/Samples/"):
                n_samples += 1
            elif rel.startswith("evaluation/"):
                n_eval += 1
            else:
                n_img += 1
            if (n_samples + n_eval + n_img) % 50 == 0:
                print(f"  samples={n_samples} eval={n_eval} images={n_img} "
                      f"({time.time()-t0:.0f}s)", flush=True)
    print(f"[ok] samples={n_samples} evaluation={n_eval} images={n_img} in {time.time()-t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
