"""探测 OpenCode Go 端点：模型列表 + 一次最小 chat 请求。"""

import json
import os
import uuid

import requests

BASE = "https://opencode.ai/inference/go/openai/v1"
KEY = os.environ["OC_KEY"]
H = {
    "Authorization": f"Bearer {KEY}",
    "x-opencode-session": os.environ.get("OC_SESSION") or str(uuid.uuid4()),
    "Content-Type": "application/json",
}
PROXY = os.environ.get("PROBE_PROXY")
kw = {"timeout": 60}
if PROXY:
    kw["proxies"] = {"http": PROXY, "https": PROXY}

print("== /models ==")
try:
    r = requests.get(f"{BASE}/models", headers=H, **kw)
    print(r.status_code)
    data = r.json()
    for m in data.get("data", [])[:40]:
        print("  ", m.get("id"))
except Exception as exc:
    print("FAILED", type(exc).__name__, exc)

print("\n== chat ==")
for model in ["deepseek-v4.1-flash", "gpt-5", "claude-sonnet-4-5"]:
    try:
        r = requests.post(
            f"{BASE}/chat/completions",
            headers=H,
            json={
                "model": model,
                "messages": [{"role": "user", "content": "Reply with exactly: PONG"}],
                "max_tokens": 16,
            },
            **kw,
        )
        body = r.text[:300].replace("\n", " ")
        print(f"{model:24} {r.status_code} {body}")
    except Exception as exc:
        print(f"{model:24} FAILED {type(exc).__name__} {exc}")