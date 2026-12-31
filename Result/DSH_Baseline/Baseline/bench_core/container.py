"""Run one DSH task inside a throw-away Docker container.

Only the prepared task workspace is visible to the process inside the container
(mounted at /workspace). DSH's isolated home, patch, and session files live only
in the container's writable layer; after the process ends they are copied to the
host run directory for the normal outcome/conversation post-processing. The
container is then force-removed in a finally block. The shared image is built
once and reused; gold data, the host filesystem, and the host credential store
are never mounted.
"""
from __future__ import annotations

import json
import secrets
import shutil
import subprocess
import time
from pathlib import Path
from typing import Any

IMAGE = "dsh-bench-sandbox:0.3.0-rc.2"
LABEL = ("bench.kind", "dsh-bench-sandbox")
RELAY_LABEL = ("bench.kind", "dsh-bench-relay")
NET_LABEL = ("bench.kind", "dsh-bench-net")
RELAY_ALIAS = "bench-relay"
RELAY_SIDECAR_PORT = 8080
RELAY_SIDECAR_SCRIPT = Path(__file__).resolve().parent / "relay_sidecar.py"
DOCKERFILE = Path(__file__).resolve().parent / "dockerfiles" / "sandbox.Dockerfile"
DSH_NPM_PACKAGE = "@deepseek-ai/dsh@0.3.0-rc.2"
SESSIONS_SRC = "/dsh/home/sessions"


def _run(args: list[str], *, env: dict[str, str] | None = None, timeout: float | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(args, env=env, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=timeout)


def ensure_image(env: dict[str, str] | None = None) -> None:
    """Build the shared sandbox image on first use (immutable after that)."""
    p = _run(["docker", "image", "inspect", IMAGE], env=env)
    if p.returncode == 0:
        return
    build = subprocess.run(["docker", "build", "--tag", IMAGE, "--file", str(DOCKERFILE),
                            str(DOCKERFILE.parent)], capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
    if build.returncode != 0:
        raise RuntimeError("building sandbox image failed: " + (build.stderr or build.stdout)[-1500:])


def cleanup_stale(env: dict[str, str] | None = None) -> None:
    """Remove our labelled containers left in a stopped state by a crashed run."""
    for status in ("created", "exited", "dead"):
        for label in (LABEL, RELAY_LABEL):
            p = _run(["docker", "ps", "-aq", "--filter", f"label={label[0]}={label[1]}", "--filter", f"status={status}"], env=env)
            if p.returncode != 0:
                return
            for cid in p.stdout.split():
                _run(["docker", "rm", "-f", cid], env=env, timeout=30)


def _safe_workspace_rel(rel: str) -> str:
    """Validate an adapter-owned writable path below /workspace."""
    p = str(rel).replace("\\", "/").strip("/")
    if not p or p in (".", "..") or any(part in ("", ".", "..") for part in p.split("/")):
        raise ValueError(f"invalid sandbox writable path: {rel!r}")
    return p


def create_args(name: str, workdir: Path | str, prompt: str, provider: Any,
                *, network: str | None = None, sandbox: Any = None,
                patch_path: Path | str | None = None,
                home_dir: Path | str | None = None) -> list[str]:
    """The ``docker create`` argv for one task (pure, testable).

    Exactly one host bind mount: the prepared task ``work`` directory, at
    ``/workspace``. Host paths of home/logs/artifacts/credentials/gold never occur.
    Only the provider's single API-key variable is passed into the container (by
    name; Docker copies its value from this client process's environment), never
    the value in the argv.
    """
    work = str(Path(workdir).resolve())
    args = [
        "docker", "create", "--name", name,
        "--label", f"{LABEL[0]}={LABEL[1]}",
    ]
    if sandbox is not None:
        # Local-file sandbox: read-only task inputs with narrowly mounted
        # writable outputs, a scratch tmpfs, a read-only root, and explicit
        # mounts for the DSH home and config.
        ro = ",readonly" if getattr(sandbox, "input_readonly", True) else ""
        args += ["--mount", f"type=bind,source={work},target=/workspace{ro}"]
        for raw in getattr(sandbox, "writable_paths", ()) or ():
            rel = _safe_workspace_rel(raw)
            src = str((Path(work) / rel).resolve())
            args += ["--mount", f"type=bind,source={src},target=/workspace/{rel}"]
        if getattr(sandbox, "root_readonly", False):
            args.append("--read-only")
        if getattr(sandbox, "scratch_size", None):
            size = str(sandbox.scratch_size)
            args += ["--tmpfs", f"/tmp:rw,nosuid,nodev,size={size},mode=1777"]
        if patch_path is None or home_dir is None:
            raise ValueError("sandbox create_args requires patch_path and home_dir")
        args += ["--mount", f"type=bind,source={str(Path(patch_path).resolve())},target=/dsh/artifacts/patch.yml,readonly"]
        if getattr(sandbox, "home_mount", "tmpfs") == "bind":
            if home_dir is None:
                raise ValueError("bind home_mount requires home_dir")
            args += ["--mount", f"type=bind,source={str(Path(home_dir).resolve())},target=/dsh/home"]
        else:
            # DSH secures its home with chmod(0700); Windows bind mounts reject
            # chmod (EPERM, which broke read_image).  A Linux tmpfs owned by the
            # container user supports chmod and is still host-isolated; durable
            # session logs are selectively copied out before container removal.
            uid, gid = "1000", "1000"
            user = getattr(sandbox, "user", None)
            if user:
                parts = str(user).split(":", 1)
                uid = parts[0] or uid
                gid = parts[1] if len(parts) > 1 and parts[1] else (uid if uid.isdigit() else gid)
            hsize = getattr(sandbox, "home_size", "512m") or "512m"
            args += ["--tmpfs", f"/dsh/home:rw,nosuid,nodev,size={hsize},uid={uid},gid={gid},mode=0700"]
            # Only durable session logs need to survive container removal.
            # Keep them on the host via a narrow nested bind; all other DSH
            # home state stays in the chmod-able tmpfs.  This avoids both the
            # Windows chmod EPERM (which broke read_image) and loss of tmpfs
            # contents on container stop.
            args += ["--mount", f"type=bind,source={str((Path(home_dir) / 'sessions').resolve())},target=/dsh/home/sessions"]
        if getattr(sandbox, "no_new_privileges", False):
            args += ["--security-opt", "no-new-privileges:true"]
        if getattr(sandbox, "cap_drop_all", False):
            args += ["--cap-drop", "ALL"]
        if getattr(sandbox, "user", None):
            args += ["--user", str(sandbox.user)]
        if getattr(sandbox, "pids_limit", None):
            args += ["--pids-limit", str(int(sandbox.pids_limit))]
        if getattr(sandbox, "memory", None):
            args += ["--memory", str(sandbox.memory)]
        if getattr(sandbox, "cpus", None):
            args += ["--cpus", str(sandbox.cpus)]
    else:
        args += ["--mount", f"type=bind,source={work},target=/workspace"]
    args += [
        "--workdir", "/workspace",
        "--env", "DSH_HOME=/dsh/home",
        "--env", "DSH_TELEMETRY_MODE=DISABLED",
        "--env", "NO_COLOR=1",
        "--env", provider.api_key_env,
        "--env", f"BENCH_PROVIDER={provider.provider}",
    ]
    if sandbox is not None:
        # HOME/XDG on the writable tmpfs keep Node/Python caches off the
        # read-only root and out of the session-log bind mount.
        args += [
            "--env", "HOME=/tmp",
            "--env", "TMPDIR=/tmp",
            "--env", "XDG_CACHE_HOME=/tmp/.cache",
            "--env", "XDG_CONFIG_HOME=/tmp/.config",
            "--env", "PYTHONDONTWRITEBYTECODE=1",
            # DSH's native-addon loader copies its .node binding through a
            # tmpdir cache; loading the read-only packaged binding directly
            # avoids that cache (which is unreliable on a tmpfs under Docker).
            "--env", "NARB_DISABLE_NATIVE_CACHE=1",
        ]
    if network:
        args += ["--network", network]
    args += [
        IMAGE,
        "dsh", "--profile", "headless", "--patch", "/dsh/artifacts/patch.yml", "--json", prompt,
    ]
    return args


def create_internal_network(env: dict[str, str] | None = None) -> str:
    """Create a per-run internal Docker network (no public egress)."""
    network = "dsh-net-" + secrets.token_hex(5)
    p = _run(["docker", "network", "create", "--internal", "--label", f"{NET_LABEL[0]}={NET_LABEL[1]}", network],
             env=env, timeout=30)
    if p.returncode != 0:
        raise RuntimeError("creating isolated network failed: " + (p.stderr or p.stdout)[-800:])
    return network


def start_relay_sidecar(network: str, relay_port: int, env: dict[str, str] | None = None) -> str:
    """Start the per-run TCP sidecar and attach it to ``network`` as bench-relay.

    The sidecar runs on the default bridge (so it can reach the host relay via
    host.docker.internal) and is joined to the internal agent network under the
    alias ``bench-relay``. It carries no provider key; the host-side ModelRelay
    still authorizes the per-run token and substitutes the key.
    """
    name = "dsh-relay-" + secrets.token_hex(5)
    args = [
        "docker", "run", "-d", "--name", name,
        "--label", f"{RELAY_LABEL[0]}={RELAY_LABEL[1]}",
        "--network", "bridge",
        "--add-host", "host.docker.internal:host-gateway",
        "--entrypoint", "python3",
        "--mount", f"type=bind,source={RELAY_SIDECAR_SCRIPT},target=/relay_sidecar.py,readonly",
        IMAGE, "/relay_sidecar.py", str(RELAY_SIDECAR_PORT), "host.docker.internal", str(int(relay_port)),
    ]
    p = _run(args, env=env, timeout=60)
    if p.returncode != 0:
        raise RuntimeError("starting relay sidecar failed: " + (p.stderr or p.stdout)[-800:])
    try:
        c = _run(["docker", "network", "connect", "--alias", RELAY_ALIAS, network, name], env=env, timeout=30)
        if c.returncode != 0:
            raise RuntimeError("attaching relay sidecar to isolated network failed: " + (c.stderr or c.stdout)[-800:])
        # Wait until the sidecar listener accepts TCP connections.
        probe = (
            "import socket,sys; s=socket.create_connection(('127.0.0.1',"
            + str(RELAY_SIDECAR_PORT) + "),1); s.close()"
        )
        last = ""
        for _ in range(40):
            q = _run(["docker", "exec", name, "python3", "-c", probe], env=env, timeout=10)
            if q.returncode == 0:
                return name
            last = (q.stderr or q.stdout)[-300:]
            time.sleep(0.25)
        logs = _run(["docker", "logs", name], env=env, timeout=15)
        raise RuntimeError("relay sidecar did not start listening: " + ((logs.stderr or "") + (logs.stdout or "") + last)[-1000:])
    except Exception:
        _run(["docker", "rm", "-f", name], env=env, timeout=30)
        raise


def stop_relay_sidecar(name: str, env: dict[str, str] | None = None) -> None:
    _run(["docker", "rm", "-f", name], env=env, timeout=30)


def _capture_sessions(name: str, paths: Any, env: dict[str, str] | None = None) -> dict[str, Any]:
    """Copy ONLY the durable session logs (per-turn I/O) out of the container.

    ``/dsh/home/attachments`` (potentially gigabytes of image copies) and other
    caches are deliberately skipped: grading reads answers from the host-mounted
    work dir, final text from events.jsonl, and per-turn input/output plus usage
    from ``home/sessions``. Each attempt has its own short timeout; partial
    output is discarded before a retry.
    """
    home = Path(paths.home)
    dest = home / "sessions"
    record: dict[str, Any] = {"sessions": "failed", "source": SESSIONS_SRC, "attempts": []}
    for attempt in range(1, 4):
        try:
            if dest.exists():
                shutil.rmtree(dest, ignore_errors=True)
            cp = _run(["docker", "cp", f"{name}:{SESSIONS_SRC}", str(home)], env=env, timeout=60)
            attempt_rec: dict[str, Any] = {"n": attempt, "returncode": cp.returncode}
            if cp.returncode == 0:
                record["sessions"] = "ok"
                record["attempts"].append(attempt_rec)
                return record
            attempt_rec["error"] = ((cp.stderr or "") + (cp.stdout or ""))[-600:]
            record["attempts"].append(attempt_rec)
        except subprocess.TimeoutExpired:
            record["attempts"].append({"n": attempt, "error": "docker cp sessions timed out after 60s"})
        except Exception as exc:  # noqa: BLE001
            record["attempts"].append({"n": attempt, "error": f"{type(exc).__name__}: {exc}"})
        if attempt < 3:
            time.sleep(0.5 * attempt)
    return record


def run_container(paths: Any, workdir: Path | str, patch_path: Path, prompt: str, timeout: float,
                  provider: Any, env: dict[str, str] | None = None, *,
                  isolated_network: bool = False, relay: Any = None,
                  sandbox: Any = None) -> tuple[int | None, bool]:
    """Create/start one container, wait, copy evidence out, and always remove it.

    When ``isolated_network`` is true, the agent container is attached only to a
    fresh ``--internal`` Docker network; a per-run TCP sidecar exposes the host
    model relay to that network under the alias ``bench-relay``. The sidecar is
    attached to the default bridge and forwards only to the host relay port.
    """
    # 2026-12-24: do NOT call cleanup_stale(env) from the per-run hot path.
    # It removes status=created containers (another concurrent run can be between
    # docker create and start) and exited containers during its owner's docker cp;
    # three concurrent case7 shards hit exactly that race at startup
    # ("dsh exited with code 1" / "container ... is marked for removal").
    # Leftover containers are cleaned explicitly when no run is active instead.
    # (The function stays for that manual/offline use.)
    ensure_image(env)
    name = "dsh-bench-" + secrets.token_hex(5)
    created = False
    code: int | None = None
    timed_out = False
    network: str | None = None
    sidecar: str | None = None
    try:
        if isolated_network:
            if relay is None:
                raise RuntimeError("isolated container network requires the host model relay")
            network = create_internal_network(env)
        if sandbox is not None:
            # Adapters normally create these before spec(), but a directly
            # constructed TaskSpec must not fail because an empty whitelist
            # directory is missing. Never create paths outside /workspace.
            for raw in getattr(sandbox, "writable_paths", ()) or ():
                rel = _safe_workspace_rel(raw)
                (Path(workdir) / rel).mkdir(parents=True, exist_ok=True)
            if getattr(sandbox, "home_mount", "tmpfs") != "bind":
                (Path(paths.home) / "sessions").mkdir(parents=True, exist_ok=True)
        c = _run(create_args(name, workdir, prompt, provider, network=network, sandbox=sandbox,
                              patch_path=patch_path, home_dir=getattr(paths, "home", None)),
                 env=env, timeout=60)
        if c.returncode != 0:
            raise RuntimeError("docker create failed: " + (c.stderr or c.stdout)[-1200:])
        created = True
        if sandbox is None:
            cp = _run(["docker", "cp", str(patch_path), f"{name}:/dsh/artifacts/patch.yml"], env=env, timeout=60)
            if cp.returncode != 0:
                raise RuntimeError("docker cp patch failed: " + (cp.stderr or cp.stdout)[-800:])
        if isolated_network:
            sidecar = start_relay_sidecar(network, relay.port, env=env)
        with open(paths.logs / "events.jsonl", "w", encoding="utf-8") as evf, \
                open(paths.logs / "stderr.log", "w", encoding="utf-8") as erf:
            proc = subprocess.Popen(["docker", "start", "-a", name], env=env, stdout=evf, stderr=erf)
            try:
                code = proc.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                timed_out = True
                # Ask DSH to flush its durable session logs first; Docker stops
                # the process if it does not exit within 10 seconds.
                stop = _run(["docker", "stop", "--time", "10", name], env=env, timeout=20)
                try:
                    proc.wait(timeout=15)
                except subprocess.TimeoutExpired:
                    _run(["docker", "kill", name], env=env, timeout=30)
                    try:
                        proc.wait(timeout=10)
                    except Exception:
                        pass
                code = proc.returncode
        # Copy only the durable session logs (the question/answer deliverables
        # are already on host: answers in the mounted work dir, events.jsonl
        # captured from stdout). Never pull home/attachments or other caches.
        if created:
            if sandbox is not None:
                # Durable logs are already on the host (either a full home
                # bind or the nested sessions bind under tmpfs home); never
                # use docker cp or copy home/attachments.
                htransport = ("bind" if getattr(sandbox, "home_mount", "tmpfs") == "bind"
                              else "bind-sessions-tmpfs-home")
                evidence = {
                    "sessions": "ok",
                    "source": SESSIONS_SRC,
                    "transport": htransport,
                    "host_path": str(getattr(paths, "home", "")),
                    "attempts": [],
                    "sessions_dir_observed": (Path(paths.home) / "sessions").is_dir()
                    if getattr(paths, "home", None) is not None else False,
                }
            else:
                evidence = _capture_sessions(name, paths, env=env)
            paths.evidence = evidence
            try:
                (paths.artifacts / "evidence_capture.json").write_text(
                    json.dumps(evidence, ensure_ascii=False, indent=1), encoding="utf-8")
            except Exception:
                pass
            if evidence["sessions"] != "ok":
                try:
                    (paths.logs / "container_cp_error.txt").write_text(
                        json.dumps(evidence, ensure_ascii=False, indent=1), encoding="utf-8")
                except Exception:
                    pass
        return code, timed_out
    finally:
        if created or _name_exists(name, env):
            _run(["docker", "rm", "-f", name], env=env, timeout=60)
        if sidecar:
            stop_relay_sidecar(sidecar, env=env)
        if network:
            _run(["docker", "network", "rm", network], env=env, timeout=30)


def _name_exists(name: str, env: dict[str, str] | None = None) -> bool:
    p = _run(["docker", "ps", "-aq", "--filter", f"name=^{name}$"], env=env, timeout=30)
    return bool(p.stdout.strip()) if p.returncode == 0 else False
