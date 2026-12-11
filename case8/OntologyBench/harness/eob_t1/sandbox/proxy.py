"""Host-side allowlisting HTTP CONNECT proxy for network=llm_only.

Only CONNECT host:443 (or plain-HTTP requests) to hosts in the allowlist are relayed; everything else gets 403.
Listens on 127.0.0.1:<port> and, optionally, a Unix socket (for the userns backend). Runs in a daemon thread.
"""
from __future__ import annotations

import os
import socket
import threading
from urllib.parse import urlsplit


class AllowlistProxy:
    def __init__(self, allow_hosts: list[str], port: int = 0, unix_path: str | None = None, log=None):
        self.allow = {h.lower() for h in allow_hosts}
        self.log = log or (lambda *_: None)
        self.tcp = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.tcp.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.tcp.bind(("127.0.0.1", port))
        self.tcp.listen(128)
        self.port = self.tcp.getsockname()[1]
        self.unix_path = unix_path
        self.unix = None
        if unix_path:
            if os.path.exists(unix_path):
                os.unlink(unix_path)
            self.unix = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            self.unix.bind(unix_path)
            os.chmod(unix_path, 0o666)
            self.unix.listen(128)
        self.denied: list[str] = []
        self.allowed: list[str] = []

    def allowed_host(self, host: str) -> bool:
        host = host.lower().strip("[]")
        return host in self.allow or any(host.endswith("." + a) for a in self.allow)

    def start(self) -> "AllowlistProxy":
        for server in [self.tcp] + ([self.unix] if self.unix else []):
            threading.Thread(target=self._accept, args=(server,), daemon=True).start()
        return self

    def close(self) -> None:
        for s in [self.tcp, self.unix]:
            if s:
                try:
                    s.close()
                except OSError:
                    pass
        if self.unix_path and os.path.exists(self.unix_path):
            os.unlink(self.unix_path)

    def _accept(self, server: socket.socket) -> None:
        while True:
            try:
                client, _ = server.accept()
            except OSError:
                return
            threading.Thread(target=self._handle, args=(client,), daemon=True).start()

    @staticmethod
    def _pipe(a: socket.socket, b: socket.socket) -> None:
        try:
            while data := a.recv(65536):
                b.sendall(data)
        except OSError:
            pass
        finally:
            for s in (a, b):
                try:
                    s.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass

    def _handle(self, client: socket.socket) -> None:
        try:
            head = b""
            while b"\r\n\r\n" not in head and len(head) < 65536:
                chunk = client.recv(4096)
                if not chunk:
                    return
                head += chunk
            line = head.split(b"\r\n", 1)[0].decode("latin-1")
            method, target, _ = line.split(" ", 2)
            if method.upper() == "CONNECT":
                host, _, port = target.rpartition(":")
                port = int(port or 443)
            else:
                parts = urlsplit(target)
                host, port = parts.hostname or "", parts.port or 80
            if not self.allowed_host(host):
                self.denied.append(host)
                self.log(f"proxy deny {host}:{port}")
                client.sendall(b"HTTP/1.1 403 Forbidden\r\nContent-Length: 0\r\n\r\n")
                client.close()
                return
            self.allowed.append(host)
            upstream = socket.create_connection((host, port), timeout=30)
            upstream.settimeout(None)
            if method.upper() == "CONNECT":
                client.sendall(b"HTTP/1.1 200 Connection Established\r\n\r\n")
                rest = head.split(b"\r\n\r\n", 1)[1]
            else:
                rest = head
            if rest:
                upstream.sendall(rest)
            threading.Thread(target=self._pipe, args=(client, upstream), daemon=True).start()
            self._pipe(upstream, client)
        except Exception as error:  # noqa: BLE001
            self.log(f"proxy error {error!r}")
            try:
                client.close()
            except OSError:
                pass
