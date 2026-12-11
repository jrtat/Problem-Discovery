import os

import requests

KEY = os.environ["ARK_PLAN_API_KEY"]
BASE = "https://ark.cn-beijing.volces.com/api/plan/v3"
H = {"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"}

body = {
    "model": "deepseek-v4.1-flash-1017",
    "messages": [{"role": "user", "content": "What is 2+2? Use the calc tool."}],
    "tools": [
        {
            "type": "function",
            "function": {
                "name": "calc",
                "description": "evaluate an expression",
                "parameters": {"type": "object", "properties": {"expr": {"type": "string"}}, "required": ["expr"]},
            },
        }
    ],
    "max_tokens": 200,
}
r = requests.post(f"{BASE}/chat/completions", headers=H, json=body, timeout=90)
print("HTTP", r.status_code)
print(r.text[:700])