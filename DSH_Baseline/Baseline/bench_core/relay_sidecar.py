# -*- coding: utf-8 -*-
"""Minimal TCP relay sidecar for isolated benchmark containers.

The agent container has NO route to the public Internet and only joins an
internal Docker network.  DSH still needs to reach the host-side ModelRelay to
call the model.  On Docker Desktop/Linux the host gateway is not reachable from
an ``--internal`` network, so this tiny sidecar is started by
``bench_core.container`` and attached to:

  * the default bridge (outbound route to the host relay only), and
  * the per-run internal network, under the alias ``bench-relay``.

It forwards a single TCP listener (8080 inside the sidecar) to the host-side
ModelRelay port.  It never sees the real provider API key or upstream URL: the
host relay still validates the per-run bearer token and substitutes the key.
Only the agent's internal network can resolve ``bench-relay``; the sidecar
exposes no other service.
"""
from __future__ import annotations

import socket
import socketserver
import sys
import threading


def _pipe(src: socket.socket, dst: socket.socket) -> None:
    try:
        while True:
            data = src.recv(65536)
            if not data:
                break
            dst.sendall(data)
    except OSError:
        pass
    finally:
        try:
            dst.shutdown(socket.SHUT_WR)
        except OSError:
            pass


def _serve_connection(client: socket.socket, upstream_host: str, upstream_port: int) -> None:
    try:
        upstream = socket.create_connection((upstream_host, upstream_port), timeout=15)
    except OSError:
        try:
            client.close()
        except OSError:
            pass
        return
    client.settimeout(None)
    upstream.settimeout(None)
    forward = threading.Thread(target=_pipe, args=(client, upstream), daemon=True)
    forward.start()
    _pipe(upstream, client)
    forward.join(timeout=5)
    for s in (client, upstream):
        try:
            s.close()
        except OSError:
            pass


class _Handler(socketserver.BaseRequestHandler):
    upstream_host: str = "host.docker.internal"
    upstream_port: int = 8000

    def handle(self) -> None:  # noqa: D401
        _serve_connection(self.request, self.upstream_host, self.upstream_port)


class _Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) != 3:
        print("usage: relay_sidecar.py LISTEN_PORT UPSTREAM_HOST UPSTREAM_PORT", file=sys.stderr)
        return 2
    listen_port, upstream_host, upstream_port = int(argv[0]), argv[1], int(argv[2])
    _Handler.upstream_host = upstream_host
    _Handler.upstream_port = upstream_port
    with _Server(("0.0.0.0", listen_port), _Handler) as srv:
        srv.serve_forever()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
