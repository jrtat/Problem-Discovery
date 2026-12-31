import json
import os

import requests

key = os.environ["QWEN_TOKENPLAN_API_KEY"]
r = requests.post(
    "https://token-plan.maas.qianwenaiapi.com/compatible-mode/v1/chat/completions",
    headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
    json={
        "model": "glm-5.3",
        "messages": [{"role": "user", "content": 'Reply with exactly: {"match": 1, "reason": "ok"}'}],
        "max_tokens": 80,
    },
    timeout=90,
)
print("HTTP", r.status_code)
print(r.text[:500])