"""Download / verify the public AgenticDataBench Hugging Face datasets for case12.

The official testbed expects ``testbed/datasets/<domain>/...``.  Only the
public ``datasets`` tree is fetched (the large ``steps-embed.npy`` at repo root
is not needed for evaluation).  Re-running downloads is safe: completed files
are skipped by huggingface_hub.

Usage::

    python case12/utils/prepare_data.py            # download missing files
    python case12/utils/prepare_data.py --check    # verify file set and sizes
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASE = HERE.parent
TESTBED = CASE / "AgenticDataBench" / "testbed"
DATASETS = TESTBED / "datasets"
REPO_ID = "shawnzzzh/AgenticDataBench"


def expected_files() -> list[tuple[str, int]]:
    from huggingface_hub import HfApi

    out: list[tuple[str, int]] = []
    for entry in HfApi().list_repo_tree(
        REPO_ID, repo_type="dataset", path_in_repo="datasets", recursive=True
    ):
        size = getattr(entry, "size", None)
        if size is not None:
            # entry.path is "datasets/<domain>/..."; relative to DATASETS it
            # is "<domain>/...".
            rel = entry.path[len("datasets/"):]
            out.append((rel, int(size)))
    return out


def check_complete() -> list[str]:
    missing: list[str] = []
    bad_size: list[str] = []
    for rel, size in expected_files():
        p = DATASETS / rel
        if not p.is_file():
            missing.append(rel)
        elif p.stat().st_size != size:
            bad_size.append(f"{rel}: {p.stat().st_size} != {size}")
    total = len(expected_files())
    print(f"expected files: {total}; present={total - len(missing)}; "
          f"missing={len(missing)}; size_mismatch={len(bad_size)}")
    for x in (missing + bad_size)[:20]:
        print("  BAD:", x)
    return missing + bad_size


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Download/verify AgenticDataBench datasets")
    ap.add_argument("--check", action="store_true", help="only verify existing files")
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args(argv)
    if not args.check:
        os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
        from huggingface_hub import snapshot_download

        TESTBED.mkdir(parents=True, exist_ok=True)
        print(f"downloading {REPO_ID} datasets/ -> {TESTBED}", flush=True)
        snapshot_download(
            repo_id=REPO_ID,
            repo_type="dataset",
            local_dir=str(TESTBED),
            allow_patterns=["datasets/*"],
            max_workers=args.workers,
        )
        print("download finished", flush=True)
    bad = check_complete()
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
