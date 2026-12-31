"""Stop only the DSH headless sessions that belong to this case.

Never use `Get-Process node | Stop-Process`: the DSH web host is also a node
process (`node ... bin.ts web`), and killing it makes pnpm print
`[ELIFECYCLE] Command failed with exit code 4294967295.` and takes the whole
GUI session down with it.

Usage:
  python stop_sessions.py            # list what would be killed
  python stop_sessions.py --kill     # actually kill it
"""
from __future__ import annotations

import argparse
import subprocess


def headless_pids(workspace: str) -> list[tuple[int, str]]:
    ps = ("Get-CimInstance Win32_Process -Filter \"Name='node.exe'\" | "
          "Where-Object { $_.CommandLine -match 'headless' } | "
          "ForEach-Object { \"$($_.ProcessId)`t$($_.CommandLine)\" }")
    out = subprocess.run(["powershell", "-NoProfile", "-Command", ps],
                         capture_output=True, text=True).stdout
    found = []
    for line in out.splitlines():
        if not line.strip():
            continue
        pid, _, cmd = line.partition("\t")
        if workspace.lower() in cmd.lower():
            found.append((int(pid), cmd))
    return found


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--workspace", default=r"D:\DSH\final_task_find_problem\case10")
    ap.add_argument("--kill", action="store_true")
    args = ap.parse_args()

    found = headless_pids(args.workspace)
    print(f"headless sessions for {args.workspace}: {len(found)}")
    for pid, cmd in found[:20]:
        print(f"  pid={pid} {cmd[:110]}")
    if args.kill:
        for pid, _ in found:
            subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True)
        print(f"killed {len(found)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())