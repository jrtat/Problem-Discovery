"""Real end-to-end smoke of the OSINT toolbox (network + local tools).

Run with::

    cd D:\\DSH\\final_task_find_problem
    python Benchmarks\\Baseline\\tests\\probe_osint_tools.py

It creates a disposable workspace under Benchmarks/Baseline/tests/_probe_osint_tmp
and deletes it at the end.  It exercises every group of custom tools with real
services/files where available, prints PASS/FAIL per probe, and exits nonzero
if a mandatory probe fails.  Optional pieces (docling real conversion, Whisper
on synthetic speech) are reported separately.
"""
from __future__ import annotations

import base64
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE_DIR = HERE.parent
sys.path.insert(0, str(BASE_DIR))

from bench_core.osint import OsintToolbox  # noqa: E402

WORK = HERE / "_probe_osint_tmp"
RESULTS: list[tuple[str, bool, str]] = []


def record(name: str, ok: bool, detail: str) -> None:
    RESULTS.append((name, ok, detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail[:400]}", flush=True)


def call(tb, name, args):
    spec = {s.name: s for s in tb.tool_specs()}[name]
    return spec.handler(args)


def main() -> int:
    if WORK.exists():
        shutil.rmtree(WORK, ignore_errors=True)
    (WORK / "handouts").mkdir(parents=True)
    tb = OsintToolbox(WORK, browser=True, ytdlp=True, docling=True, asr=True)
    try:
        names = tb.tool_names()
        record("tool_specs", len(names) >= 23, f"{len(names)} tools: {', '.join(names)}")

        # 1) web search
        t0 = time.time()
        r = call(tb, "web_search", {"query": "OpenStreetMap headquarters", "count": 5})
        record("web_search(bing)", isinstance(r, str) and "http" in r and "Error" not in r[:12], f"{time.time()-t0:.1f}s {r[:220]!r}")

        # 2) web fetch
        r = call(tb, "web_fetch", {"url": "https://example.com/"})
        record("web_fetch(example.com)", ("Example Domain" in r and "text" in r.lower() and "Status: 200" in r), r[:260].replace("\n", " "))
        r = call(tb, "web_fetch", {"url": "https://en.wikipedia.org/wiki/OpenStreetMap", "max_chars": 2200})
        record("web_fetch(wikipedia)", ("OpenStreetMap" in r and "https://" in r), r[:160].replace("\n", " "))

        # 3) download
        r = call(tb, "download_file", {"url": "https://example.com/", "filename": "example.html"})
        fp = WORK / "downloads" / "example.html"
        record("download_file", fp.is_file() and fp.stat().st_size > 100, f"{r[:150]!r} saved={fp.stat().st_size if fp.is_file() else 0}")

        # 4) browser real
        t0 = time.time()
        r = call(tb, "browser_open", {"url": "https://example.com/"})
        ok = isinstance(r, str) and ("Example Domain" in r or "Page URL" in r or "heading" in r.lower()) and not r.startswith("Error")
        record("browser_open", ok, f"{time.time()-t0:.1f}s {str(r)[:260]!r}")
        r = call(tb, "browser_evaluate", {"function": "() => document.title"})
        record("browser_evaluate", "Example Domain" in str(r), str(r)[:180].replace("\n", " "))
        t0 = time.time()
        r = call(tb, "browser_screenshot", {})
        if isinstance(r, dict) and r.get("images"):
            raw = base64.b64decode(r["images"][0]["data"])
            from PIL import Image
            import io
            im = Image.open(io.BytesIO(raw))
            saved = list((WORK / "scratch" / "screenshots").glob("*")) if (WORK / "scratch" / "screenshots").is_dir() else []
            record("browser_screenshot(image)", im.width > 300 and len(saved) >= 1,
                   f"{time.time()-t0:.1f}s {r['images'][0]['mimeType']} decoded={im.size} saved={[p.name for p in saved][:3]}")
        else:
            record("browser_screenshot(image)", False, str(r)[:300])
        r = call(tb, "browser_tabs", {"action": "list"})
        record("browser_tabs", "Error" not in str(r)[:10], str(r)[:140].replace("\n", " "))
        r = call(tb, "browser_close", {})
        record("browser_close", "Error" not in str(r)[:10], str(r)[:100])

        # 5) yt-dlp metadata
        t0 = time.time()
        r = call(tb, "ytdlp_info", {"url": "https://www.youtube.com/watch?v=jNQXAC9IVRw"})
        record("ytdlp_info", isinstance(r, str) and ("Me at the zoo" in r) and not r.startswith("Error"), f"{time.time()-t0:.1f}s {r[:320]!r}")

        # 6) yt-dlp subtitles download (small text, live)
        t0 = time.time()
        r = call(tb, "ytdlp_download", {"url": "https://www.youtube.com/watch?v=jNQXAC9IVRw", "kind": "subtitles", "subtitle_lang": "en"})
        vtt = list((WORK / "downloads").glob("*.vtt")) if (WORK / "downloads").is_dir() else []
        record("ytdlp_download(subtitles)", isinstance(r, str) and not r.startswith("Error") and bool(vtt),
               f"{time.time()-t0:.1f}s {r[:260]!r} vtt={[p.name for p in vtt][:2]}")

        # 7) image_info / view_image on real downloaded screenshot or generated image
        from PIL import Image, ImageDraw
        im = Image.new("RGB", (1200, 800), (245, 245, 250))
        d = ImageDraw.Draw(im)
        d.rectangle([100, 100, 500, 300], fill=(200, 30, 30))
        d.text((120, 140), "OSINT SMOKE TEST 65.714 N", fill=(255, 255, 255))
        im.save(WORK / "handouts" / "smoke.png")
        r = call(tb, "image_info", {"path": "handouts/smoke.png"})
        record("image_info", "1200" in r and "800" in r and "Error" not in r[:10], r[:160].replace("\n", " "))
        r = call(tb, "view_image", {"path": "handouts/smoke.png"})
        if isinstance(r, dict) and r.get("images"):
            raw = base64.b64decode(r["images"][0]["data"])
            im2 = Image.open(io.BytesIO(raw))
            record("view_image", im2.width >= 1000 and r["images"][0]["mimeType"] == "image/jpeg", f"{r['images'][0]['mimeType']} {im2.size} b64={len(r['images'][0]['data'])}")
        else:
            record("view_image", False, str(r)[:300])
        r = call(tb, "view_image", {"path": "handouts/smoke.png", "box": [0.05, 0.1, 0.45, 0.42]})
        record("view_image(crop)", isinstance(r, dict) and bool(r.get("images")), str(r)[:110] if isinstance(r, str) else r.get("content", "")[:110].replace("\n", " "))

        # 8) ffmpeg synthetic video -> media_probe + extract_frames
        ffmpeg = shutil.which("ffmpeg")
        vid = WORK / "handouts" / "testsrc.mp4"
        cp = subprocess.run([ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=480x360:rate=10:duration=3",
                             "-pix_fmt", "yuv420p", str(vid)], capture_output=True, timeout=60)
        record("ffmpeg(make test mp4)", cp.returncode == 0 and vid.is_file() and vid.stat().st_size > 0, f"rc={cp.returncode} size={vid.stat().st_size if vid.exists() else 0}")
        r = call(tb, "media_probe", {"path": "handouts/testsrc.mp4"})
        record("media_probe", isinstance(r, str) and ("480" in r and "360" in r) and "Error" not in r[:10], r[:220].replace("\n", " "))
        t0 = time.time()
        r = call(tb, "extract_frames", {"path": "handouts/testsrc.mp4", "count": 4, "max_width": 480})
        if isinstance(r, dict) and r.get("images"):
            raw = base64.b64decode(r["images"][0]["data"])
            im3 = Image.open(io.BytesIO(raw))
            frames = list((WORK / "scratch" / "frames").glob("*.jpg")) if (WORK / "scratch" / "frames").is_dir() else []
            record("extract_frames", im3.width >= 300 and len(frames) >= 4, f"{time.time()-t0:.1f}s sheet={im3.size} saved={len(frames)} {r['content'][:150]!s}")
        else:
            record("extract_frames", False, str(r)[:300])

        # 9) transcribe_audio on synthetic speech (SAPI -> 16k wav)
        wav = WORK / "handouts" / "speech.wav"
        ps = (r'Add-Type -AssemblyName System.Speech; $s=New-Object System.Speech.Synthesis.SpeechSynthesizer; '
              r'$s.SetOutputToWaveFile("' + str(wav) + r'"); $s.Speak("The quick brown fox jumps over the lazy dog. Coordinates forty five north."); $s.Dispose()')
        rc = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, timeout=60)
        record("tts(make wav via SAPI)", wav.is_file() and wav.stat().st_size > 1000, f"rc={rc.returncode} size={wav.stat().st_size if wav.exists() else 0}")
        if wav.is_file():
            t0 = time.time()
            r = call(tb, "transcribe_audio", {"path": "handouts/speech.wav", "language": "en"})
            ok = isinstance(r, str) and not r.startswith("Error") and ("quick brown fox" in r.lower() or "transcript" in r.lower())
            record("transcribe_audio(faster-whisper)", ok, f"{time.time()-t0:.1f}s {r[:520]!r}")

        # 10) document fast (pdf real handout from DIVER docling-known office? use tiny generated pdf)
        # tiny PDF with real text
        pdf = WORK / "handouts" / "sample.pdf"
        content = b"BT /F1 18 Tf 72 720 Td (OSINT smoke: local PDF text extraction works.) Tj ET"
        objs = [b"<< /Type /Catalog /Pages 2 0 R >>", b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
                b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
                b"<< /Length %d >>\nstream\n" % len(content) + content + b"\nendstream",
                b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
        buf = b"%PDF-1.4\n"; offs = []
        for i, o in enumerate(objs, 1):
            offs.append(len(buf)); buf += b"%d 0 obj\n" % i + o + b"\nendobj\n"
        xref = len(buf); buf += b"xref\n0 %d\n" % (len(objs) + 1) + b"0000000000 65535 f \n" + b"".join(b"%010d 00000 n \n" % o for o in offs)
        buf += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objs) + 1, xref)
        pdf.write_bytes(buf)
        r = call(tb, "extract_document", {"path": "handouts/sample.pdf", "engine": "fast"})
        record("extract_document(fast pypdf)", "local PDF text extraction works" in r, r[:220].replace("\n", " "))
        r = call(tb, "extract_document", {"path": "handouts/sample.pdf", "engine": "auto"})
        record("extract_document(auto)", "local PDF text extraction works" in r, r[:160].replace("\n", " "))

        # 11) docling real (MCP): one real PDF conversion; may take 1-3 min
        t0 = time.time()
        r = call(tb, "extract_document", {"path": "handouts/sample.pdf", "engine": "docling", "max_chars": 4000})
        ok = isinstance(r, str) and not r.startswith("Error") and ("Docling" in r or "local PDF text" in r)
        record("extract_document(docling real)", ok, f"{time.time()-t0:.1f}s {r[:420]!r}")

        # 12) path sandbox
        r = call(tb, "read_text", {"path": "../Baseline/README.md"})
        record("path sandbox", isinstance(r, str) and r.startswith("Error"), r[:140])

        # 13) real images from handouts: view actual DIVER jpg (if exists)
        sample_img = None
        for cand in sorted((BASE_DIR.parent / "case4" / "Data" / "tasks").glob("*/handouts/**/*.jpg")):
            sample_img = cand
            if cand.stat().st_size > 100_000:
                break
        if sample_img is not None:
            dst = WORK / "handouts" / ("sample_" + sample_img.name.replace(" ", "_"))
            shutil.copy2(sample_img, dst)
            rel = "handouts/" + dst.name
            r = call(tb, "image_info", {"path": rel})
            record("image_info(real handout jpg)", isinstance(r, str) and "Error" not in r[:10], r[:220].replace("\n", " "))
            r = call(tb, "view_image", {"path": rel})
            ok = isinstance(r, dict) and bool(r.get("images"))
            record("view_image(real handout jpg)", ok, r.get("content", "")[:200].replace("\n", " ") if ok else str(r)[:200])
    except Exception as exc:
        import traceback
        traceback.print_exc()
        record("probe crashed", False, f"{type(exc).__name__}: {exc}")
    finally:
        try:
            tb.close()
        except Exception as exc:
            record("toolbox.close", False, f"{exc}")
        finally:
            shutil.rmtree(WORK, ignore_errors=True)
    print("\n===== PROBE SUMMARY =====")
    passed = sum(1 for _, ok, _ in RESULTS if ok)
    for name, ok, detail in RESULTS:
        print(f"  {'PASS' if ok else 'FAIL'}  {name}")
    print(f"TOTAL {passed}/{len(RESULTS)} passed")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
