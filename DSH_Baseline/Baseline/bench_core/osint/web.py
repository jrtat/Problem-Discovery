"""OSINT web tools: search (modsearch first, Bing RSS/Wikipedia fallback), fetch, download.

The original adapter only used Bing RSS for search; on this machine Bing RSS
returns almost entirely unrelated Chinese results for English OSINT queries
(see Benchmarks/temp/Analysis/osint_audit_1227).  We keep the old code as a
last-resort fallback, but prefer the locally-installed modsearch CLI (Tavily /
Firecrawl / Exa with failover) that the WebUI profile also uses.  Likewise,
static web_fetch now falls back to modsearch's markdown reader for JS-rendered,
blocked, or binary pages.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import quote, quote_plus, unquote, urljoin, urlsplit

import requests

from ._core import (
    ToolError, UrlError, clip, decode_bytes, header_filename, http_headers, normalize_ws,
    rel_posix, sanitize_filename, subprocess_flags, unique_path, validate_public_url,
)


def _bs(text):
    from bs4 import BeautifulSoup
    return BeautifulSoup(text, "html.parser")


def parse_bing_rss(xml_bytes):
    root = ET.fromstring(xml_bytes)
    out = []
    for it in root.iter("item"):
        title = normalize_ws(it.findtext("title") or "")
        link = (it.findtext("link") or "").strip()
        desc = it.findtext("description") or ""
        if desc:
            desc = normalize_ws(_bs(desc).get_text(" "))
        if link:
            out.append({"title": title, "url": link, "snippet": desc})
    return out


def _bing_rss(query, count, timeout):
    url = "https://www.bing.com/search?format=rss&q=" + quote_plus(query)
    resp = requests.get(url, headers=http_headers(accept_html=False), timeout=timeout)
    resp.raise_for_status()
    return parse_bing_rss(resp.content)[:count]


def _wikipedia(query, count, timeout, lang="en"):
    api = "https://%s.wikipedia.org/w/api.php" % lang
    params = {"action": "query", "list": "search", "srsearch": query,
              "srlimit": min(count, 20), "format": "json", "utf8": 1}
    resp = requests.get(api, params=params, headers=http_headers(accept_html=False), timeout=timeout)
    resp.raise_for_status()
    data = resp.json()
    out = []
    hits = (data.get("query") or {}).get("search") or []
    for hit in hits:
        title = hit.get("title") or ""
        snippet = normalize_ws(_bs(hit.get("snippet") or "").get_text(" "))
        url = "https://%s.wikipedia.org/wiki/%s" % (lang, quote(title.replace(" ", "_")))
        out.append({"title": title, "url": url, "snippet": snippet})
    return out[:count]


def format_search(results, used, query):
    lines = ["Search (%s) for %r: %d result(s)" % (used, query, len(results))]
    for i, item in enumerate(results, 1):
        lines.append("%d. %s\n   URL: %s" % (i, item["title"], item["url"]))
        if item.get("snippet"):
            lines.append("   " + clip(item["snippet"], 320))
    lines.append("Use web_fetch on useful URLs for full text; use browser_open for JS-heavy pages.")
    return "\n".join(lines)


# --------------------------------------------------------------------------- modsearch CLI bridge

_MODSEARCH_CACHE: dict[str, Path | None] = {}
_SEARCH_CACHE: dict[tuple[str, int], tuple[float, str]] = {}
_WRITEUP_RE = re.compile(r"(?i)\b(write[\s_-]?ups?|walk-?through|solution|answer[\s_-]?key|flag[\s_-]?dump)\b")
_WRITEUP_BLOG_HOSTS = ("medium.com", "tistory.com", "hatenablog.com", "blogspot.com", "github.io", "blog.csdn.net",
                       "ediscoverychannel.com", "ctf7.com", "hackrocks.com", "hackmd.io")
_CHALLENGE_TERMS = ("ctf", "challenge", "writeup", "walkthrough", "solution", "umdctf", "ductf", "diver", "bellingcat")


def _modsearch_cli() -> Path | None:
    """Locate the installed @liustack/modsearch CLI without copying any keys.

    Override with OSINT_MODSEARCH_CLI.  Set OSINT_MODSEARCH_DISABLED=1 to force
    the old Bing/Wikipedia path (used by offline tests).
    """
    if os.environ.get("OSINT_MODSEARCH_DISABLED", "").strip() in ("1", "true", "yes"):
        return None
    if "path" in _MODSEARCH_CACHE:
        return _MODSEARCH_CACHE["path"]
    candidates = []
    env_path = os.environ.get("OSINT_MODSEARCH_CLI", "").strip()
    if env_path:
        candidates.append(Path(env_path))
    candidates.append(Path.home() / ".dsh" / "profiles" / "web" / "node_modules" / "@liustack" / "modsearch" / "dist" / "main.js")
    candidates.append(Path.home() / ".dsh" / "profiles" / "web" / "node_modules" / "@liustack" / "modsearch" / "dist" / "main.js")
    appdata = os.environ.get("APPDATA")
    if appdata:
        candidates.append(Path(appdata) / "npm" / "node_modules" / "@liustack" / "modsearch" / "dist" / "main.js")
    found = next((p for p in candidates if p.is_file()), None)
    _MODSEARCH_CACHE["path"] = found
    return found


def _node_exe() -> str:
    env_node = os.environ.get("OSINT_NODE", "").strip()
    candidates = [env_node] if env_node else []
    candidates.append(r"C:\JRTAT\Environment\Nodejs\node.exe")
    for c in candidates:
        if c and Path(c).is_file():
            return c
    return shutil.which("node") or "node"


def _parse_json_output(raw: str):
    text = (raw or "").lstrip("\ufeff").strip()
    if not text:
        return None
    try:
        return json.loads(text)
    except Exception:
        # modsearch normally prints one JSON document; tolerate a trailing
        # debugging line by cutting at the final closing brace.
        last = text.rfind("}")
        if last > 0:
            try:
                return json.loads(text[: last + 1])
            except Exception:
                pass
    return None


def _modsearch_call(args: list[str], *, timeout_s: float) -> tuple[dict | None, str]:
    cli = _modsearch_cli()
    if cli is None:
        return None, "modsearch CLI not found"
    cmd = [_node_exe(), str(cli), *args]
    try:
        cp = subprocess.run(
            cmd, capture_output=True, timeout=timeout_s, creationflags=subprocess_flags(),
            env=os.environ.copy(),
        )
    except subprocess.TimeoutExpired:
        return None, f"modsearch timed out after {timeout_s:.0f}s"
    except Exception as exc:
        return None, f"modsearch launch failed: {type(exc).__name__}: {exc}"
    out = cp.stdout.decode("utf-8", "replace")
    err = cp.stderr.decode("utf-8", "replace")
    data = _parse_json_output(out)
    if data is None:
        return None, f"modsearch returned no JSON (rc={cp.returncode}): {(err or out)[:300]}"
    return data, ""


def modsearch_search(query: str, count: int = 8) -> dict | None:
    """Return {'engine','summary','items'} from modsearch, or raise RuntimeError."""
    timeout_ms = int(os.environ.get("OSINT_MODSEARCH_SEARCH_TIMEOUT_MS", "30000"))
    deadline_ms = int(os.environ.get("OSINT_MODSEARCH_SEARCH_DEADLINE_MS", "45000"))
    data, err = _modsearch_call(
        ["-q", query, "--source", "web", "--timeout", str(timeout_ms),
         "--deadline", str(deadline_ms), "--max-results", str(count)],
        timeout_s=deadline_ms / 1000.0 + 15.0,
    )
    if data is None:
        raise RuntimeError(err)
    results = data.get("results")
    if not isinstance(results, list) or not results:
        raise RuntimeError("modsearch returned no results array")
    entry = results[0] or {}
    items = []
    for raw in entry.get("items") or []:
        if not isinstance(raw, dict):
            continue
        url = str(raw.get("url") or "").strip()
        if not url:
            continue
        items.append({
            "title": normalize_ws(str(raw.get("title") or "")),
            "url": url,
            "snippet": normalize_ws(str(raw.get("snippet") or raw.get("description") or "")),
        })
    if not items:
        raise RuntimeError(f"modsearch engine={entry.get('engine')} returned no items: {str(entry.get('warnings') or '')[:160]}")
    # Search engines' synthesized summaries can incorporate published CTF
    # writeups and literally repeat the answer even when the query is an
    # innocent factual question.  The OSINT persona explicitly forbids
    # intentionally consuming published writeups/solution repositories; keep
    # search results as primary-evidence snippets only and never pass an
    # engine-generated answer summary to the model.
    return {"engine": str(entry.get("engine") or "modsearch"),
            "items": items[:max(count, 10)]}


def _is_writeup_like(query: str, item: dict) -> bool:
    """Best-effort exclusion of published CTF writeups / answer keys.

    This is a benchmark-policy filter, not a certificate: suspicious hosts or
    writeup words in URL/title/snippet are dropped before the model sees them.
    """
    url = str(item.get("url") or "").lower()
    host = urlsplit(url).hostname or ""
    path = urlsplit(url).path or ""
    text = (str(item.get("title") or "") + " " + str(item.get("snippet") or "")).lower()
    q = (query or "").lower()
    if host == "bellingcat-challenges.beehiiv.com" or (host.endswith("beehiiv.com") and "bellingcat" in (host + path + text)):
        # Bellingcat's monthly challenge newsletter is the published answer
        # list ("Hidden Hazards" etc.), not a primary source for the puzzle.
        return True
    if host.endswith("ediscoverychannel.com"):
        return True
    # Observed in the 2026-12-27 direct-Dots rerun: ctf42.online serves full
    # UMDCTF writeups, hackyourmom.com republishes Bellingcat-adjacent
    # solutions, and Bellingcat's official "Open Source Challenges - Live!"
    # stream is a live solve (transcript shouts the answer).  Keep these
    # out of results/fetch/ytdlp when they are aimed at CTF challenge material.
    if host.endswith(("ctf42.online", "hackyourmom.com")):
        return True
    if host == "hackmd.io" or host.endswith(".hackmd.io"):
        # HackMD is used for public CTF solve notes (seen: /@tsuneki/HyfEQFGXlg.md
        # giving full Diver 2025 bid steps).
        return True
    if "github.com" in host and any(t in path for t in ("zenn-contents", "write-ups", "ctf-archives", "writeups", "author-solve")):
        return True
    if "youtube.com" in host or "youtu.be" in host:
        # Official live-solve streams are walkthroughs, not primary evidence.
        if any(t in (text + " " + q) for t in ("bellingcat open source challenges - live", "open source challenges - live")):
            return True
    if "ctf.bugku.com" in host and ("/writeup/" in path or q.strip()):
        return True
    if _WRITEUP_RE.search(url) or _WRITEUP_RE.search(text):
        return True
    if "ctftime.org" in host and ("writeup" in path or "writeup" in text):
        return True
    if any(host == h or host.endswith("." + h) for h in _WRITEUP_BLOG_HOSTS):
        if any(t in (text + " " + q + " " + path) for t in _CHALLENGE_TERMS) or host.endswith(("tistory.com", "hatenablog.com", "ediscoverychannel.com")):
            return True
    if "github.com" in host:
        # Public challenge repositories often contain README flag lines,
        # official solutions or author-solve directories.  Exclude them when
        # they look CTF/challenge-related; generic GitHub project pages for
        # non-CTF questions remain available.
        if any(t in path for t in ("ctf", "challenge", "writeup", "solution")) and any(t in q for t in _CHALLENGE_TERMS):
            return True
        if any(t in text for t in ("writeup", "walkthrough", "solution")) and any(t in (text + " " + q) for t in ("ctf", "challenge")):
            return True
    return False


def _filter_search_items(query: str, items: list[dict]) -> tuple[list[dict], int]:
    kept = []
    dropped = 0
    for item in items:
        if _is_writeup_like(query, item):
            dropped += 1
            continue
        kept.append(item)
    return kept, dropped


def _policy_blocked_url(url: str) -> str | None:
    """Block obvious published CTF writeups / solution repositories on fetch.

    The OSINT persona already instructs the model not to intentionally use
    writeups.  With a stronger search backend, those pages now rank highly for
    repetitive queries containing challenge names; enforce the prohibition at
    the tool boundary so a re-run cannot consume them as evidence.
    """
    try:
        parts = urlsplit(url)
        host = (parts.hostname or "").lower()
        pathq = (parts.path + "?" + parts.query).lower()
    except Exception:
        return None
    path_words = re.search(r"(write[\s_-]?ups?|walk-?through|solution|answer[-_]?key|flagtxt|flag\.txt)", pathq)
    blog_hosts = ("medium.com", "tistory.com", "hatenablog.com", "blogspot.com", "github.io", "hackmd.io",
                  "ctf.zeyu2001.com", "csdn.net")
    if host == "bellingcat-challenges.beehiiv.com" or host.endswith("ediscoverychannel.com"):
        return "published Bellingcat challenge answer list / walkthrough"
    if host.endswith(("ctf7.com", "hackrocks.com", "ctf42.online", "hackyourmom.com", "ctf.bugku.com")):
        return "published CTF writeup/solve video site"
    if host == "hackmd.io" or host.endswith(".hackmd.io"):
        return "public HackMD CTF solve notes"
    if "github.com" in host and any(t in pathq for t in ("zenn-contents", "write-ups", "ctf-archives", "author-solve")):
        return "published CTF writeup repository"
    if host == "youtu.be" or host.endswith("youtube.com"):
        # Match the official live-solve video by id irrespective of extra
        # params/time stamps (watch?v=..., youtu.be/..., &t=...).
        if "doqc2sdgtc8" in (host + pathq).lower():
            return "Bellingcat official live solve stream (full walkthrough)"
    challenge_word = re.search(r"(ctf|challenge|umdctf|ductf|diver|bellingcat|osint)", pathq)
    if path_words and (challenge_word or any(host == h or host.endswith("." + h) for h in blog_hosts)
                       or "ctf" in host or "writeup" in host):
        return "URL looks like a published CTF writeup/solution"
    if any(host == h or host.endswith("." + h) for h in blog_hosts) and challenge_word:
        if any(t in pathq for t in ("writeup", "walkthrough", "bellingcat-challenge", "ctf-", "ctf_", "ctf/", "challenge-", "challenge_")):
            return "challenge writeup on a public blog host"
    if "github.com" in host:
        if re.search(r"(ctf|challenge|writeup|solution|author-solve|flags?)", pathq) and any(
                t in (host + pathq) for t in ("umdctf", "ductf", "downunderctf", "diver-osint", "writeup", "ctf-public")):
            return "URL looks like a CTF challenge/solution repository"
    if host.endswith("ctftime.org") and "/writeup/" in pathq:
        return "CTFtime writeup page"
    return None


def _format_modsearch_search(info: dict, query: str) -> str:
    items = info.get("items") or []
    used = f"modsearch/{info.get('engine') or 'modsearch'}"
    lines = [f"Search ({used}) for {query!r}: {len(items)} result(s)"]
    for i, item in enumerate(items, 1):
        lines.append("%d. %s\n   URL: %s" % (i, item.get("title") or "", item.get("url") or ""))
        if item.get("snippet"):
            lines.append("   " + clip(item["snippet"], 320))
    lines.append("Use web_fetch on useful URLs for full text; use browser_open for JS-heavy pages.")
    return "\n".join(lines)


def _search_cache_get(query: str, count: int) -> str | None:
    try:
        ttl = float(os.environ.get("OSINT_MODSEARCH_CACHE_TTL_S", "900"))
    except ValueError:
        ttl = 900.0
    if ttl <= 0:
        return None
    hit = _SEARCH_CACHE.get((query.strip().casefold(), count))
    if hit and time.monotonic() - hit[0] <= ttl:
        return hit[1]
    return None


def _search_cache_put(query: str, count: int, value: str) -> None:
    try:
        ttl = float(os.environ.get("OSINT_MODSEARCH_CACHE_TTL_S", "900"))
    except ValueError:
        ttl = 900.0
    if ttl <= 0:
        return
    if len(_SEARCH_CACHE) > 256:
        # Bounded in-process cache only (each task has its own process).
        for key in list(_SEARCH_CACHE)[:64]:
            _SEARCH_CACHE.pop(key, None)
    _SEARCH_CACHE[(query.strip().casefold(), count)] = (time.monotonic(), value)


def modsearch_fetch(url: str, start_char: int = 0, max_chars: int = 12000) -> dict | None:
    """Fetch/read a URL as markdown through modsearch; returns {'engine','content','links','warnings'}."""
    timeout_ms = int(os.environ.get("OSINT_MODSEARCH_FETCH_TIMEOUT_MS", "20000"))
    deadline_ms = int(os.environ.get("OSINT_MODSEARCH_FETCH_DEADLINE_MS", "30000"))
    data, err = _modsearch_call(
        ["-u", url, "--timeout", str(timeout_ms), "--deadline", str(deadline_ms),
         "--start", str(max(0, int(start_char))), "--max-length", str(max(1000, int(max_chars)))],
        timeout_s=deadline_ms / 1000.0 + 15.0,
    )
    if data is None:
        raise RuntimeError(err)
    results = data.get("results")
    if not isinstance(results, list) or not results:
        raise RuntimeError("modsearch fetch returned no results array")
    entry = results[0] or {}
    content = entry.get("content")
    if not isinstance(content, str) or not content.strip():
        raise RuntimeError(f"modsearch fetch returned no content: {str(entry.get('warnings') or entry.get('uncertainty') or '')[:200]}")
    return {
        "engine": str(entry.get("engine") or "modsearch"),
        "content": content,
        "links": entry.get("links") if isinstance(entry.get("links"), list) else [],
        "warnings": entry.get("warnings") if isinstance(entry.get("warnings"), list) else [],
        "content_range": entry.get("contentRange"),
    }


def web_search(toolbox, args):
    query = str(args.get("query", "") or "").strip()
    if not query:
        return "Error: 'query' is required."
    try:
        count = int(args.get("count", 8)) if args.get("count") is not None else 8
    except (TypeError, ValueError):
        count = 8
    count = max(1, min(15, count))
    engine = str(args.get("engine") or "auto").lower()
    if engine not in ("auto", "modsearch", "bing", "wikipedia"):
        engine = "auto"
    errors = []
    results = []
    used = ""
    if engine in ("auto", "modsearch"):
        try:
            cached = _search_cache_get(query, count)
            if cached is not None:
                return cached
            info = modsearch_search(query, count)
            filtered, dropped = _filter_search_items(query, info.get("items") or [])
            if dropped:
                info = dict(info)
                info["items"] = filtered
            # Keep at least one result if filtering removed everything (the
            # caller then treats this like any other empty search and can
            # re-query); do not silently return writeup content.
            rendered = _format_modsearch_search(info, query)
            if dropped:
                rendered += f"\n[{dropped} published writeup/solution-like result(s) were filtered out by the benchmark policy.]"
            _search_cache_put(query, count, rendered)
            return rendered
        except Exception as exc:
            errors.append("modsearch failed: %s" % exc)
            if engine == "modsearch":
                return "No search results for %r. %s" % (query, "; ".join(errors))
            # In 'auto' never silently fall back to the Bing RSS reader: it
            # returns unrelated Chinese dictionary/baike results for most
            # English OSINT queries (71.8% of first results in dots1225), which
            # misleads the model worse than a clear retryable error.  Bing can
            # still be forced explicitly with engine='bing'.
            return ("No search results for %r. modsearch is temporarily unavailable: %s. "
                    "Retry shortly or rephrase the query; use engine='bing' only as an explicit experiment." %
                    (query, clip(errors[0], 300)))
    if engine in ("auto", "bing"):
        try:
            results = _bing_rss(query, count, 20.0)
            used = "bing"
            if not results:
                errors.append("Bing returned no results")
        except Exception as exc:
            errors.append("Bing failed: %s" % exc)
    if not results and engine in ("auto", "wikipedia"):
        try:
            results = _wikipedia(query, count, 20.0)
            used = "wikipedia"
            if not results:
                errors.append("Wikipedia returned no results")
        except Exception as exc:
            errors.append("Wikipedia failed: %s" % exc)
    if not results:
        return "No search results for %r. %s" % (query, "; ".join(errors))
    return format_search(results, used, query)


class _TooLarge(Exception):
    pass


def _read_capped(resp, limit):
    chunks = []
    total = 0
    for chunk in resp.iter_content(chunk_size=65536):
        if not chunk:
            continue
        total += len(chunk)
        if total > limit:
            raise _TooLarge()
        chunks.append(chunk)
    return b"".join(chunks)


def _open_redirects(method, url, timeout, stream=False, max_redirects=5, headers=None):
    current = validate_public_url(url)
    for _ in range(max_redirects + 1):
        resp = requests.request(method, current, headers=headers or http_headers(), timeout=timeout,
                                allow_redirects=False, stream=stream)
        if resp.status_code in (301, 302, 303, 307, 308):
            location = resp.headers.get("Location")
            code = resp.status_code
            resp.close()
            if not location:
                raise UrlError("redirect without Location header")
            current = validate_public_url(urljoin(current, location))
            if code == 303 or (code in (301, 302) and method != "HEAD"):
                method = "GET"
            continue
        return resp, current
    raise UrlError("too many redirects (max %d)" % max_redirects)


_BINARY_PREFIXES = ("image/", "audio/", "video/", "font/")
_BINARY_MIMES = ("application/pdf", "application/octet-stream", "application/zip",
                 "application/x-rar", "application/x-7z")
_TEXT_HINTS = ("json", "xml", "javascript", "yaml", "csv")


def _is_text_mime(mime):
    return mime.startswith("text/") or any(k in mime for k in _TEXT_HINTS)


def _is_binary_mime(mime):
    return any(mime.startswith(p) for p in _BINARY_PREFIXES) or mime in _BINARY_MIMES


def extract_html(html, base_url):
    soup = _bs(html)
    for tag in soup(["script", "style", "noscript", "svg", "template", "iframe"]):
        tag.decompose()
    title = normalize_ws(soup.title.get_text()) if soup.title else ""
    whole = normalize_ws(soup.get_text(" ", strip=True))
    node = soup.body or soup
    for sel in ("main", "article", '[role="main"]'):
        el = soup.select_one(sel)
        if el is not None and len(normalize_ws(el.get_text(" ", strip=True))) >= max(120, int(len(whole) * 0.25)):
            node = el
            break
    blocks = []
    seen = set()
    names = ["h1", "h2", "h3", "h4", "h5", "h6", "p", "li", "pre", "blockquote", "tr", "dd", "dt", "figcaption", "caption"]
    for el in node.find_all(names):
        if el.name in ("p", "h1", "h2", "h3", "h4", "h5", "h6") and el.find(["p", "li", "pre", "table"]):
            continue
        if el.name == "li" and el.find(["p", "ul", "ol", "pre"]):
            continue
        text = normalize_ws(el.get_text(" ", strip=True))
        if not text:
            continue
        if el.name in ("h1", "h2", "h3", "h4", "h5", "h6"):
            line = {"h1": "# ", "h2": "## ", "h3": "### "}.get(el.name, "#### ") + text
        elif el.name == "li":
            line = "- " + text
        elif el.name == "tr":
            cells = [normalize_ws(c.get_text(" ", strip=True)) for c in el.find_all(["th", "td"])]
            if not any(cells):
                continue
            line = " | ".join(cells)
        elif el.name == "blockquote":
            line = "> " + text
        else:
            line = text
        if line in seen:
            continue
        seen.add(line)
        blocks.append(line)
    text = "\n".join(blocks).strip()
    if len(text) < 40 and len(whole) > len(text):
        text = whole
    links = []
    seen_links = set()
    for a in soup.find_all("a", href=True):
        href = (a.get("href") or "").strip()
        if not href or href.lower().startswith(("javascript:", "mailto:", "tel:", "#", "data:")):
            continue
        absolute = urljoin(base_url, href)
        if not absolute.lower().startswith(("http://", "https://")) or absolute in seen_links:
            continue
        label = normalize_ws(a.get_text(" ", strip=True)) or normalize_ws(a.get("aria-label") or a.get("title") or "")
        if not label:
            continue
        seen_links.add(absolute)
        links.append("[" + clip(label, 100, "...") + "](" + absolute + ")")
        if len(links) >= 30:
            break
    return {"title": title, "text": text, "links": links}


def _web_fetch_local(toolbox, args):
    url = args.get("url", "")
    try:
        start = max(0, int(args.get("start_char", 0) or 0))
        max_chars = int(args.get("max_chars", 12000) if args.get("max_chars") is not None else 12000)
    except (TypeError, ValueError):
        return "Error: start_char and max_chars must be numbers."
    max_chars = max(1000, min(30000, max_chars))
    limit_bytes = 5 * 1024 * 1024
    try:
        resp, final_url = _open_redirects("GET", url, timeout=(10, 20), stream=True, headers=http_headers())
    except UrlError as exc:
        return "Error: %s" % exc
    except requests.RequestException as exc:
        return "Error fetching %s: %s" % (url, exc)
    try:
        status = resp.status_code
        ctype = (resp.headers.get("Content-Type") or "").strip()
        mime = ctype.split(";")[0].strip().lower()
        if status >= 400:
            return "Error: HTTP %d %s for %s" % (status, resp.reason, final_url)
        binary = _is_binary_mime(mime)
        text_mime = _is_text_mime(mime)
        if binary or (not text_mime and mime):
            return ("Binary content (%s) at %s: web_fetch returns text only. Use download_file to save it, "
                    "then view_image / extract_document / transcribe_audio / media_probe / extract_frames." % (ctype or "unknown", final_url))
        truncated_bytes = False
        try:
            raw = _read_capped(resp, limit_bytes)
        except _TooLarge:
            if text_mime:
                raw = b""
                truncated_bytes = True
            else:
                return "Error: response exceeds 5MB; use download_file."
    except requests.RequestException as exc:
        return "Error while reading response: %s" % exc
    finally:
        try:
            resp.close()
        except Exception:
            pass
    header = ["Status: %d" % status, "Final URL: " + final_url, "Content-Type: " + (ctype or "unknown")]
    if truncated_bytes:
        header.append("NOTE: body exceeded 5MB and was not read; use download_file.")
    if text_mime and not (mime.startswith("text/") or mime == "application/xhtml+xml"):
        text = decode_bytes(raw, ctype)
        shown = text[start:start + max_chars]
        header.append("Showing characters %d..%d of %d." % (start, start + len(shown), len(text)))
        return "\n".join(header) + "\n\n" + shown
    html = decode_bytes(raw, ctype)
    info = extract_html(html, final_url)
    title, text, links = info["title"], info["text"], info["links"]
    header.append("Title: " + title)
    header.append("Text length: %d; showing from char %d for at most %d." % (len(text), start, max_chars))
    out = "\n".join(header) + "\n\n==== Readable text ====\n" + text[start:start + max_chars]
    if start + max_chars < len(text):
        out += "\n\n[text truncated at char %d; call web_fetch with start_char=%d for more]" % (start + max_chars, start + max_chars)
    if links:
        out += "\n\n==== Links on page ====\n" + "\n".join(links)
    out += "\n\nFor JavaScript-rendered pages use browser_open; for binary files use download_file."
    return out


def _format_modsearch_fetch(info: dict, url: str, start: int, max_chars: int) -> str:
    content = info["content"]
    rng = info.get("content_range") or {}
    total = rng.get("total") if isinstance(rng, dict) else None
    engine = info.get("engine") or "modsearch"
    header = ["Status: 200 (content extracted by modsearch/%s)" % engine,
              "Final URL: " + url,
              "Content-Type: text/markdown",
              "Title: (see markdown heading below)",
              "Text length: %s; showing from char %d for at most %d." % (
                  total if total is not None else len(content), start, max_chars)]
    for w in (info.get("warnings") or [])[:2]:
        header.append("Note: " + clip(str(w), 240))
    out = "\n".join(header) + "\n\n==== Readable text ====\n" + content[:max_chars]
    range_end = rng.get("end") if isinstance(rng, dict) else None
    if isinstance(total, int) and isinstance(range_end, int) and range_end < total:
        out += "\n\n[text truncated at char %d; call web_fetch with start_char=%d for more]" % (range_end, range_end)
    links = info.get("links") or []
    if links:
        rendered = []
        for link in links[:30]:
            if isinstance(link, dict) and link.get("url"):
                label = normalize_ws(str(link.get("text") or link.get("url") or ""))
                rendered.append("[%s](%s)" % (clip(label, 100, "..."), link["url"]))
            elif isinstance(link, str) and link.startswith("http"):
                rendered.append(link)
        if rendered:
            out += "\n\n==== Links on page ====\n" + "\n".join(rendered)
    return out


def _needs_modsearch_fetch(local_result: str) -> bool:
    """Whether a local fetch result is unusable enough to ask modsearch to read it."""
    if not isinstance(local_result, str):
        return True
    if local_result.startswith("Error:"):
        # A missing resource will not become present through another reader.
        return not re.search(r"HTTP (404|410)\b", local_result[:120])
    if local_result.startswith("Binary content ("):
        return True
    if "==== Readable text ====\n" in local_result:
        body = local_result.split("==== Readable text ====\n", 1)[1]
        # Stop at the suffix/link section before measuring.
        body = re.split(r"\n\n==== Links on page ====|\n\nFor JavaScript-rendered pages|\n\n\[text truncated", body, 1)[0]
        # Very short pages are normally real (example.com is ~156 chars), so
        # only treat near-empty output as a fetch failure worth escalating.
        if len(body.strip()) < 80:
            return True
        low = body.lower()
        for marker in ("enable javascript", "javascript is required", "captcha", "access denied", "just a moment..."):
            if marker in low[:2500]:
                return True
    return False


def web_fetch(toolbox, args):
    url = args.get("url", "")
    blocked = _policy_blocked_url(url)
    if blocked:
        return f"Error: blocked by benchmark integrity policy: {blocked}. Use primary sources instead of published CTF writeups/solution repositories."
    try:
        start = max(0, int(args.get("start_char", 0) or 0))
        max_chars = int(args.get("max_chars", 12000) if args.get("max_chars") is not None else 12000)
    except (TypeError, ValueError):
        return "Error: start_char and max_chars must be numbers."
    max_chars = max(1000, min(30000, max_chars))
    local = _web_fetch_local(toolbox, args)
    if not _needs_modsearch_fetch(local):
        return local
    # Try the markdown reader (Firecrawl/Keenable) for JS pages, bot-blocked
    # responses and PDFs.  If it fails, return the original response so the
    # caller still has whatever evidence the direct request produced.
    try:
        info = modsearch_fetch(url, start_char=start, max_chars=max_chars)
        return _format_modsearch_fetch(info, url, start, max_chars)
    except Exception as exc:
        return local + ("\n[modsearch reader fallback unavailable: %s]" % clip(str(exc), 200) if local.startswith("Error:") else "")


def download_file(toolbox, args):
    url = args.get("url", "")
    blocked = _policy_blocked_url(url)
    if blocked:
        return f"Error: blocked by benchmark integrity policy: {blocked}. Use primary sources instead of published writeups/solution videos."
    filename_arg = args.get("filename")
    try:
        max_bytes = int(args.get("_max_bytes", 150 * 1024 * 1024))
    except (TypeError, ValueError):
        max_bytes = 150 * 1024 * 1024
    root = toolbox.root
    try:
        resp, final_url = _open_redirects("GET", url, timeout=(20, 60), stream=True, headers=http_headers())
    except UrlError as exc:
        return "Error: %s" % exc
    except requests.RequestException as exc:
        return "Error downloading %s: %s" % (url, exc)
    tmp = None
    try:
        if resp.status_code >= 400:
            return "Error: HTTP %d %s for %s" % (resp.status_code, resp.reason, final_url)
        downloads = root / "downloads"
        downloads.mkdir(parents=True, exist_ok=True)
        if filename_arg:
            name = str(filename_arg)
        else:
            name = header_filename(resp.headers.get("Content-Disposition")) or ""
        if not name:
            path = urlsplit(final_url).path
            name = unquote(path.rstrip("/").split("/")[-1]) if path.strip("/") else ""
        if not name:
            mime = (resp.headers.get("Content-Type") or "").split(";")[0].strip().lower()
            ext_map = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp", "image/gif": ".gif",
                       "application/pdf": ".pdf", "text/html": ".html", "text/plain": ".txt", "application/json": ".json",
                       "video/mp4": ".mp4", "audio/mpeg": ".mp3", "audio/wav": ".wav", "audio/x-wav": ".wav"}
            name = "download" + ext_map.get(mime, '.bin')
        safe_name = sanitize_filename(name)
        dest = unique_path(downloads, safe_name)
        tmp = dest.with_name(dest.name + ".part")
        total = 0
        sha = hashlib.sha256()
        with open(tmp, "wb") as f:
            for chunk in resp.iter_content(chunk_size=65536):
                if not chunk:
                    continue
                total += len(chunk)
                if total > max_bytes:
                    raise ToolError("file exceeds download limit of %d bytes" % max_bytes)
                sha.update(chunk)
                f.write(chunk)
        tmp.replace(dest)
        tmp = None
        return ("Downloaded %s (%d bytes, sha256 %s...)\nFinal URL: %s\nContent-Type: %s\nUse extract_document / view_image / media_probe to inspect it." % (rel_posix(root, dest), total, sha.hexdigest()[:16], final_url, resp.headers.get("Content-Type") or "unknown"))
    except ToolError as exc:
        return "Error: %s" % exc
    except (requests.RequestException, OSError) as exc:
        return "Error downloading %s: %s" % (url, exc)
    finally:
        try:
            resp.close()
        except Exception:
            pass
        if tmp is not None:
            for leftover in (tmp, tmp.with_name(tmp.name + ".part")):
                try:
                    if leftover.exists():
                        leftover.unlink()
                except Exception:
                    pass
