"""OsintToolbox: registers the custom OSINT toolset as bench_core ToolSpecs.

Public API used by adapters/runners::

    tb = OsintToolbox(workdir, browser=True, ytdlp=True, docling=True, asr=True)
    specs = tb.tool_specs()      # list[bench_core.contract.ToolSpec]
    tb.submissions               # list[{"answer": ..., "explanation": ..., "step": ...}]
    tb.close()                   # idempotent; stops Playwright/Docling MCP subprocess trees

All handlers operate on host Python and the task workspace only (path sandbox in
``_core.resolve_path``); no shell is exposed to the model. Image-returning
handlers return ``{"content": text, "images": [{"mimeType", "data"(base64), "name"}]}``;
bench_core.bridge + plugins/bridge render those as real multimodal blocks.
"""
from __future__ import annotations

import base64
import os
import threading
import time
from pathlib import Path
from typing import Any, Callable

from . import actions, browser as browser_mod, files, images, media, views, web
from ._core import ToolError, clip, resolve_path, resolve_workdir

try:  # documents imports optional heavy modules lazily; keep import tolerant for unit use
    from . import documents
except Exception as _exc:  # pragma: no cover
    documents = None  # type: ignore
    _DOC_IMPORT_ERROR = f"{type(_exc).__name__}: {_exc}"
else:
    _DOC_IMPORT_ERROR = ""


def _obj(props: dict, required: list[str] | None = None, description: str | None = None) -> dict:
    schema: dict[str, Any] = {"type": "object", "properties": props}
    if required:
        schema["required"] = list(required)
    if description:
        schema["description"] = description
    return schema


def _s(desc: str, **kw) -> dict:
    d: dict[str, Any] = {"type": "string", "description": desc}
    d.update(kw)
    return d


def _i(desc: str, **kw) -> dict:
    d: dict[str, Any] = {"type": "integer", "description": desc}
    d.update(kw)
    return d


def _n(desc: str, **kw) -> dict:
    d: dict[str, Any] = {"type": "number", "description": desc}
    d.update(kw)
    return d


def _b(desc: str) -> dict:
    return {"type": "boolean", "description": desc}


SUBMIT_SCHEMA = _obj({
    "answer": _s("Your final answer. For flag tasks submit the exact flag/answer string (preserve case, braces, punctuation and spaces). For coordinate tasks submit 'latitude, longitude' in decimal degrees (WGS84). For free-form tasks submit your report/answer text."),
    "explanation": _s("Optional short summary of evidence/reasoning (for audit; not graded)."),
}, ["answer"])

# name, description, input schema, handler attribute
TOOL_DEFS: list[tuple[str, str, dict, Callable[[Any, dict], Any]]] = [
    ("submit_answer",
     "Record the final answer for this OSINT task and end the current turn. This is the authoritative graded submission (the last call wins). Does NOT reveal correctness. "
     "Flag tasks: submit the exact expected flag/answer string preserving case, braces and punctuation; if the challenge expects a bare answer without braces, submit it bare. "
     "Coordinate/map tasks: submit 'latitude, longitude'. Free-form tasks: submit the answer text.",
     SUBMIT_SCHEMA, None),
    ("list_files",
     "List files in the task workspace (relative paths with sizes). Workspace initially contains problem.md and handouts/...; downloads/, scratch/ are created by tools as needed. Read-only.",
     _obj({"path": _s("Optional directory relative to the workspace (default '.').")}), files.list_files),
    ("read_text",
     "Read a UTF-8 text file from the workspace (markdown, txt, json, yaml, csv, html source, vtt subtitles...) with line numbers and pagination. Not for binary media: use view_image/image_info/extract_document/media_probe for those.",
     _obj({"path": _s("Relative file path in the workspace, e.g. handouts/notes.txt"),
           "start_line": _i("1-based first line (default 1)."),
           "max_lines": _i("Maximum lines to return (default 200; capped for output size).")}, ["path"]), files.read_text),
 ("web_search",
     "Search the public web. 'auto' (default) uses modsearch (Tavily/Firecrawl/Exa with automatic failover) and returns numbered title, URL and snippet results. Published CTF writeup/solution-like results are filtered by benchmark policy. 'bing' and 'wikipedia' force the old direct engines; 'modsearch' forces the new route. For deep JS-heavy pages use browser_open or web_fetch.",
     _obj({"query": _s("Search keywords."),
           "count": _i("Number of results (1-15, default 8)."),
           "engine": _s("One of: auto, modsearch, bing, wikipedia (default auto).", enum=["auto", "modsearch", "bing", "wikipedia"])}, ["query"]), web.web_search),
    ("web_fetch",
     "Fetch a public page/URL and return title, readable text and up to 30 links. Uses direct HTTP GET first, then falls back to modsearch's markdown reader for JS-rendered, bot-blocked or PDF pages. Paginate with start_char. Blocks private/loopback hosts; published CTF writeup/solution-like URLs are blocked by benchmark policy. For interactive sites use browser_open.",
     _obj({"url": _s("http(s) URL to fetch."),
           "start_char": _i("Character offset for pagination (default 0)."),
           "max_chars": _i("Max chars to return (1000-30000, default 12000).")}, ["url"]), web.web_fetch),
    ("download_file",
     "Download a public http(s) file/stream into the workspace downloads/ directory (filename chosen from filename arg, Content-Disposition or URL; collisions get a suffix). Returns local relative path and size; then inspect with extract_document / view_image / media_probe / transcribe_audio.",
     _obj({"url": _s("http(s) URL of the file."),
           "filename": _s("Optional desired filename (sanitized).")}, ["url"]), web.download_file),
    ("browser_open",
     "Open a public http(s) URL in a real headless Chrome browser (Playwright) and return the page title/URL plus accessibility snapshot with clickable refs such as [ref=e12]. Use for JavaScript-heavy, social-media, map or interactive sites. Reuse the same open page for browser_* tools; call browser_screenshot to see the layout.",
     _obj({"url": _s("http(s) public URL to open."),
           "wait_ms": _i("Optional extra wait before re-snapshot (0-15000 ms).")}, ["url"]), actions.browser_open),
    ("browser_snapshot",
     "Capture the current browser page's accessibility tree (text with element refs). Optionally pass a CSS target/ref to scope it, a max depth, and boxes for bounding boxes.",
     _obj({"target": _s("Optional element ref/CSS selector to scope the snapshot."),
           "depth": _i("Optional max tree depth."),
           "boxes": _b("Include element bounding boxes.")}), actions.browser_snapshot),
    ("browser_click",
     "Click an element on the current browser page, given a ref from browser_snapshot (e.g. 'e12') or a unique CSS selector. Returns the updated page snapshot text.",
     _obj({"target": _s("Element ref (e.g. e12) or unique CSS selector."),
           "element": _s("Human-readable description of the element.")}, ["target"]), actions.browser_click),
    ("browser_type",
     "Type text into an editable element on the current browser page (input/textarea/contenteditable), optionally pressing Enter (submit) or typing slowly for autocomplete.",
     _obj({"target": _s("Editable element ref or CSS selector."),
           "text": _s("Text to type."),
           "submit": _b("Press Enter after typing (default false)."),
           "slowly": _b("Type one character at a time (default false).")}, ["target", "text"]), actions.browser_type),
    ("browser_press_key",
     "Press a keyboard key on the current browser page (e.g. 'Enter', 'Escape', 'PageDown', 'Tab').",
     _obj({"key": _s("Key name, e.g. Enter / Escape / PageDown / ArrowDown.")}, ["key"]), actions.browser_press_key),
    ("browser_evaluate",
     "Evaluate a JavaScript function in the current browser page, e.g. '() => document.title' or '() => Array.from(document.querySelectorAll(\"img\")).map(i => [i.src, i.alt, i.naturalWidth])'. Returns the JSON value as text. Use to extract links, DOM text, attributes or coordinates without taking screenshots.",
     _obj({"function": _s("JavaScript function expression, e.g. () => document.title"),
           "target": _s("Optional element ref/CSS selector; then function receives (element)."),
           "element": _s("Optional human-readable element description.")}, ["function"]), actions.browser_evaluate),
    ("browser_screenshot",
     "Take a screenshot of the current browser page and return it as an IMAGE you can visually inspect (plus saved copy under scratch/screenshots/). Use full_page=true to capture the whole scrollable page; target=CSS/ref for one element. Call browser_open first.",
     _obj({"full_page": _b("Capture the full scrollable page (default false = viewport)."),
           "target": _s("Optional ref/CSS selector for an element screenshot."),
           "element": _s("Optional human-readable element description.")}), actions.browser_screenshot),
    ("browser_tabs",
     "List, create, close or select browser tabs: action 'list' | 'new' | 'close' | 'select', optional index (1-based for select/close where applicable).",
     _obj({"action": _s("One of: list, new, close, select", enum=["list", "new", "close", "select"]),
           "index": _i("Optional 1-based tab index for select/close.")}, ["action"]), actions.browser_tabs),
    ("browser_close",
     "Close the browser page and stop the Playwright browser process to free resources. A later browser_open restarts it automatically.",
     _obj({}), actions.browser_close),
    ("image_info",
     "Inspect a local image's technical metadata: format, dimensions, EXIF fields (camera, date/time, software, GPS position converted to decimal degrees, orientation etc.), PNG text chunks, info keys. Use this first on photo handouts/ downloads for metadata clues. Does not OCR pixels; use view_image to see the picture or extract_document engine=docling for OCR.",
     _obj({"path": _s("Relative image path, e.g. handouts/Files/CoffeeMill.jpg")}, ["path"]), images.image_info),
    ("view_image",
     "Open a local image handout/download (png/jpeg/webp/gif/bmp/tiff) and return it as an IMAGE you can visually inspect; optionally crop with normalized box [x0,y0,x1,y1] in 0..1 (left-top-right-bottom) for closer inspection of text/signs/landmarks. Large images are downscaled; never invent image content without viewing.",
     _obj({"path": _s("Relative image path in the workspace."),
           "box": {"type": "array", "items": {"type": "number"}, "description": "Optional normalized crop [x0,y0,x1,y1] between 0 and 1 (left, top, right, bottom)."}}, ["path"]), views.view_image),
    ("extract_document",
     "Extract text/markdown from a workspace document: PDF, DOCX, PPTX, XLSX, ODT, HTML, CSV, txt, JSON etc. engine 'auto' uses fast pure-Python extraction and falls back to Docling (OCR/layout-aware; can take 1-3 minutes to start/convert) for scanned PDFs/images; 'fast' forces pure-Python; 'docling' forces Docling OCR/markdown for complex PDFs, scanned docs, or text in images. Returns text truncated to max_chars.",
     _obj({"path": _s("Relative path, e.g. downloads/report.pdf"),
           "engine": _s("One of: auto, fast, docling (default auto).", enum=["auto", "fast", "docling"]),
           "max_chars": _i("Max chars to return (2000-80000, default 30000).")}, ["path"]), documents.extract_document if documents is not None else None),
    ("media_probe",
     "Inspect a local audio/video/image file using ffprobe: container/format, duration, video/audio stream codecs, resolution, fps, channels, sample rate and metadata tags. Useful before extracting frames or transcribing audio.",
     _obj({"path": _s("Relative media path, e.g. downloads/song.mp3")}, ["path"]), media.media_probe),
    ("extract_frames",
     "Extract frames from a local video at explicit timestamps (seconds) or evenly spaced across its duration, and return a labeled contact-sheet IMAGE for visual analysis; individual frame JPEGs are saved under scratch/frames/ and can be opened with view_image for detail. Uses ffmpeg.",
     _obj({"path": _s("Relative video path."),
           "count": _i("Number of evenly spaced frames if timestamps omitted (1-12, default 6)."),
           "timestamps": {"type": "array", "items": {"type": "number"}, "description": "Optional explicit timestamps in seconds (e.g. [0.0, 12.5, 30])."},
           "max_width": _i("Max width per frame/thumbnail (320-1200, default 640).")}, ["path"]), media.extract_frames),
    ("ytdlp_info",
     "Get public video/site metadata via yt-dlp: title, id, uploader/channel, duration, upload date, description, view/like counts, thumbnail, abbreviated formats and available subtitle/automatic caption languages. No download. Use for YouTube and many other platforms.",
     _obj({"url": _s("http(s) public video URL.")}, ["url"]), media.ytdlp_info),
    ("ytdlp_download",
     "Download a public video/site using yt-dlp into workspace downloads/. kind='video' (mp4 up to 720p default; resolution 480/720/1080/best), 'audio' (bestaudio converted to mp3), or 'subtitles' (VTT captions/subtitles for subtitle_lang, default en). Optional start_time/end_time in seconds for a clip. Returns downloaded relative paths and sizes; then use media_probe/extract_frames/transcribe_audio/view_image.",
     _obj({"url": _s("http(s) public video URL."),
           "kind": _s("One of: video, audio, subtitles (default video).", enum=["video", "audio", "subtitles"]),
           "resolution": _s("Preferred max video quality: 480, 720, 1080 or best (default 720).", enum=["480", "720", "1080", "best"]),
           "start_time": _n("Optional clip start in seconds."),
           "end_time": _n("Optional clip end in seconds."),
           "subtitle_lang": _s("Subtitle language code for kind=subtitles (default en).")}, ["url"]), media.ytdlp_download),
    ("transcribe_audio",
     "Transcribe speech from a local audio/video file using local faster-whisper (small model on CPU; no network needed after model is present). Returns detected language, duration and timestamped transcript segments. Optional start/end seconds trim first; optional language code (e.g. en, ja, zh). Use for songs/radio/podcasts/voicemail clues.",
     _obj({"path": _s("Relative local audio/video path."),
           "language": _s("Optional ISO language code (en, ja, zh, ...); omit for auto-detect."),
           "start": _n("Optional start time in seconds."),
           "end": _n("Optional end time in seconds.")}, ["path"]), media.transcribe_audio),
]


def _validate(delta: list[Any] | None) -> Callable[[dict], Any] | None:
    def check(args: dict):
        if not isinstance(args, dict):
            raise ToolError("arguments must be a JSON object")
        if delta:
            for name in delta:
                if name not in args or args[name] in (None, ""):
                    raise ToolError(f"missing required argument: {name}")
        return None
    return check


class OsintToolbox:
    def __init__(self, workdir: str | os.PathLike, *, browser: bool = True, ytdlp: bool = True,
                 docling: bool = True, asr: bool = True, max_download_mb: int = 150):
        self.root = resolve_workdir(workdir)
        self.enabled = {"browser": bool(browser), "ytdlp": bool(ytdlp), "docling": bool(docling), "asr": bool(asr)}
        self.submissions: list[dict] = []
        self._lock = threading.RLock()
        self._specs = None
        self._closed = False
        # lazily constructed subsystems only when needed
        self._browser = None
        self._docling = None
        self._asr_model = None
        self._counter = 0
        self.max_download_mb = int(max_download_mb)

    # ---- lazily created resources -----------------------------------------
    @property
    def browser(self):
        if self._browser is None:
            self._browser = browser_mod.BrowserSession(self)
        return self._browser

    @property
    def docling(self):
        if self._docling is None:
            if documents is None:
                raise ToolError(f"document support unavailable: {_DOC_IMPORT_ERROR}")
            self._docling = documents.DoclingClient(self)
        return self._docling

    # ---- handlers ------------------------------------------------------------
    def _submit_answer(self, args: dict) -> dict:
        answer = args.get("answer")
        if not isinstance(answer, str) or answer.strip() == "":
            return {"content": "Error: submit_answer requires a non-empty string 'answer'. Nothing was recorded.", "conclude_turn": False}
        with self._lock:
            self._counter += 1
            rec = {"answer": answer, "explanation": str(args.get("explanation") or ""), "step": self._counter,
                   "ts": round(time.time(), 3)}
            self.submissions.append(rec)
        return {"content": f"Answer recorded (submission #{rec['step']}, {len(answer)} chars). Grading happens after this turn; correctness is not revealed here.",
                "conclude_turn": True}

    def _call_handler(self, handler: Callable[[Any, dict], Any], args: dict):
        # Do NOT hold the toolbox-wide lock across handler execution: a slow
        # handler (e.g. yt-dlp downloading a long video, or a Playwright wait)
        # must not block concurrent bridge calls such as list_files /
        # browser_evaluate.  Only state mutations (submit_answer) need locking.
        raw = handler(self, args if isinstance(args, dict) else {})
        if isinstance(raw, dict) and ("content" in raw or "images" in raw or "conclude_turn" in raw):
            return raw
        if isinstance(raw, str):
            return raw
        # handler returned structured images dict already handled; lists -> join
        if isinstance(raw, list):
            parts = []
            for x in raw:
                if isinstance(x, dict) and x.get("type") == "text":
                    parts.append(str(x.get("text", "")))
            if parts:
                return "\n".join(parts)
        return str(raw)

    def _dispatch(self, name: str, handler: Callable[[Any, dict], Any], args: dict) -> Any:
        try:
            return self._call_handler(handler, args)
        except ToolError as exc:
            return f"Error: {exc}"
        except Exception as exc:  # benchmark tool failure is model-visible text
            return f"Error: {name} failed: {type(exc).__name__}: {exc}"

    # ---- tool specs ----------------------------------------------------------
    def tool_specs(self) -> list:
        from bench_core.contract import ToolSpec

        if self._specs is not None:
            return self._specs
        specs: list = []
        for name, desc, schema, handler in TOOL_DEFS:
            if handler is None and name != "submit_answer":
                continue
            if name.startswith("browser_") and not self.enabled["browser"]:
                continue
            if name.startswith("ytdlp_") and not self.enabled["ytdlp"]:
                continue
            if name == "extract_document" and not self.enabled["docling"] and handler is None:
                continue
            if name == "transcribe_audio" and not self.enabled["asr"]:
                continue
            if name == "submit_answer":
                h = self._submit_answer
            else:
                h = (lambda hh, nm: (lambda args: self._dispatch(nm, hh, args)))(handler, name)
            required = list(schema.get("required") or [])
            specs.append(ToolSpec(name=name, description=desc, input_schema=schema, handler=h,
                                  validate=_validate(required)))
        self._specs = specs
        return specs

    def tool_names(self) -> list[str]:
        return [s.name for s in self.tool_specs()]

    # ---- lifecycle --------------------------------------------------------------
    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        for attr in ("_browser",):
            obj = getattr(self, attr, None)
            if obj is not None:
                try:
                    obj.close()
                except Exception:
                    pass
                setattr(self, attr, None)
        if self._docling is not None:
            try:
                self._docling.close()
            except Exception:
                pass
            self._docling = None
        self._asr_model = None

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
