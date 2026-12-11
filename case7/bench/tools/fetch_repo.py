"""Download the DataClaw repository tarball through the local Clash proxy."""
from __future__ import annotations

import sys
import time
from pathlib import Path

import requests

URL = "https://codeload.github.com/GTML-LAB-sysu/DataClaw/tar.gz/refs/heads/main"
OUT = Path(r"D:\DSH\final_task_find_problem\case7\bench\repo.tar.gz")
PROXIES = {"http": "http://127.0.0.1:7897", "https": "http://127.0.0.1:7897"}


def main() -> int:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    with requests.get(URL, proxies=PROXIES, stream=True, timeout=120) as r:
        print("status", r.status_code, flush=True)
        r.raise_for_status()
        total = int(r.headers.get("content-length") or 0)
        print(f"content-length {total/1e6:.1f} MB", flush=True)
        written = 0
        last = 0.0
        with open(OUT, "wb") as f:
            for chunk in r.iter_content(1 << 20):
                if not chunk:
                    continue
                f.write(chunk)
                written += len(chunk)
                now = time.time()
                if now - last > 3:
                    last = now
                    speed = written / (now - t0) / 1e6
                    print(f"{written/1e6:.1f}/{total/1e6:.1f} MB  {speed:.1f} MB/s", flush=True)
    print("done bytes", OUT.stat().st_size, f"in {time.time()-t0:.0f}s", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())