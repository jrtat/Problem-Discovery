# -*- coding: utf-8 -*-
"""Strict shared limiter for the dot1225 ZenMux rerun.

Every model request from every benchmark (DSH agent, container relay, case9
user simulator / judge, case7 judge) is sent through this process.  The gateway
is a local, single-instance HTTP proxy with one SQLite ledger.  It admits an
upstream request only when conservative token reservations plus measured usage
fit inside the rolling-minute budget, then records the real usage returned by
the provider.  It never logs request/response bodies or Authorization values.

The limits are deliberately below the externally advertised limits to leave
headroom for clock/timing uncertainty.  Raw exact-limit audit is in audit.py.
"""
from __future__ import annotations

import argparse
import json
import os
import sqlite3
import sys
import threading
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

import requests
import yaml

MODEL = "dots-studio/dots3-note-prev"
DEFAULT_PORT = 18081
REQ_SAFE = 56          # advertised 60 / rolling 60 s; keep headroom
TOKEN_SAFE = 1_400_000  # advertised 1,500,000 / rolling 60 s
WINDOW = 61.0          # slight boundary headroom over a minute
MAX_WAIT_S = 900.0
INPUT_OVERHEAD = 8192
INPUT_MARGIN_NUM = 115
INPUT_MARGIN_DEN = 100
MAX_OUTPUT_TOKENS = 32768   # per-call cap for the remaining dot1225 run (--max-output-tokens)
UPSTREAM_CONNECT_TIMEOUT = 15.0
UPSTREAM_READ_TIMEOUT = 300.0  # stale/indefinite stream guard, not a task timeout
# Official Dots API docs (2026-12-27): dots3-note-prev has a 512K token
# context window (524288).  The old ZenMux page reported 393100.  Use the
# route actually in service here; this only bounds the input reservation,
# never truncates the request.
CONTEXT_CEILING = 524288


def usage_token_count(raw: dict | None) -> tuple[int, dict]:
    """Conservative total from OpenAI-compatible usage.

    Chat-completions usage may expose prompt/completion or input/output names.
    Dots reports cache_read tokens separately; include all of them, as the old
    dots1225 audit did.  Return max of all totals and the explicit components.
    """
    if not isinstance(raw, dict):
        return 0, {}
    prompt = int(raw.get("prompt_tokens") or raw.get("input_tokens") or 0)
    completion = int(raw.get("completion_tokens") or raw.get("output_tokens") or 0)
    prompt_details = raw.get("prompt_tokens_details") or raw.get("input_tokens_details") or {}
    completion_details = raw.get("completion_tokens_details") or raw.get("output_tokens_details") or {}
    cached_reported = 0
    if isinstance(prompt_details, dict):
        cached_reported = int(prompt_details.get("cached_tokens") or 0)
    cached_reported = max(cached_reported, int(raw.get("cache_read_input_tokens") or raw.get("cacheReadTokens") or 0))
    reported = int(raw.get("total_tokens") or raw.get("totalTokens") or 0)
    reasoning = 0
    if isinstance(completion_details, dict):
        reasoning = int(completion_details.get("reasoning_tokens") or 0)
    # OpenAI-compatible usage: prompt_tokens ALREADY includes cached prompt
    # tokens (prompt_tokens_details.cached_tokens is a breakdown). DSH splits
    # the same quantity into inputTokens (uncached) + cacheReadTokens. Counting
    # cacheRead a second time would halve effective throughput. The provider's
    # total_tokens (or prompt+completion) is the token quantity to budget.
    # If a gateway uses the older input_tokens field without prompt_tokens
    # (Anthropic-shaped), add cache_read_input_tokens separately.
    if "prompt_tokens" in raw:
        conservative = prompt + completion
        if cached_reported > prompt:  # defensive: malformed/additional cache quantity
            conservative += cached_reported - prompt
    else:
        conservative = prompt + cached_reported + completion
    total = max(reported, conservative)
    small = {k: v for k, v in raw.items() if isinstance(v, (int, float))}
    return total, {"raw": raw, "small": small, "reasoning_tokens": reasoning}


def parse_usage_from_sse(raw: bytes, content_type: str) -> dict | None:
    """Extract the last usage object from JSON or SSE response bytes."""
    text = raw.decode("utf-8", "replace").strip()
    if not text:
        return None
    if "text/event-stream" in content_type.lower() or text.startswith("data:"):
        found = None
        for line in text.splitlines():
            line = line.strip()
            if not line.startswith("data:"):
                continue
            data = line[5:].strip()
            if not data or data == "[DONE]":
                continue
            try:
                doc = json.loads(data)
            except Exception:
                continue
            if isinstance(doc, dict) and isinstance(doc.get("usage"), dict):
                found = doc["usage"]
        return found
    try:
        doc = json.loads(text)
    except Exception:
        return None
    return doc.get("usage") if isinstance(doc, dict) and isinstance(doc.get("usage"), dict) else None


class Ledger:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        self.conn = sqlite3.connect(str(path), timeout=30, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.execute("PRAGMA synchronous=NORMAL")
        self.conn.executescript("""
            CREATE TABLE IF NOT EXISTS attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                started REAL NOT NULL,
                completed REAL,
                req_kind TEXT NOT NULL DEFAULT 'chat',
                model TEXT,
                client_path TEXT,
                body_bytes INTEGER,
                requested_output INTEGER,
                sent_max_tokens INTEGER,
                reserve_input INTEGER NOT NULL,
                reserve_output INTEGER NOT NULL,
                reserved_total INTEGER NOT NULL,
                upstream_status INTEGER,
                usage_json TEXT,
                actual_tokens INTEGER,
                charged_tokens INTEGER,
                finish_reason TEXT,
                chunks INTEGER DEFAULT 0,
                error TEXT,
                peak_over_limit INTEGER DEFAULT 0
            );
            CREATE INDEX IF NOT EXISTS idx_attempts_started ON attempts(started);
            CREATE INDEX IF NOT EXISTS idx_attempts_completed ON attempts(completed);
        """)
        self.conn.commit()
        # A restarted gateway is conservative about any request that was in flight.
        now = time.time()
        rows = self.conn.execute("SELECT id FROM attempts WHERE completed IS NULL").fetchall()
        for r in rows:
            self.conn.execute("UPDATE attempts SET completed=?, error=COALESCE(error,'gateway_restarted'), charged_tokens=reserved_total, upstream_status=COALESCE(upstream_status,0) WHERE id=?", (now, r["id"]))
        self.conn.commit()


class GatewayState:
    def __init__(self, db_path: Path, *, req_safe: int, token_safe: int, window: float):
        self.db_path = str(db_path)
        self.req_safe = req_safe
        self.token_safe = token_safe
        self.window = window
        self.max_output_tokens = MAX_OUTPUT_TOKENS
        self.read_timeout_s = UPSTREAM_READ_TIMEOUT
        # Defaults preserve the earlier ZenMux deployment.  The official Dots
        # run sets these explicitly: model=dots3-note-prev, api-key header with
        # no "Bearer " prefix.  Only the gateway process holds the real key.
        self.model = MODEL
        self.api_key_header = "Authorization"
        self.auth_prefix = "Bearer "
        self.cv = threading.Condition(threading.RLock())
        self.ledger = Ledger(db_path)
        self.started_at = time.time()
        self.total_attempts = 0
        self.min_free_tokens = token_safe
        self.blocked = {"requests": 0, "tokens": 0}

    def snapshot_locked(self, now: float | None = None) -> dict:
        now = time.time() if now is None else now
        lo = now - self.window
        rows = self.ledger.conn.execute(
            # A still-pending request started before the rolling window is
            # STILL fully reserved (it has neither completed nor aged out).
            # Omitting it here let long calls disappear from the budget while
            # in flight; the completed IS NULL arm keeps every such request.
            "SELECT id,started,completed,reserve_input,reserve_output,reserved_total,actual_tokens,charged_tokens,error FROM attempts WHERE started>? OR completed>? OR completed IS NULL",
            (lo, lo)).fetchall()
        req_count = 0
        committed = 0
        pending_reserved = 0
        pending_n = 0
        for r in rows:
            if r["started"] > lo:
                req_count += 1
            if r["completed"] is None:
                # In-flight calls remain fully reserved regardless of age.
                committed += r["reserved_total"]
                pending_reserved += r["reserved_total"]
                pending_n += 1
            elif r["completed"] > lo:
                committed += r["charged_tokens"] or r["reserved_total"]
        return {"now": now, "requests": req_count, "tokens": committed,
                "pending_reserved": pending_reserved, "pending": pending_n,
                "free_tokens": self.token_safe - committed,
                "free_requests": self.req_safe - req_count}

    def acquire(self, body_bytes: int, requested_output: int | None, client_path: str) -> dict | None:
        """Block under the condition variable until a safe slot is available."""
        deadline = time.monotonic() + MAX_WAIT_S
        with self.cv:
            while True:
                if os.environ.get("BENCH_GATEWAY_STOP"):
                    return None
                now = time.time()
                snap = self.snapshot_locked(now)
                reserve_in = min(CONTEXT_CEILING,
                                 (body_bytes * INPUT_MARGIN_NUM + INPUT_MARGIN_DEN - 1) // INPUT_MARGIN_DEN + INPUT_OVERHEAD)
                wanted_out = int(requested_output or self.max_output_tokens) if requested_output else self.max_output_tokens
                sent_out = min(wanted_out, self.max_output_tokens)
                free_tokens = self.token_safe - snap["tokens"]
                # 131k output per slot cannot be reserved eight times at 1.4M,
                # so the retuned remaining run explicitly bounds max_tokens at
                # 32k per call.  Dots produced max 28,341 completion tokens in
                # 1,451 successful calls; base 1024x is still 32k+ reasoning.
                # Truncation is recorded as finish_reason=length (never masked).
                free_after_in = free_tokens - reserve_in
                may_fit = snap["requests"] < self.req_safe and free_after_in >= sent_out
                if may_fit:
                    reserve_out = sent_out
                    total_reserve = reserve_in + reserve_out
                    cur = self.ledger.conn.execute(
                        "INSERT INTO attempts(started,req_kind,model,client_path,body_bytes,requested_output,sent_max_tokens,reserve_input,reserve_output,reserved_total) VALUES(?,?,?,?,?,?,?,?,?,?)",
                        (now, "acquire", self.model, client_path, body_bytes, wanted_out, reserve_out, reserve_in, reserve_out, total_reserve))
                    self.ledger.conn.commit()
                    self.total_attempts += 1
                    self.min_free_tokens = min(self.min_free_tokens, free_after_in)
                    return {"id": cur.lastrowid, "started": now, "reserve_input": reserve_in,
                            "reserve_output": reserve_out, "reserved_total": total_reserve,
                            "max_tokens_to_send": reserve_out, "requested_output": wanted_out,
                            "original_capped": reserve_out < wanted_out}
                # Wait until a completed charge ages out or a pending response finishes.
                self.blocked["requests" if snap["requests"] >= self.req_safe else "tokens"] += 1
                if time.monotonic() >= deadline:
                    return {"reject": "throttled_wait_timeout", "snapshot": snap}
                candidates = []
                for r in self.ledger.conn.execute("SELECT started,completed,charged_tokens,reserved_total FROM attempts WHERE started>? OR completed>? OR completed IS NULL", (now - self.window, now - self.window)).fetchall():
                    if r["completed"] is not None and r["completed"] > now - self.window:
                        candidates.append(r["completed"] + self.window - now)
                    elif r["started"] <= now - self.window:
                        candidates.append(max(0.0, (r["started"] + self.window) - now))
                # Also wake periodically for a pending call that is using less than its reservation.
                delay = min(1.0, min(candidates) if candidates else 0.25)
                self.cv.wait(max(0.02, min(delay + 0.005, 2.0)))

    def complete(self, aid: int, *, status: int | None, raw_usage: dict | None, raw_bytes: bytes,
                 content_type: str, error: str | None = None) -> dict:
        with self.cv:
            now = time.time()
            r = self.ledger.conn.execute("SELECT reserved_total,started FROM attempts WHERE id=?", (aid,)).fetchone()
            if r is None:
                raise KeyError(aid)
            actual = None
            usage_log = None
            finish = None
            chunks = 0
            if not error and status == 200 and raw_usage is None:
                raw_usage = parse_usage_from_sse(raw_bytes, content_type)
            if isinstance(raw_usage, dict):
                actual_est, detail = usage_token_count(raw_usage)
                if actual_est > 0:
                    actual = actual_est
                    usage_log = detail
            if not error and status == 200 and raw_bytes:
                chunks = raw_bytes.count(b"data:")
                # Record finish reason when obtainable (no prompt/body content).
                text = raw_bytes.decode("utf-8", "replace")
                for candidate in ([json.loads(text)] if text.startswith("{") else
                                  [json.loads(line[5:].strip()) for line in text.splitlines()
                                   if line.strip().startswith("data:") and line[5:].strip() not in ("", "[DONE]")]):
                    try:
                        choices = candidate.get("choices", []) if isinstance(candidate, dict) else []
                        for ch in choices or []:
                            if isinstance(ch, dict) and ch.get("finish_reason") is not None:
                                finish = ch.get("finish_reason")
                    except Exception:
                        pass
            # Unknown usage on a success/failed attempt stays conservatively reserved.
            charged = actual if actual is not None else int(r["reserved_total"])
            self.ledger.conn.execute(
                "UPDATE attempts SET completed=?,upstream_status=?,usage_json=?,actual_tokens=?,charged_tokens=?,finish_reason=?,chunks=?,error=? WHERE id=?",
                (now, status, json.dumps(usage_log, ensure_ascii=False) if usage_log else None, actual, charged, finish, chunks, error, aid))
            self.ledger.conn.commit()
            self.cv.notify_all()
            return {"actual": actual, "charged": charged, "reserved": int(r["reserved_total"]),
                    "reservation_exceeded": (actual is not None and actual > int(r["reserved_total"])), "finish_reason": finish}

    def task_meta(self, aid: int, **kw) -> None:
        with self.cv:
            fields = ["req_kind", "model", "sent_max_tokens", "client_path", "upstream_status", "finish_reason"]
            updates = {k: v for k, v in kw.items() if k in fields}
            if updates:
                self.ledger.conn.execute("UPDATE attempts SET " + ",".join(k + "=?" for k in updates) + " WHERE id=?", (*updates.values(), aid))
                self.ledger.conn.commit()
            self.cv.notify_all()


STATE: GatewayState


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *args):
        return

    def send_json(self, status: int, obj: dict) -> None:
        data = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        try:
            self.wfile.write(data)
        except Exception:
            pass

    def do_GET(self):  # noqa: N802
        path = urllib.parse.urlsplit(self.path).path
        if path == "/health":
            with STATE.cv:
                s = STATE.snapshot_locked()
            self.send_json(200, {"ok": True, "limits": {"requests": STATE.req_safe, "tokens": STATE.token_safe, "window_s": STATE.window},
                                 "state": s, "pid": os.getpid(), "started_at": STATE.started_at})
        elif path == "/stats":
            with STATE.cv:
                s = STATE.snapshot_locked()
            self.send_json(200, s)
        else:
            self.send_json(404, {"error": "not found"})

    def do_POST(self):  # noqa: N802
        path = urllib.parse.urlsplit(self.path).path
        if path != "/v1/chat/completions":
            self.send_json(404, {"error": "only /v1/chat/completions is proxied"})
            return
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            length = 0
        if length <= 0 or length > 64 * 1024 * 1024:
            self.send_json(413, {"error": "bad request size"})
            return
        raw = self.rfile.read(length)
        # Optional local-only diagnostic capture.  Only ever enabled on a
        # separate test gateway; the production audit ledger contains neither
        # prompts nor response bodies.  Used to inspect an upstream error.
        debug_dir = STATE.debug_dir
        try:
            doc = json.loads(raw)
        except Exception as exc:
            self.send_json(400, {"error": "invalid JSON: " + type(exc).__name__})
            return
        model = doc.get("model")
        if model != STATE.model:
            self.send_json(403, {"error": "this rerun is restricted to the selected dots model", "model": model})
            return
        requested_out = doc.get("max_tokens") or doc.get("max_completion_tokens") or 131072
        try:
            requested_out = int(requested_out)
        except Exception:
            requested_out = 131072
        ticket = STATE.acquire(len(raw), requested_out, self.client_address[0])
        if ticket is None:
            self.send_json(503, {"error": "gateway stopping"})
            return
        if "reject" in ticket:
            self.send_json(503 if ticket["reject"] == "throttled_wait_timeout" else 413,
                           {"error": {"message": ticket["reject"], "type": "local_rate_gate"}, "snapshot": ticket.get("snapshot")})
            return
        aid = ticket["id"]
        stream = doc.get("stream") is True
        rewrite = False
        doc = dict(doc)
        if ticket["max_tokens_to_send"] != ticket["requested_output"]:
            doc["max_tokens"] = ticket["max_tokens_to_send"]
            if "max_completion_tokens" in doc:
                doc["max_completion_tokens"] = ticket["max_tokens_to_send"]
            rewrite = True
        # For SSE, make sure the final usage-only chunk is requested even when
        # a client omitted stream_options. Adds response metadata only.
        if stream and not (isinstance(doc.get("stream_options"), dict) and "include_usage" in doc["stream_options"]):
            opts = doc.get("stream_options") if isinstance(doc.get("stream_options"), dict) else {}
            opts = dict(opts)
            opts["include_usage"] = True
            doc = dict(doc)
            doc["stream_options"] = opts
            rewrite = True
        if rewrite:
            forward = json.dumps(doc, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        else:
            forward = raw
        upstream = STATE.upstream_url
        proxies = {"http": STATE.proxy, "https": STATE.proxy} if STATE.proxy else None
        headers = {"Content-Type": "application/json"}
        headers[STATE.api_key_header] = STATE.auth_prefix + STATE.api_key
        if isinstance(doc.get("stream"), bool) and doc["stream"]:
            headers["Accept"] = "text/event-stream"
        status = None
        resp_bytes = b""
        ctype = "application/json"
        error = None
        usage = None
        client_failed = False
        resp = None
        headers_sent = False
        try:
            resp = requests.post(upstream, data=forward, headers=headers, stream=True,
                                 timeout=(UPSTREAM_CONNECT_TIMEOUT, STATE.read_timeout_s), proxies=proxies)
            status = resp.status_code
            ctype = resp.headers.get("Content-Type") or "application/json"
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Connection", "close")
            self.send_header("Transfer-Encoding", "chunked")
            self.end_headers()
            self.close_connection = True
            headers_sent = True
            for chunk in resp.iter_content(chunk_size=8192):
                if not chunk:
                    continue
                resp_bytes += chunk
                if not client_failed:
                    try:
                        self.wfile.write(f"{len(chunk):X}\r\n".encode("ascii") + chunk + b"\r\n")
                        self.wfile.flush()
                    except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError, OSError):
                        client_failed = True
                        # Client cancelled: the provider may already have billed
                        # output. Stop draining and conservatively keep the full
                        # reservation so no concurrent call can exploit a
                        # cancelled-but-billed slot.
                        break
            if not client_failed:
                try:
                    self.wfile.write(b"0\r\n\r\n")
                    self.wfile.flush()
                except Exception:
                    client_failed = True
            # Some OpenAI-compatible providers send a JSON body even when the
            # request/stream script requests SSE; Content-Type is authoritative.
            # Tests do the same (bodies indexed by stream flag).
            usage = parse_usage_from_sse(resp_bytes, "text/event-stream" if stream else ctype)
            if status != 200:
                error = "upstream_http_" + str(status)
            if client_failed:
                error = (error + "; " if error else "") + "client_disconnected"
        except Exception as exc:
            error = type(exc).__name__ + ":" + str(exc)[:200]
            status = status or 502
        finally:
            if resp is not None:
                try:
                    resp.close()
                except Exception:
                    pass
            result = STATE.complete(aid, status=status, raw_usage=usage, raw_bytes=resp_bytes,
                                    content_type=ctype, error=error)
            if debug_dir:
                try:
                    name = f"{aid:08d}_{status or 0}.json"
                    (Path(debug_dir) / name).write_text(json.dumps({
                        "request": doc, "request_bytes": len(raw), "response_status": status,
                        "response_body": resp_bytes[:32768].decode("utf-8", "replace"),
                    }, ensure_ascii=False, indent=1), encoding="utf-8")
                except Exception:
                    pass
        if not headers_sent:
            self.send_json(status or 502, {"error": {"message": error or "gateway upstream", "type": "gateway_upstream"}})
            return


def main(argv=None) -> int:
    global STATE
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=DEFAULT_PORT)
    ap.add_argument("--ledger", default=str(Path(__file__).resolve().parent / "state" / "gateway.sqlite3"))
    ap.add_argument("--upstream", default="https://zenmux.ai/api/v1/chat/completions")
    ap.add_argument("--proxy", default=os.environ.get("BENCH_GATEWAY_PROXY", "http://127.0.0.1:7897"))
    ap.add_argument("--req-safe", type=int, default=REQ_SAFE)
    ap.add_argument("--token-safe", type=int, default=TOKEN_SAFE)
    ap.add_argument("--window", type=float, default=WINDOW)
    ap.add_argument("--max-output-tokens", type=int, default=MAX_OUTPUT_TOKENS)
    ap.add_argument("--read-timeout", type=float, default=UPSTREAM_READ_TIMEOUT)
    ap.add_argument("--model", default=MODEL, help="the only model identifier accepted from the client")
    ap.add_argument("--api-key-env", default="ZENMUX_API_KEY", help="credential-store ref or env var for upstream")
    ap.add_argument("--api-key-header", default="Authorization", help="upstream auth header name")
    ap.add_argument("--auth-prefix", default="Bearer ", help="prefix for the upstream key; empty for raw api-key")
    args = ap.parse_args(argv)
    if args.req_safe > 60 or args.token_safe > 1_500_000:
        print("configured safe budget must not exceed advertised limits", file=sys.stderr)
        return 2
    home = Path(os.environ.get("DSH_HOME") or (Path.home() / ".dsh"))
    refs = {}
    try:
        doc = yaml.safe_load((home / ".credentials.yaml").read_text(encoding="utf-8")) or {}
        refs = {str(k): str(v) for k, v in (doc.get("refs") or {}).items() if isinstance(v, str)}
    except Exception:
        pass
    key = os.environ.get(args.api_key_env) or refs.get(args.api_key_env)
    if not key:
        print(f"missing {args.api_key_env} credential", file=sys.stderr)
        return 2
    STATE = GatewayState(Path(args.ledger), req_safe=args.req_safe, token_safe=args.token_safe,
                         window=args.window)
    STATE.api_key = key
    STATE.model = args.model
    STATE.api_key_header = args.api_key_header
    STATE.auth_prefix = args.auth_prefix
    STATE.upstream_url = args.upstream
    STATE.proxy = args.proxy
    STATE.max_output_tokens = args.max_output_tokens
    STATE.read_timeout_s = args.read_timeout
    STATE.debug_dir = os.environ.get("BENCH_GATEWAY_DEBUG_DIR", "")
    server = ThreadingHTTPServer((args.host, args.port), Handler)
    server.daemon_threads = True
    print(json.dumps({"gateway_started": True, "pid": os.getpid(), "listen": f"{args.host}:{args.port}",
                      "ledger": args.ledger, "req_safe": args.req_safe, "token_safe": args.token_safe,
                      "window_s": args.window, "max_output_tokens": args.max_output_tokens,
                      "read_timeout_s": args.read_timeout, "upstream": args.upstream,
                      "proxy": args.proxy, "model": args.model,
                      "api_key_env": args.api_key_env, "api_key_header": args.api_key_header}), flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
