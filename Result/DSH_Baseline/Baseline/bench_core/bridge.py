"""Benchmark-side HTTP tool bridge.

Adapters register :class:`ToolSpec` objects whose handlers run in-process against
the official benchmark environment. DSH loads ``plugins/bridge/index.mjs`` as a
native tool plugin; it asks this server for the manifest once at startup and POSTs
every tool call back with the original tool name and parsed JSON arguments.
State (databases, containers, simulators) never leaves the adapter process.
"""
from __future__ import annotations

import json
import secrets
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

from .contract import ToolOutcome, ToolSpec


class ToolBridge:
    def __init__(self, token: str | None = None, host: str = "127.0.0.1", port: int = 0):
        # None = no auth (in-process tests only); runners pass a fresh random token.
        self.token = token
        self.host, self.port = host, port
        self._specs: dict[str, ToolSpec] = {}
        self._order: list[str] = []
        self.calls: list[ToolOutcome] = []
        self._lock = threading.Lock()
        self._server: ThreadingHTTPServer | None = None
        self._thread: threading.Thread | None = None

    # -- registration ---------------------------------------------------------
    def register(self, spec: ToolSpec) -> None:
        if spec.name in self._specs:
            raise ValueError(f"duplicate bridge tool: {spec.name}")
        if spec.handler is None:
            raise ValueError(f"bridge tool {spec.name} needs a handler")
        self._specs[spec.name] = spec
        self._order.append(spec.name)

    def manifest(self) -> dict:
        return {"tools": [{
            "name": self._specs[n].name,
            "description": self._specs[n].description or self._specs[n].name,
            "inputSchema": self._specs[n].input_schema or {"type": "object", "properties": {}},
        } for n in self._order]}

    # -- call handling --------------------------------------------------------
    def call(self, name: str, arguments: Any, call_id: str = "") -> dict:
        spec = self._specs.get(name)
        if spec is None:
            return {"ok": False, "content": f"Unknown tool: {name}", "conclude_turn": False}
        args = arguments if isinstance(arguments, dict) else {}
        tc = ToolOutcome(call_id=call_id, name=name, arguments=args, status="pending")
        try:
            if spec.validate is not None:
                spec.validate(args)
            raw = spec.handler(args)
        except Exception as exc:  # benchmark tool failure is a model-visible tool error
            tc.status, tc.result = "error", f"{type(exc).__name__}: {exc}"
            with self._lock:
                self.calls.append(tc)
            return {"ok": False, "content": tc.result, "conclude_turn": False}
        conclude = False
        images = None
        if isinstance(raw, dict) and ("content" in raw or "conclude_turn" in raw or "images" in raw) and set(raw) <= {"content", "conclude_turn", "raw", "images"}:
            content = raw.get("content", "")
            conclude = bool(raw.get("conclude_turn", False))
            images = raw.get("images")
        else:
            content = raw
        if not isinstance(content, str):
            content = json.dumps(content, ensure_ascii=False, default=str)
        tc.status, tc.result = "completed", content
        with self._lock:
            self.calls.append(tc)
        out = {"ok": True, "content": content, "conclude_turn": conclude}
        if images:
            # Multimodal (OSINT) bridge variant: base64 image blocks travel to the
            # plugin only, which commits them to DSH's attachment store. They are
            # not kept in the text-only call log above.
            out["images"] = images
        return out

    # -- lifecycle ------------------------------------------------------------
    def start(self) -> "ToolBridge":
        bridge = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, fmt, *args):  # keep stdout/stderr clean
                return

            def _authorized(self) -> bool:
                return not bridge.token or self.headers.get("X-Bridge-Token") == bridge.token

            def _send(self, code: int, doc: dict) -> None:
                body = json.dumps(doc, ensure_ascii=False).encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                if not self._authorized():
                    return self._send(403, {"error": "forbidden"})
                if self.path.split("?")[0] == "/manifest":
                    return self._send(200, bridge.manifest())
                if self.path.split("?")[0] == "/health":
                    return self._send(200, {"ok": True})
                self._send(404, {"error": "not found"})

            def do_POST(self):
                if not self._authorized():
                    return self._send(403, {"error": "forbidden"})
                if self.path.split("?")[0] != "/call":
                    return self._send(404, {"error": "not found"})
                try:
                    n = int(self.headers.get("Content-Length") or 0)
                    payload = json.loads(self.rfile.read(n).decode("utf-8")) if n else {}
                except Exception as exc:
                    return self._send(400, {"ok": False, "content": f"bad request: {exc}", "conclude_turn": False})
                out = bridge.call(str(payload.get("name", "")), payload.get("arguments"), str(payload.get("callId", "")))
                self._send(200, out)

        class _Server(ThreadingHTTPServer):
            daemon_threads = True

            def handle_error(self, request, client_address):
                # A closing DSH process may reset an idle keep-alive connection; that
                # is not a bridge failure and must not pollute the run logs.
                import sys

                exc = sys.exc_info()[1]
                if isinstance(exc, (ConnectionResetError, ConnectionAbortedError, BrokenPipeError)):
                    return
                super().handle_error(request, client_address)

        self._server = _Server((self.host, self.port), Handler)
        self.port = self._server.server_address[1]
        self._thread = threading.Thread(target=self._server.serve_forever, name="bench-tool-bridge", daemon=True)
        self._thread.start()
        return self

    @property
    def url(self) -> str:
        return f"http://{self.host}:{self.port}"

    @property
    def tool_names(self) -> list[str]:
        return list(self._order)

    def close(self) -> None:
        if self._server is not None:
            self._server.shutdown()
            self._server.server_close()
            self._server = None
        if self._thread is not None:
            self._thread.join(timeout=5)
            self._thread = None

    def __enter__(self) -> "ToolBridge":
        return self.start()

    def __exit__(self, *exc) -> None:
        self.close()
