# -*- coding: utf-8 -*-
"""Image byte-format sniffing and non-destructive workspace normalization.

SMMBench's published dataset contains many files whose suffix (``.png``)
disagrees with their actual bytes (JPEG/WebP).  DSH's ``read_image`` uses the
suffix, so this module checks magic bytes and fixes only *working copies*:

* preferred: rename to the real format's extension and rewrite JSON string
  references in the working data copies (no re-encoding, no quality loss);
* fallback (unsupported real format or bad suffix): Pillow transcode to the
  declared format, keeping the filename;
* unreadable image: raise, never silently hand an undecodable image to tools.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

SUPPORTED_SUFFIXES = {
    "jpeg": (".jpg", ".jpeg"),
    "png": (".png",),
    "webp": (".webp",),
    "gif": (".gif",),
    "bmp": (".bmp",),
    "tiff": (".tif", ".tiff"),
}
CANONICAL_SUFFIX = {"jpeg": ".jpg", "png": ".png", "webp": ".webp", "gif": ".gif",
                    "bmp": ".bmp", "tiff": ".tif"}
PIL_FORMAT = {"jpeg": "JPEG", "png": "PNG", "webp": "WEBP", "gif": "GIF", "bmp": "BMP", "tiff": "TIFF"}


class ImageNormalizationError(RuntimeError):
    pass


def sniff_image_format(path: Path | str) -> str | None:
    """Return canonical format name from magic bytes; Pillow fallback if exotic."""
    p = Path(path)
    try:
        with open(p, "rb") as fh:
            head = fh.read(32)
    except OSError:
        return None
    if head.startswith(b"\xff\xd8\xff"):
        return "jpeg"
    if head.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if len(head) >= 12 and head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        return "webp"
    if head[:6] in (b"GIF87a", b"GIF89a"):
        return "gif"
    if head.startswith(b"BM"):
        return "bmp"
    if head[:4] in (b"II*\x00", b"MM\x00*"):
        return "tiff"
    # Pillow knows a few more (e.g. ICO/JPEG variants); use it only as fallback.
    try:
        from PIL import Image
        with Image.open(p) as im:
            fmt = (im.format or "").lower()
        return {"jpg": "jpeg"}.get(fmt, fmt) if fmt in ("jpeg", "png", "webp", "gif", "bmp", "tiff", "jpg") else None
    except Exception:
        return None


def _unique_target(image_dir: Path, old_name: str, ext: str, mapped_values: set[str]) -> str:
    stem = Path(old_name).stem
    cand = stem + ext
    i = 1
    while cand.lower() == old_name.lower() or cand in mapped_values or (image_dir / cand).exists():
        cand = f"{stem}__dsh{i}{ext}"
        i += 1
    return cand


def _transcode_in_place(path: Path) -> None:
    """Pillow decode + re-encode to the format implied by the current suffix."""
    try:
        from PIL import Image
    except Exception as exc:  # pragma: no cover - preflight catches missing PIL
        raise ImageNormalizationError("Pillow is required to transcode mismatched images") from exc
    suffix = path.suffix.lower()
    target_fmt = {".jpg": "JPEG", ".jpeg": "JPEG", ".png": "PNG", ".webp": "WEBP",
                  ".gif": "GIF", ".bmp": "BMP", ".tif": "TIFF", ".tiff": "TIFF"}.get(suffix)
    if target_fmt is None:
        raise ImageNormalizationError(f"unsupported suffix {suffix!r} for {path.name}")
    tmp = path.with_name(path.name + ".normalizing.tmp")
    try:
        with Image.open(path) as im:
            im.load()
            if target_fmt == "JPEG" and im.mode not in ("RGB", "L"):
                im = im.convert("RGB")
            elif target_fmt in ("WEBP", "PNG") and im.mode == "P" and "transparency" in im.info:
                im = im.convert("RGBA")
            save_kwargs: dict[str, Any] = {}
            if target_fmt == "JPEG":
                save_kwargs = {"quality": 95, "subsampling": 0}
            im.save(tmp, format=target_fmt, **save_kwargs)
        os.replace(tmp, path)
    except ImageNormalizationError:
        raise
    except Exception as exc:
        try:
            tmp.unlink(missing_ok=True)
        except OSError:
            pass
        raise ImageNormalizationError(f"cannot decode/transcode {path.name}: {type(exc).__name__}: {exc}") from exc


def _rewrite_json_refs(json_dir: Path, mapping: dict[str, str]) -> int:
    if not mapping or not json_dir.exists():
        return 0
    changed = 0

    def walk(obj):
        nonlocal changed
        if isinstance(obj, dict):
            return {k: walk(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [walk(v) for v in obj]
        if isinstance(obj, str):
            if obj in mapping:
                changed += 1
                return mapping[obj]
            for old, new in mapping.items():
                if obj.endswith("/" + old) or obj.endswith("\\" + old):
                    changed += 1
                    return obj[: len(obj) - len(old)] + new
        return obj

    for jp in sorted(json_dir.glob("*.json")):
        try:
            doc = json.loads(jp.read_text(encoding="utf-8"))
        except Exception:
            continue
        updated = walk(doc)
        if updated != doc:
            tmp = jp.with_name(jp.name + ".tmp")
            tmp.write_text(json.dumps(updated, ensure_ascii=False, indent=1), encoding="utf-8")
            os.replace(tmp, jp)
    return changed


def normalize_image_workspace(image_dir: Path | str, json_dir: Path | str,
                              expected_names: set[str] | None = None) -> dict[str, Any]:
    """Normalize every image copied into ``image_dir`` and rewrite JSON refs."""
    idir, jdir = Path(image_dir), Path(json_dir)
    report: dict[str, Any] = {"checked": 0, "unchanged": 0, "renamed": [], "transcoded": [],
                              "refs_updated": 0, "errors": []}
    mapping: dict[str, str] = {}
    mapped_values: set[str] = set()
    for p in sorted(idir.iterdir()) if idir.exists() else []:
        if not p.is_file() or p.name.endswith(".tmp"):
            continue
        report["checked"] += 1
        actual = sniff_image_format(p)
        suffix = p.suffix.lower()
        if actual is not None and suffix in SUPPORTED_SUFFIXES.get(actual, ()):
            report["unchanged"] += 1
            continue
        if actual is not None and actual in SUPPORTED_SUFFIXES:
            new_name = _unique_target(idir, p.name, CANONICAL_SUFFIX[actual], mapped_values)
            old_name = p.name
            os.replace(p, idir / new_name)
            mapping[old_name] = new_name
            mapped_values.add(new_name)
            report["renamed"].append({"from": old_name, "to": new_name,
                                      "actual_format": actual, "declared_suffix": suffix})
        else:
            # Unknown actual bytes (or unsupported actual container): try
            # re-encoding to declared format in place, keeping the reference name.
            try:
                _transcode_in_place(p)
                report["transcoded"].append({"name": p.name, "actual_format": actual,
                                             "target_format": p.suffix.lower()})
            except ImageNormalizationError as exc:
                report["errors"].append({"name": p.name, "error": str(exc)})
                raise
    report["refs_updated"] = _rewrite_json_refs(jdir, mapping)
    # Verify all references now point at files with matching extension.
    residual: list[dict] = []
    for jp in sorted(jdir.glob("*.json")) if jdir.exists() else []:
        try:
            doc = json.loads(jp.read_text(encoding="utf-8"))
        except Exception:
            continue

        def collect(x):
            if isinstance(x, dict):
                for k, v in x.items():
                    if k == "image_path" and isinstance(v, str) and v:
                        yield v
                    yield from collect(v)
            elif isinstance(x, list):
                for y in x:
                    yield from collect(y)

        for ref in collect(doc):
            name = Path(ref).name
            if expected_names is not None and name not in expected_names and name not in mapping.values():
                # Conversation logs copied as cluster context can mention
                # images that were intentionally not copied for this question;
                # only validate images actually placed in the working dir.
                continue
            fp = idir / name
            if not fp.is_file():
                residual.append({"json": jp.name, "ref": ref, "reason": "missing_file"})
                continue
            actual = sniff_image_format(fp)
            if actual is None or fp.suffix.lower() not in SUPPORTED_SUFFIXES.get(actual, ()):
                residual.append({"json": jp.name, "ref": ref, "reason": "format_suffix_mismatch"})
    report["residual_mismatches"] = residual
    if residual:
        report["errors"].append({"residual_mismatches": residual[:10]})
    return report
