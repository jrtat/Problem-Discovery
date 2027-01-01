"""Document extraction: fast local extractors and a lazy Docling MCP client."""
from __future__ import annotations

import json
import os
import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

from ._core import clip, normalize_ws, resolve_path


def _local(tag):
    return tag.rsplit("}", 1)[-1]


def _para_text(el):
    return "".join(t.text or "" for t in el.iter() if _local(t.tag) == "t")


def _fast_docx(path):
    lines = []
    with zipfile.ZipFile(path) as z:
        pattern = r"word/(document|header\d*|footer\d*|footnotes|endnotes)\.xml$"
        names = [n for n in z.namelist() if re.match(pattern, n)]
        for name in sorted(names):
            try:
                root = ET.fromstring(z.read(name))
            except ET.ParseError:
                continue
            for child in list(root):
                if _local(child.tag) == "body":
                    for el in list(child):
                        etag = _local(el.tag)
                        if etag == "p":
                            txt = normalize_ws(_para_text(el))
                            if txt:
                                lines.append(txt)
                        elif etag == "tbl":
                            for tr in el:
                                if _local(tr.tag) != "tr":
                                    continue
                                cells = []
                                for tc in tr:
                                    if _local(tc.tag) == "tc":
                                        cells.append(normalize_ws(_para_text(tc)))
                                if any(cells):
                                    lines.append(" | ".join(cells))
                elif _local(child.tag) == "p":
                    txt = normalize_ws(_para_text(child))
                    if txt:
                        lines.append(txt)
    return "\n".join(lines)


def _fast_pptx(path):
    lines = []
    with zipfile.ZipFile(path) as z:
        names = [n for n in z.namelist() if re.match(r"ppt/slides/slide\d+\.xml$", n)]
        names.sort(key=lambda n: int(re.search(r"slide(\d+)\.xml$", n).group(1)))
        for idx, name in enumerate(names, 1):
            try:
                root = ET.fromstring(z.read(name))
            except ET.ParseError:
                continue
            lines.append("=== Slide %d ===" % idx)
            paras = [normalize_ws("".join(t.text or " " for t in p.iter() if _local(t.tag) == "t"))
                     for p in root.iter() if _local(p.tag) == "p"]
            lines.extend(x for x in paras if x)
        return "\n".join(lines)


def _fast_xlsx(path):
    import openpyxl
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        out = []
        for ws in wb.worksheets:
            out.append("=== Sheet: %s ===" % ws.title)
            for row in ws.iter_rows(values_only=True):
                vals = ["" if v is None else str(v) for v in row]
                if any(v.strip() for v in vals):
                    out.append(" | ".join(vals))
        return "\n".join(out)
    finally:
        wb.close()


def _fast_odt(path):
    lines = []
    with zipfile.ZipFile(path) as z:
        try:
            root = ET.fromstring(z.read("content.xml"))
        except (KeyError, ET.ParseError):
            return ""
        for el in root.iter():
            if _local(el.tag) in ("p", "h"):
                txt = normalize_ws("".join(t.text or "" for t in el.iter() if _local(t.tag) == "t"))
                if txt:
                    lines.append(txt)
    return "\n".join(lines)


def _fast_pdf(path):
    from pypdf import PdfReader
    reader = PdfReader(str(path))
    out = []
    for i, page in enumerate(reader.pages, 1):
        try:
            txt = page.extract_text() or ""
        except Exception as exc:
            txt = "[page %d extraction error: %s]" % (i, exc)
        out.append("=== Page %d / %d ===\n%s" % (i, len(reader.pages), txt.strip()))
    text = "\n\n".join(out)
    meta = ""
    try:
        if reader.metadata:
            meta = "PDF metadata: " + "; ".join("%s=%s" % (k, str(v)[:300]) for k, v in list(reader.metadata.items())[:20]) + "\n\n"
    except Exception:
        pass
    return meta + text


def fast_extract(path, data):
    ext = path.suffix.lower()
    if ext == ".pdf":
        return _fast_pdf(path)
    if ext == ".docx":
        return _fast_docx(path)
    if ext == ".pptx":
        return _fast_pptx(path)
    if ext == ".xlsx":
        return _fast_xlsx(path)
    if ext == ".odt":
        return _fast_odt(path)
    if ext in (".html", ".htm", ".xhtml"):
        from .web import extract_html
        info = extract_html(data.decode("utf-8-sig", errors="replace"), "file:///")
        parts = [info["title"], info["text"]]
        return "\n\n".join(x for x in parts if x)
    if ext == ".rtf":
        text = data.decode("latin-1", errors="replace")
        text = re.sub(r"\\par[d]?", "\n", text)
        text = re.sub(r"\\[a-zA-Z]+-?\d* ?", "", text)
        text = text.replace("{", "").replace("}", "")
        return "\n".join(l.strip() for l in text.splitlines() if l.strip())
    if ext == ".eml":
        import email
        from email import policy
        msg = email.message_from_bytes(data, policy=policy.default)
        out = []
        for h in ("From", "To", "Subject", "Date"):
            if msg.get(h):
                out.append(h + ": " + str(msg.get(h)))
        body = msg.get_body(preferencelist=("plain", "html"))
        if body is not None:
            content = body.get_content()
            if isinstance(content, bytes):
                content = content.decode("utf-8", "replace")
            if body.get_content_type() == "text/html":
                from .web import extract_html
                content = extract_html(content, "file:///")["text"]
            out.append("")
            out.append(content)
        return "\n".join(out)
    return data.decode("utf-8-sig", errors="replace")


_DOC_EXTENSIONS_DOCLING = {".pdf", ".docx", ".pptx", ".xlsx", ".html", ".htm", ".md", ".adoc", ".asciidoc",
                           ".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".tif", ".tiff", ".odt", ".rtf", ".epub"}
_IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".tif", ".tiff"}
_DOCLING_DEFAULT = r"C:\JRTAT\Application\DSH\appendix\mcp\docling\venv\Scripts\docling-mcp-server.exe"


class DoclingClient:
    def __init__(self, toolbox):
        self.tb = toolbox
        self.client = None

    def _env(self):
        env = dict(os.environ)
        env["DOCLING_MCP_CONVERSION_MODE"] = "local"
        env.setdefault("HF_ENDPOINT", "https://hf-mirror.com")
        env["NO_PROXY"] = "*"
        env["no_proxy"] = "*"
        env["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"
        env["HF_HUB_DISABLE_TELEMETRY"] = "1"
        return env

    def _get(self):
        if self.client is not None and self.client.proc is not None and self.client.proc.poll() is None:
            return self.client
        if self.client is not None:
            try:
                self.client.close()
            except Exception:
                pass
        exe = os.environ.get("OSINT_DOCLING_MCP", _DOCLING_DEFAULT)
        if not Path(exe).exists():
            raise RuntimeError("Docling MCP server not found at %s (set OSINT_DOCLING_MCP to override)" % exe)
        from ._mcp import StdioMcpClient
        cmd = [exe, "--transport", "stdio"]
        client = StdioMcpClient(cmd, env=self._env(), cwd=str(self.tb.root), name="docling")
        last = None
        for _attempt in range(2):
            try:
                client._start(timeout=60.0)
                break
            except Exception as exc:
                last = exc
                client.close()
        else:
            raise RuntimeError("Docling startup failed: %s" % last)
        self.client = client
        return client

    def convert_markdown(self, path):
        client = self._get()
        res = client.call_tool("convert_document_into_docling_document", {"source": str(path.resolve())},
                               timeout=360.0, startup_timeout=60.0)
        text = client.content_text(res)
        key = None
        try:
            obj = json.loads(text)
            key = obj.get("document_key")
            if not key and isinstance(obj.get("document"), dict):
                key = obj["document"].get("document_key")
        except Exception:
            key = None
        if not isinstance(key, str) or not key:
            raise RuntimeError("Docling did not return a document_key: %s" % clip(text, 500))
        exp = client.call_tool("export_docling_document_to_markdown", {"document_key": key},
                               timeout=180.0, startup_timeout=60.0)
        etext = client.content_text(exp)
        try:
            eobj = json.loads(etext)
            md = eobj.get("markdown")
            if isinstance(md, dict):
                md = md.get("text") or json.dumps(md)
        except Exception:
            md = etext
        if not isinstance(md, str) or not md.strip():
            raise RuntimeError("Docling returned empty markdown")
        return md

    def close(self):
        if self.client is not None:
            try:
                self.client.close()
            except Exception:
                pass
            self.client = None


def extract_document(toolbox, args):
    root = toolbox.root
    raw_path = args.get("path")
    if not raw_path:
        return "Error: 'path' is required."
    p = resolve_path(root, raw_path)
    if not p.exists():
        return "Error: file not found: %s" % raw_path
    if not p.is_file():
        return "Error: not a regular file: %s" % raw_path
    rel = p.relative_to(root).as_posix()
    engine = str(args.get("engine") or "auto").lower()
    if engine not in ("auto", "fast", "docling"):
        engine = "auto"
    try:
        max_chars = int(args.get("max_chars", 30000) if args.get("max_chars") is not None else 30000)
    except (TypeError, ValueError):
        max_chars = 30000
    max_chars = max(2000, min(80000, max_chars))
    ext = p.suffix.lower()
    try:
        data = p.read_bytes()
    except OSError as exc:
        return "Error: cannot read %s: %s" % (rel, exc)
    if len(data) > 200 * 1024 * 1024:
        return "Error: file too large for extraction (%d bytes)." % len(data)
    fast_text = ""
    fast_note = ""
    if engine in ("auto", "fast"):
        try:
            fast_text = fast_extract(p, data) or ""
        except Exception as exc:
            fast_note = "Fast extraction failed: %s" % exc
            if engine == "fast":
                return "Error: %s (%s)" % (fast_note, rel)
    use_docling = False
    if engine == "docling":
        use_docling = True
    elif engine == "auto":
        if ext in _IMAGE_EXTS:
            return ("Error: %s is an image file; extract_document does not describe image content. "
                    "Use view_image to see it or image_info for metadata. For text inside an image, call extract_document with engine='docling' explicitly." % rel)
        stripped = re.sub(r"\s+", "", fast_text)
        if ext == ".pdf" and len(stripped) < 30:
            use_docling = True
        elif not fast_text.strip() and not fast_note and ext in _DOC_EXTENSIONS_DOCLING:
            use_docling = True
    if use_docling:
        try:
            md = toolbox.docling.convert_markdown(p)
            if not md.strip():
                raise RuntimeError("Docling produced empty markdown")
            header = "Extracted %s with Docling (markdown); total %d chars.\n\n" % (rel, len(md))
            return header + clip(md, max_chars, "\n\n[Truncated at %d chars]" % max_chars)
        except Exception as exc:
            msg = "Docling extraction failed for %s: %s" % (rel, exc)
            if fast_text.strip():
                return msg + "\nFallback to fast extractor text:\n\n" + clip(fast_text.strip(), max_chars, "\n\n[Truncated]")
            return "Error: " + msg
    text = fast_text.strip()
    if not text:
        return "Error: no extractable text found in %s. %s" % (rel, fast_note or "No text was found.")
    header = "Extracted %s with fast extractor (total %d chars).\n\n" % (rel, len(text))
    return header + clip(text, max_chars, "\n\n[Truncated at %d chars]" % max_chars)
