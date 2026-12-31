"""Redact API keys and account tokens that leaked into the run traces.

During the M-tier run some shell commands printed `~/.dsh/.credentials.yaml`
(and the case's own `_secrets/*.key`) into tool output, so the raw event
streams, the normalised logs and the rendered reports contain live secrets.
GitHub's secret scanning refuses the push; more importantly they must not be
published.

Usage:
  python sanitize_secrets.py --root .            # dry run: only report counts
  python sanitize_secrets.py --root . --apply    # rewrite files in place
"""
from __future__ import annotations

import argparse
import os
import re

MARK = "***REDACTED***"

# Ordered: most specific first.  The minimum lengths are deliberately low so
# that truncated prints (`sk-sp-***REDACTED***`, `sk-dc7d5e85c`) are caught too —
# the agent often printed only a prefix of the key it had just read.
PATTERNS = [
    (re.compile(r"sk-sp-[A-Za-z0-9._\-]{8,}"), "sk-sp-" + MARK),
    (re.compile(r"oc_sk_[A-Za-z0-9_]{8,}"), "oc_sk_" + MARK),
    (re.compile(r"user_[A-Za-z0-9]{10,}"), "user_" + MARK),
    (re.compile(r"gho_[A-Za-z0-9]{8,}"), "gho_" + MARK),
    (re.compile(r"ms-[0-9a-f]{8}-[0-9a-f\-]{12,}"), "ms-" + MARK),
    (re.compile(r"ark-[0-9a-f]{8}-[0-9a-f\-]{12,}"), "ark-" + MARK),
    (re.compile(r"sk-[A-Za-z0-9]{12,}"), "sk-" + MARK),
    (re.compile(r"(secret|token): [A-Za-z0-9_\-]{28,}"), r"\1: " + MARK),
    (re.compile(r"\bS-[A-Za-z0-9]{20,}"), "S-" + MARK),
    (re.compile(r"\b[A-Za-z0-9]{64}\b"), MARK),
]

TEXT_EXT = {".json", ".jsonl", ".md", ".txt", ".py", ".yml", ".yaml", ".ps1", ".log", ".csv"}
SKIP_DIRS = {"work", "dsh_home", "_secrets", "__pycache__", ".git"}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    changed = 0
    hits = 0
    for base, dirs, files in os.walk(args.root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            ext = os.path.splitext(name)[1].lower()
            if ext not in TEXT_EXT:
                continue
            path = os.path.join(base, name)
            try:
                if os.path.getsize(path) > 20 * 1024 * 1024:
                    continue
                text = open(path, encoding="utf-8", errors="replace").read()
            except OSError:
                continue
            new = text
            n = 0
            for pat, repl in PATTERNS:
                new, k = pat.subn(repl, new)
                n += k
            if n:
                hits += n
                changed += 1
                print(f"{'REDACT' if args.apply else 'WOULD'} {n:4d}  {os.path.relpath(path, args.root)}")
                if args.apply:
                    with open(path, "w", encoding="utf-8", newline="") as f:
                        f.write(new)
    print(f"\nfiles={changed} replacements={hits} applied={args.apply}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
