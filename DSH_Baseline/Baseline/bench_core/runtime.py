"""DSH runtime drivers: headless one-shot (``oneshot``) and persistent SDK turns.

Both drivers share the same overlay construction (``patches.render_task_patch``),
the same bridge lifecycle (``bridge.ToolBridge``), and the same normalised
outcome (``events.normalize_headless`` / ``events.normalize_sdk``).

Credentials are resolved in-process from the user's DSH credential store (or the
ambient environment) and injected into the child environment only. They are never
written into patch files, run logs, or result JSON.
"""
from __future__ import annotations
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any, Callable, Optional
# 作用见 contract.py

import json # 处理 JSON 数据
import os # 与操作系统交互，处理路径、环境变量、目录、文件等
import secrets # 生成密码学安全的随机数
import shutil # 高级文件操作，常用于复制、移动、删除目录
import subprocess # 启动和交互外部命令/子进程
import sys # 访问 Python 解释器相关信息和功能
import threading # 创建和管理线程，实现并发执行
import time # 时间相关功能，包括时间戳、睡眠、计时

from .bridge import ToolBridge
from .container import (IMAGE as CONTAINER_IMAGE, RELAY_ALIAS, RELAY_SIDECAR_PORT,
                        run_container)
from .conversation import export_conversation
from .contract import RunOutcome, TaskSpec
from .events import normalize_headless, normalize_sdk, sdk_final_text
from .patches import BRIDGE_PLUGIN, DEFAULT_PROVIDER, ProviderSpec, dump_patch, render_task_patch
from .sandbox import sandbox_system_note

DEFAULT_CLI_JS = Path(r"C:\JRTAT\Application\DSH\deepseek-harness\apps\cli\lib\bin.js")
# DSH 命令行（CLI）的编译后入口 JS 文件路径（用在 run_oneshot 的 headless 路线）

SDK_SRC = Path(r"C:\JRTAT\Application\DSH\deepseek-harness\python\sdk\src")
# DSH Python SDK 的源码根目录，之后会插进 sys.path（用在 SessionDriver 的 SDK 持久会话路线）

NODE = shutil.which("node") or "node"
# 用来执行上面那个 JS 的 Node 可执行文件路径（用于找到 Node）


# --------------------------------------------------------------------------- credentials

def credential_refs() -> dict[str, str]: # 读 DSH 的凭证文件中的 refs 字段，转成字典
    """Read ``refs`` from ``$DSH_HOME/.credentials.yaml`` (never logged)."""
  
    home = Path(os.environ.get("DSH_HOME") or (Path.home() / ".dsh"))
    p = home / ".credentials.yaml" # 找到 DSH 的凭证文件（$DSH_HOME/.credentials.yaml）
  
    if not p.exists():
        return {}
      
    try:
        import yaml

        doc = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
        # 一份 YAML 解析成 Python 对象（通常是 dict / list / str）
        refs = doc.get("refs") or {}
        # 取出 refs 段；没有或为 None 就用空 dict。
        return {str(k): str(v) for k, v in refs.items() if isinstance(v, str)}
        # 遍历 refs.items() 的每个 (k, v)，条件 isinstance(v, str) 只留值是字符串的项，
        # 再把键和值都 str(...) 一下组成新 dict。
    except Exception:
        return {}


def build_env(
    extra: dict[str, str] | None = None, # 额外补进子进程环境的键值对
    key_names: tuple[str, ...] | list[str] | None = None # 按名字去环境变量（凭证文件）里找的变量名清单
) -> dict[str, str]: # 造子进程的环境变量
    """Child environment: ambient minus proxies, plus only the key(s) the model route needs.

    Least privilege: the DSH process (and any shell tool it runs) must not inherit
    unrelated credentials from the user's credential store. ``key_names`` defaults
    to the single default provider key.
    """
    # Credential-shaped names (KEY/TOKEN/SECRET/PASSWORD) are copied only for the
    # single wanted provider variable; everything else needs the explicit allow-list.
    import re as _re

    _secretish = _re.compile(r"(KEY|TOKEN|SECRET|PASSWORD|CREDENTIAL)", _re.I)
   # 正则预编译成 Pattern 对象，后面反复 .search() 时不用重新解析。
  
    env = {k: v for k, v in os.environ.items()
           if not k.lower().endswith("_proxy") and not _secretish.search(k)}
    # os.environ.items() 的 (k, v) 逐项过一遍，只留下同时满足两个条件才留
    # 1. 以 _proxy 结尾（不区分大小写）
    # 2. 名字里不含那五个词之一（KEY|TOKEN|SECRET|PASSWORD|CREDENTIAL）
    
    refs = credential_refs() # 见上
  
    wanted = tuple(key_names) if key_names is not None else (DEFAULT_PROVIDER.api_key_env,)
    # 把 key_names 统一成 tuple 格式，如果是 None，则用 (DEFAULT_PROVIDER.api_key_env,)

    for k in wanted: # 把 os.environ.items() 和 凭证文件中的变量加入到 env 中
        val = os.environ.get(k) or refs.get(k) 
        if val:
            env[k] = val
    
    env["DSH_TELEMETRY_MODE"] = "DISABLED" # 关遥测
    env["NO_COLOR"] = "1" # 不要彩色输出
  
    if extra:
        env.update(extra) # 把本函数参数中的 extra 加入到 env 中

    return env


def apply_network_env(env: dict[str, str], provider: ProviderSpec) -> dict[str, str]:
    """Host-side DSH Node process only: honour the machine's local HTTP proxy.

    The ZenMux route is not reachable by a direct TCP connection from this
    machine; it is reachable through the user's Clash Verge mixed port. Node's
    built-in fetch ignores the Windows system proxy unless NODE_USE_ENV_PROXY is
    set, and this agent's shell does not export *_PROXY. Add those variables to
    the DSH child environment only for the ZenMux provider. Docker children use
    a host-side ModelRelay and do not get this environment.
    """
    if provider.provider != "zenmux":
        return env
    proxy = os.environ.get("BENCH_ZENMUX_PROXY", "http://127.0.0.1:7897")
    env = dict(env)
    env.update({
        "NODE_USE_ENV_PROXY": "1",
        "HTTP_PROXY": proxy,
        "HTTPS_PROXY": proxy,
        "NO_PROXY": "localhost,127.0.0.1,::1,host.docker.internal,10.66.4.145",
    })
    return env


def gateway_provider(provider: ProviderSpec) -> ProviderSpec:
    """Route a host-side model through the shared local ledger gateway.

    Opt-in is explicit via BENCH_RATE_GATEWAY (a loopback base URL ending /v1).
    The child receives only the loopback URL and a non-secret placeholder key.
    The gateway owns the real credential and enforces the shared rolling limits.
    When unset, previous model routing is unchanged.
    """
    url = os.environ.get("BENCH_RATE_GATEWAY", "").strip().rstrip("/")
    if not url or provider.provider == "deepseek-official":
        return provider
    return replace(provider, provider="gateway", base_url=url, api_key_env="BENCH_GATEWAY_LOCAL_KEY")


def node_argv( # 拼命令行参数列表
    cli_js: Path,  
    *args: str
) -> list[str]:
    return [NODE, str(cli_js), *args]


# --------------------------------------------------------------------------- workspace hygiene

def materialize_workspace(
    src: Path, # 源目录
    work: Path, # 目标目录
    entries: list[str] | None = None # 可选列表
) -> None: # 把源目录复制成 work 里的真实普通文件和目录（不保留链接），可以只复制顶层 entries 指定的项；
           # 如果 work 已存在，先把它整个删掉。
    """Copy read-only benchmark assets into ``work`` as real files (not links/junctions).

    Datasets on this machine carry Windows directory junctions back into their
    source checkout; copying with ``shutil.copytree(..., symlinks=False)`` alone
    still writes links when the source entries are reparse points. This helper
    copies file contents and creates ordinary directories, so the agent's
    workspace contains only the declared files and no path back to other data.
    ``entries`` limits the copy to named top-level entries of ``src``.
    """
    src, work = Path(src), Path(work) # 统一类型
  
    if work.exists(): # 如果 work 已经存在，先清空
        shutil.rmtree(work, ignore_errors=False)
    
    work.mkdir(parents=True) # 新建目标目录
  
    todo: list[tuple[Path, Path]] = [] # 准备一个「待处理 (源, 目标) 对」的列表，当栈用
  
    for name in (entries if entries is not None else [p.name for p in src.iterdir()]):
        todo.append((src / name, work / name))
    # 调用方给了 entries 就只用它（哪怕空列表）；否则用列表推导式取 src 下所有直接子项的名字
  
    while todo:
        s, d = todo.pop()
        if s.is_symlink():
            real = s.resolve()
            if real.is_dir():
                d.mkdir(parents=True, exist_ok=True)
                todo.extend((c, d / c.name) for c in real.iterdir())
            elif real.is_file():
                d.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(real, d)
            continue
        if s.is_dir():
            d.mkdir(parents=True, exist_ok=True)
            todo.extend((c, d / c.name) for c in s.iterdir())
        elif s.is_file():
            d.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(s, d)
    # 把 src 目录的内容真实地复制到 work 目录——一边遍历，一边在磁盘上建目录、复制文件。
    return None

def rmtree_force(path: Path) -> None: # 强制删除一个目录
    """Remove a run directory tree even if some files were made read-only."""
    import stat

    def onexc(func, p, exc):
        try:
            os.chmod(p, stat.S_IWRITE)
            func(p)
        except Exception:
            pass

    if Path(path).exists():
        shutil.rmtree(path, onexc=onexc)


# --------------------------------------------------------------------------- helpers

def _tail(path: Path, limit: int = 4000) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")[-limit:]
    except OSError:
        return ""


def _kill_tree(proc: subprocess.Popen) -> None:
    if proc.poll() is not None:
        return
    if os.name == "nt":
        try:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], capture_output=True, timeout=60)
        except Exception:
            pass
    else:
        try:
            proc.kill()
        except Exception:
            pass
    try:
        proc.wait(timeout=20)
    except Exception:
        pass


def _error_audit(policy: str, message: str) -> dict:
    """Well-formed non-clean audit record when the checker itself cannot run."""
    return {
        "schema_version": 1, "policy": policy, "audit_status": "error", "audit_clean": None,
        "audited_events": 0, "tool_calls": 0, "violations": [],
        "checks": {"audit_complete": False}, "error": message,
    }


def _audit_after_run(spec: TaskSpec, paths: Any) -> dict | None:
    """Run the deterministic post-hoc audit and write artifacts/audit.json.

    Audit never changes the score. Any checker exception or write failure is
    represented as error/unknown (audit_clean=None), never as clean.
    """
    profile = getattr(spec, "sandbox_profile", None)
    if profile is None or not getattr(profile, "audit", True):
        return None
    events_path = Path(paths.logs) / "events.jsonl"
    try:
        from .audit import audit_run
        result = audit_run(
            events_path, policy=profile.name,
            writable_paths=tuple(getattr(profile, "writable_paths", ()) or ()),
            allowed_tools=tuple(getattr(profile, "allowed_tools", ()) or ()),
            network_allowed=False, workspace="/workspace", scratch="/tmp",
        )
        if not isinstance(result, dict):
            raise TypeError("audit_run returned non-dict")
        result.setdefault("audit_status", "error")
        result.setdefault("audit_clean", None)
    except Exception as exc:  # checker failure must never look clean
        result = _error_audit(profile.name, f"audit_engine_error: {type(exc).__name__}: {exc}")
    target = Path(paths.artifacts) / "audit.json"
    try:
        tmp = target.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(target)
    except Exception as exc:
        result = _error_audit(profile.name, f"audit_write_error: {type(exc).__name__}: {exc}")
    return result


@dataclass
class RunPaths:
    root: Path
    work: Path
    home: Path
    logs: Path
    artifacts: Path


def make_run_paths(
    root: Path, 
    work: Path | None = None
) -> RunPaths:
    root = Path(root)
    paths = RunPaths(root=root, work=Path(work) if work else root / "work", home=root / "home",
                     logs=root / "logs", artifacts=root / "artifacts")
    paths.work.mkdir(parents=True, exist_ok=True)
    paths.home.mkdir(parents=True, exist_ok=True)
    paths.logs.mkdir(parents=True, exist_ok=True)
    paths.artifacts.mkdir(parents=True, exist_ok=True)
    return paths

# --------------------------------------------------------------------------- headless

def run_oneshot(
    spec: TaskSpec,
    run_dir: Path,
    *,
    provider: ProviderSpec = DEFAULT_PROVIDER,
    cli_js: Path = DEFAULT_CLI_JS,
    timeout_s: float | None = None,
    prompt: str | None = None,
    container: bool | None = None,
) -> RunOutcome:
    """Run one headless DSH process for ``spec`` and return its normalised outcome.

    Structure of ``run_dir``::

        work/        task workspace (the adapter prepared it; only this is mounted)
        home/        isolated DSH_HOME copied out of the container after the run
        logs/        events.jsonl, stderr.log
        artifacts/   patch.yml, outcome.json, conversation.json

    Tasks that use DSH's built-in shell + files (the four local-file cases) run
    DSH in a throw-away Docker container with only ``work`` bind-mounted at
    /workspace. Gold data, credentials, and the host filesystem are not mounted.
    Tasks that bring their own bridge tools (CTF, KC) run on the host as before;
    their benchmark environment already owns the isolation boundary.
    """
    paths = make_run_paths(run_dir, spec.workdir)
    # The default is the safe choice: no container wrapped yet would mean the
    # local-shell tasks these options were built for run outside any cage.
    if container is None:
        container = bool(spec.builtin_shell and not spec.tools)
    bridge: ToolBridge | None = None
    if spec.tools:
        bridge = ToolBridge(token=secrets.token_hex(16))
        for t in spec.tools:
            bridge.register(t)
        bridge.start()
    bridge_cfg = {"url": bridge.url, "token": bridge.token, "path": str(BRIDGE_PLUGIN)} if bridge else None
    # The container never receives the real model key. When a provider credential
    # is available on the host, a request-scoped relay on the host gateway injects
    # it upstream; the container sees only a random per-run token. An explicit
    # ``provider.base_url`` that differs from the upstream (e.g. a local stub) is
    # kept verbatim and no relay is created (the stub uses the dummy key).
    relay = None
    runtime_provider = provider
    relay_needed = False
    if container:
        if provider.provider == "deepseek-official":
            raise RuntimeError("container mode needs an explicit OpenAI-compatible provider (not deepseek-official)")
        refs = credential_refs()
        real_key = os.environ.get(provider.api_key_env) or refs.get(provider.api_key_env)
        if real_key and not provider.base_url:
            raise RuntimeError(f"provider {provider.provider} needs a base_url for the host relay")
        # A custom base_url pointing at localhost / host.docker.internal is a test stub: no relay.
        explicit_test_url = bool(provider.base_url) and any(
            h in provider.base_url for h in ("://127.0.0.1", "://localhost", "host.docker.internal"))
        if real_key and provider.base_url and not explicit_test_url:
            relay_needed = True
        elif not real_key and not explicit_test_url:
            raise RuntimeError(f"container mode: no host credential for provider {provider.provider!r}; "
                               f"set {provider.api_key_env} or store it in the DSH credential store")
    if relay_needed:
        from .llm_relay import ModelRelay
        relay = ModelRelay(provider.base_url, real_key, bind="0.0.0.0",
                           extra_headers=provider.headers)
        relay.start()
        if container and getattr(spec, "isolate_network", False):
            # The agent container is on an internal Docker network; a per-run
            # relay sidecar bridges bench-relay:8080 to the host-side relay.
            relay_base_url = f"http://{RELAY_ALIAS}:{RELAY_SIDECAR_PORT}/v1"
        else:
            relay_base_url = relay.container_base_url
        runtime_provider = replace(
            provider, provider="relay", api_key_env="BENCH_RELAY_TOKEN",
            base_url=relay_base_url, display_name="Bench host relay",
        )
        runtime_workdir = "/workspace"
    elif container:
        runtime_provider = replace(provider, api_key_env="BENCH_CONTAINER_KEY")
    runtime_workdir = "/workspace" if container else str(spec.workdir)
    isolated_network = bool(container and getattr(spec, "isolate_network", False))
    if isolated_network and relay is None:
        raise RuntimeError("isolate_network requires a host model relay (a real provider credential with base_url)")
    routed_provider = runtime_provider if container else gateway_provider(runtime_provider)
    entries = render_task_patch(
        system_prompt=(spec.system_prompt or default_persona(spec))
        + (sandbox_system_note(spec.sandbox_profile) if spec.sandbox_profile is not None else ""),
        builtin_shell=spec.builtin_shell, builtin_fs=spec.builtin_fs,
        builtin_extra=spec.builtin_extra, bridge=bridge_cfg, profile="headless",
        max_tokens=spec.max_tokens, provider=routed_provider, workdir=runtime_workdir,
    )
    patch_path = dump_patch(entries, paths.artifacts / "patch.yml")
    cmd = node_argv(cli_js, "--profile", "headless", "--patch", str(patch_path), "--json", prompt or spec.prompt)
    env = build_env(None if container else {"DSH_HOME": str(paths.home)}, [routed_provider.api_key_env])
    if routed_provider.provider == "gateway":
        env[routed_provider.api_key_env] = "local-gateway-only"
    if not container:
        env = apply_network_env(env, runtime_provider)
    if relay is not None:
        env["BENCH_RELAY_TOKEN"] = relay.token
        env.pop(provider.api_key_env, None)  # real key never enters the docker client env
    elif container and not env.get("BENCH_CONTAINER_KEY"):
        env["BENCH_CONTAINER_KEY"] = "stub-key"
    events_path, err_path = paths.logs / "events.jsonl", paths.logs / "stderr.log"
    timeout = timeout_s if timeout_s is not None else spec.timeout_s
    t0 = time.time()
    timed_out = False
    exit_code: int | None = None
    try:
        if container:
            exit_code, timed_out = run_container(paths, spec.workdir, patch_path, prompt or spec.prompt,
                                                  timeout, runtime_provider, env=env,
                                                  isolated_network=isolated_network, relay=relay,
                                                  sandbox=spec.sandbox_profile)
        else:
            with open(events_path, "w", encoding="utf-8") as evf, open(err_path, "w", encoding="utf-8") as erf:
                proc = subprocess.Popen(cmd, cwd=str(spec.workdir), env=env, stdout=evf, stderr=erf)
                try:
                    proc.wait(timeout=timeout)
                except subprocess.TimeoutExpired:
                    timed_out = True
                    _kill_tree(proc)
                exit_code = proc.returncode
    except Exception as exc:  # launch failure is an outcome, not a crash
        out = RunOutcome(error=f"{type(exc).__name__}: {exc}", timed_out=timed_out, exit_code=exit_code)
        out.duration_s = round(time.time() - t0, 2)
        out.extra["audit"] = _audit_after_run(spec, paths)
        (paths.artifacts / "outcome.json").write_text(json.dumps(out.as_dict(), ensure_ascii=False, indent=1), encoding="utf-8")
        if bridge:
            bridge.close()
        if relay is not None:
            relay.close()
        return out

    lines: list[dict] = []
    bad_lines = 0
    for raw in events_path.read_text(encoding="utf-8", errors="replace").splitlines():
        if not raw.strip():
            continue
        try:
            lines.append(json.loads(raw))
        except json.JSONDecodeError:
            bad_lines += 1
    out = normalize_headless(lines)
    out.exit_code = exit_code
    out.timed_out = timed_out
    out.duration_s = round(time.time() - t0, 2)
    out.stderr_tail = _tail(err_path)
    if bad_lines:
        out.error = (out.error or "") + f" [{bad_lines} non-JSON stdout lines]"
    if exit_code != 0 and not out.error:
        out.error = f"dsh exited with code {exit_code}"
    if timed_out:
        out.error = f"timed out after {timeout}s"
    evidence = getattr(paths, "evidence", None)
    if evidence is not None:
        out.extra["evidence"] = evidence
        if evidence.get("sessions") != "ok":
            msg = "artifact_capture_failed: durable session logs were not copied"
            out.error = f"{out.error}; {msg}" if out.error else msg
    out.extra["patch_path"] = str(patch_path)
    out.extra["event_count"] = len(lines)
    sandbox_meta = {"kind": "docker", "image": CONTAINER_IMAGE, "workdir": "/workspace",
                             "credential": ("host-relay (container holds only a per-run token)" if relay is not None
                                            else "none/stub"),
                             "network": ("isolated-internal (relay-only)" if isolated_network else "docker-default")}
    profile = getattr(spec, "sandbox_profile", None)
    if container and profile is not None:
        sandbox_meta.update({
            "profile": profile.name, "input_readonly": bool(profile.input_readonly),
            "root_readonly": bool(profile.root_readonly),
            "writable_paths": [f"/workspace/{p}" for p in profile.writable_paths],
            "scratch": "/tmp", "scratch_size": profile.scratch_size,
            "limits": {"pids": profile.pids_limit, "memory": profile.memory, "cpus": profile.cpus},
            "no_new_privileges": bool(profile.no_new_privileges),
            "cap_drop_all": bool(profile.cap_drop_all), "user": profile.user,
            "home_mount": "bind", "patch_mount": "readonly",
        })
    out.extra["sandbox"] = (sandbox_meta if container else {"kind": "host", "note": "bridge-owned environment"})
    out.extra["bridge_tools"] = bridge.tool_names if bridge else []
    if bridge:
        out.extra["bridge_calls"] = [c.as_dict() for c in bridge.calls]
        bridge.close()
    if relay is not None:
        out.extra["relay"] = {"kind": "host-openai-compatible", "requests": len(relay.log),
                              "upstream_statuses": [r.get("status") for r in relay.log], "key_in_container": False}
        relay.close()
    out.extra["audit"] = _audit_after_run(spec, paths)
    # Readable copy of the real dialogue (source of truth: the durable session log).
    # The same durable records are also authoritative for usage: unlike the stdout
    # stream, they include a model call whose step/end or final line was lost to a
    # timeout or corrupted stdout.
    try:
        doc = export_conversation(paths.home, out.session_id, paths.artifacts / "conversation.json")
        if doc.get("source_log") and doc.get("usage"):
            out.usage = doc["usage"]
            out.extra["model_calls"] = doc.get("model_calls", 0)
        elif doc.get("source_log"):
            out.extra["model_calls"] = doc.get("model_calls", 0)
        if doc.get("source_log"):
            out.extra["image_offload"] = {
                "events": doc.get("image_offload_events", 0),
                "images": doc.get("images_offloaded", 0),
            }
    except Exception as exc:  # never turn a finished run into a failure
        out.extra["conversation_error"] = f"{type(exc).__name__}: {exc}"
    (paths.artifacts / "outcome.json").write_text(json.dumps(out.as_dict(), ensure_ascii=False, indent=1), encoding="utf-8")
    return out


def default_persona(spec: TaskSpec) -> str:
    """Fallback persona when an adapter gives none: task-only, no harness chatter."""
    return (
        "You are solving one benchmark task inside an evaluation harness. Use only the tools and files "
        "provided for this task. When you have the answer, output it directly as the final message, "
        "following the requested format exactly."
    )


# --------------------------------------------------------------------------- session (SDK)


class SessionDriverStartError(RuntimeError):
    """DSH SDK runtime failed to start after bounded transient retries."""

    def __init__(self, message: str, attempts: list[dict]):
        super().__init__(message)
        self.attempts = attempts


def _is_retryable_start_error(exc: BaseException) -> bool:
    """Only transient startup transport/timeouts; config/auth errors fail fast."""
    names = {type(e).__name__ for e in _exception_chain(exc)}
    return any(n in names for n in ("TimeoutError", "TransportClosedError", "ConnectionError", "EOFError"))


def _exception_chain(exc: BaseException):
    seen: set[int] = set()
    cur: BaseException | None = exc
    while cur is not None and id(cur) not in seen:
        seen.add(id(cur))
        yield cur
        cur = cur.__cause__ or cur.__context__


class SessionDriver:
    """One DSH process + one persistent SDK session across many ``send`` calls.

    Uses the official ``deepseek_harness`` Python SDK from the checkout. The
    ``sdk-minimal`` composition is preferred: it is an explicit standalone tree
    (no file-reference / time-context / preset reminders). We insert ``llm-pi-ai``
    so the same model routing patch as headless works, and disable the shell.
    """

    def __init__(self, spec: TaskSpec, run_dir: Path, *, provider: ProviderSpec = DEFAULT_PROVIDER,
                 profile: str = "sdk-minimal", cli_cmd: Path | None = None, max_tokens: int | None = None,
                 extra_disabled: tuple[str, ...] | list[str] = (),
                 start_attempts: int = 3, initialize_timeout_s: float = 120.0,
                 start_backoff_s: tuple[float, ...] = (2.0, 5.0, 10.0)):
        self.spec = spec
        self.paths = make_run_paths(run_dir, spec.workdir)
        self.provider = gateway_provider(provider)
        self.profile = profile
        self.cli_cmd = cli_cmd
        self.max_tokens = max_tokens if max_tokens is not None else (spec.max_tokens or 131072)
        self.extra_disabled = tuple(extra_disabled)
        self.start_attempts = max(1, int(start_attempts))
        self.initialize_timeout_s = float(initialize_timeout_s)
        self.start_backoff_s = tuple(float(x) for x in start_backoff_s)
        self.start_report: list[dict] = []
        self.bridge: ToolBridge | None = None
        self.patch_path: Path | None = None
        self._harness: Any = None
        self._session: Any = None
        self.session_id: str | None = None
        self.turns: list[dict] = []
        self._started_at: float | None = None

    def start(self) -> "SessionDriver":
        sdk_src = str(SDK_SRC)
        if sdk_src not in sys.path:
            sys.path.insert(0, sdk_src)
        from deepseek_harness import DeepSeekHarness
        from deepseek_harness.api import DeepSeekHarnessConfig

        if self.spec.tools:
            self.bridge = ToolBridge(token=secrets.token_hex(16))
            for t in self.spec.tools:
                self.bridge.register(t)
            self.bridge.start()
        bridge_cfg = ({"url": self.bridge.url, "token": self.bridge.token, "path": str(BRIDGE_PLUGIN)}
                      if self.bridge else None)
        extra = (("working-directory-context", "time-context", "latest-reminder", "harness-dev-context",
                  "tool-plugin-manager", "tool-document", "mcp-manager", "creation-recommendations",
                  "plugin-recommendations", "connections", "connection", "workspace", "schedule", "file-upload",
                  "tool-schedule", "tool-ask-user", "present", "deliverable-file-references", "tool-cordis",
                  "cordis-host-runner", "action-cards") if self.profile == "sdk" else
                 ("tool-plugin-manager", "tool-document", "mcp-manager", "creation-recommendations",
                  "plugin-recommendations", "working-directory-context", "time-context", "latest-reminder",
                  "harness-dev-context")) + self.extra_disabled
        entries = render_task_patch(
            system_prompt=self.spec.system_prompt or default_persona(self.spec),
            builtin_shell=self.spec.builtin_shell, builtin_fs=self.spec.builtin_fs,
            builtin_extra=self.spec.builtin_extra, bridge=bridge_cfg, profile=self.profile,
            max_tokens=None, provider=self.provider, workdir=str(self.spec.workdir),
            insert_pi_ai=True, extra_disabled=extra,
        )
        # The model patch is redundant when initialize() supplies provider/model; it is
        # still harmless for non-deepseek providers, but the adapter-default model is not used.
        self.patch_path = dump_patch(entries, self.paths.artifacts / "patch.yml")
        env = build_env(key_names=(self.provider.api_key_env,))
        if self.provider.provider == "gateway":
            env[self.provider.api_key_env] = "local-gateway-only"
        env = apply_network_env(env, self.provider)
        env["DSH_HOME"] = str(self.paths.home)
        self._log_fh = open(self.paths.logs / "sdk.log", "a", encoding="utf-8")
        cmd = self.cli_cmd or (Path(__file__).resolve().parent.parent / "bin" / "dsh.cmd")
        attempts: list[dict] = []
        start_log = self.paths.logs / "sdk_start_attempts.jsonl"
        for attempt in range(1, self.start_attempts + 1):
            t_attempt = time.time()
            harness = None
            try:
                cfg = DeepSeekHarnessConfig(
                    provider=self.provider.provider, model=self.provider.model,
                    cwd=str(self.spec.workdir), dsh_bin=str(cmd), profile=self.profile,
                    patches=(str(self.patch_path),), dsh_home=str(self.paths.home), env=env,
                    max_tokens=self.max_tokens,
                    initialize_timeout_seconds=self.initialize_timeout_s,
                )
                harness = DeepSeekHarness(cfg)
                self._harness = harness
                self._started_at = time.time()
                harness.start()
                session = harness.start_session()
                self._session = session
                self.session_id = session.id
                rec = {"attempt": attempt, "outcome": "ok",
                       "elapsed_s": round(time.time() - t_attempt, 2),
                       "initialize_timeout_s": self.initialize_timeout_s}
                attempts.append(rec)
                self._append_start_log(start_log, rec)
                break
            except Exception as exc:  # noqa: BLE001
                retryable = _is_retryable_start_error(exc)
                will_retry = retryable and attempt < self.start_attempts
                delay = (self.start_backoff_s[min(attempt - 1, len(self.start_backoff_s) - 1)]
                         if self.start_backoff_s else 0.0) if will_retry else 0.0
                rec = {"attempt": attempt, "outcome": "error",
                       "elapsed_s": round(time.time() - t_attempt, 2),
                       "initialize_timeout_s": self.initialize_timeout_s,
                       "error": f"{type(exc).__name__}: {str(exc)[:600]}",
                       "retryable": retryable, "will_retry": will_retry,
                       "backoff_s": delay}
                attempts.append(rec)
                self._append_start_log(start_log, rec)
                if harness is not None:
                    try:
                        harness.close()
                    except Exception:
                        pass
                self._harness = None
                self._session = None
                self.session_id = None
                if not will_retry:
                    self._cleanup_failed_start()
                    raise SessionDriverStartError(
                        f"DSH SDK start failed after {attempt} attempt(s): {type(exc).__name__}: {exc}",
                        attempts,
                    ) from exc
                time.sleep(max(0.0, delay))
        self.start_report = attempts
        return self

    def _append_start_log(self, path: Path, rec: dict) -> None:
        try:
            with open(path, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
        except Exception:
            pass

    def _cleanup_failed_start(self) -> None:
        if self.bridge is not None:
            try:
                self.bridge.close()
            finally:
                self.bridge = None
        if getattr(self, "_log_fh", None) is not None:
            try:
                self._log_fh.close()
            except Exception:
                pass
            self._log_fh = None

    def send(self, text: str, timeout_s: float | None = None) -> RunOutcome:
        """Send one user turn and wait for the whole-agent idle; returns the turn outcome."""
        if self._session is None:
            raise RuntimeError("SessionDriver.start() first")
        effective_timeout = timeout_s if timeout_s is not None else (self.spec.timeout_s or None)
        events: list[dict] = []
        notifications: list[Any] = []
        t0 = time.time()

        def on_note(n):
            notifications.append(n)
            try:
                if n.method == "session.event" and n.payload.get("sessionId") == self.session_id:
                    ev = n.payload.get("event")
                    if isinstance(ev, dict):
                        events.append(ev)
            except Exception:
                pass

        box: dict[str, Any] = {}

        def _work() -> None:
            try:
                box["result"] = self._session.run(text, on_notification=on_note)
            except BaseException as exc:  # re-raised on the caller thread below
                box["exc"] = exc

        worker = threading.Thread(target=_work, name="bench-session-send", daemon=True)
        worker.start()
        worker.join(effective_timeout)
        if worker.is_alive():
            # The SDK call blocks on a notification queue with no timeout. Kill the
            # runtime so the reader thread unblocks, then report a timed-out turn.
            try:
                self._harness.close()
            except Exception:
                pass
            # Keep the durable conversation readable even when this turn raised.
            self.refresh_conversation()
            raise TimeoutError(f"DSH session turn timed out after {effective_timeout}s")
        if "exc" in box:
            raise box["exc"]
        result = box["result"]
        out = normalize_sdk(events, session_id=self.session_id, final_text=result.final_response)
        out.duration_s = round(time.time() - t0, 2)
        out.reason = result.finish_reason if out.reason is None else out.reason
        out.extra["notification_count"] = len(notifications)
        # The durable log already holds every turn; the readable export is
        # rebuilt from it on demand (see refresh_conversation) instead of
        # keeping a second growing copy in logs/turns.jsonl.
        self.turns.append({"text": text, "outcome": out.as_dict()})
        self.refresh_conversation()
        return out

    # -- helpers ----------------------------------------------------------------
    def request_header(self) -> dict:
        """First ``request/header`` from this session's durable log (tools + config)."""
        return session_log_info(self.paths.home, self.session_id or "").get("header", {})

    def system_texts(self) -> list[str]:
        return session_log_info(self.paths.home, self.session_id or "").get("system_texts", [])

    def user_texts(self) -> list[str]:
        return session_log_info(self.paths.home, self.session_id or "").get("user_texts", [])

    def refresh_conversation(self) -> bool:
        """Rebuild artifacts/conversation.json from the durable log (all turns so far)."""
        try:
            export_conversation(self.paths.home, self.session_id, self.paths.artifacts / "conversation.json")
            return True
        except Exception:
            return False

    def close(self) -> None:
        try:
            if self._harness is not None:
                self._harness.close()
        finally:
            self.refresh_conversation()
            self._harness = None
            self._session = None
            if getattr(self, "_log_fh", None) is not None:
                self._log_fh.close()
                self._log_fh = None
            if self.bridge is not None:
                try:
                    # No second bridge trace here: the calls and their results are
                    # already in artifacts/conversation.json (and KC keeps its own
                    # tool_trace.json / dsh_turns.json).
                    pass
                finally:
                    self.bridge.close()
                    self.bridge = None

    def __enter__(self) -> "SessionDriver":
        return self.start()

    def __exit__(self, *exc) -> None:
        self.close()


def _decode_session_file(path: Path) -> str:
    if path.suffix == ".zstd":
        import zstandard as zstd

        with open(path, "rb") as f:
            return zstd.ZstdDecompressor().stream_reader(f, read_across_frames=True).read().decode("utf-8", "replace")
    return path.read_text(encoding="utf-8", errors="replace")


def session_log_info(home: Path, session_id: str) -> dict:
    """Decode the durable session log and return system texts, first request header and user texts."""
    home = Path(home)
    cands = sorted(home.rglob(f"*{session_id}*"), key=lambda p: p.stat().st_mtime if p.exists() else 0, reverse=True)
    log = None
    for d in cands:
        if d.is_dir():
            files = [f for f in d.iterdir() if f.name.startswith("session.v")]
            if files:
                log = max(files, key=lambda p: p.stat().st_mtime)
                break
    if log is None:
        return {}
    events = []
    for line in _decode_session_file(log).splitlines():
        try:
            e = json.loads(line)
        except Exception:
            continue
        if isinstance(e, dict) and "type" in e:
            events.append(e)
    system_texts: list[str] = []
    user_texts: list[str] = []
    header: dict = {}
    for e in events:
        t = e.get("type")
        data = e.get("data") or {}
        if t == "system/message":
            content = (data.get("message") or {}).get("content") or []
            system_texts.append("".join(str(b.get("text", "")) for b in content if isinstance(b, dict) and b.get("type") == "text"))
        elif t == "user/message":
            content = data.get("content")
            if isinstance(content, list):
                user_texts.append("".join(str(b.get("text", "")) for b in content if isinstance(b, dict) and b.get("type") == "text"))
            elif isinstance(content, str):
                user_texts.append(content)
        elif t == "request/header" and not header:
            header = data.get("header") or {}
    return {"log": str(log), "events": events, "system_texts": system_texts, "user_texts": user_texts, "header": header}
