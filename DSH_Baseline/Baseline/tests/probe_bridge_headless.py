"""Small verification 1: a real headless DSH model turn calls a bridge tool by name."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

import yaml

BASE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE))

from bench_core.bridge import ToolBridge
from bench_core.contract import ToolSpec
from bench_core.events import normalize_headless
from bench_core.patches import BRIDGE_PLUGIN, render_task_patch, dump_patch, DEFAULT_PROVIDER

VERIFY = Path(__file__).resolve().parent / "probe_bridge"
CLI = r"C:\JRTAT\Application\DSH\deepseek-harness\apps\cli\lib\bin.js"
HOME = VERIFY / "home"
WORK = VERIFY / "work"


def env_with_key():
    creds = yaml.safe_load((Path(os.environ["USERPROFILE"]) / ".dsh" / ".credentials.yaml")
                           .read_text(encoding="utf-8")).get("refs", {})
    env = {k: v for k, v in os.environ.items() if not k.lower().endswith("_proxy")}
    env["DSH_HOME"] = str(HOME)
    env["DSH_TELEMETRY_MODE"] = "DISABLED"
    env["NO_COLOR"] = "1"
    for k in ("ARK_AGENT_PLAN_API_KEY", "OPENCODE_GO_API_KEY"):
        if creds.get(k):
            env[k] = creds[k]
    return env


def main():
    HOME.mkdir(parents=True, exist_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)
    bridge = ToolBridge(token="probe-secret")
    bridge.register(ToolSpec(
        name="get_current_weather",
        description="Get the current weather for a city.",
        input_schema={"type": "object", "properties": {"location": {"type": "string", "description": "City name"}},
                      "required": ["location"]},
        handler=lambda a: {"content": json.dumps({"status": "success", "temperature": "25C", "condition": "Cloudy",
                                                  "location": a["location"]}), "conclude_turn": False},
    ))
    bridge.register(ToolSpec(
        name="tinyrest", description="Registration stress test with an unusual schema.",
        input_schema={"type": "object", "properties": {"q": {"type": "string", "default": "x"},
                                                      "n": {"type": ["integer", "null"]}},
                       "required": ["q"]},
        handler=lambda a: "ok:" + str(a.get("q")),
    ))
    bridge.start()
    patch = VERIFY / "probe.patch.yml"
    entries = render_task_patch(
        system_prompt=("You are evaluating a tool bridge. Use the provided tools to answer. "
                       "Reply in one short sentence."),
        builtin_shell=False, builtin_fs=False, bridge={"url": bridge.url, "token": bridge.token, "path": str(BRIDGE_PLUGIN)},
        profile="headless", provider=DEFAULT_PROVIDER, workdir=WORK,
    )
    dump_patch(entries, patch)
    print("patch:", patch, "bridge:", bridge.url, "tools:", bridge.tool_names)
    cmd = ["node", CLI, "--profile", "headless", "--patch", str(patch), "--json",
           "Call get_current_weather for Paris using the tool, then tell me the temperature in one short sentence."]
    t0 = time.time()
    p = subprocess.run(cmd, cwd=str(WORK), env=env_with_key(), capture_output=True, text=True,
                       encoding="utf-8", errors="replace", timeout=240)
    print("exit", p.returncode, "secs", round(time.time() - t0, 1))
    print("stdout first 400:", p.stdout[:400])
    print("stderr tail:", p.stderr[-1500:])
    lines = [json.loads(l) for l in p.stdout.splitlines() if l.strip()]
    out = normalize_headless(lines)
    print("session:", out.session_id, "final:", out.final_text)
    print("steps:", out.steps, "usage:", out.usage)
    for tc in out.tool_calls:
        print("  call:", tc.name, tc.arguments, "->", tc.status, str(tc.result)[:160])
    print("bridge.calls:", [(c.name, c.arguments, c.status, str(c.result)[:80]) for c in bridge.calls])
    bridge.close()


if __name__ == "__main__":
    main()
