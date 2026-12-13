"""Download the SMMBench repo tarball through the local proxy and extract it.

Usage: python _dl_repo.py
Writes:  smmbench/repo.tar.gz  ->  smmbench/SMMBench-main/
"""
import os
import sys
import time

import requests

PROXY = {"http": "http://127.0.0.1:7897", "https": "http://127.0.0.1:7897"}
URL = "https://codeload.github.com/FatCatCHC/SMMBench/tar.gz/refs/heads/main"
ROOT = os.path.dirname(os.path.abspath(__file__))
TAR = os.path.join(ROOT, "repo.tar.gz")


def main() -> int:
    if os.path.exists(TAR) and os.path.getsize(TAR) > 100_000_000:
        print(f"[skip] tarball already present: {TAR} ({os.path.getsize(TAR)/1e6:.0f} MB)")
        return 0
    t0 = time.time()
    got = 0
    tmp = TAR + ".part"
    with requests.get(URL, proxies=PROXY, stream=True, timeout=120) as r:
        r.raise_for_status()
        with open(tmp, "wb") as f:
            for chunk in r.iter_content(1 << 20):
                if not chunk:
                    continue
                f.write(chunk)
                got += len(chunk)
                if got % (20 << 20) < (1 << 20):
                    el = time.time() - t0
                    print(f"  {got/1e6:7.1f} MB  {got/1e6/el:5.2f} MB/s", flush=True)
    os.replace(tmp, TAR)
    print(f"[ok] downloaded {got/1e6:.1f} MB in {time.time()-t0:.0f}s -> {TAR}")
    return 0


if __name__ == "__main__":
    sys.exit(main())