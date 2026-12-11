"""Fetch the Git LFS objects that the tarball left as pointer files."""
from __future__ import annotations

import os
import sys
from pathlib import Path

import requests

CASE = Path(__file__).resolve().parents[2]
DB = CASE / "bench" / "DataClaw-main" / "assets" / "database"
MEDIA = "https://media.githubusercontent.com/media/GTML-LAB-sysu/DataClaw/main/assets/database/"
PROXIES = {"http": "http://127.0.0.1:7897", "https": "http://127.0.0.1:7897"}


def pointers() -> list[Path]:
    out = []
    for root, _, files in os.walk(DB):
        for f in files:
            p = Path(root) / f
            if p.stat().st_size < 400:
                head = p.read_bytes()[:60]
                if b"git-lfs" in head:
                    out.append(p)
    return sorted(out)


def main() -> int:
    got = 0
    for p in pointers():
        rel = p.relative_to(DB).as_posix()
        txt = p.read_text(encoding="utf-8", errors="replace")
        want = 0
        for line in txt.splitlines():
            if line.startswith("size "):
                want = int(line.split()[1])
        url = MEDIA + rel
        print(f"-> {rel} (expect {want/1e6:.1f} MB)", flush=True)
        try:
            r = requests.get(url, proxies=PROXIES, timeout=300, stream=True)
            print("   http", r.status_code, r.headers.get("content-length"), flush=True)
            r.raise_for_status()
            tmp = p.with_suffix(p.suffix + ".part")
            with open(tmp, "wb") as fh:
                for chunk in r.iter_content(1 << 20):
                    fh.write(chunk)
            size = tmp.stat().st_size
            if want and size != want:
                print(f"   SIZE MISMATCH got {size} want {want}", flush=True)
                tmp.unlink()
                continue
            tmp.replace(p)
            got += 1
            print(f"   ok {size/1e6:.2f} MB", flush=True)
        except Exception as e:  # noqa: BLE001
            print("   FAIL", e, flush=True)
    print(f"fetched {got} files")
    return 0 if got else 1


if __name__ == "__main__":
    sys.exit(main())