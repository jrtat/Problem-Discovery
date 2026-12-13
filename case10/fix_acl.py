"""Give the current user full control on every SMMBench workspace.

DSH's sandbox provisions its per-run workspace grant with SetNamedSecurityInfoW,
which requires WRITE_DAC and WRITE_OWNER on the workspace directory itself. The
inherited entries on these folders do not include them, so every workspace gets
its own explicit allow ACE. Idempotent.
"""
from __future__ import annotations

import os
import subprocess
import sys

WORK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "work")


def main() -> int:
    user = f"{os.environ.get('USERDOMAIN')}\\{os.environ.get('USERNAME')}"
    dirs = sorted(d for d in os.listdir(WORK) if os.path.isdir(os.path.join(WORK, d)))
    print(f"workspaces: {len(dirs)}  user: {user}", flush=True)

    granted = failed = 0
    for name in dirs:
        path = os.path.join(WORK, name)
        r = subprocess.run(["icacls", path, "/grant", f"{user}:(OI)(CI)(F)"],
                           capture_output=True, text=True)
        if r.returncode == 0:
            granted += 1
        else:
            failed += 1
            print(f"FAIL {path}: {r.stdout.strip()} {r.stderr.strip()}", flush=True)

    for extra in (WORK, os.path.dirname(WORK)):
        subprocess.run(["icacls", extra, "/grant", f"{user}:(OI)(CI)(F)"],
                       capture_output=True, text=True)

    print(f"granted={granted} failed={failed}", flush=True)

    sample = os.path.join(WORK, dirs[0])
    out = subprocess.run(["icacls", sample], capture_output=True, text=True).stdout
    needle = f"{user}:(OI)(CI)(F)"
    if needle in out:
        print(f"VERIFY ok: {needle} present on {sample}", flush=True)
        return 0
    print(f"VERIFY failed: {needle} missing on {sample}", flush=True)
    print(out, flush=True)
    return 1


if __name__ == "__main__":
    sys.exit(main())