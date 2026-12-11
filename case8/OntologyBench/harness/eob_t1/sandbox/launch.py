"""Sandbox launcher: apply the isolation in this process, then exec the target command.

Usage:  python -I launch.py <config.json> -- <command> [args...]

Stdlib only (it runs before any project code and may run under a bare interpreter). Backends:

- landlock  Linux with Landlock ABI >= 3: filesystem rules by Landlock; network denied by seccomp
            (network=deny) or, with ABI >= 4, TCP connect restricted to the local LLM proxy port (network=llm_only).
- userns    Linux without Landlock but with unprivileged user namespaces (e.g. a k8s pod): new user, mount and
            network namespaces; a fresh root built from read-only binds of read_roots and read-write binds of
            write_roots; an empty network namespace (deny) or one whose only way out is a forwarder to the host
            proxy's Unix socket (llm_only).
- posixuser Linux without either: run as a dedicated unprivileged user (file access by POSIX permissions set up
            by `eob-t1 sandbox-setup-user`) plus seccomp denying sockets. Weakest; network=llm_only unsupported.
- seatbelt  macOS: handled by the caller (sandbox-exec wraps this launcher); this launcher only execs.

A failed restriction exits 125 before the target runs.
"""
from __future__ import annotations

import ctypes
import errno
import json
import os
import socket
import sys
import threading
from pathlib import Path

LIBC = ctypes.CDLL(None, use_errno=True) if sys.platform == "linux" else None

# ---------------------------------------------------------------- seccomp ----

NET_SYSCALLS = ["socket", "socketpair", "connect", "bind", "listen", "accept", "accept4", "sendto", "sendmsg",
                "sendmmsg", "recvfrom", "recvmsg", "recvmmsg"]
ESCAPE_SYSCALLS = ["ptrace", "process_vm_readv", "process_vm_writev", "open_by_handle_at", "mount", "umount2",
                   "pivot_root", "setns", "unshare", "bpf", "userfaultfd", "io_uring_setup", "kexec_load"]


def seccomp_deny(names: list[str]) -> None:
    lib = ctypes.CDLL("libseccomp.so.2", use_errno=True)
    lib.seccomp_init.argtypes = [ctypes.c_uint32]
    lib.seccomp_init.restype = ctypes.c_void_p
    lib.seccomp_syscall_resolve_name.argtypes = [ctypes.c_char_p]
    lib.seccomp_syscall_resolve_name.restype = ctypes.c_int
    lib.seccomp_rule_add.argtypes = [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_int, ctypes.c_uint]
    lib.seccomp_load.argtypes = [ctypes.c_void_p]
    lib.seccomp_release.argtypes = [ctypes.c_void_p]
    context = lib.seccomp_init(0x7FFF0000)  # SCMP_ACT_ALLOW
    if not context:
        raise RuntimeError("seccomp_init failed")
    try:
        deny = 0x00050000 | errno.EPERM
        for name in names:
            number = lib.seccomp_syscall_resolve_name(name.encode())
            if number >= 0 and lib.seccomp_rule_add(context, deny, number, 0) != 0:
                raise RuntimeError(f"seccomp rule failed: {name}")
        if lib.seccomp_load(context) != 0:
            raise RuntimeError("seccomp_load failed")
    finally:
        lib.seccomp_release(context)


def no_new_privs() -> None:
    if LIBC.prctl(38, 1, 0, 0, 0) != 0:
        raise OSError(ctypes.get_errno(), "PR_SET_NO_NEW_PRIVS")

# --------------------------------------------------------------- landlock ----


def landlock_abi() -> int:
    if LIBC is None:
        return -1
    return LIBC.syscall(444, None, 0, 1)


def landlock(read_roots: list[str], write_roots: list[str], proxy_port: int | None, extra_ports=()) -> None:
    abi = landlock_abi()
    if abi < 3:
        raise RuntimeError(f"Landlock ABI >= 3 required, got {abi}")
    use_net = proxy_port is not None
    if use_net and abi < 4:
        raise RuntimeError("network=llm_only under landlock needs ABI >= 4 (TCP connect rules)")

    class Ruleset(ctypes.Structure):
        _fields_ = [("handled_access_fs", ctypes.c_uint64), ("handled_access_net", ctypes.c_uint64)]

    class PathRule(ctypes.Structure):
        _pack_ = 1
        _fields_ = [("allowed_access", ctypes.c_uint64), ("parent_fd", ctypes.c_int32)]

    class NetRule(ctypes.Structure):
        _pack_ = 1
        _fields_ = [("allowed_access", ctypes.c_uint64), ("port", ctypes.c_uint64)]

    all_fs = (1 << 15) - 1  # ABI 3: EXECUTE .. TRUNCATE
    read_fs = (1 << 0) | (1 << 2) | (1 << 3)  # EXECUTE, READ_FILE, READ_DIR
    file_only = (1 << 0) | (1 << 1) | (1 << 2) | (1 << 14)
    net_bits = (1 << 0) | (1 << 1)  # BIND_TCP, CONNECT_TCP
    ruleset = Ruleset(all_fs, net_bits if use_net else 0)
    size = ctypes.sizeof(Ruleset) if use_net else ctypes.sizeof(ctypes.c_uint64)
    fd = LIBC.syscall(444, ctypes.byref(ruleset), size, 0)
    if fd < 0:
        raise OSError(ctypes.get_errno(), "landlock_create_ruleset")
    try:
        for path, access in [(p, read_fs) for p in read_roots] + [(p, all_fs) for p in write_roots]:
            target = Path(path)
            if not target.exists():
                continue
            allowed = access if target.is_dir() else access & file_only
            parent = os.open(target, os.O_PATH | os.O_CLOEXEC)
            try:
                if LIBC.syscall(445, fd, 1, ctypes.byref(PathRule(allowed, parent)), 0) != 0:
                    raise OSError(ctypes.get_errno(), f"landlock_add_rule {path}")
            finally:
                os.close(parent)
        for port in ([proxy_port, *extra_ports] if use_net else []):
            if LIBC.syscall(445, fd, 2, ctypes.byref(NetRule(1 << 1, int(port))), 0) != 0:
                raise OSError(ctypes.get_errno(), "landlock_add_rule net")
        no_new_privs()
        if LIBC.syscall(446, fd, 0) != 0:
            raise OSError(ctypes.get_errno(), "landlock_restrict_self")
    finally:
        os.close(fd)

# ----------------------------------------------------------------- userns ----

CLONE_NEWNS, CLONE_NEWUSER, CLONE_NEWNET = 0x00020000, 0x10000000, 0x40000000
MS_RDONLY, MS_NOSUID, MS_NODEV, MS_REMOUNT, MS_BIND, MS_REC, MS_PRIVATE = 1, 2, 4, 32, 4096, 16384, 1 << 18


def _mount(source: str | None, target: str, fstype: str | None, flags: int, data: str | None = None) -> None:
    enc = lambda s: s.encode() if s is not None else None  # noqa: E731
    if LIBC.mount(enc(source), enc(target), enc(fstype), ctypes.c_ulong(flags), enc(data)) != 0:
        raise OSError(ctypes.get_errno(), f"mount {source} -> {target}")


def _bind(source: str, root: str, read_only: bool) -> None:
    src = Path(os.path.abspath(source))
    if not src.exists():
        return
    dest = Path(root + str(src))
    if not dest.exists():  # never create anything inside an already bound host tree
        if src.is_dir():
            dest.mkdir(parents=True)
        else:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.touch()
    _mount(str(src.resolve()), str(dest), None, MS_BIND | MS_REC)
    if read_only:
        # A remount inside a user namespace must keep the locked flags of the original mount.
        st = os.statvfs(str(dest))
        locked = (st.f_flag & (MS_NOSUID | MS_NODEV | 8)) | MS_NOSUID  # 8 = MS_NOEXEC / ST_NOEXEC
        try:
            _mount(None, str(dest), None, MS_REMOUNT | MS_BIND | MS_RDONLY | locked)
        except OSError:
            _mount(None, str(dest), None, MS_REMOUNT | MS_BIND | MS_RDONLY | locked | MS_NODEV)


def _plan(read_roots: list[str], write_roots: list[str]) -> list[tuple[str, bool]]:
    """Binds in parent-first order; read roots inside another read root are already visible and skipped."""
    items = [(os.path.abspath(p), True) for p in read_roots] + [(os.path.abspath(p), False) for p in write_roots]
    items.sort(key=lambda item: (item[0].count("/"), item[0]))
    plan: list[tuple[str, bool]] = []
    for path, ro in items:
        covered = [(p, r) for p, r in plan if path == p or path.startswith(p.rstrip("/") + "/")]
        if ro and covered:
            continue
        if any(p == path for p, _ in plan):
            continue
        plan.append((path, ro))
    return plan


def _interface_up(name: str = "lo") -> None:
    import fcntl
    import struct
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        ifreq = struct.pack("16sH14s", name.encode(), 0, b"")
        flags = struct.unpack("16sH14s", fcntl.ioctl(sock, 0x8913, ifreq))[1]  # SIOCGIFFLAGS
        fcntl.ioctl(sock, 0x8914, struct.pack("16sH14s", name.encode(), flags | 1, b""))  # SIOCSIFFLAGS IFF_UP
    finally:
        sock.close()


def _forward(port: int, unix_path: str) -> None:
    """Inside the empty network namespace: 127.0.0.1:port -> the host proxy's Unix socket."""
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(("127.0.0.1", port))
    server.listen(64)

    def pipe(a: socket.socket, b: socket.socket) -> None:
        try:
            while data := a.recv(65536):
                b.sendall(data)
        except OSError:
            pass
        finally:
            for s in (a, b):
                try:
                    s.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass

    def serve() -> None:
        while True:
            client, _ = server.accept()
            upstream = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            upstream.connect(unix_path)
            threading.Thread(target=pipe, args=(client, upstream), daemon=True).start()
            threading.Thread(target=pipe, args=(upstream, client), daemon=True).start()

    serve()


def userns(read_roots: list[str], write_roots: list[str], cwd: str, proxy: dict | None) -> None:
    uid, gid = os.getuid(), os.getgid()
    if LIBC.unshare(CLONE_NEWUSER | CLONE_NEWNS | CLONE_NEWNET) != 0:
        raise OSError(ctypes.get_errno(), "unshare(user|mount|net)")
    Path("/proc/self/setgroups").write_text("deny")
    Path("/proc/self/uid_map").write_text(f"{uid} {uid} 1")
    Path("/proc/self/gid_map").write_text(f"{gid} {gid} 1")
    _mount(None, "/", None, MS_REC | MS_PRIVATE)
    root = "/tmp/.eob-sandbox-root"  # mounts are private to this namespace; the empty dir is shared
    os.makedirs(root, exist_ok=True)
    _mount("tmpfs", root, "tmpfs", MS_NOSUID | MS_NODEV, "mode=755")
    for path, read_only in _plan(read_roots, write_roots):
        _bind(path, root, read_only=read_only)
    for node in ("/dev/null", "/dev/zero", "/dev/urandom", "/dev/random"):
        _bind(node, root, read_only=False)
    os.makedirs(root + "/tmp", exist_ok=True)
    os.chmod(root + "/tmp", 0o1777)
    unix_path = None
    if proxy:
        unix_path = "/.eob-proxy.sock"
        Path(root + unix_path).touch()
        _mount(proxy["unix"], root + unix_path, None, MS_BIND)
    os.chroot(root)
    os.chdir(cwd if Path(cwd).is_dir() else "/")
    if proxy:
        _interface_up("lo")
        if os.fork() == 0:  # forwarder child: lives in the namespace, killed when the target exits
            LIBC.prctl(1, 9, 0, 0, 0)  # PR_SET_PDEATHSIG = SIGKILL
            _forward(int(proxy["port"]), unix_path)
            os._exit(0)
    no_new_privs()
    seccomp_deny(ESCAPE_SYSCALLS)

# -------------------------------------------------------------- posixuser ----


def posixuser(user: str) -> None:
    import pwd
    entry = pwd.getpwnam(user)
    os.setgroups([])
    os.setgid(entry.pw_gid)
    os.setuid(entry.pw_uid)
    no_new_privs()
    seccomp_deny(NET_SYSCALLS + ESCAPE_SYSCALLS)

# ------------------------------------------------------------------- main ----


def main() -> None:
    if "--" not in sys.argv:
        raise SystemExit("usage: launch.py <config.json> -- <command> ...")
    split = sys.argv.index("--")
    config = json.loads(Path(sys.argv[1]).read_text())
    command = sys.argv[split + 1:]
    backend, network = config["backend"], config.get("network", "deny")
    reads, writes = config["read_roots"], config["write_roots"]
    proxy = config.get("proxy") if network == "llm_only" else None
    try:
        if backend == "landlock":
            landlock(reads, writes, int(proxy["port"]) if proxy else None, config.get("local_ports", []))
            seccomp_deny((NET_SYSCALLS if network == "deny" else []) + ESCAPE_SYSCALLS)
        elif backend == "userns":
            userns(reads, writes, config.get("cwd", os.getcwd()), proxy)
        elif backend == "posixuser":
            if network != "deny":
                raise RuntimeError("posixuser backend supports network=deny only")
            posixuser(config["user"])
        elif backend == "seatbelt":
            pass  # applied by sandbox-exec around this process
        elif backend == "none":
            pass
        else:
            raise RuntimeError(f"unknown backend {backend}")
    except BaseException as error:  # noqa: BLE001
        print(f"SANDBOX_SETUP_FAILED: {type(error).__name__}: {error}", file=sys.stderr)
        raise SystemExit(125)
    env = config.get("env")
    if env is not None:
        os.execvpe(command[0], command, env)
    os.execvp(command[0], command)


if __name__ == "__main__":
    main()
