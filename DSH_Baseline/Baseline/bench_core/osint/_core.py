"""Shared helpers for OSINT tools: path sandbox, URL guard and small utilities."""
from __future__ import annotations

import ipaddress
import os
import re
import socket
import subprocess
import time
from pathlib import Path
from typing import Any


class ToolError(Exception):
    """Friendly error reported to the model as text."""


class PathError(ToolError):
    """A path escaped the workspace."""


class UrlError(ToolError):
    """A URL failed validation."""


def subprocess_flags() -> int:
    if os.name == "nt":
        return getattr(subprocess, "CREATE_NO_WINDOW", 0)
    return 0


def resolve_workdir(workdir: Any) -> Path:
    root = Path(workdir).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    return root


def resolve_path(root: Path, raw: Any) -> Path:
    """Resolve a path against root and reject any escape from the workspace."""
    if not isinstance(raw, (str, os.PathLike)):
        raise PathError("path must be a string relative to the workspace")
    txt = os.fspath(raw)
    if not isinstance(txt, str):
        raise PathError("path must be a string")
    if "\x00" in txt:
        raise PathError("NUL in path")
    if not txt.strip():
        return root.resolve()
    try:
        p = Path(txt)
        if not p.is_absolute():
            p = root / p
        p = p.resolve(strict=False)
    except (OSError, RuntimeError, ValueError) as exc:
        raise PathError(str(exc)) from exc
    if not p.is_relative_to(root):
        raise PathError(f"path outside workspace: {txt}")
    return p


def rel_posix(root: Path, path: Path) -> str:
    return path.resolve(strict=False).relative_to(root.resolve()).as_posix()


def require_file(root: Path, raw: Any) -> tuple[Path, str]:
    p = resolve_path(root, raw)
    if not p.exists():
        raise ToolError(f"file not found: {raw}")
    if not p.is_file():
        raise ToolError(f"not a regular file: {raw}")
    return p, rel_posix(root, p)


def sanitize_filename(name: str, fallback: str = "download") -> str:
    """Make an untrusted filename safe on Windows."""
    name = str(name or "").replace("\\", "/").split("/")[-1]
    name = re.sub(r'[\x00-\x1f\x7f<>:"/\\|?*]', "_", name)
    name = name.strip().rstrip(". ")
    name = re.sub(r"\s+", " ", name)
    if not name or name in (".", ".."):
        name = fallback
    if re.fullmatch(r"(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])", name.split(".")[0].upper()):
        name = "_" + name
    if len(name) > 120:
        p = Path(name)
        if len(p.stem) > 80:
            name = p.stem[:80].rstrip(". ") + p.suffix[:20]
        else:
            name = name[:120].rstrip(". ")
    return name


def unique_path(directory: Path, filename: str) -> Path:
    p = directory / filename
    if not p.exists():
        return p
    n = 2
    while True:
        c = directory / f"{p.stem}_{n}{p.suffix}"
        if not c.exists():
            return c
        n += 1


def clip(text: str, limit: int, note: str = "\n\n[Output truncated]") -> str:
    if text is None:
        return ""
    if len(text) <= limit:
        return text
    return text[:limit] + note


def now_tag() -> str:
    return str(int(time.time() * 1000) % 10_000_000_000)


_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
)
_HEADERS = {
    "User-Agent": _UA,
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,application/json;q=0.8,text/plain;q=0.7,*/*;q=0.5",
    "Accept-Language": "en-US,en;q=0.9,zh-CN;q=0.8",
    "Accept-Encoding": "gzip, deflate",
}


def http_headers(extra: dict | None = None, accept_html: bool = True) -> dict:
    h = dict(_HEADERS)
    if not accept_html:
        h.pop("Accept", None)
    if extra:
        h.update(extra)
    return h


def validate_http_url(url: Any) -> str:
    """Check http(s) syntax and return the trimmed URL."""
    if not isinstance(url, str):
        raise UrlError("URL must be a string")
    url = url.strip()
    if not url or any(ch.isspace() for ch in url):
        raise UrlError("URL is empty or contains whitespace")
    try:
        from urllib.parse import urlsplit
        parts = urlsplit(url)
        parts.port
    except ValueError as exc:
        raise UrlError(f"invalid URL: {exc}") from exc
    if parts.scheme.lower() not in ("http", "https"):
        raise UrlError("only http and https URLs are allowed")
    if not parts.hostname:
        raise UrlError("URL has no host")
    return url


def _non_public(ip) -> bool:
    return bool(
        ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast
        or ip.is_reserved or ip.is_unspecified or not ip.is_global
    )


def validate_public_url(url: Any, *, port: int | None = None) -> str:
    """Best-effort SSRF guard: http(s) only; every resolved address must be public.

    Environment HTTP proxies are still honoured by requests; a hostile proxy could
    fetch a private target, so this is not a complete boundary against that case.
    """
    url = validate_http_url(url)
    from urllib.parse import urlsplit
    parts = urlsplit(url)
    host = (parts.hostname or "").rstrip(".").lower()
    if "%" in host:
        raise UrlError(f"blocked host: {host}")
    for suffix in (".localhost", ".local", ".internal"):
        if host == "localhost" or host.endswith(suffix):
            raise UrlError(f"blocked host: {host} (local names are not allowed)")
    try:
        p = port if port is not None else (parts.port or (443 if parts.scheme.lower() == "https" else 80))
    except ValueError as exc:
        raise UrlError(f"invalid port: {exc}") from exc
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        ip = None
    if ip is not None:
        if _non_public(ip):
            raise UrlError(f"blocked host {host}: {ip} is not publicly routable")
        return url
    try:
        infos = socket.getaddrinfo(host, p, type=socket.SOCK_STREAM)
    except (socket.gaierror, UnicodeError, OSError) as exc:
        raise UrlError(f"could not resolve host {host}: {exc}") from exc
    if not infos:
        raise UrlError(f"could not resolve host {host}")
    for info in infos:
        addr = str(info[4][0]).split("%")[0]
        try:
            resolved = ipaddress.ip_address(addr)
        except ValueError:
            raise UrlError(f"host {host} resolved to unrecognized address {addr!r}")
        if _non_public(resolved):
            raise UrlError(f"blocked host {host}: resolves to non-public address {resolved}")
    return url


def response_charset(content_type: str) -> str | None:
    m = re.search(r"charset\s*=\s*[\"']?([A-Za-z0-9_.:-]+)", content_type or "", re.I)
    return m.group(1) if m else None


def decode_bytes(raw: bytes, content_type: str = "", default: str = "utf-8") -> str:
    encodings: list[str] = []
    cs = response_charset(content_type)
    if cs:
        encodings.append(cs)
    encodings.extend([default, "utf-8-sig", "gb18030", "cp1252"])
    for enc in encodings:
        try:
            return raw.decode(enc)
        except (LookupError, UnicodeDecodeError):
            continue
    return raw.decode("utf-8", errors="replace")


def header_filename(content_disposition: str | None) -> str | None:
    if not content_disposition:
        return None
    try:
        from email.message import Message
        m = Message()
        m["content-disposition"] = content_disposition
        fn = m.get_filename()
        return fn if fn else None
    except Exception:
        return None


def normalize_ws(text: str, limit: int | None = None) -> str:
    out = re.sub(r"\s+", " ", text or "").strip()
    if limit is not None and len(out) > limit:
        out = out[: limit - 2] + " …"
    return out
