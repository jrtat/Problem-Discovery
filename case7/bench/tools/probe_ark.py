import os

import requests

KEY = os.environ["ARK_PLAN_API_KEY"]
BASE = "https://ark.cn-beijing.volces.com/api/plan/v3"
H = {"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"}

r = requests.get(f"{BASE}/models", headers=H, timeout=60)
print("GET /models ->", r.status_code)
print(r.text[:800])

for model in ("deepseek-v4.1-flash-1017", "deepseek-v3.1", "deepseek-v4-pro", "doubao-seed-1.6"):
    try:
        r = requests.post(
            f"{BASE}/chat/completions",
            headers=H,
            json={"model": model, "messages": [{"role": "user", "content": "hi"}], "max_tokens": 8},
            timeout=60,
        )
        print(f"chat {model} -> {r.status_code} {r.text[:200]}")
    except Exception as e:  # noqa: BLE001
        print(f"chat {model} -> ERROR {e}")