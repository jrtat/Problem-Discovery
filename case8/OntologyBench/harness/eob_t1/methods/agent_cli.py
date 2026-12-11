"""Claude Code (`claude`) and Codex CLI (`codex`) coding agents as T1 methods.

Isolation: the task prompt (no network, read only ./lake and ./guide, write only ./out)
plus the tool's own permission settings, plus a post-hoc transcript audit (eob_t1.audit) — a run with network use
or file access outside the work directory is marked invalid.
- claude: --permission-mode dontAsk (anything not pre-approved is refused), allow-list of file tools limited to the
  work dir and of Bash commands (python, ls, head, ...), deny WebFetch, WebSearch and network/installer commands,
  --setting-sources project so user-level allow rules do not apply.
- codex: `exec -s workspace-write` with sandbox_workspace_write.network_access=false (Codex's own OS sandbox:
  writes limited to the work dir, network off; reads are not limited, so the audit covers them).

Work dir (one per run): lake/ (copy of the unit's files), guide/ (format guide, two examples, check_eob.py), out/,
TASK.md. Nothing else of the project (gold, questions, reviews) is copied or reachable through it.
"""
from __future__ import annotations

import glob
import json
import os
import shutil
import signal
import subprocess
import time
from pathlib import Path

from ..audit import audit
from .base import SRC, Method, RunResult, RunSpec

# The format guide and the official Ossie validator are vendored in guide/ (see guide/SOURCE.md).
FORMAT_DIR = Path(os.environ.get("EOB_FORMAT_DIR", SRC / "guide"))
OSSIE_DIR = Path(os.environ.get("EOB_OSSIE_DIR", SRC / "guide" / "ossie"))
OSSIE_FILES = ["validation/validate.py", "core-spec/ossie-schema.json", "ontology/ontology.json", "ontology/mapping.json"]
# Default CLI model IDs per harness & family.
# Override any model ID via EOB_CLI_MODEL_<METHOD>_<FAMILY> (e.g., EOB_CLI_MODEL_CLAUDE_DEEPSEEK)
# and CLI binary paths via EOB_CLAUDE_BIN / EOB_CODEX_BIN (defaults: "claude" / "codex").
CLAUDE_BIN = os.environ.get("EOB_CLAUDE_BIN", "claude")
CODEX_BIN = os.environ.get("EOB_CODEX_BIN", "codex")
CODEX_HOME = os.environ.get("EOB_CODEX_HOME", "~/.codex")

MODEL_IDS = {
    "claude": {"claude": "claude-opus-5.5", "glm": "glm-5.3-flash", "deepseek": "deepseek-v4.1-flash"},
    "codex": {"gpt": "gpt-6.1-sol", "glm": "glm-5.3-flash", "deepseek": "deepseek-v4.1-flash"},
}


def resolve_cli_model(method: str, family: str) -> str:
    env_key = f"EOB_CLI_MODEL_{method.upper()}_{family.upper()}"
    return os.environ.get(env_key) or MODEL_IDS[method][family]
NET_DENY = ["curl", "wget", "pip", "pip3", "uv", "npm", "npx", "pnpm", "yarn", "git", "ssh", "scp", "rsync", "nc",
            "ncat", "telnet", "ftp", "open", "brew", "conda", "mamba", "apt", "apt-get", "yum", "docker", "kubectl"]
BASH_ALLOW = ["python", "python3", "ls", "head", "tail", "wc", "cat", "file", "sort", "uniq", "cut", "awk", "grep",
              "mkdir", "cp", "mv", "echo", "find"]


def run_cli(command, cwd, env, stdout, stderr, timeout) -> tuple[int, bool]:
    """Run the CLI in its own process group; on timeout kill the whole group (the CLIs spawn children).
    Returns (exit code, timed_out). Output written so far is kept."""
    proc = subprocess.Popen(command, cwd=cwd, env=env, stdout=stdout, stderr=stderr, stdin=subprocess.DEVNULL,
                            start_new_session=True)
    try:
        return proc.wait(timeout=timeout), False
    except subprocess.TimeoutExpired:
        for sig in (signal.SIGTERM, signal.SIGKILL):
            try:
                os.killpg(proc.pid, sig)
            except ProcessLookupError:
                break
            try:
                proc.wait(timeout=20)
                break
            except subprocess.TimeoutExpired:
                continue
        return -9, True


def prepare_workdir(spec: RunSpec) -> Path:
    work = spec.out / "work"
    if work.exists():
        shutil.rmtree(work)
    (work / "out").mkdir(parents=True)
    shutil.copytree(spec.unit_lake, work / "lake")
    guide = work / "guide"
    (guide / "examples").mkdir(parents=True)
    shutil.copy(FORMAT_DIR / "README.md", guide / "README.md")
    shutil.copy(FORMAT_DIR / "check_eob.py", guide / "check_eob.py")
    for path in sorted((FORMAT_DIR / "examples").glob("*.yaml")):
        shutil.copy(path, guide / "examples" / path.name)
    for rel in OSSIE_FILES:  # the official Ossie validator, so the agent can check its own output
        (guide / "ossie" / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(OSSIE_DIR / rel, guide / "ossie" / rel)
    prompt = (SRC / "prompts" / "t1_build.md").read_text().replace("{unit}", spec.unit)
    (work / "TASK.md").write_text(prompt)
    for path in (work / "lake").rglob("*"):
        if path.is_file():
            path.chmod(0o444)
    return work


def env_dir(spec: RunSpec) -> Path:
    """The Python env with pandas / pyarrow / duckdb / openpyxl / pyyaml / jsonschema for the agent and the checks:
    envs/agent (scripts/setup_cli_env.sh), envs/ogda, or the current Python environment."""
    for name in ("agent", "ogda"):
        if (spec.home / "envs" / name / "bin" / "python").exists():
            return spec.home / "envs" / name
    return Path(os.sys.executable).resolve().parent.parent


def python_bin(spec: RunSpec) -> str:
    override = os.environ.get("EOB_PYTHON_BIN")
    if override:
        p = Path(override)
        return str(p.parent if p.is_file() else p)
    return str(env_dir(spec) / "bin")


def validate(spec: RunSpec, eob: Path) -> tuple[str, dict]:
    """check_eob summary line and the official Ossie result per layer for the three files in eob/."""
    python = str(env_dir(spec) / "bin" / "python")
    check = subprocess.run([python, str(FORMAT_DIR / "check_eob.py"), str(eob), spec.unit], capture_output=True, text=True)
    ossie = {}
    for kind, schema in (("semantic_model", None), ("ontology", "ontology/ontology.json"),
                         ("mapping", "ontology/mapping.json")):
        argv = [python, str(OSSIE_DIR / "validation" / "validate.py")]
        argv += (["--schema", str(OSSIE_DIR / schema)] if schema else []) + [str(eob / f"{spec.unit}.{kind}.yaml")]
        done = subprocess.run(argv, capture_output=True, text=True)
        ossie[kind] = "PASSED" if "Validation PASSED" in done.stdout else \
            [l for l in done.stdout.splitlines() if l.strip().startswith("[")][:5]
    return (check.stdout.strip().splitlines() or [""])[-1], ossie


def valid(check_eob: str, ossie: dict) -> bool:
    return all(v == "PASSED" for v in ossie.values()) and check_eob.endswith(" 0 errors")


def collect(spec: RunSpec, work: Path, transcripts: list[Path], info: dict) -> RunResult:
    report = audit(transcripts, [str(work), str(work.resolve())])
    (spec.out / "audit.json").write_text(json.dumps(report, indent=1, ensure_ascii=False))
    produced = [work / "out" / f"{spec.unit}.{k}.yaml" for k in ("semantic_model", "ontology", "mapping")]
    eob = spec.out / "eob"
    eob.mkdir(exist_ok=True)
    for path in produced:
        if path.exists():
            shutil.copy(path, eob / path.name)
    if all(p.exists() for p in produced):
        info["check_eob"], info["ossie"] = validate(spec, eob)
    else:
        info["check_eob"], info["ossie"] = "missing files", {}
    info["audit"] = {"clean": report["clean"], "counts": report["counts"]}
    (spec.out / "cli-info.json").write_text(json.dumps(info, indent=1, ensure_ascii=False))
    if not report["clean"]:
        return RunResult("invalid", f"audit flags {report['counts']}", usage=info.get("usage", {}), convert=info)
    if info.get("timed_out"):
        return RunResult("timeout", f"wall-clock limit reached; files present: {[p.name for p in produced if p.exists()]}",
                         usage=info.get("usage", {}), convert=info)
    if not all(p.exists() for p in produced):
        return RunResult("no_output", "the agent did not write all three files", usage=info.get("usage", {}),
                         convert=info)
    if not valid(info["check_eob"], info["ossie"]):
        return RunResult("format_error", f"ossie={info['ossie']} check_eob={info['check_eob']}",
                         usage=info.get("usage", {}), convert=info)
    return RunResult("ok", info["check_eob"], usage=info.get("usage", {}), convert=info)


class AgentCLI(Method):
    def __init__(self, name: str):
        self.name = name

    def supports(self, spec: RunSpec) -> str | None:
        if spec.model not in MODEL_IDS[self.name]:
            return f"{self.name} has no {spec.model} model"
        return None

    def run(self, spec: RunSpec) -> RunResult:
        work = prepare_workdir(spec)
        effort = spec.options.get("effort", "medium")
        model_id = spec.options.get("model_id", resolve_cli_model(self.name, spec.model))
        env = dict(os.environ)
        env["PATH"] = f"{python_bin(spec)}:{env.get('PATH', '/usr/bin:/bin')}"
        timeout = int(spec.options.get("timeout", 3 * 3600))
        prompt = (work / "TASK.md").read_text()
        started = time.time()
        if self.name == "claude":
            return self._claude(spec, work, model_id, effort, env, prompt, timeout)
        return self._codex(spec, work, model_id, effort, env, prompt, timeout, started)

    def _claude(self, spec, work, model_id, effort, env, prompt, timeout) -> RunResult:
        settings = {"permissions": {
            "defaultMode": "dontAsk",
            "allow": ["Read(./lake/**)", "Read(./guide/**)", "Read(./out/**)", "Read(./TASK.md)", "Glob", "Grep",
                      "Edit(./out/**)", "Write(./out/**)"] + [f"Bash({c}:*)" for c in BASH_ALLOW],
            "deny": ["WebFetch", "WebSearch"] + [f"Bash({c}:*)" for c in NET_DENY]}}
        # Project settings in an untrusted work dir are ignored by Claude Code, so the rules go in through --settings
        # (a file outside the work dir) and --allowedTools / --disallowedTools.
        settings_path = spec.out / "claude-settings.json"
        settings_path.write_text(json.dumps(settings, indent=1))
        command = [CLAUDE_BIN, "-p", prompt, "--model", model_id, "--effort", effort, "--output-format", "stream-json",
                   "--verbose", "--permission-mode", "dontAsk", "--setting-sources", "project",
                   "--settings", str(settings_path), "--strict-mcp-config",
                   "--allowedTools", *settings["permissions"]["allow"],
                   "--disallowedTools", "WebFetch", "WebSearch", "Agent", "Task", *[f"Bash({c}:*)" for c in NET_DENY]]
        transcript = spec.out / "transcript.jsonl"
        with open(transcript, "w") as out, open(spec.out / "stderr.log", "w") as err:
            exit_code, timed_out = run_cli(command, work, env, out, err, timeout)
        final = {}
        for line in transcript.read_text().splitlines():
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue
            if event.get("type") == "result":
                final = event
        info = {"cli": "claude", "model_id": model_id, "effort": effort, "exit": exit_code, "timed_out": timed_out,
                "models_used": sorted((final.get("modelUsage") or {}).keys()),
                "usage": final.get("usage") or {}, "model_usage": final.get("modelUsage") or {},
                "num_turns": final.get("num_turns"), "duration_ms": final.get("duration_ms"),
                "cost_usd": final.get("total_cost_usd"), "result": str(final.get("result"))[:300]}
        return collect(spec, work, [transcript], info)

    def _codex(self, spec, work, model_id, effort, env, prompt, timeout, started) -> RunResult:
        command = [CODEX_BIN, "exec", "-m", model_id, "-c", f"model_reasoning_effort={effort}",
                   "-s", "workspace-write", "-c", "sandbox_workspace_write.network_access=false",
                   "--skip-git-repo-check", "-C", str(work), "--json", prompt]
        transcript = spec.out / "transcript.jsonl"
        with open(transcript, "w") as out, open(spec.out / "stderr.log", "w") as err:
            exit_code, timed_out = run_cli(command, work, env, out, err, timeout)
        usage: dict = {}
        for line in transcript.read_text().splitlines():
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue
            if event.get("type") == "turn.completed" and isinstance(event.get("usage"), dict):
                for k, v in event["usage"].items():
                    if isinstance(v, (int, float)):
                        usage[k] = usage.get(k, 0) + v
        # The routed model is recorded in Codex's session rollout (the model's self-report is not reliable).
        rollouts = [Path(p) for p in glob.glob(os.path.expanduser(f"{CODEX_HOME}/sessions/*/*/*/rollout-*.jsonl"))
                    if os.path.getmtime(p) >= started - 5]
        models, rollout = set(), None
        for path in sorted(rollouts, key=os.path.getmtime):
            text = path.read_text(errors="replace")
            if str(work) in text:
                rollout = path
                for line in text.splitlines():
                    try:
                        event = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    stack = [event]
                    while stack:
                        node = stack.pop()
                        if isinstance(node, dict):
                            if isinstance(node.get("model"), str):
                                models.add(node["model"])
                            stack.extend(node.values())
                        elif isinstance(node, list):
                            stack.extend(node)
        if rollout:
            shutil.copy(rollout, spec.out / "rollout.jsonl")
        info = {"cli": "codex", "model_id": model_id, "effort": effort, "exit": exit_code, "timed_out": timed_out,
                "models_used": sorted(models), "usage": usage, "rollout": str(rollout) if rollout else None,
                "seconds": round(time.time() - started, 1)}
        # Audit the --json event stream (the agent's commands and file changes); the rollout also embeds Codex's own
        # system prompt and environment description, so it is kept for the model id only.
        return collect(spec, work, [transcript], info)
