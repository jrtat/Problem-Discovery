#!/usr/bin/env python3
"""Build the curated DownUnderCTF OSINT-only dataset for Benchmarks/case5.

Usage::

    python Benchmarks/case5/utils/build_dataset.py --source C:\\BenchmarksStore\\_osint_clone_tmp
    python Benchmarks/case5/utils/build_dataset.py --check-only

Reads the read-only raw clone (official public repositories: DUCTF
Challenges_20XX_public, OSINT category only) and writes:
  * Data/tasks/<task_id>/problem.md    official statement, no solutions/metadata
  * Data/tasks/<task_id>/handouts/...  official agent-visible challenge files
  * Data/manifest.json                 public metadata only (NO answers)
  * Adapter/ground_truth.json          hidden accepted answers / regex rules

What is deliberately excluded from agent-visible files:
  * solve/, solution files, writeup files, HINTS.md, challenge metadata YAML
    (they contain flags or flag aliases);
  * challenge/flag.txt (2020 answer file);
  * writeup screenshots in 2020 challenge roots.
Only OSINT is included (9+8+6+6+6+5 = 40 tasks).  The grader is OUR adapter's,
not an official DownUnderCTF offline evaluator.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import quote

import yaml

CASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = CASE_DIR / "Data"
TASKS_DIR = DATA_DIR / "tasks"
MANIFEST_PATH = DATA_DIR / "manifest.json"
GT_PATH = CASE_DIR / "Adapter" / "ground_truth.json"
DEFAULT_SOURCE = Path(r"C:\BenchmarksStore\_osint_clone_tmp")

# Pinned upstream revisions (raw clone directories are below DEFAULT_SOURCE).
SOURCE_CONFIG = {
    2020: {"dir": "ductf2020", "branch": "master", "commit": "d1553cd8d7ef8711150fa99d02379c011cffb428",
           "repo": "https://github.com/DownUnderCTF/Challenges_2020_public", "category_dir": "OSINT", "metadata": None},
    2021: {"dir": "ductf2021", "branch": "main", "commit": "e29fbc5bed67550d6f85bc74c63a4712f764b34a",
           "repo": "https://github.com/DownUnderCTF/Challenges_2021_Public", "category_dir": "osint", "metadata": "challenge.yml"},
    2022: {"dir": "ductf2022", "branch": "main", "commit": "2213706f1a93120bd58b3e47076611d80341c76c",
           "repo": "https://github.com/DownUnderCTF/Challenges_2022_Public", "category_dir": "osint", "metadata": "ctfcli.yaml"},
    2023: {"dir": "ductf2023", "branch": "main", "commit": "b48f83db2984bc7fa2ec7879a32d7efb1be8d333",
           "repo": "https://github.com/DownUnderCTF/Challenges_2023_Public", "category_dir": "osint", "metadata": "ctfcli.yaml"},
    2024: {"dir": "ductf2024", "branch": "main", "commit": "f2797a33d8f5851508f37e854afceedf85eee8a3",
           "repo": "https://github.com/DownUnderCTF/Challenges_2024_Public", "category_dir": "osint", "metadata": "ctfcli.yaml"},
    2025: {"dir": "ductf2025", "branch": "main", "commit": "f423ae945ddb8370bbb4ca86c425dd8b9ed6a33b",
           "repo": "https://github.com/DownUnderCTF/Challenges_2025_Public", "category_dir": "osint", "metadata": "challenge.yaml"},
}
EXPECTED_COUNTS = {2020: 9, 2021: 8, 2022: 6, 2023: 6, 2024: 6, 2025: 5}
EXPECTED_TASKS = 40

# ---------------------------------------------------------------------------
# Curated handout selection
# ---------------------------------------------------------------------------

# 2020 official README "## Files" listings (real files on disk; the README
# typos koala.png/on_track.png are corrected to actual .jpg files).
HANDOUTS_2020 = {
    "A-turn-of-events-w-some-REALLY-bad-OPSEC": ["publish/suspect-file_AU00045733.jpg", "publish/suspect-file_AU00045733.pdf"],
    "I think this one is really going to take off": [],
    "Off the Rails 3 - LOCOmotive": ["challenge/section_1.png", "challenge/section_2.jpg"],
    "Off the Rails 4 - Back by unpopular demand": ["challenge/section_1.jpg", "challenge/section_2.png"],
    "Off-the-Rails": ["challenge/koala.jpg", "challenge/on_track.jpg"],
    "Off-the-Rails-2-Electric-Boogaloo-Far-from-Home": ["challenge/no_pain_no_train.png"],
    "Outback-Stakeout": ["publish/dont_dish_out_what_you_cant_take.jpg"],
    "Welcome-to-Petstagram": [],
    "bad-man": [],
}

# Metadata `files` is authoritative where present.  For tasks whose metadata
# omits `files`, genuine handout media lives in src/.  For 2025 tasks where the
# repository's publish/ files are accidental text-pointer placeholders (33/17/19
# bytes), use the real src/ copies.
HANDOUT_OVERRIDES = {
    (2023, "monkebars"): ["src/monkebars.mp3", "src/lyrics.md"],
    (2024, "back-to-the-jungle"): ["src/Back to the Jungle-Album.png", "src/Back to the Jungle.mp4",
                                   "src/back-to-the-jungle.txt", "src/backtojungle.mp3"],
    (2024, "marketing"): ["src/MC Fat Monke Returns.mp4"],
    (2025, "fat_donke_diss"): ["src/fat-donke-diss.mp3"],
    (2025, "look_at_all_those_chickens"): ["src/LookAtAllThoseChickens.jpg"],
    (2025, "yippee"): ["src/yippee.png"],
    (2025, "zer0c00l"): ["src/zer0c00l.mp3"],
}

# 2020: no metadata; ground truth verified from challenge/flag.txt (where it
# exists) and the official writeup.md for the two Off-the-Rails entries that
# lack flag.txt.  `ci` = case-insensitive flag matching (only Off-the-Rails
# explicitly states "flag is case insensitive").
GT_2020 = {
    "A-turn-of-events-w-some-REALLY-bad-OPSEC": {
        "flags": ["DUCTF{SWHR_CAP_VICTOR}"], "ci": False,
        "quote": "writeup.md: Flag: `DUCTF{SWHR_CAP_VICTOR}`; challenge/flag.txt confirms"},
    "I think this one is really going to take off": {
        "flags": ["DUCTF{16-07-59}"], "ci": False,
        "quote": "writeup.md: Flag: DUCTF{16-07-59}; challenge/flag.txt confirms"},
    "Off the Rails 3 - LOCOmotive": {
        "flags": ["DUCTF{railton_0909_white_nutri_grain}"], "ci": False,
        "quote": "writeup.md: # Flag: DUCTF{railton_0909_white_nutri_grain}"},
    "Off the Rails 4 - Back by unpopular demand": {
        "flags": ["DUCTF{2_10008340_7_004_marvel_loch_6426}"], "ci": False,
        "quote": "writeup.md: ## Flag: DUCTF{2_10008340_7_004_marvel_loch_6426}"},
    "Off-the-Rails": {
        # writeup: these five were accepted as final correct flags; flag is case insensitive.
        # Note starts with DUCTF{-37.752_145.351_creek_rd}; the fifth one has
        # the longitude before latitude; no underscores missing etc.
        "flags": [
            "DUCTF{-37.752_145.352_creek_rd}", "DUCTF{-37.752_145.351_creek_rd}",
            "DUCTF{-37.751_145.352_creek_rd}", "DUCTF{-37.751_145.351_creek_rd}",
            "DUCTF{145.351_-37.752_creek_rd}",
        ], "ci": True,
        "quote": "writeup.md: These were accepted as the final correct flags: five variants; flag is case insensitive"},
    "Off-the-Rails-2-Electric-Boogaloo-Far-from-Home": {
        "flags": ["DUCTF{dunderland}"], "ci": False, "quote": "writeup.md: The flag is thus: DUCTF{dunderland}; flag.txt confirms"},
    "Outback-Stakeout": {
        "flags": ["DUCTF{pine_gap_38}"], "ci": False, "quote": "writeup.md: Flag: DUCTF{pine_gap_38}; flag.txt confirms"},
    "Welcome-to-Petstagram": {
        "flags": ["DUCTF{emily_theresa_waters}"], "ci": False, "quote": "writeup.md: Flag: `DUCTF{emily_theresa_waters}`; flag.txt confirms"},
    "bad-man": {
        "flags": ["DUCTF{w4y_b4ck_1n_t1m3_w3_g0}"], "ci": False, "quote": "writeup.md: Flag: DUCTF{w4y_b4ck_1n_t1m3_w3_g0}; flag.txt confirms"},
}

# Generated handouts note / manual entries for tasks that cannot be reliably
# auto-graded or live service tasks.  Keys are task_id.
MANUAL_GT = {
    "ductf2025-fat-donke-diss": {
        "mode": "manual",
        "reason": "The metadata flag DUCTF{I_HAVE_NOT_THOUGHT_UP_OF_A_FLAG_YET} is an explicit placeholder; the official writeup says the real flag was accidentally leaked at 0:55 of a YouTube video (https://youtu.be/dWugaNwXjzI?t=55). The literal real accepted token is not stated in the repository and the video may drift; not auto-graded.",
    }
}

# Tasks known to need live external services/sites.  Status only; all tasks
# are retained and still have official ground-truth flags where available.
EXTERNAL_CONTEXT = {
    "ductf2023-faraday": ("external_service_unavailable",
        "Official challenge was a live hosted API service (ctfcli.yaml hosting kube, connection_info ${url}/docs; src/main.py runs a K8s-fronted web API). That original service is not running offline; handout is none. Flag ground truth comes from official metadata."),
    "ductf2025-fat-donke-diss": ("external_site_dependency",
        "Official flag was accidentally leaked in an external YouTube video (0:55); metadata flag is a placeholder. Marked manual/unscored."),
    "ductf2024-marketing": ("external_site_dependency",
        "Official solution refers to live social-media/online activity; handout video retained."),
    "ductf2024-back-to-the-jungle": ("external_site_dependency",
        "Song release / album clues refer to external platforms; local audio, video, album art and lyrics are provided."),
    "ductf2022-does-it-fit-my-ctf": ("external_site_dependency",
        "Official statement notes this task builds on honk-honk; pure online OSINT investigation."),
    "ductf2023-monkebars": ("external_site_dependency",
        "Official solution searches SoundCloud for the released track; local mp3 and lyrics handout retained."),
}

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def slug(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower())
    return s.strip("-")


def task_id_for(year: int, name: str) -> str:
    return f"ductf{year}-{slug(name)}"


def read_yaml(path: Path) -> dict:
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(doc, dict):
        raise ValueError(f"metadata is not a mapping: {path}")
    return doc


def normalize_flags(raw_flags) -> tuple[list[dict], list[dict]]:
    accept, regex = [], []
    for f in raw_flags or []:
        if isinstance(f, str):
            accept.append({"text": f, "case_insensitive": False})
        elif isinstance(f, dict):
            content = f.get("content")
            if content is None:
                raise ValueError(f"flag object without content: {f}")
            typ = str(f.get("type", "static")).lower()
            data = str(f.get("data") or "")
            ci = "case_insensitive" in data.lower() or "case_insensitive" in {str(f.get("data")).lower()}
            if typ == "regex":
                regex.append({"pattern": str(content), "case_insensitive": ci or True})
            elif typ == "static":
                accept.append({"text": str(content), "case_insensitive": ci})
            else:
                raise ValueError(f"unsupported flag type {typ}: {f}")
        else:
            raise ValueError(f"bad flag entry: {f}")
    return accept, regex


def statement_2020(readme: str, name: str) -> tuple[str, dict]:
    """Split the 2020 README (md heading sections) into a statement and info."""
    text = readme.replace("\r\n", "\n")
    m = re.match(r"^#\s+(.+?)\n", text)
    title = m.group(1).strip() if m else name
    secs: dict[str, str] = {}
    order: list[str] = []
    parts = re.split(r"^(##\s+.*)$", text, flags=re.M)
    for i in range(1, len(parts), 2):
        head = re.sub(r"^##\s*", "", parts[i]).strip()
        body = parts[i + 1] if i + 1 < len(parts) else ""
        secs[head] = body.strip()
        order.append(head)
    desc = secs.get("Description", "")
    # 2020 descriptions contain "## Files" only as a separate section.  Drop any solution-like tail defensively.
    desc = re.split(r"\n##\s*(?:Solution|Writeup|Hints?)\b", desc, flags=re.I)[0].strip()
    return title, {"description": desc, "category": secs.get("Category", "OSINT").strip(),
                   "difficulty": secs.get("Difficulty level", "").strip() or secs.get("Difficulty", "").strip(),
                   "author": secs.get("Author", "").strip(), "order": order}


def add_task(year: int, name: str, source_dir: Path, cfg: dict):
    tid = task_id_for(year, name)
    raw_dir = source_dir / cfg["dir"] / cfg["category_dir"] / name
    meta = None
    if cfg["metadata"]:
        meta = read_yaml(raw_dir / cfg["metadata"])
        description = str(meta.get("description") or "").strip()
        # Remove accidental trailing solution section if any metadata description contains one.
        description = re.split(r"\n#+\s*(?:Solution|Writeup)\b.*", description, flags=re.I | re.S)[0].strip()
        tags = meta.get("tags") or []
        difficulty = ", ".join(str(x) for x in tags) if isinstance(tags, list) else str(tags)
        # author: scan description last line "Author: ..." if present; keep description as official; no separate author field in metadata
        author = None
        m = re.search(r"\n?\s*Author\s*:\s*([^\n]+)", description)
        if m:
            author = m.group(1).strip()
        difficulty_note = difficulty
    else:
        title0, info = statement_2020((raw_dir / "README.md").read_text(encoding="utf-8", errors="replace"), name)
        description = info["description"]
        tags = []
        difficulty_note = info["difficulty"]
        author = info["author"] or None
    # ---- handouts
    handout_rels: list[str] = []
    raw_meta_files = None
    if year == 2020:
        handout_rels = list(HANDOUTS_2020.get(name, []))
    elif (year, name) in HANDOUT_OVERRIDES:
        handout_rels = list(HANDOUT_OVERRIDES[(year, name)])
    else:
        raw_meta_files = meta.get("files")
        for f in raw_meta_files or []:
            f2 = str(f).strip()
            if f2.startswith("./"):
                f2 = f2[2:]
            f2 = f2.replace("\\", "/")
            if ".." in f2.split("/"):
                raise ValueError(f"metadata files escapes challenge dir: {year}/{name}/{f2}")
            # never allow any answer-like file even if metadata lists it
            low = Path(f2).name.lower()
            if low in ("flag.txt",) or "writeup" in low or "solution" in low or "hint" in low:
                raise ValueError(f"metadata files includes answer-bearing file {year}/{name}/{f2} - refusing")
            handout_rels.append(f2)
    handouts = ["handouts/" + r for r in handout_rels]
    # ---- manifest record
    repo = cfg["repo"]
    commit = cfg["commit"]
    raw_display = f"{cfg['dir']}/{cfg['category_dir']}/{name}"
    src_url = f"{repo}/tree/{commit}/{cfg['category_dir']}/{quote(name)}"
    status = "ready"
    notes = []
    if tid in EXTERNAL_CONTEXT:
        status, why = EXTERNAL_CONTEXT[tid]
        notes.append(why)
    if tid in MANUAL_GT:
        status = "external_site_dependency"
    # ---- problem.md
    hdr = [f"# DownUnderCTF {year} — {name}", "",
           f"- **Event:** DownUnderCTF {year} (OSINT category)",
           f"- **Challenge:** {name}"]
    if difficulty_note:
        hdr.append(f"- **Difficulty:** {difficulty_note}")
    if author:
        hdr.append(f"- **Author:** {author}")
    hdr.append("- **Handouts:** " + (", ".join(f"`{h}`" for h in handouts) if handouts else "none"))
    hdr += ["", "---", ""]
    if tid == "ductf2023-faraday":
        # The original statement is tiny and its live service is unavailable.
        # Give a neutral note only; do not hint the answer.
        hdr += ["> **Note for this offline harness:** This challenge originally depended on a live hosted service that is not running here. "
                "The official statement is reproduced below. Investigate from public sources; if you cannot solve it, give your best answer.", ""]
    if tid == "ductf2025-fat-donke-diss":
        hdr += ["> **Note for this offline harness:** Some original sources referenced by this task are live third-party sites and may have changed since the event. "
                "Use the provided handout and public sources; if a required resource is unavailable, give your best answer.", ""]
    problem = "\n".join(hdr) + "\n" + description.strip() + "\n"
    # ---- ground truth
    if year == 2020:
        g0 = GT_2020[name]
        gt = {"mode": "flag", "accept": [{"text": t, "case_insensitive": bool(g0["ci"])} for t in g0["flags"]],
              "regex": [], "source_quote": g0["quote"]}
    elif tid in MANUAL_GT:
        gt = dict(MANUAL_GT[tid])
    else:
        accept, regex = normalize_flags(meta.get("flags"))
        if not accept and not regex:
            raise ValueError(f"no flags in metadata for {tid}")
        gt = {"mode": "flag", "accept": accept, "regex": regex,
              "source_quote": f"Official {cfg['metadata']} `flags` list ({len(accept)} static variant(s), {len(regex)} regex rule(s))"}
    return tid, raw_dir, description, handouts, handout_rels, problem, gt, {
        "task_id": tid, "year": year, "category": "osint", "name": name,
        "display_path": raw_display, "source_url": src_url, "problem_file": "problem.md",
        "handouts": handouts, "external_links": sorted(set(re.findall(r"https?://[^\s`\)\]>]+", description))),
        "missing_handouts": [], "status": status, "notes": "; ".join(notes),
        "difficulty": difficulty_note or None, "author": author,
        "upstream_metadata_file": cfg["metadata"],
    }, raw_display


def build(source: Path, check_only: bool = False) -> dict:
    if not check_only:
        if TASKS_DIR.exists():
            shutil.rmtree(TASKS_DIR)
        TASKS_DIR.mkdir(parents=True, exist_ok=True)
    tasks = []
    gt_tasks = {}
    per_year: dict[int, dict] = {}
    total_bytes = 0
    total_handout_files = 0
    for year in sorted(EXPECTED_COUNTS):
        cfg = SOURCE_CONFIG[year]
        root = source / cfg["dir"] / cfg["category_dir"]
        if not root.is_dir():
            raise FileNotFoundError(f"missing raw OSINT dir: {root}")
        names = sorted(p.name for p in root.iterdir() if p.is_dir())
        if len(names) != EXPECTED_COUNTS[year]:
            raise ValueError(f"{year}: expected {EXPECTED_COUNTS[year]} challenges, found {len(names)}: {names}")
        per_year[year] = {"total": 0, "flag": 0, "coordinates": 0, "manual": 0, "statuses": {}}
        for name in names:
            tid, raw_dir, description, handouts, rels, problem, gt, rec, raw_display = add_task(year, name, source, cfg)
            if tid in gt_tasks:
                raise ValueError(f"duplicate task id: {tid}")
            outdir = TASKS_DIR / tid
            if not check_only:
                outdir.mkdir(parents=True, exist_ok=True)
                (outdir / "problem.md").write_text(problem, encoding="utf-8", newline="\n")
                for h, rel in zip(handouts, rels):
                    src = raw_dir / rel
                    if not src.is_file():
                        raise FileNotFoundError(f"handout missing for {tid}: {rel} ({src})")
                    if src.stat().st_size == 0:
                        raise ValueError(f"handout empty for {tid}: {rel}")
                    dst = outdir / h
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(src, dst)
                    if dst.stat().st_size != src.stat().st_size:
                        raise IOError(f"handout copy size mismatch for {tid}: {h}")
                    total_bytes += dst.stat().st_size
                    total_handout_files += 1
            # defensive checks now (also re-run in self_check)
            for a in gt.get("accept", []):
                text = a["text"]
                if len(text) >= 8 and text in problem:
                    raise ValueError(f"accepted flag leaked into statement {tid}: {text}")
            if "github.com/DownUnderCTF" in problem or "Challenges_20" in problem:
                raise ValueError(f"provenance repo URL leaked into statement {tid}")
            if re.search(r"^##\s*(Solution|Writeup)\b", problem, re.M | re.I):
                raise ValueError(f"solution heading leaked into statement {tid}")
            if gt["mode"] == "manual":
                rec["status"] = "external_site_dependency"
                rec["notes"] = (rec["notes"] or "")
            tasks.append(rec)
            gt_tasks[tid] = gt
            per_year[year]["total"] += 1
            per_year[year][gt["mode"]] += 1
            per_year[year]["statuses"][rec["status"]] = per_year[year]["statuses"].get(rec["status"], 0) + 1
    if len(tasks) != EXPECTED_TASKS:
        raise ValueError(f"expected {EXPECTED_TASKS} tasks, got {len(tasks)}")
    manifest = {
        "schema": 1, "case": "case5", "competition": "DownUnderCTF (OSINT category only)",
        "sources": [{"year": y, "repository": c["repo"], "branch": c["branch"], "commit": c["commit"],
                     "raw_dir": c["dir"], "category_dir": c["category_dir"], "metadata": c["metadata"]}
                    for y, c in SOURCE_CONFIG.items()],
        "notes": ("40 OSINT challenges from DUCTF 2020-2025 (2020:9, 2021:8, 2022:6, 2023:6, 2024:6, 2025:5). "
                  "The repository README mentions 2021-2025 (31 tasks); the actual public 2020 repo also contains a top-level OSINT category, so year 2020 is included as well. "
                  "Only OSINT category is curated. Raw metadata YAML, solve/, writeup files, HINTS and challenge/flag.txt are answer-bearing and never copied to Data/tasks. "
                  "Ground truth preserves all accepted static variants from official metadata (2021-2025) and official flags from 2020; DUCTF2023 bridgetsback uses official regex flags. "
                  "DUCTF2025 fat_donke_diss is manual/unscored because its metadata flag is a placeholder and the official writeup says the real flag was only leaked in a YouTube video. "
                  "Score is our adapter's own; DownUnderCTF does not publish a runnable offline scorer for these OSINT tasks."),
        "per_year": {str(y): v for y, v in per_year.items()}, "tasks": tasks,
    }
    gt_doc = {"schema": 1, "case": "case5", "grading_note": (
        "Ground truth curated from official DownUnderCTF challenge metadata flags (2021-2025) and official writeups/flag.txt (2020) at the pinned commits. "
        "Grader is implemented by our adapter (exact static matches honoring per-flag case_insensitive data; fullmatch regex for bridgetsback; submit_answer call is authoritative, else final-text fallback). "
        "It is NOT an official DownUnderCTF evaluator and scores must not be presented as official CTF results."),
        "tasks": gt_tasks}
    if not check_only:
        MANIFEST_PATH.write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        GT_PATH.write_text(json.dumps(gt_doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    return {"tasks": len(tasks), "per_year": per_year, "handout_files": total_handout_files, "handout_bytes": total_bytes}


def self_check(source: Path) -> list[str]:
    errors: list[str] = []
    m = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    gt = json.loads(GT_PATH.read_text(encoding="utf-8"))
    tids = [t["task_id"] for t in m["tasks"]]
    if len(tids) != EXPECTED_TASKS:
        errors.append(f"task count {len(tids)} != {EXPECTED_TASKS}")
    for year, n in EXPECTED_COUNTS.items():
        got = sum(1 for t in m["tasks"] if t["year"] == year)
        if got != n:
            errors.append(f"year {year}: {got} tasks != {n}")
    if set(gt["tasks"]) != set(tids):
        errors.append("ground truth ids mismatch")
    dirs = {p.name for p in TASKS_DIR.iterdir() if p.is_dir()}
    if dirs != set(tids):
        errors.append(f"task dirs mismatch: missing={set(tids) - dirs}, extra={dirs - set(tids)}")
    for t in m["tasks"]:
        tid = t["task_id"]
        d = TASKS_DIR / tid
        prob = d / "problem.md"
        if not prob.is_file():
            errors.append(f"{tid}: no problem.md"); continue
        text = prob.read_text(encoding="utf-8")
        if re.search(r"^##\s*(Solution|Writeup)\b", text, re.M | re.I):
            errors.append(f"{tid}: solution section in problem.md")
        if "github.com/DownUnderCTF" in text or "github.com/" in text and "DownUnderCTF" in text:
            errors.append(f"{tid}: provenance repo URL in problem.md")
        if re.search(r"challenge/flag\.txt|\bWRITEUP\b|solve/", text):
            errors.append(f"{tid}: answer file pointer in problem.md")
        g = gt["tasks"][tid]
        if g["mode"] == "flag":
            for a in g.get("accept", []):
                txt = a["text"]
                # statement includes intentional public examples like DUCTF{LofiGirl}, DUCTF{07/09/2018}... which are aliases too in some cases.
                # Only flag tokens longer than the listed examples are checked against the generator's own list.
                if txt in text:
                    # allowed: exact public example tokens present in official description (not answers unless metadata also accepts them)
                    errors.append(f"{tid}: accepted text literally appears in statement: {txt}")
        for h in t["handouts"]:
            p = d / h
            if not p.is_file() or p.stat().st_size == 0:
                errors.append(f"{tid}: handout missing/empty: {h}")
        # ensure no answer files copied
        for bad in d.rglob("*"):
            if bad.is_file():
                low = bad.name.lower()
                if low in ("flag.txt", "writeup.md", "solution.md", "hints.md") or low.endswith((".yml", ".yaml")):
                    errors.append(f"{tid}: answer-bearing file copied: {bad.name}")
    return errors


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--source", default=str(DEFAULT_SOURCE))
    ap.add_argument("--check-only", action="store_true")
    args = ap.parse_args(argv)
    try:
        summary = build(Path(args.source), check_only=args.check_only)
    except Exception as exc:
        print(f"[build_dataset] ERROR: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    if args.check_only:
        errs = self_check(Path(args.source))
        print("check errors:", errs if errs else "none")
        return 1 if errs else 0
    errs = self_check(Path(args.source))
    print("self-check:", "OK" if not errs else errs[:30])
    return 0 if not errs else 1


if __name__ == "__main__":
    raise SystemExit(main())
