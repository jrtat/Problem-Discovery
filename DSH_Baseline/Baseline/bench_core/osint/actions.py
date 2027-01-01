"""Playwright browser handlers: open, snapshot, click, type, key, evaluate, screenshot, tabs, close."""
from __future__ import annotations

import base64
import io
import re
import time

from ._core import clip, validate_public_url
from .browser import _PREFIX


_SNAPSHOT_LINK_RE = re.compile(r"^- \[Snapshot\]\(([^)]+)\)\s*$", re.M)


def _page_text_snippet(toolbox, limit: int = 9000) -> str:
    """Read the rendered page's visible text after a file-only snapshot.

    Playwright MCP on this version returns large accessibility snapshots as a
    local YAML file link (``[Snapshot](scratch\\browser_mcp_output\\page-...yml)``)
    instead of inline text, so the model would otherwise see only the title and
    URL.  Evaluate a small DOM reader and append readable text to the same
    tool result; the YAML link is kept too for reference if the model wants it.
    """
    fn = ("() => {"
          "const main = document.querySelector('main, article, [role=\"main\"], #mw-content-text, #content, .markdown-body');"
          "const el = main || document.body;"
          "return el ? el.innerText : '';"
          "}")
    try:
        res = toolbox.browser._call("browser_evaluate", {"function": fn}, timeout=30.0)
        raw = browser_result_text(res)
        # Tool returns a quoted JS string block, e.g. `### Result\n"..."`; decode
        # the JSON string arm if present so newlines are real text, not escapes.
        txt = raw.strip()
        if "### Result" in txt:
            txt = txt.split("### Result", 1)[1].strip()
        if txt.startswith('"'):
            try:
                import json as _json
                val = _json.loads(txt)
                txt = str(val) if isinstance(val, str) else txt
            except Exception:
                pass
        elif txt.startswith("{"):
            try:
                import json as _json
                val = _json.loads(txt)
                if isinstance(val, dict) and isinstance(val.get("text"), str):
                    txt = val["text"]
            except Exception:
                pass
        txt = re.sub(r"\n{3,}", "\n\n", str(txt)).strip()
        if not txt:
            return ""
        return clip(txt, limit, "\n[page visible text truncated]")
    except Exception:
        return ""


def browser_result_text(res):
    texts = []
    for c in res.get("content") or []:
        if isinstance(c, dict) and c.get("type") == "text":
            texts.append(str(c.get("text", "")))
    text = "\n".join(t for t in texts if t)
    return _PREFIX.sub("", text).strip()


def browser_open(toolbox, args):
    url = args.get("url", "")
    try:
        url = validate_public_url(url)
    except Exception as exc:
        return "Error: %s" % exc
    try:
        wait_ms = int(args.get("wait_ms", 0) or 0)
    except (TypeError, ValueError):
        wait_ms = 0
    wait_ms = max(0, min(15000, wait_ms))
    session = toolbox.browser
    try:
        res = session._call("browser_navigate", {"url": url}, timeout=90.0)
        session.page_open = True
        if wait_ms:
            time.sleep(wait_ms / 1000.0)
            res = session._call("browser_snapshot", {}, timeout=30.0)
        text = browser_result_text(res)
    except Exception as exc:
        session.close()
        return "Error: browser_open failed: %s" % exc
    if not text:
        text = "(page opened; no snapshot text returned)"
    link_only = bool(_SNAPSHOT_LINK_RE.search(text)) and "```" not in text
    body = clip(text, 12000, "\n\n[Snapshot truncated at 12000 chars; use browser_snapshot with depth/target for details]")
    out = ("Opened %s. Use refs such as [ref=e12] as target for browser_click / browser_type.\n" % url) + body + "\nUse browser_screenshot to see the visual layout."
    if link_only:
        # The MCP returned only a link to its YAML snapshot file.  Pull the
        # rendered page text back into this response so it is actually visible
        # to the model, and tell the model a follow-up snapshot is available.
        visible = _page_text_snippet(toolbox)
        if visible:
            out += ("\n\n==== Readable page text (auto-extracted from the live page because the "
                    "browser only returned a snapshot file link) ====\n" + visible +
                    "\n\n[The accessibility refs are in the linked YAML; call browser_snapshot with "
                    "target/depth to get refs inline, or browser_evaluate to query elements.]")
        else:
            out += ("\n\n[The browser returned a snapshot FILE link rather than inline page text, and "
                    "an automatic browser_evaluate text read failed. Call browser_snapshot to retrieve "
                    "the accessibility snapshot inline before trying to click.]")
    return out


def browser_snapshot(toolbox, args):
    call_args = {}
    if args.get("target"):
        call_args["target"] = str(args["target"])
    if args.get("depth") is not None:
        try:
            call_args["depth"] = int(args["depth"])
        except (TypeError, ValueError):
            pass
    if args.get("boxes") is not None:
        call_args["boxes"] = bool(args["boxes"])
    try:
        res = toolbox.browser._call("browser_snapshot", call_args, timeout=60.0)
    except Exception as exc:
        return "Error: browser_snapshot failed: %s" % exc
    return clip(browser_result_text(res), 14000, "\n\n[Snapshot truncated at 14000 chars]")


def browser_click(toolbox, args):
    target = str(args.get("target") or "").strip()
    if not target:
        return "Error: 'target' is required (a ref from browser_snapshot, or a CSS selector)."
    call_args = {"target": target}
    if args.get("element"):
        call_args["element"] = str(args["element"])
    try:
        res = toolbox.browser._call("browser_click", call_args, timeout=60.0)
    except Exception as exc:
        return "Error: browser_click failed: %s" % exc
    return ("Clicked %s.\n" % target) + clip(browser_result_text(res), 12000)


def browser_type(toolbox, args):
    target = str(args.get("target") or "").strip()
    text = args.get("text")
    if not target:
        return "Error: 'target' is required."
    if text is None:
        return "Error: 'text' is required."
    call_args = {"target": target, "text": str(text)}
    if args.get("submit") is not None:
        call_args["submit"] = bool(args["submit"])
    if args.get("slowly") is not None:
        call_args["slowly"] = bool(args["slowly"])
    try:
        res = toolbox.browser._call("browser_type", call_args, timeout=60.0)
    except Exception as exc:
        return "Error: browser_type failed: %s" % exc
    return ("Typed into %s.\n" % target) + clip(browser_result_text(res), 12000)


def browser_press_key(toolbox, args):
    key = args.get("key")
    if not isinstance(key, str) or not key.strip():
        return "Error: 'key' is required, for example 'Enter' or 'PageDown'."
    try:
        res = toolbox.browser._call("browser_press_key", {"key": key}, timeout=45.0)
    except Exception as exc:
        return "Error: browser_press_key failed: %s" % exc
    return ("Pressed %s.\n" % key) + clip(browser_result_text(res), 8000)


def browser_evaluate(toolbox, args):
    function = args.get("function")
    if not isinstance(function, str) or not function.strip():
        return "Error: 'function' is required, e.g. () => document.title or (element) => element.innerText."
    call_args = {"function": function}
    if args.get("target"):
        call_args["target"] = str(args["target"])
    if args.get("element"):
        call_args["element"] = str(args["element"])
    try:
        res = toolbox.browser._call("browser_evaluate", call_args, timeout=60.0)
    except Exception as exc:
        return "Error: browser_evaluate failed: %s" % exc
    return clip(browser_result_text(res), 12000)


def browser_screenshot(toolbox, args):
    from PIL import Image
    images = []
    call_args = {"type": "png"}
    if args.get("full_page"):
        call_args["fullPage"] = True
    if args.get("target"):
        call_args["target"] = str(args["target"])
    if args.get("element"):
        call_args["element"] = str(args["element"])
    session = toolbox.browser
    try:
        res = session._call("browser_take_screenshot", call_args, timeout=90.0)
    except Exception as exc:
        return "Error: browser_screenshot failed: %s (if no page is open yet, call browser_open first)" % exc
    shot_dir = toolbox.root / "scratch" / "screenshots"
    shot_dir.mkdir(parents=True, exist_ok=True)
    for c in res.get("content") or []:
        if isinstance(c, dict) and c.get("type") == "image":
            try:
                raw = base64.b64decode(c.get("data") or "")
                im = Image.open(io.BytesIO(raw))
                im.load()
                fmt = (im.format or "PNG").lower()
                ext = {"jpeg": ".jpg", "png": ".png", "webp": ".webp", "gif": ".gif"}.get(fmt, ".png")
                session.shot_n += 1
                name = "browser_%d%s" % (session.shot_n, ext)
                dest = shot_dir / name
                dest.write_bytes(raw)
                w, h = im.size
                if len(raw) > 1500000 or max(w, h) > 1600:
                    im = im.convert("RGB")
                    if max(w, h) > 1600:
                        scale = 1600.0 / max(w, h)
                        im = im.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.LANCZOS)
                    buf = io.BytesIO()
                    im.save(buf, "JPEG", quality=85)
                    raw = buf.getvalue()
                    images.append({"mimeType": "image/jpeg", "data": base64.b64encode(raw).decode("ascii"), "name": "browser_%d.jpg" % session.shot_n})
                else:
                    mime = {"jpeg": "image/jpeg", "png": "image/png", "webp": "image/webp", "gif": "image/gif"}.get(fmt, "image/png")
                    images.append({"mimeType": mime, "data": base64.b64encode(raw).decode("ascii"), "name": name})
            except Exception:
                continue
    text = browser_result_text(res)
    if not images:
        return "Error: browser_screenshot returned no image data. " + clip(text, 500)
    return {"content": ("Screenshot captured (%d image(s); see attached image). Screenshot files are saved under scratch/screenshots/.\n" % len(images)) + clip(text, 4000), "images": images}


def browser_tabs(toolbox, args):
    action = args.get("action")
    if action not in ("list", "new", "close", "select"):
        return "Error: action must be list, new, close, or select."
    call_args = {"action": action}
    if args.get("index") is not None:
        try:
            call_args["index"] = int(args["index"])
        except (TypeError, ValueError):
            pass
    try:
        res = toolbox.browser._call("browser_tabs", call_args, timeout=60.0)
    except Exception as exc:
        return "Error: browser_tabs failed: %s" % exc
    return clip(browser_result_text(res), 10000)


def browser_close(toolbox, args):
    session = toolbox.browser
    had = session.client is not None
    if session.client is not None:
        try:
            session._call("browser_close", {}, timeout=15.0)
        except Exception:
            pass
    session.close()
    return "Browser closed." if had else "Browser was not open; nothing to close."
