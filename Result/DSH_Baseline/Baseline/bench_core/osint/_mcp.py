"""Minimal stdio MCP client (newline-delimited JSON-RPC 2.0), stdlib only."""
from __future__ import annotations

import json
import os
import queue
import subprocess
import threading
import time

from ._core import subprocess_flags


class McpError(RuntimeError):
    pass


class StdioMcpClient:
    """Long-lived MCP server over stdio, with timeouts and tree-kill on close."""

    def __init__(self, argv, env=None, cwd=None, name="mcp"):
        self.argv = argv
        self.env = env
        self.cwd = cwd
        self.name = name
        self.proc = None
        self._q = queue.Queue()
        self._n = 0
        self._lock = threading.Lock()
        self._write_lock = threading.Lock()
        self._stderr_tail = []

    def _reader(self, pipe):
        try:
            for line in iter(pipe.readline, b""):
                self._q.put(line)
        except Exception:
            pass

    def _err_reader(self, pipe):
        try:
            for line in iter(pipe.readline, b""):
                try:
                    self._stderr_tail.append(line.decode("utf-8", "replace"))
                except Exception:
                    pass
                del self._stderr_tail[:-40]
        except Exception:
            pass

    def _start(self, timeout=90.0):
        self._n = 0
        self.proc = subprocess.Popen(
            self.argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            env=self.env, cwd=self.cwd, creationflags=subprocess_flags(),
        )
        self._q = queue.Queue()
        self._stderr_tail = []
        threading.Thread(target=self._reader, args=(self.proc.stdout,), daemon=True).start()
        threading.Thread(target=self._err_reader, args=(self.proc.stderr,), daemon=True).start()
        self._rpc("initialize", {"protocolVersion": "2024-11-05", "capabilities": {},
                                 "clientInfo": {"name": "osint-toolbox", "version": "1.0"}},
                  timeout=timeout)
        self._notify("notifications/initialized", {})

    def _ensure(self, timeout=90.0):
        if self.proc is not None and self.proc.poll() is not None:
            self.close()
        if self.proc is None:
            self._start(timeout=timeout)

    def _write(self, msg):
        if self.proc is None:
            raise McpError(self.name + " server is not running")
        try:
            with self._write_lock:
                self.proc.stdin.write((json.dumps(msg, ensure_ascii=False) + "\n").encode("utf-8"))
                self.proc.stdin.flush()
        except (BrokenPipeError, OSError, ValueError, AttributeError) as exc:
            raise McpError(f"{self.name} pipe closed: {exc}") from exc

    def _notify(self, method, params):
        self._write({"jsonrpc": "2.0", "method": method, "params": params})

    def _rpc(self, method, params, timeout=120.0):
        with self._lock:
            self._n += 1
            n = self._n
        if self.proc is None or self.proc.poll() is not None:
            raise McpError(self.name + " server is not running")
        self._write({"jsonrpc": "2.0", "id": n, "method": method, "params": params})
        end = time.time() + timeout
        while True:
            left = end - time.time()
            if left <= 0:
                raise McpError(f"{self.name} {method} timed out after {timeout:.0f}s")
            try:
                line = self._q.get(timeout=min(0.3, left))
            except queue.Empty:
                if self.proc.poll() is not None:
                    tail = " | ".join(x.strip() for x in self._stderr_tail[-3:])[:400]
                    raise McpError(f"{self.name} server exited: {tail}")
                continue
            try:
                obj = json.loads(line)
            except Exception:
                continue
            if not isinstance(obj, dict):
                continue
            if obj.get("id") == n:
                if "error" in obj:
                    raise McpError(f"{self.name}: {obj['error']}")
                return obj.get("result") or {}

    def request(self, method, params=None, timeout=120.0, startup_timeout=90.0):
        self._ensure(timeout=startup_timeout)
        return self._rpc(method, params or {}, timeout=timeout)

    def list_tools(self, timeout=90.0):
        return self.request("tools/list", {}, timeout=timeout, startup_timeout=timeout).get("tools", [])

    def call_tool(self, tool, arguments, timeout=120.0, startup_timeout=90.0):
        res = self.request("tools/call", {"name": tool, "arguments": arguments},
                           timeout=timeout, startup_timeout=startup_timeout)
        if res.get("isError"):
            raise McpError(self.content_text(res)[:2000] or f"{tool} failed")
        return res

    @staticmethod
    def content_text(res):
        parts = []
        for c in res.get("content") or []:
            if not isinstance(c, dict):
                continue
            if c.get("type") == "text":
                parts.append(str(c.get("text", "")))
            elif c.get("type") == "resource":
                reso = c.get("resource") or {}
                if reso.get("text"):
                    parts.append(str(reso["text"]))
        return "\n".join(p for p in parts if p)

    def close(self):
        p = self.proc
        self.proc = None
        if p is None:
            return
        try:
            if os.name == "nt":
                subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)],
                               capture_output=True, timeout=15, creationflags=subprocess_flags())
            else:
                p.terminate()
        except Exception:
            try:
                p.kill()
            except Exception:
                pass
        for stream in (p.stdin, p.stdout, p.stderr):
            try:
                stream.close()
            except Exception:
                pass
        try:
            p.wait(timeout=5)
        except Exception:
            pass
