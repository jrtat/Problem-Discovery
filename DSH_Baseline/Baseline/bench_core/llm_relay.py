# -*- coding: utf-8 -*-
"""Host-side model relay for containerised DSH tasks.

The container needs to reach the model API, but the real provider API key must
never enter the container: a shell-capable model could read its own environment
or /proc to exfiltrate it. The relay is a tiny HTTP server on the host that

  * listens on the Docker host gateway (all interfaces / random port),
  * accepts ONLY ``POST /v1/chat/completions`` carrying a random per-run token,
  * forwards that request to the single configured upstream endpoint, replacing
    the token with the real provider credential from host memory,
  * streams the upstream SSE response straight back to DSH.

The container only ever sees ``apiKeyEnv = <random relay token>`` and the relay
URL. It cannot ask the relay for any other upstream or path.
"""
from __future__ import annotations

import json
import os
import secrets
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

import requests


class ModelRelay:
    def __init__(self, upstream_base_url: str, api_key: str, *, bind: str = "0.0.0.0",
                 token: str | None = None, request_timeout: tuple[float, float] = (15.0, 3600.0),
                 log: list[dict] | None = None,
                 extra_headers: dict[str, str] | None = None):
        if not upstream_base_url:
            raise ValueError("relay needs an upstream base_url")
        base = upstream_base_url.rstrip("/")
        # Opt-in: when the shared ledger gateway is configured, the host relay
        # targets that loopback gateway with a placeholder key. The gateway
        # holds the real provider credential and applies the global rolling
        # request/token limits to agent, judge and simulator calls alike.
        gateway = os.environ.get("BENCH_RATE_GATEWAY", "").strip()
        if gateway and "/v1" in base:
            base = gateway.rstrip("/")
            api_key = "local-gateway-only"
        if base.endswith("/chat/completions"):
            self.upstream_url = base
        else:
            self.upstream_url = base + "/chat/completions"
        self.api_key = api_key
        self.token = token or secrets.token_urlsafe(24)
        self.request_timeout = request_timeout
        self.log = log if log is not None else []
        # Provider-specific routing headers (e.g. x-opencode-session), supplied
        # by the host-side ProviderSpec, never credentials read from the container.
        self.extra_headers = dict(extra_headers or {})
        relay = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *a):  # never print headers/tokens
                return

            def _json(self, status: int, obj: dict):
                data = json.dumps(obj).encode("utf-8")
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def do_POST(self):  # noqa: N802
                path = urlsplit(self.path).path.rstrip("/")
                if path != "/v1/chat/completions":
                    self._json(403, {"error": {"message": "relay only serves /v1/chat/completions"}})
                    return
                auth = self.headers.get("Authorization", "")
                supplied = auth[7:] if auth.lower().startswith("bearer ") else ""
                if not secrets.compare_digest(supplied, relay.token):
                    self._json(401, {"error": {"message": "invalid relay token"}})
                    return
                try:
                    length = int(self.headers.get("Content-Length") or 0)
                except ValueError:
                    length = 0
                if length <= 0 or length > 64 * 1024 * 1024:
                    self._json(413, {"error": {"message": "bad request size"}})
                    return
                body = self.rfile.read(length)
                headers = {"Authorization": "Bearer " + relay.api_key, "Content-Type": "application/json",
                           "Accept": self.headers.get("Accept", "text/event-stream")}
                headers.update(relay.extra_headers)
                relay.log.append({"path": path, "bytes": length, "started": True})
                try:
                    up = requests.post(relay.upstream_url, data=body, headers=headers, stream=True,
                                       timeout=relay.request_timeout)
                except Exception as exc:  # noqa: BLE001
                    relay.log[-1]["error"] = type(exc).__name__
                    self._json(502, {"error": {"message": f"relay upstream error: {type(exc).__name__}"}})
                    return
                try:
                    relay.log[-1]["status"] = up.status_code
                    self.send_response(up.status_code)
                    ctype = up.headers.get("Content-Type") or "application/json"
                    self.send_header("Content-Type", ctype)
                    self.send_header("Cache-Control", "no-cache")
                    self.send_header("Connection", "close")
                    self.end_headers()
                    self.close_connection = True
                    for chunk in up.iter_content(chunk_size=8192):
                        if chunk:
                            self.wfile.write(chunk)
                            self.wfile.flush()
                except (BrokenPipeError, ConnectionResetError):
                    pass
                finally:
                    up.close()

        self._server = ThreadingHTTPServer((bind, 0), Handler)
        self._server.daemon_threads = True
        self._thread = threading.Thread(target=self._server.serve_forever, name="dsh-model-relay", daemon=True)

    @property
    def port(self) -> int:
        return self._server.server_address[1]

    def start(self) -> "ModelRelay":
        self._thread.start()
        return self

    @property
    def container_base_url(self) -> str:
        return f"http://host.docker.internal:{self.port}/v1"

    def close(self) -> None:
        try:
            self._server.shutdown()
            self._server.server_close()
        except Exception:
            pass

    def __enter__(self):
        return self.start()

    def __exit__(self, *exc):
        self.close()
        return False
