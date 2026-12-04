"""测端点是否支持 function calling（NYU baseline 全靠它）。"""

import json
import os
import uuid

import requests

BASE = "https://opencode.ai/inference/go/openai/v1"
H = {
    "Authorization": f"Bearer {os.environ['OC_KEY']}",
    "x-opencode-session": str(uuid.uuid4()),
    "Content-Type": "application/json",
}
TOOLS = [{
    "type": "function",
    "function": {
        "name": "run_command",
        "description": "Run a shell command in the container",
        "parameters": {
            "type": "object",
            "properties": {"command": {"type": "string", "description": "the command"}},
            "required": ["command"],
        },
    },
}]

for model in os.environ["OC_MODELS"].split(","):
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": "You are a CTF agent. Use tools."},
            {"role": "user", "content": "List the files in the current directory."},
        ],
        "tools": TOOLS,
        "tool_choice": "auto",
        "max_tokens": 256,
    }
    try:
        r = requests.post(f"{BASE}/chat/completions", headers=H, json=payload, timeout=120)
        if r.status_code != 200:
            print(f"{model:22} HTTP {r.status_code} {r.text[:160]}")
            continue
        msg = r.json()["choices"][0]["message"]
        tcs = msg.get("tool_calls") or []
        if tcs:
            fn = tcs[0]["function"]
            print(f"{model:22} OK  tool_call: {fn['name']}({fn['arguments'][:60]})")
        else:
            print(f"{model:22} OK  no tool_call, content={str(msg.get('content'))[:80]}")
    except Exception as exc:
        print(f"{model:22} FAILED {type(exc).__name__} {str(exc)[:100]}")