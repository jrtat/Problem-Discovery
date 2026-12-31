"""Integration/unit tests for the OSINT toolbox (fast, offline)."""
from __future__ import annotations

import base64
import io
import os
import sys
import time
import wave
from pathlib import Path

import pytest

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from bench_core.osint import OsintToolbox  # noqa: E402
from bench_core.bridge import ToolBridge  # noqa: E402
from bench_core.contract import ToolSpec  # noqa: E402

WORKSPACE_TMP = BASE_DIR / "tests" / "_tmp_osint_tools"


@pytest.fixture()
def tb():
    # ffmpeg on this Windows host cannot write inside pytest's system-TEMP
    # directory (Permission denied), while the real runner workspace is under
    # Benchmarks/... which is writable. Use a workspace-local temp dir.
    import shutil
    import uuid
    work = WORKSPACE_TMP / ("work_" + uuid.uuid4().hex[:8])
    if work.exists():
        shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    (work / "handouts").mkdir()
    (work / "handouts" / "hello.txt").write_text("line one\nline two\nline three\n", encoding="utf-8")
    (work.parent / "secret_outside.txt").write_text("should not be readable via ..", encoding="utf-8")
    box = OsintToolbox(work, browser=False, ytdlp=True, docling=False, asr=True)
    try:
        yield box
    finally:
        box.close()
        shutil.rmtree(work, ignore_errors=True)


def _call(tb, name, args):
    specs = {s.name: s for s in tb.tool_specs()}
    assert name in specs, f"tool {name} not registered"
    h = specs[name].handler
    assert h is not None
    return h(args)


def test_tool_names_and_schemas(tb):
    names = tb.tool_names()
    for required in ("submit_answer", "web_search", "web_fetch", "download_file", "list_files", "read_text",
                     "image_info", "view_image", "extract_document", "media_probe", "extract_frames",
                     "transcribe_audio", "ytdlp_info", "ytdlp_download"):
        assert required in names, f"missing tool {required}"
    assert len(names) >= 13 and len(names) == len(set(names))
    full = OsintToolbox(tb.root, browser=True, ytdlp=True, docling=True, asr=True)
    try:
        full_names = full.tool_names()
        assert len(full_names) >= 23, len(full_names)
        for n in ("browser_open", "browser_screenshot", "browser_evaluate", "ytdlp_download", "extract_document"):
            assert n in full_names, n
        assert len(full_names) == len(set(full_names))
    finally:
        full.close()
    specs = tb.tool_specs()
    for s in specs:
        assert isinstance(s, ToolSpec) and s.description and isinstance(s.input_schema, dict)
        assert s.input_schema.get("type") == "object"
        assert s.handler is not None
    by = {s.name: s for s in specs}
    assert "answer" in by["submit_answer"].input_schema["required"]
    assert by["submit_answer"].handler({"answer": ""})["conclude_turn"] is False


def test_submit_answer_records_and_concludes(tb):
    out = _call(tb, "submit_answer", {"answer": "DUCTF{abc}", "explanation": "found it"})
    assert isinstance(out, dict) and out["conclude_turn"] is True
    assert len(tb.submissions) == 1 and tb.submissions[0]["answer"] == "DUCTF{abc}"
    out2 = _call(tb, "submit_answer", {"answer": "second"})
    assert out2["conclude_turn"] is True and len(tb.submissions) == 2
    # empty answer is not recorded and does not conclude
    out3 = _call(tb, "submit_answer", {"answer": "   "})
    assert out3["conclude_turn"] is False and len(tb.submissions) == 2


def test_list_files_and_read_text_pagination(tb):
    listing = _call(tb, "list_files", {})
    assert "hello.txt" in listing and "problem" not in listing.lower()
    out = _call(tb, "read_text", {"path": "handouts/hello.txt", "start_line": 2, "max_lines": 1})
    assert "2" in out and "line two" in out and "line one" not in out
    assert "Error" in _call(tb, "read_text", {"path": "missing.txt"})
    out2 = _call(tb, "read_text", {"path": "handouts/hello.txt"})
    assert "line three" in out2


def test_path_sandbox_blocks_escapes(tb):
    for bad in ("../secret_outside.txt", "..\\secret_outside.txt", str(tb.root.parent / "secret_outside.txt"),
                "handouts/../../secret_outside.txt", "C:\\Windows\\win.ini"):
        out = _call(tb, "read_text", {"path": bad})
        assert isinstance(out, str) and out.startswith("Error"), (bad, out)
        out = _call(tb, "view_image", {"path": bad})
        assert isinstance(out, str) and out.startswith("Error"), (bad, out)
    out = _call(tb, "list_files", {"path": ".."})
    assert out.startswith("Error")


def test_image_info_and_view_image_real_png(tb):
    from PIL import Image
    im = Image.new("RGB", (400, 200), (200, 40, 40))
    im.save(tb.root / "handouts" / "red.png")
    info = _call(tb, "image_info", {"path": "handouts/red.png"})
    assert "400" in info and "200" in info and "PNG" in info.upper()
    out = _call(tb, "view_image", {"path": "handouts/red.png"})
    assert isinstance(out, dict) and out.get("images") and len(out["images"]) == 1
    img = out["images"][0]
    assert img["mimeType"] in ("image/jpeg", "image/png", "image/webp") and img["data"]
    raw = base64.b64decode(img["data"])
    from PIL import Image as Image2
    im2 = Image2.open(io.BytesIO(raw))
    assert im2.size[0] <= 1800 and im2.width >= 300
    # crop top-left quarter; output smaller/equal
    out2 = _call(tb, "view_image", {"path": "handouts/red.png", "box": [0, 0, 0.5, 0.5]})
    raw2 = base64.b64decode(out2["images"][0]["data"])
    assert Image2.open(io.BytesIO(raw2)).width < im2.width
    # bad crop fails gracefully
    bad = _call(tb, "view_image", {"path": "handouts/red.png", "box": [0.9, 0.9, 0.1, 0.1]})
    assert isinstance(bad, str) and bad.startswith("Error")


def test_extract_frames_and_media_probe_real(tb):
    import shutil, subprocess
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        pytest.skip("ffmpeg not available")
    vid = tb.root / "handouts" / "clip.mp4"
    cp = subprocess.run([ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=320x240:rate=10:duration=2",
                         "-pix_fmt", "yuv420p", str(vid)], capture_output=True, timeout=60)
    if cp.returncode != 0 or not vid.is_file() or vid.stat().st_size == 0:
        pytest.fail(f"could not create test video: {cp.stderr[-200:]!r}")
    probe = _call(tb, "media_probe", {"path": "handouts/clip.mp4"})
    assert "h264" in probe or "video" in probe
    assert "320" in probe and "240" in probe
    out = _call(tb, "extract_frames", {"path": "handouts/clip.mp4", "count": 3, "max_width": 320})
    assert isinstance(out, dict) and out.get("images"), out if isinstance(out, str) else "no images"
    saved = [p for p in (tb.root / "scratch" / "frames").glob("*") if p.is_file()]
    assert saved, "frames not saved under scratch/frames"
    raw = base64.b64decode(out["images"][0]["data"])
    from PIL import Image
    sheet = Image.open(io.BytesIO(raw))
    assert sheet.width >= 300 and sheet.height >= 100
    assert "t=" in out["content"] and "scratch/frames" in out["content"]
    # timestamps explicit
    out2 = _call(tb, "extract_frames", {"path": "handouts/clip.mp4", "timestamps": [0.2, 1.2], "max_width": 320})
    assert isinstance(out2, dict) and out2.get("images")


def test_transcribe_audio_local_model_on_generated_wave(tb, tmp_path):
    # 0.4 s of silence -> must fail gracefully if model unavailable, else produce a transcript-like output or "no speech"
    wavp = tb.root / "handouts" / "tiny.wav"
    with wave.open(str(wavp), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000)
        w.writeframes(b"\x00\x00" * 8000)
    out = _call(tb, "transcribe_audio", {"path": "handouts/tiny.wav"})
    assert isinstance(out, str)
    assert not out.startswith("Traceback")
    if out.startswith("Error") and "Model" not in out:
        # missing optional dependency/model is acceptable; syntax/runtime errors are not
        assert "faster-whisper" in out or "Whisper" in out or "transcribe" in out, out[:300]
    # invalid range -> friendly error
    bad = _call(tb, "transcribe_audio", {"path": "handouts/tiny.wav", "start": 5, "end": 2})
    assert bad.startswith("Error")


def test_extract_document_fast_on_txt_and_docx_like(tmp_path, tb):
    (tb.root / "handouts" / "notes.md").write_text("# Heading\n\nsome evidence text", encoding="utf-8")
    out = _call(tb, "extract_document", {"path": "handouts/notes.md"})
    assert "some evidence text" in out and "Heading" in out
    # minimal HTML extraction
    (tb.root / "handouts" / "page.html").write_text("<html><head><title>T</title></head><body><p>Hello <b>OSINT</b></p></body></html>", encoding="utf-8")
    out = _call(tb, "extract_document", {"path": "handouts/page.html"})
    assert "Hello" in out and "OSINT" in out
    # missing file -> friendly error
    assert _call(tb, "extract_document", {"path": "handouts/nope.pdf"}).startswith("Error")


def test_tool_errors_never_raise(tb):
    out = _call(tb, "web_search", {"query": ""})  # empty query invalid, friendly error or no hits
    assert isinstance(out, str) and not out.startswith("Traceback")
    for name, args in [("web_fetch", {"url": "not a url"}), ("web_fetch", {"url": "file:///c:/windows/win.ini"}),
                       ("web_fetch", {"url": "http://127.0.0.1:9/"}), ("web_fetch", {"url": "http://localhost/"}),
                       ("media_probe", {"path": "handouts/hello.txt"}), ("view_image", {"path": "handouts/hello.txt"}),
                       ("image_info", {"path": "handouts/hello.txt"})]:
        out = _call(tb, name, args)
        assert isinstance(out, str) and not out.startswith("Traceback"), (name, args, str(out)[:200])


def test_bridge_dispatches_submit_answer_and_image_blocks(tmp_path):
    """Smoke the bridge's extended image response path without spawning DSH."""
    import threading, urllib.request, json
    work = tmp_path / "work"; work.mkdir()
    from PIL import Image
    Image.new("RGB", (64, 64), (10, 200, 30)).save(work / "x.png")
    box = OsintToolbox(work, browser=False, ytdlp=False, docling=False, asr=True)
    try:
        specs = box.tool_specs()
        bridge = ToolBridge(token="tok")
        for s in specs:
            bridge.register(s)
        bridge.start()
        try:
            # manifest
            req = urllib.request.Request(bridge.url + "/manifest", headers={"X-Bridge-Token": "tok"})
            man = json.loads(urllib.request.urlopen(req, timeout=10).read())
            assert any(t["name"] == "submit_answer" for t in man["tools"])
            # image tool through bridge HTTP -> images field preserved
            def post(name, args):
                payload = json.dumps({"name": name, "arguments": args, "callId": "c1"}).encode()
                req = urllib.request.Request(bridge.url + "/call", data=payload,
                                             headers={"Content-Type": "application/json", "X-Bridge-Token": "tok"})
                return json.loads(urllib.request.urlopen(req, timeout=20).read())
            out = post("view_image", {"path": "x.png"})
            assert out["ok"] is True and isinstance(out.get("images"), list) and len(out["images"]) == 1
            img = out["images"][0]
            assert img["mimeType"] == "image/jpeg" and base64.b64decode(img["data"]).startswith(b"\xff\xd8")
            # text-only tools keep old shape (no images key)
            out2 = post("list_files", {})
            assert out2["ok"] and "x.png" in out2["content"] and "images" not in out2
            # submit records and concludes through bridge
            out3 = post("submit_answer", {"answer": "DUCTF{x}"})
            assert out3["ok"] and out3["conclude_turn"] is True
            assert box.submissions[-1]["answer"] == "DUCTF{x}"
        finally:
            bridge.close()
    finally:
        box.close()
