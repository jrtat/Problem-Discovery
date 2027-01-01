"""Small verification 2: official Python SDK drives one DSH session across turns.

Checks, in one real run:
  * the custom overlay (persona, no builtin tools, bridge row) is accepted by --profile sdk;
  * the first system/message sent to the model is exactly the official KC system prompt;
  * two session.run() calls reuse ONE session id, and context accumulates;
  * bridge tools are visible and executable through the SDK profile.
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import time
from pathlib import Path

import yaml

BASE = Path(__file__).resolve().parents[1]
VERIFY = Path(__file__).resolve().parent / "probe_sdk"
CLI = BASE / "bin" / "dsh.cmd"

sys.path.insert(0, r"C:\JRTAT\Application\DSH\deepseek-harness\python\sdk\src")
sys.path.insert(0, str(BASE))
from bench_core.bridge import ToolBridge
from bench_core.contract import ToolSpec
from bench_core.events import normalize_sdk, event_text
from bench_core.patches import render_task_patch, dump_patch, DEFAULT_PROVIDER, BRIDGE_PLUGIN


def env_with_keys():
    creds = yaml.safe_load((Path(os.environ["USERPROFILE"]) / ".dsh" / ".credentials.yaml")
                           .read_text(encoding="utf-8")).get("refs", {})
    env = {k: v for k, v in os.environ.items() if not k.lower().endswith("_proxy") and not k.startswith("DSH_")}
    env["DSH_TELEMETRY_MODE"] = "DISABLED"
    env["NO_COLOR"] = "1"
    if creds.get("ARK_AGENT_PLAN_API_KEY"):
        env["ARK_AGENT_PLAN_API_KEY"] = creds["ARK_AGENT_PLAN_API_KEY"]
    return env


def main():
    from deepseek_harness import DeepSeekHarness
    from deepseek_harness.api import DeepSeekHarnessConfig

    HERE = VERIFY
    if HERE.exists():
        shutil.rmtree(HERE, ignore_errors=True)
    home, work = HERE / "home", HERE / "work"
    home.mkdir(parents=True); work.mkdir(parents=True)

    bridge = ToolBridge(token="sdk-secret")
    bridge.register(ToolSpec(
        "get_current_weather", "Get the current weather for a city.",
        {"type": "object", "properties": {"location": {"type": "string", "description": "City name"}},
         "required": ["location"]},
        lambda a: {"content": json.dumps({"temperature": "25C", "condition": "Cloudy", "location": a["location"]}),
                   "conclude_turn": False}))
    bridge.start()
    official_prompt = ("<instructions>\nYou are a customer service agent that helps the user according to the <policy> "
                       "provided below.\n</instructions>\n<policy>\nAlways use tools for weather.\n</policy>")
    entries = render_task_patch(system_prompt=official_prompt, builtin_shell=False, builtin_fs=False,
                                bridge={"url": bridge.url, "token": bridge.token, "path": str(BRIDGE_PLUGIN)},
                                profile="sdk", provider=DEFAULT_PROVIDER, workdir=work)
    # SDK base toggle rows differ from headless; also disable remaining optional tool producers
    for rid in ("tool-plugin-manager", "tool-document", "mcp-manager", "creation-recommendations",
                "plugin-recommendations", "working-directory-context"):
        entries.append({"id": rid, "disabled": True})
    entries.insert(0, {"insert": [{"id": "llm-pi-ai", "name": "@deepseek-ai/dsh-llm-pi-ai"}]})
    patch = HERE / "probe.patch.yml"
    dump_patch(entries, patch)

    cfg = DeepSeekHarnessConfig(
        provider="ark-agent-plan", model="deepseek-v4.1-flash", cwd=str(work),
        dsh_bin=str(CLI), profile="sdk-minimal", patches=(str(patch),), dsh_home=str(home),
        env=env_with_keys(), max_tokens=4096,
    )
    t0 = time.time()
    with DeepSeekHarness(cfg) as h:
        print("started in", round(time.time() - t0, 1), "s")
        s = h.start_session()
        seen1 = []
        r1 = s.run("First turn: call get_current_weather for Paris with the tool, then reply in one short sentence. Remember the word BANANA.",
                   on_notification=lambda n: seen1.append(n))
        print("turn1 session", r1.session_id, "finish", r1.finish_reason, "final:", r1.final_response[:200])
        print("turn1 events", len(r1.events), "notifications", len(seen1))
        r2 = s.run("Second turn: which word did I ask you to remember? Reply with just that word.")
        print("turn2 session", r2.session_id, "same:", r1.session_id == r2.session_id, "finish", r2.finish_reason)
        print("turn2 final:", r2.final_response[:200])
        # inspect the SESSION LOG for the first request
        import zstandard as zstd
        log = next(home.rglob("session.v4.jsonl*"))
        if log.suffix == ".zstd":
            with open(log, "rb") as f:
                raw = zstd.ZstdDecompressor().stream_reader(f, read_across_frames=True).read().decode("utf-8")
        else:
            raw = log.read_text(encoding="utf-8")
        evs = []
        for line in raw.splitlines():
            try:
                e = json.loads(line)
            except Exception:
                continue
            if isinstance(e, dict) and "type" in e:
                evs.append(e)
        system_texts = []
        for e in evs:
            if e["type"] == "system/message":
                system_texts.append("".join(b.get("text", "") for b in e["data"]["message"]["content"]))
        headers = [e["data"]["header"] for e in evs if e["type"] == "request/header"]
        print("system/message count:", len(system_texts))
        if system_texts:
            print("first system text == official prompt:", system_texts[0] == official_prompt)
            print("first system text repr:", repr(system_texts[0][:300]))
        if headers:
            print("request tools:", [t["name"] for t in headers[0].get("tools", [])])
            print("request config:", headers[0].get("config"))
        types = {}
        for e in evs:
            types[e["type"]] = types.get(e["type"], 0) + 1
        print("log event types:", types)
        for n in seen1:
            if n.method == "session.event":
                ev = n.payload.get("event") or {}
                if ev.get("type") in ("tool/call", "tool/result", "step/start", "step/end", "turn/start", "turn/end", "user/message", "assistant/message"):
                    print("  notif:", n.payload.get("sessionId") == r1.session_id, ev.get("type"), str(ev.get("data"))[:110])
        norm = normalize_sdk(r1.events, session_id=r1.session_id, final_text=r1.final_response)
        print("normalised turn1:", norm.final_text[:80], "steps", norm.steps, "tools", [(t.name, t.status) for t in norm.tool_calls])
        print("bridge calls:", [(c.name, c.arguments, c.status) for c in bridge.calls])
        print("total secs", round(time.time() - t0, 1))
    bridge.close()


if __name__ == "__main__":
    main()
