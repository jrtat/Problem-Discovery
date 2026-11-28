#!/usr/bin/env python
"""在 OpenCode Go 网关上跑冠军方案：给所有出站请求注入 x-opencode-session。

OpenCode Go 网关强制要求 `x-opencode-session`，缺失返回 400 MissingSessionID。
冠军方案里有两类客户端：
  1. pydantic-ai 的 `create_async_http_client()`（主 agent / 各 subagent）
  2. 直接 `OpenAI(base_url=...)` 的 openai SDK（视频 ASR initial_prompt、frame_html）
只有 1 能通过改 `_build_http_client` 覆盖，2 是 SDK 内部自建 httpx client。
因此这里在 httpx 层做：只对 opencode.ai 的请求补 header，不影响其它出站流量。

用法（cwd=仓库根，PYTHONPATH=src:src/data_agent_baseline）：
    python /path/to/_deploy/oc_launch.py --only-tasks task_10 --max-parallel 1
"""
from __future__ import annotations

import os
import runpy
import sys
import uuid
from pathlib import Path

import httpx

REPO = Path(__file__).resolve().parents[1] / "dataspace_champion"
ENTRY = REPO / "src" / "data_agent_baseline" / "zz_agent_v2.py"
GATE_HOST = "opencode.ai"


def install_httpx_hook(session: str, ua: str) -> None:
    orig_send = httpx.AsyncClient.send

    async def send(self, request, *args, **kwargs):  # noqa: ANN001, ANN202
        try:
            host = request.url.host or ""
            if GATE_HOST in host:
                if "x-opencode-session" not in request.headers:
                    request.headers["x-opencode-session"] = session
                request.headers["user-agent"] = ua
        except Exception:  # noqa: BLE001
            pass
        return await orig_send(self, request, *args, **kwargs)

    httpx.AsyncClient.send = send

    orig_send_sync = httpx.Client.send

    def send_sync(self, request, *args, **kwargs):  # noqa: ANN001, ANN202
        try:
            host = request.url.host or ""
            if GATE_HOST in host:
                if "x-opencode-session" not in request.headers:
                    request.headers["x-opencode-session"] = session
                request.headers["user-agent"] = ua
        except Exception:  # noqa: BLE001
            pass
        return orig_send_sync(self, request, *args, **kwargs)

    httpx.Client.send = send_sync


def main() -> None:
    session = os.environ.get("OC_SESSION") or str(uuid.uuid4())
    os.environ["OC_SESSION"] = session
    ua = os.environ.get("OC_USER_AGENT", "dataspace-champion-top1/1.0")

    install_httpx_hook(session, ua)

    # 双保险：pydantic-ai 侧那一条路径
    import tools_v2.general_tools as gt  # noqa: PLC0415

    orig = gt._build_http_client

    def patched():  # noqa: ANN202
        client = orig()
        client.headers["x-opencode-session"] = session
        client.headers["user-agent"] = ua
        return client

    gt._build_http_client = patched
    print(f"[oc_launch] session={session} ua={ua} model={os.environ.get('DEFAULT_MODEL_NAME')}")

    sys.argv = [str(ENTRY)] + sys.argv[1:]
    runpy.run_path(str(ENTRY), run_name="__main__")


if __name__ == "__main__":
    main()
