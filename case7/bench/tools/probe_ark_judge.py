import os

import requests

KEY = os.environ["ARK_PLAN_API_KEY"]
BASE = "https://ark.cn-beijing.volces.com/api/plan/v3"
H = {"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"}

for model in ("glm-5.3", "glm-5.4", "deepseek-v4-pro", "qwen4-max", "deepseek-v4.1-flash-1017"):
    try:
        r = requests.post(
            f"{BASE}/chat/completions",
            headers=H,
            json={
                "model": model,
                "messages": [{"role": "user", "content": 'Reply with exactly: {"match": 1, "reason": "ok"}'}],
                "max_tokens": 60,
            },
            timeout=90,
        )
        txt = r.text.replace("\n", " ")[:160]
        print(f"{model:28s} {r.status_code}  {txt}")
    except Exception as e:  # noqa: BLE001
        print(f"{model:28s} ERROR {e}")