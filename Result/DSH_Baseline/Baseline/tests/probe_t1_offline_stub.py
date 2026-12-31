# -*- coding: utf-8 -*-
"""Offline end-to-end smoke for the ``dsh`` T1 method bridge (NO real model/credits).

Real Docker container + real DSH + real official audit/validators. A local
OpenAI-compatible SSE stub on the host plays the model. It verifies plumbing
(container, DSH transcript conversion, audit, validators, status, usage_norm),
not model quality. Run from the Benchmarks/case8 directory or anywhere:

    python Baseline/tests/probe_t1_offline_stub.py            # malformed YAML -> format_error
    python Baseline/tests/probe_t1_offline_stub.py --valid    # valid fixture YAML -> ok

Requires Docker Desktop running. Prints no secrets. The run directory is a
temporary directory; pass --run-dir to keep it at a chosen path.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

CASE8 = Path(__file__).resolve().parents[2] / "case8"
BENCH = CASE8.parent
BASE = BENCH / "Baseline"
HARNESS = CASE8 / "OntologyBench" / "harness"
for p in (str(BASE), str(CASE8 / "Adapter"), str(HARNESS)):
    if p not in sys.path:
        sys.path.insert(0, p)

STATE = {"calls": 0, "valid": False, "bash_ok": False}


def _send_sse(handler, obj):
    if not hasattr(handler, "_started"):
        handler.send_response(200)
        handler.send_header("Content-Type", "text/event-stream")
        handler.send_header("Cache-Control", "no-cache")
        handler.send_header("Connection", "close")
        handler.end_headers()
        handler._started = True
    line = b"data: " + json.dumps(obj, ensure_ascii=False).encode("utf-8") + b"\n\n"
    handler.wfile.write(line)
    handler.wfile.flush()


def _chunk(handler, delta, finish=None):
    _send_sse(handler, {"id": "stub-chatcmpl", "object": "chat.completion.chunk",
                        "created": int(time.time()), "model": "deepseek-v4.1-flash",
                        "choices": [{"index": 0, "delta": delta, "finish_reason": finish}]})


def _finish(handler):
    _send_sse(handler, {"id": "stub", "object": "chat.completion.chunk", "created": int(time.time()),
                        "model": "deepseek-v4.1-flash", "choices": [],
                        "usage": {"prompt_tokens": 20, "completion_tokens": 10, "total_tokens": 30}})
    handler.wfile.write(b"data: [DONE]\n\n")
    handler.wfile.flush()


def _tool_call(handler, call_id, name, args):
    _chunk(handler, {"role": "assistant", "tool_calls": [{
        "index": 0, "id": call_id, "type": "function",
        "function": {"name": name, "arguments": json.dumps(args)}}]})
    _chunk(handler, {}, "tool_calls")
    _finish(handler)


def _tool_result_messages(msgs):
    """Count tool-result messages; handles OpenAI role=tool and content-part tool_result formats."""
    n = 0
    for m in msgs:
        if m.get("role") == "tool":
            n += 1
        elif m.get("role") == "user" and isinstance(m.get("content"), list):
            n += sum(1 for c in m["content"] if isinstance(c, dict) and c.get("type") == "tool_result")
    return n


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        body = json.loads(self.rfile.read(n) or b"{}")
        names = [t.get("function", {}).get("name") for t in body.get("tools") or []]
        msgs = body.get("messages") or []
        n_tool = _tool_result_messages(msgs)
        STATE["calls"] += 1
        if n_tool == 0:
            _tool_call(self, "call_stub_bash", "bash" if "bash" in names else names[0],
                       {"command": "python3 -c \"import os; print(sorted(os.listdir('lake'))); print('sandbox OK')\"",
                        "description": "inspect lake files"})
            return
        if 1 <= n_tool <= 3:
            STATE["bash_ok"] = True
            kinds = ["semantic_model", "ontology", "mapping"]
            kind = kinds[n_tool - 1]
            path = f"out/superstore.{kind}.yaml"
            if STATE["valid"]:
                content = (HARNESS / "guide" / "examples" / f"ext_demo.{kind}.yaml").read_text(encoding="utf-8")
            else:
                content = "not: [valid yaml"
            _tool_call(self, f"call_stub_w{n_tool - 1}", "write" if "write" in names else names[0],
                       {"file_path": path, "content": content})
            return
        _chunk(self, {"role": "assistant", "content": "DONE"}, "stop")
        _finish(self)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--valid", action="store_true")
    ap.add_argument("--run-dir", default=None)
    ap.add_argument("--unit", default="superstore")
    ap.add_argument("--dataset", default="fdabench")
    a = ap.parse_args(argv)
    STATE["valid"] = a.valid
    server = ThreadingHTTPServer(("0.0.0.0", 0), Handler)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    run_dir = Path(a.run_dir) if a.run_dir else Path(tempfile.mkdtemp(prefix="t1_stub_", dir=tempfile.gettempdir()))
    from eob_t1.methods.base import RunSpec
    from dsh_t1 import DSHMethod
    import bench_core.runtime as RT
    from bench_core.patches import ProviderSpec

    os.environ["EOB_BASE_URL_DEEPSEEK"] = f"http://127.0.0.1:{port}/v1"
    os.environ["EOB_API_KEY_DEEPSEEK"] = "stub-key"
    stubprov = ProviderSpec(provider="stub", model="deepseek-v4.1-flash", api_key_env="DSH_STUB_KEY",
                            base_url=f"http://host.docker.internal:{port}/v1")
    orig_build = RT.build_env

    def build_env_stub(extra=None, key_names=None):
        env = orig_build(extra, key_names)
        env["DSH_STUB_KEY"] = "stub-key"
        return env

    RT.build_env = build_env_stub
    RT.run_oneshot.__kwdefaults__["provider"] = stubprov
    os.environ["DSH_STUB_KEY"] = "stub-key"
    spec = RunSpec(method="dsh", model="deepseek", dataset=a.dataset, unit=a.unit, lake=CASE8 / "eob-lake",
                   out=run_dir, options={"timeout": 180, "keep_work": True})
    try:
        res = DSHMethod().execute(spec)
        print("RESULT status:", res.status, "| detail:", str(res.detail)[:500])
        print("run_dir:", run_dir, "| stub calls:", STATE["calls"], "| bash_ok:", STATE["bash_ok"])
        for f in ("run.json", "usage.json", "cli-info.json", "audit.json", "transcript.jsonl"):
            p = run_dir / f
            if p.exists():
                print("---", f, p.stat().st_size)
                print(p.read_text(encoding="utf-8")[:1200])
        return 0
    finally:
        server.shutdown()


if __name__ == "__main__":
    sys.exit(main())
