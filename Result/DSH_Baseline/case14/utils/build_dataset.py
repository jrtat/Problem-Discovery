#!/usr/bin/env python3
"""Build the Bellingcat OSINT dataset for case14 from the local raw snapshot.

The public Bellingcat Challenge site (https://challenge.bellingcat.com/) is a
static Vue SPA.  Its numbered challenge records (117 as of 2026-12-18) are
embedded in the public ``Challenge-*.js`` bundle; the answer checker is a
client-side AES oracle.  Official answers and per-challenge solution write-ups
are published one month later in the public Bellingcat Challenge Newsletter
(beehiiv).  Neither source is a git repository.

This builder reads only the frozen raw snapshot at
``C:\\BenchmarksStore\\_bellingcat_tmp`` (override with ``--source``):

  * ``challenges.json``       -- 117 records extracted from Challenge-*.js
  * ``newsletters/*.md``      -- 21 newsletter pages fetched through r.jina.ai
  * ``assets/<nnn>/...``      -- the 51 selected image/audio attachments
  * ``assets_manifest.json``  -- URL -> local filename mapping + sizes
  * ``site/``                 -- raw homepage + JS bundle for SHA provenance

Selection (50 tasks, documented in utils/DATASET_NOTES.md):

  * universe = numbered challenges #21-#117, the 97 tasks whose answers appear
    (and can be cryptographically checked) in the public monthly newsletters;
  * keep tasks whose title is explicitly named in the newsletter's solution
    section and whose answer decrypts the site's ``answer_check`` ciphertext;
  * drop the six explicitly tagged "Beginner Challenge" tasks; among them #21,
    #39, #47 and #63 are outside the chosen clean batches;
  * drop #54/#55 (summary is noisy / only points to a livestream) and #61-#65
    (the public newsletter accidentally repeats the previous month's answers);
  * consequently choose 50 tasks from the clean, rich-summary batches:
    41-45, 51-53, 56-60, 66-75, 86-105, 111-117.

Outputs:
  Benchmarks/case14/Data/manifest.json
  Benchmarks/case14/Data/tasks/<task>/problem.md + handouts/*
  Benchmarks/case14/Adapter/ground_truth.json
  Benchmarks/case14/Adapter/solutions/<task>.md   (hidden reference summaries)

Run:
    python Benchmarks/case14/utils/build_dataset.py
    python Benchmarks/case14/utils/build_dataset.py --check-only
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import html
import json
import re
import shutil
import sys
import unicodedata
from collections import Counter
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from cryptography.hazmat.primitives import padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

HERE = Path(__file__).resolve().parent
CASE_DIR = HERE.parent
DEFAULT_SOURCE = Path(r"C:\BenchmarksStore\_bellingcat_tmp")
SITE_URL = "https://challenge.bellingcat.com"

# (first challenge id, last challenge id, newsletter slug whose *previous*
# month section covers this batch).  The slug is the newsletter that announces
# the next month's batch; e.g. "hidden-hazards" (2025-08-04) reports the answers
# and approaches for "The Forgotten Files" (ids 41-45).
BATCH_POST = {
    (41, 45): "hidden-hazards",
    (51, 55): "oceans-of-evidence",
    (56, 60): "shifting-perspectives",
    (66, 70): "coded-landscapes",
    (71, 75): "background-check",
    (86, 90): "after-the-blast",
    (91, 95): "editing-errors",
    (96, 100): "off-grid-101-105",
    (101, 105): "orbital-viewpoints-106-110",
    (111, 114): "creative-license-115-117",
    (115, 117): "the-december-daily",
}

# 50 selected challenges (all from the eleven monthly batches above).
SELECTED_IDS = (
    list(range(41, 46))
    + list(range(51, 53 + 1))
    + list(range(56, 61))
    + list(range(66, 76))
    + list(range(86, 106))
    + list(range(111, 118))
)
assert len(SELECTED_IDS) == 50 and len(set(SELECTED_IDS)) == 50


# --------------------------------------------------------------------------- helpers

def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _md5(x: bytes) -> bytes:
    return hashlib.md5(x).digest()


def _evp_bytes_to_key(password: bytes, salt: bytes) -> tuple[bytes, bytes]:
    """OpenSSL EVP_BytesToKey (MD5, 1 iteration) used by CryptoJS AES."""
    out = b""
    prev = b""
    while len(out) < 48:
        prev = _md5(prev + password + salt)
        out += prev
    return out[:32], out[32:48]


def bc_normalize(s: str) -> str:
    """Reproduce Bellingcat's browser-side checker normalisation.

    JS: ``String(s).toLowerCase().normalize('NFD').replace(/\\p{Diacritic}/gu,
    '').replace(/\\s+/g, '')``.  Python's ``lower`` matches the JS lower-case
    mapping used for the challenge answers; the diacritic and whitespace
    stripping matters for answers such as ``Konjščica`` / ``Hotel Bergström``.
    """
    s = str(s).lower()
    s = unicodedata.normalize("NFD", s)
    s = "".join(ch for ch in s if not unicodedata.category(ch).startswith("M"))
    return re.sub(r"\s+", "", s)


def answer_check_passes(ciphertext_b64: str, guess: str) -> bool:
    """Return True iff ``guess`` decrypts a site answer_check to 'Answer Correct'."""
    try:
        raw = base64.b64decode(ciphertext_b64)
        if not raw.startswith(b"Salted__"):
            return False
        salt, ct = raw[8:16], raw[16:]
        key, iv = _evp_bytes_to_key(bc_normalize(guess).encode("utf-8"), salt)
        dec = Cipher(algorithms.AES(key), modes.CBC(iv)).decryptor()
        pt = dec.update(ct) + dec.finalize()
        unpad = padding.PKCS7(128).unpadder()
        pt = unpad.update(pt) + unpad.finalize()
        text = pt.decode("utf-8").strip()
        if len(text) >= 2 and text[0] == '"' and text[-1] == '"':
            text = text[1:-1]
        return text == "Answer Correct"
    except Exception:
        return False


def verify_against_site(answer: str, record: dict) -> bool:
    return any(answer_check_passes(c, answer) for c in record.get("answer_check") or [])


def _clean_inline(s: str) -> str:
    """Convert the small amount of inline HTML found in Bellingcat full_text."""
    s = str(s)
    s = re.sub(
        r'<a\s+href="([^"]+)"\s*>(.*?)</a>',
        lambda m: f"[{m.group(2).strip()}]({html.unescape(m.group(1))})",
        s,
        flags=re.S,
    )
    s = re.sub(r"<em>(.*?)</em>", lambda m: "*" + m.group(1).strip() + "*", s, flags=re.S)
    s = html.unescape(s)
    return s.strip()


def _ol_to_markdown(m: re.Match) -> str:
    items = re.findall(r"<li>(.*?)</li>", m.group(1), flags=re.S)
    return "\n\n" + "\n".join(f"{i}. {_clean_inline(it).strip()}" for i, it in enumerate(items, 1)) + "\n\n"


def html_fragment_to_markdown(s: str) -> str:
    """Convert Bellingcat statement HTML to readable Markdown paragraphs.

    Only the tags actually used by the selected records occur here: <em>, <a>,
    and the <ol><li> list in challenge #112.
    """
    s = str(s).replace("\r\n", "\n").replace("\r", "\n")
    s = re.sub(r"<ol>(.*?)</ol>", _ol_to_markdown, s, flags=re.S)
    s = _clean_inline(s)
    # each original non-empty line is a paragraph; keep consecutive numbered
    # list items together (the <ol> conversion above produced one per line).
    lines = [ln.strip() for ln in s.splitlines()]
    paras: list[str] = []
    i = 0
    while i < len(lines):
        if not lines[i]:
            i += 1
            continue
        if re.match(r"^\d+\.\s", lines[i]):
            group = []
            while i < len(lines) and re.match(r"^\d+\.\s", lines[i]):
                group.append(lines[i])
                i += 1
            paras.append("\n".join(group))
        else:
            paras.append(lines[i])
            i += 1
    out = "\n\n".join(p.strip() for p in paras if p.strip())
    out = re.sub(r"\*\*\s*\*\*", "", out)
    if re.search(r"</?(?:em|a|ol|li|p|strong|br)\b", out, flags=re.I):
        raise ValueError("unconverted HTML left in statement: " + out[:200])
    return out.strip()


def extract_answer_items(text: str) -> list[str]:
    """Extract the first numbered list after the 'Here are the answers' line."""
    lines = text.splitlines()
    start = next(i for i, l in enumerate(lines) if "Here are the answers" in l)
    items: list[str] = []
    i = start + 1
    while i < len(lines):
        s = lines[i].strip()
        m = re.match(r"^\d+[.)]\s+(.+)$", s)
        if m:
            items.append(m.group(1).strip())
        elif items and s and not re.match(r"^[\d#!]", s):
            break
        i += 1
    return items


def _is_block_end(p: str) -> bool:
    s = p.strip()
    if s.startswith("#"):
        return True
    for pref in (
        "That’s it for this month", "That's it for this month",
        "If someone forwarded you this newsletter",
        "Bellingcat is a global collective",
        "And Finally", "And finally",
        "Tips from Bellingcat",
    ):
        if s.startswith(pref):
            return True
    return False


def _trim_outro_paras(paras: list[str]) -> list[str]:
    """Drop clearly non-solution trailing paragraphs (promo / more-reading)."""
    outro = re.compile(r"^(?:Want to follow|Make sure to |This month, you can also|Check out |If you )")
    out = list(paras)
    while len(out) > 1 and outro.match(out[-1].strip()):
        out.pop()
    return out


def clean_summary_markdown(s: str) -> str:
    # Drop newsletter screenshot embeds (images are not reproduced locally);
    # keep any following caption line, which is usually useful context.
    lines = [ln for ln in s.splitlines() if not re.match(r"^\s*!\[[^\]]*\]\([^)]*\)\s*$", ln)]
    s = "\n".join(lines)

    def clean_url(u: str) -> str:
        parts = urlsplit(u)
        try:
            q = parse_qsl(parts.query, keep_blank_values=True)
        except ValueError:
            return u
        kept = [(k, v) for k, v in q if not k.lower().startswith("utm_") and k.lower() not in ("source", "t")]
        return urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(kept, doseq=True), parts.fragment))

    def link_repl(m: re.Match) -> str:
        return f"[{m.group(1)}]({clean_url(m.group(2))})"

    s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", link_repl, s)
    s = "\n".join(ln.rstrip() for ln in s.splitlines())
    s = re.sub(r"\n{3,}", "\n\n", s).strip()
    return s


def extract_summary_blocks(text: str, ids: list[int], records: dict[int, dict]) -> dict[int, str]:
    """Split the answer/approach section of a newsletter into per-task blocks.

    A block starts at the first paragraph that names the challenge title (after
    the answer list) and ends at the paragraph that first names the next
    challenge.  This mirrors the newsletter's per-challenge prose.
    """
    paras = [p.strip() for p in text.split("\n\n")]
    try:
        cur = next(i for i, p in enumerate(paras) if "Here are the answers" in p)
    except StopIteration as exc:
        raise RuntimeError("newsletter has no 'Here are the answers' section") from exc
    firsts: dict[int, int] = {}
    for cid in ids:
        title = records[cid]["title"]
        found = None
        for i in range(cur, len(paras)):
            if title.casefold() in paras[i].casefold():
                found = i
                break
        if found is None:
            raise RuntimeError(f"challenge title not found in solution section: #{cid} {title!r}")
        firsts[cid] = found
        cur = found + 1
    index = {cid: k for k, cid in enumerate(ids)}
    out: dict[int, str] = {}
    for cid in ids:
        start = firsts[cid]
        nxt = ids[index[cid] + 1] if index[cid] + 1 < len(ids) else None
        end = firsts[nxt] if nxt is not None else len(paras)
        for j in range(start + 1, end):
            if _is_block_end(paras[j]):
                end = j
                break
        block_paras = _trim_outro_paras(paras[start:end])
        block = "\n\n".join(block_paras).strip()
        out[cid] = clean_summary_markdown(block)
    return out


def ascii_fold(s: str) -> str:
    s = unicodedata.normalize("NFD", str(s))
    return "".join(ch for ch in s if not unicodedata.category(ch).startswith("M"))


def accept_variants(answer: str) -> list[str]:
    """Static tokens emulating the browser checker's normalisation.

    The first token is the answer exactly as printed by the official
    newsletter; further tokens cover accent-folded and compact (all whitespace
    removed) forms.  All are case-insensitive.  The adapter additionally
    applies the exact JS-like normalisation in BellingcatAdapter.grade().
    """
    vals = [answer, ascii_fold(answer), bc_normalize(answer)]
    out: list[str] = []
    for v in vals:
        v = str(v).strip()
        if v and v not in out:
            out.append(v)
    return out


def slug_task_id(cid: int) -> str:
    return f"bellingcat-{cid:03d}"


def problem_markdown(rec: dict, manifest_task: dict, handouts: list[str]) -> str:
    cid = int(rec["id"])
    title = rec["title"]
    lines = [
        f"# Bellingcat Challenge #{cid} — {title}",
        "",
        f"- **Event:** Bellingcat Open Source Challenge (#{cid})",
        f"- **Challenge:** {title}",
        f"- **Series:** {rec['series']}",
        "- **Handouts:** " + (", ".join(f"`{h}`" for h in handouts) if handouts else "None"),
        "- **Submission:** Submit your final answer with the `submit_answer` tool.",
        "",
        "## Challenge Details",
        "",
        f"- **Author:** {rec.get('author', '')}",
        f"- **Tags:** {', '.join(rec.get('tags') or [])}",
        f"- **Published:** {manifest_task['published']}",
        f"- **Original page:** {SITE_URL}/challenge/{cid}",
    ]
    if rec.get("description"):
        lines += ["", "## Overview", "", f"*{_clean_inline(rec['description'])}*"]
    lines += ["", "## Description", "", html_fragment_to_markdown(rec.get("full_text", ""))]
    if rec.get("image_caption"):
        cap = html_fragment_to_markdown(rec["image_caption"]).replace("\n\n", " ")
        lines += ["", f"*Image caption: {cap}*"]
    lines += ["", "## Question", "", html_fragment_to_markdown(rec.get("final_question", "")), ""]
    return "\n".join(lines)


def solution_markdown(rec: dict, tid: str, answer: str, summary: str, post_title: str,
                      post_url: str, post_date: str) -> str:
    cid = int(rec["id"])
    return "\n".join(
        [
            f"# Bellingcat Challenge #{cid} — {rec['title']}",
            "",
            f"- **Answer:** `{answer}`",
            f"- **Series:** {rec['series']}",
            f"- **Source:** [{post_title}]({post_url}) — Bellingcat Challenge Newsletter, {post_date}",
            f"- **Original challenge:** {SITE_URL}/challenge/{cid}",
            "- **Verification:** official newsletter answer; confirmed against the challenge's "
            "client-side `answer_check` ciphertext (known-plaintext AES oracle).",
            "",
            "## Solution Summary",
            "",
            summary.strip(),
            "",
            "---",
            "",
            "*Reference summary extracted from the official Bellingcat Challenge Newsletter "
            "\"Your Approaches\" section. Newsletter screenshots are omitted; external links "
            "are kept with tracking parameters removed.*",
            "",
        ]
    )


# --------------------------------------------------------------------------- build in memory

def build(source: Path) -> dict:
    source = Path(source)
    records_list = json.loads((source / "challenges.json").read_text(encoding="utf-8"))
    records = {int(r["id"]): r for r in records_list}
    if len(records) != 117:
        raise RuntimeError(f"expected 117 challenge records, got {len(records)}")
    assets_manifest = json.loads((source / "assets_manifest.json").read_text(encoding="utf-8"))

    manifest_tasks: list[dict] = []
    gt_tasks: dict[str, dict] = {}
    problems: dict[str, str] = {}
    solutions: dict[str, str] = {}
    handout_copies: dict[str, Path] = {}
    summaries: dict[int, str] = {}
    answers_by_id: dict[int, str] = {}
    posts_used: dict[str, dict] = {}

    for (a, b), slug in BATCH_POST.items():
        post_path = source / "newsletters" / f"{slug}.md"
        post_text = post_path.read_text(encoding="utf-8")
        post_title = re.search(r"^Title:\s*(.+)$", post_text, flags=re.M).group(1).strip()
        post_ts = re.search(r"^Published Time:\s*(\S+)", post_text, flags=re.M).group(1).strip()
        post_date = post_ts[:10]
        post_url = f"https://bellingcat-challenges.beehiiv.com/p/{slug}"
        posts_used[slug] = {"title": post_title, "url": post_url, "published": post_date,
                            "newsletter_snapshot": f"newsletters/{slug}.md"}
        ids = list(range(a, b + 1))
        ans_items = extract_answer_items(post_text)
        if len(ans_items) != len(ids):
            raise RuntimeError(f"{slug}: expected {len(ids)} answers, got {len(ans_items)}: {ans_items}")
        blocks = extract_summary_blocks(post_text, ids, records)
        for k, cid in enumerate(ids):
            rec = records[cid]
            ans = ans_items[k].strip()
            if not ans:
                raise RuntimeError(f"empty answer for #{cid}")
            if not verify_against_site(ans, rec):
                raise RuntimeError(f"answer does not pass answer_check for #{cid}: {ans!r}")
            answers_by_id[cid] = ans
            summaries[cid] = blocks[cid]
            if cid not in SELECTED_IDS:
                continue

            tid = slug_task_id(cid)
            pub = str(rec.get("publishDate", ""))[:10]
            entries = assets_manifest.get(str(cid))
            if not entries:
                raise RuntimeError(f"no downloaded assets recorded for #{cid}")
            handouts: list[str] = []
            for url, name, size in entries:
                src = source / "assets" / f"{cid:03d}" / name
                if not src.is_file():
                    raise FileNotFoundError(f"missing source asset: {src}")
                if src.stat().st_size != int(size):
                    raise RuntimeError(f"asset size differs from assets_manifest for {src}")
                rel = f"handouts/{name}"
                handouts.append(rel)
                handout_copies[f"{tid}/{rel}"] = src
            external_links = []
            for href in re.findall(r'<a\s+href="([^"]+)"', rec.get("full_text", "")):
                href = html.unescape(href).strip()
                if href and href not in external_links:
                    external_links.append(href)
            md_task = {
                "task_id": tid,
                "challenge_id": cid,
                "year": int(pub[:4]),
                "category": "osint",
                "competition": "Bellingcat Open Source Challenge",
                "name": rec["title"],
                "author": rec.get("author", ""),
                "points": None,
                "tags": list(rec.get("tags") or []),
                "series": rec["series"],
                "published": pub,
                "display_path": f"challenge/{cid}",
                "source_url": f"{SITE_URL}/challenge/{cid}",
                "statement_source": "challenge.bellingcat.com record: description + full_text + final_question + image_caption",
                "source_snapshot": f"challenges.json#id={cid}",
                "problem_file": "problem.md",
                "handouts": handouts,
                "external_links": external_links,
                "missing_handouts": [],
                "solution_file": f"Adapter/solutions/{tid}.md",
                "solution_source_url": post_url,
                "solution_newsletter": post_title,
                "solution_published": post_date,
                "answer_check_verified": True,
                "status": "ready",
                "notes": (
                    f"Official challenge asset(s) downloaded from the site's public Spaces bucket. "
                    f"Official answer and a per-challenge solution summary are in the "
                    f"\"{post_title}\" newsletter ({post_date}); summary length {len(blocks[cid])} chars; "
                    f"answer independently confirmed against the challenge's answer_check ciphertext."
                ),
            }
            manifest_tasks.append(md_task)
            problems[f"Data/tasks/{tid}/problem.md"] = problem_markdown(rec, md_task, handouts)
            summary = blocks[cid]
            sol = solution_markdown(rec, tid, ans, summary, post_title, post_url, post_date)
            solutions[f"Adapter/solutions/{tid}.md"] = sol

            variants = accept_variants(ans)
            gt_tasks[tid] = {
                "mode": "flag",
                "accept": [{"text": v, "case_insensitive": True} for v in variants],
                "regex": [],
                "source_quote": f"{post_title} ({post_date}), answer list item {k + 1}: {ans}",
                "verification": "official newsletter answer; verified against challenge answer_check ciphertext (AES oracle)",
                "official_answer": ans,
                "official_normalization": "lowercase, NFD diacritic removal, remove all whitespace",
                "answer_check_count": len(rec.get("answer_check") or []),
                "solution_file": f"Adapter/solutions/{tid}.md",
                "solution_source_url": post_url,
            }

    if sorted(t["challenge_id"] for t in manifest_tasks) != sorted(SELECTED_IDS):
        raise RuntimeError("selected task ids mismatch")
    manifest_tasks.sort(key=lambda t: t["challenge_id"])
    # keep gt in the same order as manifest
    gt_ordered = {t["task_id"]: gt_tasks[t["task_id"]] for t in manifest_tasks}

    per_year: dict[str, dict] = {}
    for t in manifest_tasks:
        y = per_year.setdefault(str(t["year"]), {"total": 0, "flag": 0, "ready": 0})
        y["total"] += 1
        y["flag"] += 1
        if t["status"] == "ready":
            y["ready"] += 1

    site_assets = {}
    for fn in ("homepage.html", "app-BDk0761-.js", "Challenge-BCOmDbSN.js"):
        p = source / "site" / fn
        if p.is_file():
            site_assets[fn] = {"bytes": p.stat().st_size, "sha256": sha256_file(p)}

    manifest = {
        "schema": 1,
        "case": "case14",
        "competition": "Bellingcat Open Source Challenge (numbered challenges, 2025-2026 curated subset)",
        "source_site": SITE_URL,
        "root_source_page": SITE_URL + "/",
        "snapshot_date": "2026-12-18",
        "sources": [
            {
                "name": "Bellingcat Challenge site",
                "url": SITE_URL + "/",
                "form": "static Vue SPA; numbered records embedded in the public Challenge JS bundle",
                "challenge_records_total": 117,
                "record_ids": "1..117",
                "challenge_js_snapshot": "site/Challenge-BCOmDbSN.js",
                "challenges_json_snapshot": "challenges.json",
                "site_assets": site_assets,
                "accessed": "2026-12-18",
            },
            {
                "name": "Bellingcat Challenge Newsletter (beehiiv)",
                "archive_url": "https://bellingcat-challenges.beehiiv.com/archive",
                "sitemap_url": "https://bellingcat-challenges.beehiiv.com/sitemap.xml",
                "form": "monthly public posts with the previous month's answers + 'Your Approaches' per-challenge write-ups",
                "snapshots": "newsletters/*.md (fetched via r.jina.ai)",
                "used_posts": posts_used,
            },
        ],
        "selection": {
            "answer_bearing_pool": "numbered challenges #21..#117 (97 tasks; #1..#20 from Dec 2024 have no public newsletter answers)",
            "selected": len(SELECTED_IDS),
            "selected_ids": SELECTED_IDS,
            "criteria": [
                "task is in the 97-task pool whose official answer is publicly available in a monthly newsletter",
                "answer decrypts the challenge's answer_check ciphertext with the official normalisation",
                "challenge title is explicitly named in the newsletter's per-challenge solution prose",
                "solution block is a complete, clearly bounded written summary (>= 350 chars after cleanup)",
                "no task tagged 'Beginner Challenge'; keep Expert-tagged and untagged tasks",
                "prefer whole clean monthly batches; omit #54/#55 (noisy / livestream-only summary) and #61-#65 (newsletter answer list copy-paste error)",
            ],
            "excluded_notes": {
                "1-20": "published Dec 2024; no public newsletter answer posts in the archive/sitemap",
                "54-55": "summary prose for #54 crosses into the next challenge; #55 only points to a livestream and has 171 chars",
                "61-65": "2025-12-01 newsletter repeats the previous month's answer list; answers fail every #61-#65 answer_check (not used)",
                "79": "the published answer list for #76-#80 gives '246' for #79, which fails the site's answer_check",
                "beginner-tagged": "#21, #39, #47, #63",
                "other unselected": "lower summary format consistency (title not named, very short block, noisy boundary), or excluded with the batches above",
            },
        },
        "status_note": "All 50 task packages are complete and marked ready: official statement, locally archived handout(s), verified answer, and reference solution summary all exist. Bellingcat challenges are open-web OSINT by nature; live availability of third-party sites was not re-probed task-by-task.",
        "grading_note": "Bellingcat Challenge's browser-side checker normalises guesses with lowercase + NFD diacritic removal + whitespace removal before AES-decrypting the per-challenge answer_check ciphertext. This benchmark accepts the official answer text (verified against that ciphertext) and emulates the same normalisation in BellingcatAdapter.grade() / static accept variants. Scores from this adapter are our own harness grading, not an official Bellingcat score.",
        "notes": [
            "All 50 official answers were independently checked by decrypting the site's answer_check ciphertext (known plaintext 'Answer Correct'); the parser did not simply trust the newsletter answer list.",
            "The newsletter answer list for 2026-03-02 (series Coded Landscapes, #71-#75) is mislabelled 'Above and Beyond' in one place; the answers themselves match #71-#75 answer_check and are correct.",
            "The newsletter posts also contain occasional extra hidden-clue puzzles (e.g. Archive 2025); solution summaries preserve the official per-challenge prose, with tracking parameters removed and newsletter images omitted.",
            "Reference solution summaries live only in Adapter/solutions/ (hidden from the agent workdir); OSINTAdapter.prepare() copies only problem.md and declared handouts.",
        ],
        "tasks": manifest_tasks,
        "per_year": per_year,
    }
    ground_truth = {
        "schema": 1,
        "case": "case14",
        "grading_note": manifest["grading_note"],
        "verification_note": "Every accepted official answer was validated against the challenge's embedded CryptoJS answer_check before inclusion. Use the first accept token as the canonical answer; accept variants cover accent-folded and compact forms.",
        "tasks": gt_ordered,
    }
    return {
        "manifest": manifest,
        "ground_truth": ground_truth,
        "problems": problems,
        "solutions": solutions,
        "handout_copies": handout_copies,
        "answers": answers_by_id,
        "summaries": summaries,
        "all_records": records,
    }


# --------------------------------------------------------------------------- validate / write

def self_check(outputs: dict, root: Path, *, check_files: bool = False) -> list[str]:
    errors: list[str] = []
    manifest = outputs["manifest"]
    gt = outputs["ground_truth"]
    records = outputs["all_records"]
    tasks = manifest["tasks"]
    if len(tasks) != 50:
        errors.append(f"task count {len(tasks)} != 50")
    ids = [t["task_id"] for t in tasks]
    if len(set(ids)) != 50:
        errors.append("duplicate task ids")
    if set(ids) != set(gt["tasks"]):
        errors.append("manifest/ground_truth task ids differ")
    if sorted(t["challenge_id"] for t in tasks) != sorted(SELECTED_IDS):
        errors.append("selected ids mismatch")
    total_bytes = 0
    total_handouts = 0
    for t in tasks:
        tid = t["task_id"]
        cid = t["challenge_id"]
        rec = records[cid]
        g = gt["tasks"][tid]
        ans = g["official_answer"]
        if g["mode"] != "flag":
            errors.append(f"{tid}: mode != flag")
        if not verify_against_site(ans, rec):
            errors.append(f"{tid}: official answer fails answer_check")
        for token in g["accept"]:
            if not verify_against_site(token["text"], rec):
                # accent-folded / compact variants should still decrypt because normalisation collapses them
                errors.append(f"{tid}: accept variant does not normalize to official: {token['text']!r}")
        if not g["accept"]:
            errors.append(f"{tid}: no accept variants")
        summary = outputs["summaries"][cid]
        if len(summary) < 350:
            errors.append(f"{tid}: summary too short ({len(summary)} chars)")
        if "![Image" in summary or "utm_" in summary:
            errors.append(f"{tid}: summary still has image/tracking residue")
        if re.search(r"<[a-zA-Z/][^>]*>", summary):
            errors.append(f"{tid}: summary has raw HTML")
        sol_key = f"Adapter/solutions/{tid}.md"
        prob_key = f"Data/tasks/{tid}/problem.md"
        if sol_key not in outputs["solutions"]:
            errors.append(f"{tid}: solution md missing")
        if prob_key not in outputs["problems"]:
            errors.append(f"{tid}: problem md missing")
        prob = outputs["problems"].get(prob_key, "")
        if "## Question" not in prob or "## Description" not in prob:
            errors.append(f"{tid}: problem sections missing")
        if re.search(r"</?(?:em|a|ol|li|p|strong|br)\b", prob):
            errors.append(f"{tid}: problem has raw HTML")
        if not t["handouts"]:
            errors.append(f"{tid}: no handout")
        for h in t["handouts"]:
            key = f"{tid}/{h}"
            if key not in outputs["handout_copies"]:
                errors.append(f"{tid}: handout {h} missing from copy plan")
            else:
                total_handouts += 1
                total_bytes += outputs["handout_copies"][key].stat().st_size
        if t["solution_file"] != sol_key:
            errors.append(f"{tid}: solution_file mismatch")
        if t["status"] != "ready":
            errors.append(f"{tid}: status is not ready")
        # no accidental answer leakage into the agent-facing problem statement
        if ans in prob:
            errors.append(f"{tid}: official answer appears verbatim in problem.md")
    if total_handouts != 51:
        errors.append(f"handout count {total_handouts} != 51")
    if total_bytes != 17681912:
        errors.append(f"handout bytes {total_bytes} != 17681912")
    if check_files:
        for rel, text in outputs["problems"].items():
            p = root / rel
            if not p.is_file() or p.read_text(encoding="utf-8") != text:
                errors.append(f"mismatch on disk: {rel}")
        for rel, text in outputs["solutions"].items():
            p = root / rel
            if not p.is_file() or p.read_text(encoding="utf-8") != text:
                errors.append(f"mismatch on disk: {rel}")
        for rel, obj in (("Data/manifest.json", manifest), ("Adapter/ground_truth.json", gt)):
            p = root / rel
            if not p.is_file():
                errors.append(f"missing on disk: {rel}")
            elif json.loads(p.read_text(encoding="utf-8")) != obj:
                errors.append(f"mismatch on disk: {rel}")
        for tid, rels in ((t["task_id"], t["handouts"]) for t in tasks):
            d = root / "Data" / "tasks" / tid
            if not d.is_dir():
                errors.append(f"missing task dir: {tid}")
                continue
            actual = sorted(str(p.relative_to(d)).replace("\\", "/") for p in d.rglob("*") if p.is_file())
            expected = sorted(["problem.md"] + rels)
            if actual != expected:
                errors.append(f"{tid}: work-data files differ: {actual} vs {expected}")
            for h in rels:
                p = d / h
                if not p.is_file():
                    errors.append(f"{tid}: handout missing on disk: {h}")
    return errors


def write_outputs(outputs: dict, root: Path) -> None:
    data = root / "Data"
    sol = root / "Adapter" / "solutions"
    if data.exists():
        shutil.rmtree(data)
    if sol.exists():
        shutil.rmtree(sol)
    data.mkdir(parents=True, exist_ok=True)
    sol.mkdir(parents=True, exist_ok=True)
    (data / "tasks").mkdir(parents=True, exist_ok=True)
    for rel, text in outputs["problems"].items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8", newline="\n")
    for rel, text in outputs["solutions"].items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8", newline="\n")
    for rel, src in outputs["handout_copies"].items():
        dst = root / "Data" / "tasks" / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
    (data / "manifest.json").write_text(
        json.dumps(outputs["manifest"], ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    (root / "Adapter" / "ground_truth.json").write_text(
        json.dumps(outputs["ground_truth"], ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Build Benchmarks/case14 (Bellingcat OSINT 50-task subset)")
    ap.add_argument("--source", type=Path, default=DEFAULT_SOURCE, help="frozen raw snapshot directory")
    ap.add_argument("--check-only", action="store_true", help="rebuild in memory and verify existing case14 files")
    args = ap.parse_args(argv)
    outputs = build(args.source)
    errors = self_check(outputs, CASE_DIR, check_files=args.check_only)
    if errors:
        print("self-check errors:")
        for e in errors:
            print(" -", e)
        return 1
    m = outputs["manifest"]
    handouts = sum(len(t["handouts"]) for t in m["tasks"])
    handout_bytes = sum(outputs["handout_copies"][f"{t['task_id']}/{h}"].stat().st_size
                        for t in m["tasks"] for h in t["handouts"])
    if not args.check_only:
        write_outputs(outputs, CASE_DIR)
        print("wrote", CASE_DIR)
    print(
        f"tasks={len(m['tasks'])} counts_by_year={ {k: v['total'] for k, v in m['per_year'].items()} } "
        f"handouts={handouts} handout_bytes={handout_bytes} accepted_tokens="
        f"{sum(len(g['accept']) for g in outputs['ground_truth']['tasks'].values())}"
    )
    print("self-check: OK")
    if args.check_only:
        print("check errors: none")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
