"""Media tools for the OSINT toolbox: yt-dlp metadata/download, ffprobe,
frame/contact-sheet extraction, and local faster-whisper transcription.

All handlers have the signature ``handler(toolbox, args) -> str | dict``.  The
module is intentionally self-contained and only imports the optional heavy
dependencies (yt_dlp, faster_whisper, PIL) inside the functions.
"""
from __future__ import annotations

import base64
import io
import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path

from ._core import (
    ToolError, clip, now_tag, rel_posix, require_file, resolve_path,
    sanitize_filename, subprocess_flags, unique_path, validate_http_url,
)

ASR_DEFAULT_MODEL = r"C:\JRTAT\Application\DSH\appendix\models\faster-whisper-small"


# --------------------------------------------------------------------------- small helpers

def _which(name: str) -> str:
    env_name = "OSINT_FFMPEG" if name == "ffmpeg" else "OSINT_FFPROBE"
    exe = os.environ.get(env_name)
    if exe and Path(exe).exists():
        return exe
    found = shutil.which(name + ".exe") or shutil.which(name)
    if not found:
        raise ToolError(f"{name} not found in PATH (set {env_name} to override)")
    return found


def _short(value, limit: int = 300) -> str:
    text = str(value or "")
    return text if len(text) <= limit else text[: limit - 3] + "..."


def _fmt_duration(seconds) -> str:
    try:
        seconds = float(seconds or 0)
    except (TypeError, ValueError):
        return str(seconds)
    m, s = divmod(int(round(seconds)), 60)
    h, m = divmod(m, 60)
    if h:
        return "%d:%02d:%02d" % (h, m, s)
    return "%d:%02d" % (m, s)


def _run(cmd: list[str], timeout: float, cwd: str | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, timeout=timeout, cwd=cwd, creationflags=subprocess_flags())


def _probe_json(ffprobe: str, path: Path) -> dict:
    cp = _run([ffprobe, "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path)], 45)
    if cp.returncode != 0:
        msg = (cp.stderr or b"").decode("utf-8", "replace").strip()[-400:]
        raise ToolError(f"ffprobe failed: {msg or 'rc=' + str(cp.returncode)}")
    try:
        return json.loads(cp.stdout.decode("utf-8", "replace") or "{}")
    except Exception as exc:
        raise ToolError(f"ffprobe returned unreadable JSON: {exc}")


# --------------------------------------------------------------------------- media_probe

def media_probe(toolbox, args: dict) -> str:
    root = toolbox.root
    try:
        p, rel = require_file(root, args.get("path"))
    except ToolError as exc:
        return f"Error: {exc}"
    ffprobe = _which("ffprobe")
    try:
        info = _probe_json(ffprobe, p)
    except Exception as exc:
        return f"Error: cannot probe {rel}: {exc}"
    fmt = info.get("format") or {}
    streams = info.get("streams") or []
    out = [f"Media probe: {rel}"]
    for k in ("format_name", "format_long_name", "duration", "size", "bit_rate", "nb_streams", "probe_score"):
        v = fmt.get(k)
        if v not in (None, "", "N/A"):
            if k == "duration":
                out.append(f"  duration: {v} s ({_fmt_duration(float(v))})")
            elif k == "bit_rate" and str(v).isdigit():
                out.append(f"  bit_rate: {v} bps (~{int(v) / 1000:.1f} kbps)")
            else:
                out.append(f"  {k}: {v}")
    tags = fmt.get("tags") or {}
    if tags:
        out.append("  format tags:")
        for k, v in tags.items():
            out.append(f"    {k}: {_short(v, 500)}")
    for idx, s in enumerate(streams):
        ct = s.get("codec_type", "?")
        out.append(f"  stream #{idx}: {ct} codec={s.get('codec_name')} ({_short(s.get('codec_long_name'), 70)})")
        if ct == "video":
            out.append(f"    {s.get('width')}x{s.get('height')} pix_fmt={s.get('pix_fmt')} fps={s.get('r_frame_rate')} "
                       f"avg_fps={s.get('avg_frame_rate')} duration={s.get('duration')} bitrate={s.get('bit_rate')} "
                       f"nb_frames={s.get('nb_frames')} sample_aspect={s.get('sample_aspect_ratio')} display_aspect={s.get('display_aspect_ratio')} "
                       f"rotation={s.get('side_data_list') or s.get('tags', {}).get('rotate')}")
        elif ct == "audio":
            out.append(f"    {s.get('sample_rate')} Hz channels={s.get('channels')} layout={s.get('channel_layout')} "
                       f"duration={s.get('duration')} bitrate={s.get('bit_rate')} sample_fmt={s.get('sample_fmt')}")
        elif ct == "subtitle":
            out.append(f"    language={s.get('tags', {}).get('language')} title={s.get('tags', {}).get('title')}")
        st = s.get("tags") or {}
        if st:
            out.append("    tags: " + "; ".join(f"{k}={_short(v, 200)}" for k, v in st.items()))
        sd = s.get("side_data_list")
        if sd:
            for item in sd[:4]:
                out.append("    side_data: " + _short(item, 250))
    chapters = info.get("chapters") or []
    if chapters:
        out.append(f"  chapters ({len(chapters)}):")
        for ch in chapters[:30]:
            out.append(f"    {_fmt_duration(ch.get('start_time'))}-{_fmt_duration(ch.get('end_time'))} {ch.get('tags', {}).get('title') or ''}")
    return clip("\n".join(out), 9000, "\n[Output truncated]")


# --------------------------------------------------------------------------- extract_frames

def _parse_time(value, duration: float | None, default: float) -> float:
    if value is None:
        return default
    if isinstance(value, (int, float)):
        t = float(value)
    else:
        s = str(value).strip()
        m = re.fullmatch(r"(?:(\d+):)?(\d+):(\d+(?:\.\d+)?)", s)
        if m:
            t = int(m.group(1) or 0) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
        else:
            t = float(s)
    if t < 0:
        t = 0.0
    if duration is not None and duration > 0:
        t = min(t, max(0.0, duration - 0.05))
    return t


def extract_frames(toolbox, args: dict) -> object:
    root = toolbox.root
    try:
        p, rel = require_file(root, args.get("path"))
    except ToolError as exc:
        return f"Error: {exc}"
    ffmpeg, ffprobe = _which("ffmpeg"), _which("ffprobe")
    try:
        info = _probe_json(ffprobe, p)
    except Exception as exc:
        return f"Error: cannot probe {rel}: {exc}"
    vstreams = [s for s in info.get("streams") or [] if s.get("codec_type") == "video"]
    if not vstreams:
        return f"Error: {rel} has no video stream; only extract_frames requires video. Audio-only files can be transcribed with transcribe_audio."
    try:
        duration = float((info.get("format") or {}).get("duration") or vstreams[0].get("duration") or 0.0)
    except (TypeError, ValueError):
        duration = 0.0
    if not duration or duration <= 0:
        return f"Error: could not determine a positive duration for {rel}"
    try:
        max_width = int(args.get("max_width") or 640)
    except (TypeError, ValueError):
        max_width = 640
    max_width = max(320, min(1200, max_width))
    raw_ts = args.get("timestamps")
    if isinstance(raw_ts, str):
        raw_ts = [x.strip() for x in raw_ts.split(",") if x.strip()]
    timestamps = []
    if raw_ts:
        for t in raw_ts[:12]:
            try:
                timestamps.append(_parse_time(t, duration, 0.0))
            except Exception:
                return f"Error: invalid timestamp {t!r}; use seconds (e.g. 12.5) or mm:ss."
    else:
        try:
            count = int(args.get("count") or 6)
        except (TypeError, ValueError):
            count = 6
        count = max(1, min(12, count))
        if count == 1:
            timestamps = [round(duration / 2.0, 3)]
        else:
            timestamps = [round(duration * (i + 0.5) / count, 3) for i in range(count)]
    try:
        from PIL import Image, ImageDraw
    except Exception as exc:
        return f"Error: Pillow unavailable for frame sheet composition: {exc}"
    frames_dir = root / "scratch" / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)
    tag = now_tag()
    safe = sanitize_filename(p.stem, "video")[:40]
    made = []
    errors = []
    tmpdir = root / ".osint_tmp" / "frames"
    tmpdir.mkdir(parents=True, exist_ok=True)
    for i, t in enumerate(timestamps, 1):
        out_jpg = frames_dir / f"{safe}_{tag}_{i:02d}.jpg"
        cmd = [ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{t}", "-i", str(p), "-frames:v", "1",
               "-vf", f"scale='min({max_width},iw)':-2", "-q:v", "3", str(out_jpg)]
        try:
            cp = _run(cmd, 60)
        except Exception as exc:
            cp = None
            errors.append(f"t={t:.2f}s: {exc}")
        if cp is not None and cp.returncode == 0 and out_jpg.is_file() and out_jpg.stat().st_size > 0:
            made.append((t, out_jpg))
        else:
            msg = ((cp.stderr if cp is not None else b"") or b"").decode("utf-8", "replace").strip()[-200:]
            errors.append(f"t={t:.2f}s: {msg or 'no frame written'}")
    if not made:
        return "Error: ffmpeg could not extract any frames from %s. %s" % (rel, " | ".join(errors[:4]))
    # contact sheet
    cols = min(3, len(made))
    rows = (len(made) + cols - 1) // cols
    thumb_w = min(max_width, 520)
    label_h = 26
    pad = 8
    images = []
    for t, fp in made:
        try:
            with Image.open(fp) as im:
                im = im.convert("RGB")
                if im.width > thumb_w:
                    h = max(1, round(im.height * thumb_w / im.width))
                    im = im.resize((thumb_w, h), Image.Resampling.LANCZOS)
                images.append((t, im.copy()))
        except Exception as exc:
            errors.append(f"t={t:.2f}s: open failed {exc}")
    if not images:
        return "Error: frames extracted but none could be opened: " + " | ".join(errors[:4])
    cell_w = max(im.width for _, im in images)
    cell_h = max(im.height for _, im in images)
    sheet_w = pad + cols * (cell_w + pad)
    sheet_h = pad + rows * (cell_h + label_h + pad)
    sheet = Image.new("RGB", (sheet_w, sheet_h), (28, 30, 34))
    draw = ImageDraw.Draw(sheet)
    for idx, (t, im) in enumerate(images):
        r, c = divmod(idx, cols)
        x = pad + c * (cell_w + pad)
        y = pad + r * (cell_h + label_h + pad)
        draw.text((x + 4, y + 5), f"#{idx + 1}  t={t:.2f}s ({_fmt_duration(t)})", fill=(245, 245, 245))
        sheet.paste(im, (x, y + label_h))
    sheet_path = frames_dir / f"{safe}_{tag}_contact.jpg"
    # keep under bridge/plugin practical size
    quality = 85
    for _ in range(4):
        buf = io.BytesIO()
        sheet.save(buf, format="JPEG", quality=quality, optimize=True)
        if buf.tell() <= 1_500_000 or quality <= 55:
            break
        quality -= 10
    if sheet.width > 1600:
        nh = max(1, round(sheet.height * 1600 / sheet.width))
        sheet = sheet.resize((1600, nh), Image.Resampling.LANCZOS)
        buf = io.BytesIO(); sheet.save(buf, format="JPEG", quality=min(quality, 80), optimize=True)
    sheet_path.write_bytes(buf.getvalue())
    lines = [f"Video: {rel} — duration {duration:.2f}s ({_fmt_duration(duration)}), {len(images)} frame(s) extracted into {frames_dir.relative_to(root).as_posix()}/",
             "Contact sheet (attached as an image) labels each frame with its timestamp; use view_image on a saved frame for closer detail."]
    for i, (t, fp) in enumerate(made, 1):
        lines.append(f"  #{i}: t={t:.2f}s ({_fmt_duration(t)}) -> {rel_posix(root, fp)}")
    if errors:
        lines.append("Some requested frames failed: " + " | ".join(errors[:4]))
    return {"content": "\n".join(lines),
            "images": [{"mimeType": "image/jpeg", "data": base64.b64encode(buf.getvalue()).decode("ascii"),
                        "name": sheet_path.name}]}


# --------------------------------------------------------------------------- transcribe_audio

def transcribe_audio(toolbox, args: dict) -> str:
    root = toolbox.root
    try:
        p, rel = require_file(root, args.get("path"))
    except ToolError as exc:
        return f"Error: {exc}"
    ffmpeg = _which("ffmpeg")
    try:
        start = float(args["start"]) if args.get("start") not in (None, "", "null") else None
        end = float(args["end"]) if args.get("end") not in (None, "", "null") else None
    except (TypeError, ValueError):
        return "Error: start and end must be numbers (seconds)."
    if start is not None and start < 0:
        return "Error: start must be >= 0."
    if end is not None and start is not None and end <= start:
        return "Error: end must be greater than start."
    lang = args.get("language")
    if lang:
        lang = str(lang).strip()
        if not re.fullmatch(r"[A-Za-z]{2,3}(?:-[A-Za-z]{2,4})?", lang):
            return "Error: language must be an ISO code such as en, ja, zh, or omitted."
        lang = lang.split("-")[0].lower()
    os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
    try:
        from faster_whisper import WhisperModel
    except Exception as exc:
        return f"Error: faster-whisper is not importable: {type(exc).__name__}: {_short(exc, 250)}"
    model_dir = os.environ.get("OSINT_WHISPER_MODEL") or ASR_DEFAULT_MODEL
    if not Path(model_dir).exists():
        return f"Error: faster-whisper model not found at {model_dir} (set OSINT_WHISPER_MODEL)."
    tmpdir = root / ".osint_tmp" / "asr"
    tmpdir.mkdir(parents=True, exist_ok=True)
    tag = now_tag()
    wav = tmpdir / f"{sanitize_filename(p.stem, 'audio')[:40]}_{tag}.wav"
    cmd = [ffmpeg, "-hide_banner", "-loglevel", "error", "-y"]
    if start is not None:
        cmd += ["-ss", str(start)]
    cmd += ["-i", str(p)]
    if end is not None:
        dur = end - (start or 0.0)
        if dur > 0:
            cmd += ["-t", str(dur)]
    cmd += ["-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", "-f", "wav", str(wav)]
    try:
        cp = _run(cmd, 180)
    except Exception as exc:
        return f"Error: ffmpeg audio conversion failed: {exc}"
    if cp.returncode != 0 or not wav.is_file():
        msg = (cp.stderr or b"").decode("utf-8", "replace").strip()[-400:]
        return f"Error: ffmpeg could not decode {rel} to WAV: {msg or ('rc=' + str(cp.returncode))}"
    try:
        wav_bytes = wav.stat().st_size
        if wav_bytes <= 44:
            return f"Error: trimmed audio is empty (check start/end against file duration)."
        model = getattr(toolbox, "_asr_model", None)
        if model is None:
            model = WhisperModel(model_dir, device="cpu", compute_type="int8")
            toolbox._asr_model = model
        t0 = time.time()
        segments, info = model.transcribe(str(wav), language=lang or None, beam_size=1, vad_filter=False)
        segs = []
        for s in segments:
            text = (s.text or "").strip()
            if text:
                segs.append((float(s.start or 0.0), float(s.end or 0.0), text))
        elapsed = time.time() - t0
    except Exception as exc:
        return f"Error: transcription failed: {type(exc).__name__}: {_short(exc, 350)}"
    finally:
        try:
            wav.unlink(missing_ok=True)
        except Exception:
            pass
    if not segs:
        return f"Transcribed {rel} but no speech segments were detected (duration from decoder ~{wav_bytes / 32000:.1f}s clipped)."
    full = " ".join(t for _, _, t in segs)
    detected = getattr(info, "language", None) or lang or "unknown"
    prob = getattr(info, "language_probability", None)
    lines = [f"Transcript of {rel}" + (f" (clipped: start={start}, end={end})" if start is not None or end is not None else ""),
             f"Detected language: {detected}" + (f" (probability {prob:.2f})" if isinstance(prob, (int, float)) else "") + f"; speech duration reported: {getattr(info, 'duration', '?')}s; ASR took {elapsed:.1f}s on CPU.",
             "", "Timestamped segments:"]
    offset = start or 0.0
    for a, b, text in segs:
        lines.append(f"  [{_fmt_duration(offset + a)} - {_fmt_duration(offset + b)}] {text}")
    lines += ["", "Plain transcript:", full]
    return clip("\n".join(lines), 24000, "\n[Transcript truncated; ask for a narrower start/end range]")


# --------------------------------------------------------------------------- yt-dlp tools

def ytdlp_info(toolbox, args: dict) -> str:
    url = args.get("url", "")
    try:
        url = validate_http_url(url)
    except Exception as exc:
        return f"Error: {exc}"
    # The same benchmark-integrity policy as web_search/web_fetch applies to
    # video metadata: an official live-solve stream is a published walkthrough.
    try:
        from .web import _policy_blocked_url as _policy_blocked_url_media
        _blocked_video = _policy_blocked_url_media(url)
    except Exception:
        _blocked_video = None
    if _blocked_video:
        return f"Error: blocked by benchmark integrity policy: {_blocked_video}. Use primary sources instead of published walkthrough/live-solve videos."
    try:
        import yt_dlp
    except Exception as exc:
        return f"Error: yt_dlp not available: {exc}"
    opts = {"skip_download": True, "quiet": True, "no_warnings": True, "noplaylist": True,
            "socket_timeout": 25, "retries": 1, "extract_flat": False}
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=False)
    except Exception as exc:
        return f"Error: yt-dlp could not extract {url}: {_short(exc, 450)}"
    if not info:
        return "Error: no metadata returned."
    entries = info.get("entries")
    if entries is not None and not info.get("title"):
        entries = [e for e in entries if e]
        lines = [f"Playlist/collection with {len(entries)} entries:"]
        for i, e in enumerate(entries[:30], 1):
            lines.append(f"{i}. {e.get('title')} | id={e.get('id')} | {e.get('webpage_url') or e.get('url')}")
        if len(entries) > 30:
            lines.append("[more entries omitted]")
        return "\n".join(lines)
    lines = ["yt-dlp metadata:"]
    for k in ("title", "id", "uploader", "channel", "extractor_key", "duration", "upload_date", "timestamp",
              "webpage_url", "thumbnail", "view_count", "like_count", "comment_count", "age_limit", "availability", "live_status"):
        v = info.get(k)
        if v not in (None, ""):
            if k == "duration":
                lines.append(f"duration: {v} sec ({_fmt_duration(v)})")
            else:
                lines.append(f"{k}: {_short(v, 300)}")
    desc = info.get("description") or ""
    lines.append("description: " + (_short(desc, 1600) if desc else "(none)"))
    tags = info.get("tags") or []
    if tags:
        lines.append("tags: " + ", ".join(str(t) for t in tags[:30]))
    chapters = info.get("chapters") or []
    if chapters:
        lines.append("chapters:")
        for ch in chapters[:30]:
            lines.append("  %s-%s %s" % (_fmt_duration(ch.get("start_time", 0)), _fmt_duration(ch.get("end_time", 0)), ch.get("title") or ""))
    fmts = info.get("formats") or []
    if fmts:
        lines.append(f"formats ({len(fmts)} total; first 25 compact):")
        for f in fmts[:25]:
            bits = [str(f.get("format_id", "?")), str(f.get("ext", "?"))]
            if f.get("height"):
                bits.append(f"{f.get('height')}p")
            if f.get("fps"):
                bits.append(f"{f.get('fps'):.0f}fps")
            if f.get("vcodec") and f.get("vcodec") != "none":
                bits.append("v=" + str(f.get("vcodec"))[:16])
            if f.get("acodec") and f.get("acodec") != "none":
                bits.append("a=" + str(f.get("acodec"))[:16])
            if f.get("filesize") or f.get("filesize_approx"):
                bits.append(f"~{round((f.get('filesize') or f.get('filesize_approx')) / 1048576, 1)}MB")
            if f.get("format_note"):
                bits.append(str(f.get("format_note"))[:30])
            lines.append("  " + " | ".join(bits))
    subs = info.get("subtitles") or {}
    lines.append("manual subtitles: " + (", ".join(sorted(subs)[:25]) if subs else "(none)"))
    auto = info.get("automatic_captions") or {}
    lines.append("automatic captions: " + (", ".join(sorted(auto)[:25]) if auto else "(none)"))
    return clip("\n".join(lines), 11000, "\n[Output truncated]")


def _new_files(directory: Path, before: dict[Path, float]) -> list[Path]:
    out = []
    if directory.is_dir():
        for p in directory.rglob("*"):
            if p.is_file() and p.name != ".write-test" and (p not in before or p.stat().st_mtime > before[p] + 0.5):
                out.append(p)
    return sorted(out, key=lambda x: x.stat().st_mtime)


def _snapshot(directory: Path) -> dict[Path, float]:
    out: dict[Path, float] = {}
    if directory.is_dir():
        for p in directory.rglob("*"):
            if p.is_file():
                try:
                    out[p] = p.stat().st_mtime
                except OSError:
                    pass
    return out


def ytdlp_download(toolbox, args: dict) -> str:
    root = toolbox.root
    url = args.get("url", "")
    try:
        url = validate_http_url(url)
    except Exception as exc:
        return f"Error: {exc}"
    try:
        from .web import _policy_blocked_url as _policy_blocked_url_media
        _blocked_video = _policy_blocked_url_media(url)
    except Exception:
        _blocked_video = None
    if _blocked_video:
        return f"Error: blocked by benchmark integrity policy: {_blocked_video}. Use primary sources instead of published walkthrough/live-solve videos (video/audio/subtitles all blocked)."
    kind = str(args.get("kind") or "video").strip().lower()
    if kind not in ("video", "audio", "subtitles"):
        return "Error: kind must be one of video, audio, subtitles."
    try:
        import yt_dlp
    except Exception as exc:
        return f"Error: yt_dlp not available: {exc}"
    download_dir = root / "downloads"
    download_dir.mkdir(parents=True, exist_ok=True)
    before = _snapshot(download_dir)
    start = args.get("start_time")
    end = args.get("end_time")
    try:
        start = float(start) if start not in (None, "") else None
        end = float(end) if end not in (None, "") else None
    except (TypeError, ValueError):
        return "Error: start_time and end_time must be numeric seconds."
    if start is not None and start < 0:
        return "Error: start_time must be >= 0."
    if end is not None and start is not None and end <= start:
        return "Error: end_time must be greater than start_time."
    resolution = str(args.get("resolution") or "720").lower()
    if resolution not in ("480", "720", "1080", "best"):
        resolution = "720"
    # A full-resolution 1–2 hour YouTube recording can take far longer than the
    # bridge's 600 s request budget.  When that happens the HTTP client reports
    # a timeout while the Python download thread keeps writing the partial file
    # and blocks every subsequent bridge call for minutes.  Clamp full-video
    # downloads to 360p: it is sufficient for OCR/frame/landmark clues and keeps
    # most recordings inside the bridge budget.  Screenshot tools and
    # browser_evaluate remain available for detailed visual checks.
    if kind == "video":
        resolution = "360"
    lang = str(args.get("subtitle_lang") or "en").strip() or "en"
    opts: dict = {
        "quiet": True, "no_warnings": True, "noprogress": True, "noplaylist": True,
        "windowsfilenames": True, "restrictfilenames": False, "retries": 2, "fragment_retries": 2,
        "socket_timeout": 30, "outtmpl": str(download_dir / "%(id)s_%(title).80s.%(ext)s"),
        "overwrites": False, "continuedl": True,
    }
    if kind == "subtitles":
        opts.update({"skip_download": True, "writesubtitles": True, "writeautomaticsub": True,
                     "subtitleslangs": list(dict.fromkeys([lang, "en"])), "subtitlesformat": "vtt/best"})
    elif kind == "audio":
        opts.update({"format": "bestaudio/best",
                     "postprocessors": [{"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": "192"}]})
    else:
        if resolution == "best":
            opts["format"] = "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best"
        else:
            h = int(resolution)
            opts["format"] = (f"bestvideo[height<={h}][ext=mp4]+bestaudio[ext=m4a]/best[height<={h}][ext=mp4]/"
                              f"best[height<={h}]/best")
        opts["merge_output_format"] = "mp4"
    if start is not None or end is not None:
        try:
            opts["download_ranges"] = yt_dlp.utils.download_range_func(None, [(start, end)])
            opts["force_keyframes_at_cuts"] = False
        except Exception as exc:
            return f"Error: could not configure start/end clipping: {exc}"
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)
    except Exception as exc:
        return f"Error: yt-dlp download failed for {url}: {_short(exc, 500)}"
    new = [p for p in _new_files(download_dir, before) if p.is_file() and p.stat().st_size > 0 and p.suffix.lower() != ".part"]
    # Also surface a file if the tool decided not to download over an existing identical file.
    if not new and info:
        for cand in (download_dir / f"{info.get('id')}_{str(info.get('title') or '')[:80]}.{info.get('ext')}",):
            if cand.is_file():
                new = [cand]
    if not new:
        return f"yt-dlp reported success for {url} but no new files were written under downloads/ (already present or no matching format)."
    lines = [f"yt-dlp {kind} download finished for: {_short(info.get('title') if info else url, 180)}"]
    for p in new:
        lines.append(f"  {rel_posix(root, p)}  ({p.stat().st_size / 1048576:.2f} MB)")
    if kind == "audio":
        lines.append("Next: media_probe if needed, then transcribe_audio on the downloaded audio path.")
    elif kind == "video":
        lines.append("Next: media_probe / extract_frames / transcribe_audio / view_image on saved frames.")
    else:
        lines.append("Next: read_text on the downloaded .vtt/.srt subtitle file.")
    return "\n".join(lines)
