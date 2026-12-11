"""Unified execution sandbox: declare read roots, write roots and a network policy; get a wrapped command.

    profile = Profile(read_roots=[lake], write_roots=[work], network="deny")
    argv = wrap(["python", "agent_code.py"], profile, workdir)

Backends are chosen per host (see `detect_backend`): landlock (Linux, ABI >= 3), seatbelt (macOS sandbox-exec),
userns (Linux without Landlock, unprivileged user namespaces allowed), posixuser (Linux fallback, dedicated user).
network: "deny" (no sockets / empty netns / seatbelt deny), "llm_only" (only an allowlisting HTTP CONNECT proxy
started by the host is reachable; clients get HTTPS_PROXY), "allow" (no network restriction; for tests).
"""
from __future__ import annotations

import json
import mimetypes
import os
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

LAUNCH = Path(__file__).with_name("launch.py")


@dataclass
class Profile:
    read_roots: list[str]
    write_roots: list[str]
    network: str = "deny"  # deny | llm_only | allow
    proxy_port: int | None = None  # llm_only: TCP port of the host proxy (landlock / seatbelt)
    proxy_unix: str | None = None  # llm_only: Unix socket of the host proxy (userns)
    cwd: str | None = None
    env: dict | None = None
    runtime: bool = True  # add the OS and interpreter trees to read_roots
    local_ports: list[int] = field(default_factory=list)  # llm_only: extra 127.0.0.1 TCP ports (e.g. local Postgres)
    extra: dict = field(default_factory=dict)


def python_roots(executable: str | None = None) -> list[str]:
    exe = Path(executable or sys.executable)
    roots = [sys.prefix, sys.base_prefix, str(exe.parent.parent)]
    hop = exe
    for _ in range(8):
        roots.append(str(hop.parent.parent))
        if not hop.is_symlink():
            break
        hop = hop.parent / os.readlink(hop)
    roots.append(str(exe.resolve().parent.parent))
    return list(dict.fromkeys(roots))


def runtime_roots() -> list[str]:
    if sys.platform == "darwin":
        base = ["/usr", "/bin", "/System", "/private/etc", "/etc", "/private/var/db/timezone",
                "/Library/Apple", "/private/var/db/dyld"]
    else:
        base = ["/usr", "/lib", "/lib64", "/bin", "/sbin", "/etc/ld.so.cache", "/etc/localtime", "/etc/ssl",
                "/etc/pki", "/etc/ca-certificates", "/etc/alternatives", "/etc/passwd", "/etc/group", "/etc/hosts",
                "/etc/resolv.conf", "/etc/nsswitch.conf"]
    base += [p for p in mimetypes.knownfiles if os.path.exists(p)]
    return [p for p in dict.fromkeys(base + python_roots()) if os.path.exists(p)]


def landlock_abi() -> int:
    if sys.platform != "linux":
        return -1
    import ctypes
    return ctypes.CDLL(None, use_errno=True).syscall(444, None, 0, 1)


def _userns_works() -> bool:
    with tempfile.TemporaryDirectory() as tmp:
        config = Path(tmp) / "c.json"
        config.write_text(json.dumps({"backend": "userns", "read_roots": runtime_roots(), "write_roots": [],
                                      "network": "deny", "cwd": "/"}))
        result = subprocess.run([sys.executable, "-I", str(LAUNCH), str(config), "--", sys.executable, "-c", "0"],
                                capture_output=True, timeout=30)
        return result.returncode == 0


def detect_backend(preferred: str | None = None) -> str:
    preferred = preferred or os.environ.get("EOB_SANDBOX_BACKEND")
    if preferred:
        return preferred
    if sys.platform == "darwin":
        return "seatbelt"
    if sys.platform == "linux":
        if landlock_abi() >= 3:
            return "landlock"
        if _userns_works():
            return "userns"
        return "posixuser"
    raise RuntimeError(f"no sandbox backend for {sys.platform}")


def _sbpl(profile: Profile, reads: list[str], writes: list[str]) -> str:
    def q(path: str) -> str:
        return json.dumps(os.path.realpath(path))
    lines = ["(version 1)", "(allow default)",
             '(deny file-read* (subpath "/"))',
             "(allow file-read-metadata)",  # path traversal; contents stay denied
             '(allow file-read* (literal "/"))',  # dyld needs to read the root directory itself
             '(allow file-read* (literal "/dev/null") (literal "/dev/urandom") (literal "/dev/random")'
             ' (literal "/dev/zero") (literal "/dev/dtracehelper") (literal "/dev/tty"))']
    lines += [f"(allow file-read* (subpath {q(p)}))" for p in reads + writes if p != "/System"]
    if "/System" in reads:
        # /System contains the firmlinked data volume (/System/Volumes/Data/Users/...): allow the OS, not the data.
        lines += ['(allow file-read* (subpath "/System"))', '(deny file-read* (subpath "/System/Volumes/Data"))']
        lines += [f'(allow file-read* (subpath {q("/System/Volumes/Data" + os.path.realpath(p))}))'
                  for p in reads + writes if p != "/System" and not os.path.realpath(p).startswith("/System")]
    lines += ['(deny file-write* (subpath "/"))',
              '(allow file-write* (literal "/dev/null") (literal "/dev/dtracehelper") (literal "/dev/tty"))']
    lines += [f"(allow file-write* (subpath {q(p)}))" for p in writes]
    if profile.network != "allow":
        lines.append("(deny network*)")
        if profile.network == "llm_only":
            for port in [profile.proxy_port, *profile.local_ports]:
                lines.append(f'(allow network-outbound (remote ip "localhost:{port}"))')
    return "\n".join(line for line in lines if line) + "\n"


def wrap(command: list[str], profile: Profile, workdir: str | Path, backend: str | None = None) -> list[str]:
    """The argv that runs `command` under `profile`. Writes its config into `workdir`."""
    backend = detect_backend(backend)
    workdir = Path(workdir)
    workdir.mkdir(parents=True, exist_ok=True)
    reads = list(dict.fromkeys((runtime_roots() if profile.runtime else []) + list(profile.read_roots)))
    reads.append(str(LAUNCH.parent))
    reads.append(str(workdir / "sandbox.json"))
    writes = list(dict.fromkeys(profile.write_roots))
    if sys.platform == "linux" and profile.runtime and backend in ("landlock", "posixuser"):
        reads += [p for p in ("/dev/urandom", "/dev/random", "/dev/zero") if os.path.exists(p)]
        # memory / CPU detection (DuckDB, numpy, Arrow): this process only, not other processes' /proc entries
        reads += [p for p in (f"/proc/{os.getpid()}", "/proc/self", "/proc/meminfo", "/proc/cpuinfo", "/proc/stat",
                              "/sys/fs/cgroup", "/sys/devices/system/cpu") if os.path.exists(p)]
        writes.append("/dev/null")  # userns binds these device nodes itself
    config = {"backend": backend, "read_roots": reads, "write_roots": writes, "network": profile.network,
              "cwd": profile.cwd or str(workdir), "env": profile.env, **profile.extra}
    if profile.network == "llm_only":
        config["proxy"] = {"port": profile.proxy_port, "unix": profile.proxy_unix}
        config["local_ports"] = list(profile.local_ports)
    path = workdir / "sandbox.json"
    path.write_text(json.dumps(config, indent=1))
    launcher = [sys.executable, "-I", str(LAUNCH), str(path), "--", *command]
    if backend == "seatbelt":
        sb = workdir / "sandbox.sb"
        sb.write_text(_sbpl(profile, reads, writes))
        return ["/usr/bin/sandbox-exec", "-f", str(sb), *launcher]
    if backend == "none":
        return list(command)
    return launcher


def isolation_strength(backend: str) -> str:
    return {
        "landlock": "kernel LSM (Landlock) path rules + seccomp; strong",
        "seatbelt": "macOS Seatbelt (sandbox-exec) path and network rules; strong; metadata (stat) stays visible",
        "userns": "user+mount+net namespaces, chroot into binds of allowed roots, no /proc; strong",
        "posixuser": "dedicated Unix user + POSIX permissions + seccomp; weaker (relies on permissions)",
        "none": "no isolation",
    }.get(backend, "unknown")


def which(name: str) -> str | None:
    return shutil.which(name)
