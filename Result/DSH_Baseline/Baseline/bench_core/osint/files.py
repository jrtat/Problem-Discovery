"""Workspace file browsing and text reading."""
from __future__ import annotations

import base64
import io
import os
from pathlib import Path

from ._core import ToolError, clip, normalize_ws, rel_posix, require_file, resolve_path


def list_files(toolbox, args):
    root = toolbox.root
    try:
        base = resolve_path(root, args.get("path") or ".")
    except ToolError as exc:
        return "Error: %s" % exc
    if not base.exists():
        return "Error: path does not exist: %s" % (args.get("path") or ".")
    rows = []
    if base.is_file():
        rows.append((rel_posix(root, base), base.stat().st_size))
    else:
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames.sort()
            for fn in filenames:
                p = Path(dirpath) / fn
                try:
                    size = p.stat().st_size
                except OSError:
                    continue
                rows.append((rel_posix(root, p), size))
        rows.sort()
    if not rows:
        return "No files found."
    total = len(rows)
    shown = rows[:500]
    lines = ["Files under %s (%d total, sorted):" % (rel_posix(root, base) or ".", total)]
    for rel, size in shown:
        lines.append("%10d  %s" % (size, rel))
    if total > len(shown):
        lines.append("[list limited to 500 files]")
    return "\n".join(lines)


def read_text(toolbox, args):
    root = toolbox.root
    try:
        p, rel = require_file(root, args.get("path"))
    except ToolError as exc:
        return "Error: %s" % exc
    try:
        start = int(args.get("start_line", 1) or 1)
        max_lines = int(args.get("max_lines", 200) if args.get("max_lines") is not None else 200)
    except (TypeError, ValueError):
        return "Error: start_line and max_lines must be integers."
    if start < 1:
        start = 1
    max_lines = max(1, min(5000, max_lines))
    data = p.read_bytes()
    if b"\x00" in data[:4096]:
        return ("Error: %s seems to be binary (%d bytes). Use view_image for images, extract_document for PDF/office files, "
                "media_probe for audio/video." % (rel, len(data)))
    raw = data.decode("utf-8-sig", errors="replace")
    lines = raw.splitlines()
    total = len(lines)
    if total == 0:
        return "%s is empty (%d bytes)." % (rel, len(data))
    chunk = []
    chars = 0
    last = start
    for i in range(start - 1, min(total, start - 1 + max_lines)):
        line = "%6d | %s" % (i + 1, lines[i])
        if chars + len(line) + 1 > 20000 and chunk:
            break
        chunk.append(line[:20000])
        chars += len(line)+ 1
        last = i + 1
    if not chunk:
        return "%s has only %d lines; start_line=%d is past the end." % (rel, total, start)
    out = "%s: %d bytes, %d lines total. Showing lines %d-%d.\n" % (rel, len(data), total, start, last)
    out += "\n".join(chunk)
    if last < total:
        out += "\n[Truncated; call read_text again with start_line=%d to continue.]" % (last + 1)
    return out
