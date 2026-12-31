import os

import requests

KEY = os.environ["OPENCODE_API_KEY"]
BASE = "https://opencode.ai/inference/go/openai/v1"
H = {
    "Authorization": f"Bearer {KEY}",
    "Content-Type": "application/json",
    "x-opencode-session": "probe-iceman",
}

for model in ("iceman-contributor-free", "hy4-flash"):
    try:
        r = requests.post(
            f"{BASE}/chat/completions",
            headers=H,
            json={
                "model": model,
                "messages": [{"role": "user", "content": "Reply with the single word ok."}],
                "max_tokens": 20,
            },
            timeout=90,
        )
        body = r.text.replace("\n", " ")[:260]
        print(f"{model:28s} {r.status_code}  {body}")
    except Exception as e:  # noqa: BLE001
        print(f"{model:28s} ERROR {e}")