"""Image metadata and view_image implementation."""
from __future__ import annotations

import base64
import io

from ._core import ToolError, clip, require_file


def _pil():
    from PIL import Image
    return Image


def _fmt_value(value):
    if isinstance(value, bytes):
        return value.decode("utf-8", "replace").strip("\x00 ")[:300]
    if isinstance(value, (tuple, list)):
        return str(value)[:400]
    return str(value)[:400]


def _gps_decimal(values):
    try:
        parts = [float(v) for v in values]
        return parts[0] + parts[1] / 60.0 + parts[2] / 3600.0
    except Exception:
        return None


def image_info(toolbox, args):
    Image = _pil()
    root = toolbox.root
    try:
        p, rel = require_file(root, args.get("path"))
    except ToolError as exc:
        return "Error: %s" % exc
    out = []
    try:
        with Image.open(p) as im:
            out.append("File: %s (%d bytes)" % (rel, p.stat().st_size))
            out.append("Format: %s; mode: %s; size: %dx%d; frames: %s" % (im.format, im.mode, im.width, im.height, getattr(im, "n_frames", 1)))
            try:
                exif = im.getexif()
            except Exception:
                exif = None
            if exif:
                from PIL.ExifTags import TAGS
                out.append("Orientation: %s" % exif.get(274))
                out.append("EXIF metadata:")
                for tag, value in exif.items():
                    if not isinstance(value, (int, str, bytes, tuple, list, float)):
                        continue
                    out.append("  %s (%s): %s" % (TAGS.get(tag, str(tag)), tag, _fmt_value(value)))
                try:
                    gps = exif.get_ifd(0x8825)
                except Exception:
                    gps = {}
                if gps:
                    lat = _gps_decimal(gps.get(2)) if gps.get(2) is not None else None
                    lon = _gps_decimal(gps.get(4)) if gps.get(4) is not None else None
                    if lat is not None and lon is not None:
                        lat_ref = str(gps.get(1, "N"))
                        lon_ref = str(gps.get(3, "E"))
                        if lat_ref == "S":
                            lat = -lat
                        if lon_ref == "W":
                            lon = -lon
                        out.append("GPS decimal: latitude=%.6f, longitude=%.6f" % (lat, lon))
                    out.append("GPS tags: " + ", ".join("%s=%s" % (k, str(v)[:80]) for k, v in list(gps.items())[:20]))
                try:
                    sub = exif.get_ifd(0x8769)
                except Exception:
                    sub = {}
                if sub:
                    extra = []
                    for tag, value in list(sub.items())[:40]:
                        extra.append("%s=%s" % (TAGS.get(tag, str(tag)), _fmt_value(value)))
                    out.append("Exif detail: " + "; ".join(extra))
            else:
                out.append("No EXIF metadata found.")
            info = getattr(im, "info", {}) or {}
            for k, v in info.items():
                if k.lower() in ("exif", "icc_profile", "transparency"):
                    continue
                if isinstance(v, bytes):
                    if len(v) < 400:
                        out.append("Info %s: %s" % (k, v.decode("utf-8", "replace")))
                    else:
                        out.append("Info %s: <%d bytes>" % (k, len(v)))
                elif isinstance(v, str):
                    out.append("Info %s: %s" % (k, v[:1500]))
                else:
                    out.append("Info %s: %s" % (k, str(v)[:200]))
    except Exception as exc:
        return "Error: could not read image %s: %s" % (rel, exc)
    return clip("\n".join(out), 8000, "\n[image_info truncated at 8000 chars]")
