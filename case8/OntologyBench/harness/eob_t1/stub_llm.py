"""A local OpenAI-compatible stub model for smoke tests (no real API key needed).

    python -m eob_t1.stub_llm --port 18080

Endpoints: POST /v1/chat/completions, /v1/embeddings, /v1/ranking and /v1/retrieval/.../reranking (NIM rerank),
GET /v1/models. Chat answers:
- a `code` tool (OGDA / smolagents CodeAgent): Python that lists the lake and probes the sandbox, then final_answer;
- response_format json_schema, or any other function tool: a minimal instance of the JSON schema;
- otherwise "{}".
Every request is appended to --log as JSON lines (method, path, model, tool names), never request bodies' secrets.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PROBE_CODE = (
    "import os\n"
    "try:\n    root = LAKE_ROOT\nexcept Exception:\n    root = None\n"
    "print('lake files:', sorted(os.listdir(str(root)))[:5] if root else 'no LAKE_ROOT in this role')\n"
    "for outside in ('/Users', '/root', '/data', '/home'):\n"
    "    if os.path.isdir(outside):\n"
    "        try:\n            os.listdir(outside); print('READ OUTSIDE OK', outside)\n"
    "        except Exception as e:\n            print('outside read blocked:', outside, repr(e)[:60])\n"
    "final_answer(ANSWER)\n")
ANSWERS = {"verdicts": '{"verdicts": []}',
           "reviewed": '{"claims": [], "reviewed": [], "summary": "stub", "unresolved": []}',
           "claims": '{"claims": [], "summary": "stub", "unresolved": []}'}


def instance(schema: dict, defs: dict | None = None, depth: int = 0):
    defs = defs or schema.get("$defs") or schema.get("definitions") or {}
    if depth > 12:
        return None
    if "$ref" in schema:
        return instance(defs.get(schema["$ref"].split("/")[-1], {}), defs, depth + 1)
    for key in ("anyOf", "oneOf"):
        if key in schema:
            options = [s for s in schema[key] if s.get("type") != "null"] or schema[key]
            return instance(options[0], defs, depth + 1)
    if "allOf" in schema:
        merged: dict = {}
        for part in schema["allOf"]:
            value = instance(part, defs, depth + 1)
            if isinstance(value, dict):
                merged.update(value)
        return merged
    if "const" in schema:
        return schema["const"]
    if "enum" in schema:
        return schema["enum"][0]
    if "default" in schema:
        return schema["default"]
    kind = schema.get("type")
    if isinstance(kind, list):
        kind = next((k for k in kind if k != "null"), "null")
    if kind == "object" or "properties" in schema:
        props = schema.get("properties", {})
        return {name: instance(sub, defs, depth + 1) for name, sub in props.items()
                if name in schema.get("required", list(props))}
    if kind == "array":
        return [] if schema.get("minItems", 0) == 0 else [instance(schema.get("items", {}), defs, depth + 1)]
    return {"string": "stub", "integer": 0, "number": 0.0, "boolean": False, "null": None}.get(kind, "stub")


def embedding(text: str, dim: int) -> list[float]:
    digest = hashlib.sha256(text.encode()).digest()
    raw = [((digest[i % 32] + i * 31) % 255) / 255.0 - 0.5 for i in range(dim)]
    norm = math.sqrt(sum(v * v for v in raw)) or 1.0
    return [v / norm for v in raw]


class Handler(BaseHTTPRequestHandler):
    log_path: str | None = None
    lock = threading.Lock()

    def log_message(self, *args):  # silence default stderr logging
        pass

    def _send(self, payload: dict, status: int = 200) -> None:
        data = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _record(self, body: dict, kind: str) -> None:
        if not self.log_path:
            return
        tools = [t.get("function", {}).get("name") for t in body.get("tools") or []]
        with self.lock, open(self.log_path, "a") as out:
            out.write(json.dumps({"t": time.time(), "path": self.path, "kind": kind, "model": body.get("model"),
                                  "tools": tools}) + "\n")

    def do_GET(self):  # noqa: N802
        if self.path.rstrip("/").endswith("/models"):
            self._send({"object": "list", "data": [{"id": "stub", "object": "model"}]})
        else:
            self._send({"status": "ok"})

    def do_POST(self):  # noqa: N802
        length = int(self.headers.get("Content-Length") or 0)
        body = json.loads(self.rfile.read(length) or b"{}")
        if self.path.endswith("/embeddings"):
            inputs = body.get("input")
            inputs = [inputs] if isinstance(inputs, str) else inputs or []
            dim = int(body.get("dimensions") or 2048)
            self._record(body, "embeddings")
            self._send({"object": "list", "model": body.get("model"),
                        "data": [{"object": "embedding", "index": i, "embedding": embedding(str(x), dim)}
                                 for i, x in enumerate(inputs)],
                        "usage": {"prompt_tokens": 1, "total_tokens": 1}})
            return
        if "rank" in self.path:
            passages = body.get("passages") or body.get("documents") or []
            self._record(body, "rerank")
            self._send({"rankings": [{"index": i, "logit": -float(i)} for i in range(len(passages))],
                        "results": [{"index": i, "relevance_score": 1.0 / (i + 1)} for i in range(len(passages))]})
            return
        self._record(body, "chat")
        tools = body.get("tools") or []
        names = [t.get("function", {}).get("name") for t in tools]
        message: dict = {"role": "assistant", "content": None}
        finish = "stop"
        if "code" in names:
            text = json.dumps(body.get("messages", []))
            kind = "verdicts" if 'final_answer({\\"verdicts' in text or "verdicts" in text[:4000] else \
                "reviewed" if '\\"reviewed\\"' in text else "claims"
            args = {"thought": "Probe the lake and the sandbox.", "code": PROBE_CODE.replace("ANSWER", ANSWERS[kind])}
            message["tool_calls"] = [{"id": "call_stub", "type": "function",
                                      "function": {"name": "code", "arguments": json.dumps(args)}}]
            finish = "tool_calls"
        elif tools:
            fn = tools[0]["function"]
            args = instance(fn.get("parameters") or {})
            message["tool_calls"] = [{"id": "call_stub", "type": "function",
                                      "function": {"name": fn["name"], "arguments": json.dumps(args)}}]
            finish = "tool_calls"
        else:
            fmt = body.get("response_format") or {}
            if fmt.get("type") == "json_schema":
                message["content"] = json.dumps(instance(fmt.get("json_schema", {}).get("schema", {})))
            else:
                message["content"] = "{}"
        self._send({"id": "stub", "object": "chat.completion", "created": int(time.time()), "model": body.get("model"),
                    "choices": [{"index": 0, "message": message, "finish_reason": finish}],
                    "usage": {"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15}})


def serve(port: int, log_path: str | None = None) -> ThreadingHTTPServer:
    Handler.log_path = log_path
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=18080)
    parser.add_argument("--log")
    args = parser.parse_args()
    server = serve(args.port, args.log)
    print(f"stub model on http://127.0.0.1:{server.server_address[1]}/v1", flush=True)
    try:
        while True:
            time.sleep(3600)
    except KeyboardInterrupt:
        server.shutdown()


if __name__ == "__main__":
    main()
