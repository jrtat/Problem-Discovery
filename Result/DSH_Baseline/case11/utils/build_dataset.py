#!/usr/bin/env python3
"""Build the curated UMDCTF OSINT-only dataset for Benchmarks/case11.

Source: the official public repository
``UMD-CSEC/UMDCTF-Public-Challenges`` at commit
``149e2c9425049255a02397c13db6730bb2ecf48d`` (``main``).

Run from anywhere::

    python Benchmarks/case11/utils/build_dataset.py
    python Benchmarks/case11/utils/build_dataset.py --check-only
    python Benchmarks/case11/utils/build_dataset.py --source C:\\BenchmarksStore\\_umdctf_tmp

The source argument is the snapshot root containing ``umdctf/`` (raw files
checked out at the pinned commit) and, when available, ``github_tree_main.json``
(the GitHub tree listing used to verify presence/size and to prove which years
have no OSINT category).

Writes:
  * ``Data/tasks/<task_id>/problem.md`` — clean statement + generated header
  * ``Data/tasks/<task_id>/handouts/...`` — only genuine challenge attachments
  * ``Data/manifest.json`` — public metadata, never answers
  * ``Adapter/ground_truth.json`` — hidden accepted flags and provenance

Only the official OSINT category is curated: 2021, 2022, 2023, 2024 and 2026
(34 official challenges).  2017–2020 and 2025 have no OSINT category at the
pinned commit and contribute zero tasks.  The 2023 category README lists seven
challenges stored in two directories: ``geosint`` (Gone Missing 1–3) and
``tcc`` (TCC 1–4); the builder splits those into seven tasks.

The score produced by the companion adapter is our own and is not an official
UMDCTF result.
"""
from __future__ import annotations

import argparse
import hashlib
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
ADAPTER_DIR = CASE_DIR / "Adapter"
GROUND_TRUTH_PATH = ADAPTER_DIR / "ground_truth.json"

DEFAULT_SOURCE = Path(r"C:\BenchmarksStore\_umdctf_tmp")
REPO = "https://github.com/UMD-CSEC/UMDCTF-Public-Challenges"
COMMIT = "149e2c9425049255a02397c13db6730bb2ecf48d"
RAW_DIRNAME = "umdctf"
TREE_FILENAME = "github_tree_main.json"

YEAR_CATEGORY = {
    2021: "UMDCTF2021/OSINT",
    2022: "UMDCTF2022/osint",
    2023: "UMDCTF2023/osint",
    2024: "UMDCTF2024/osint",
    2026: "UMDCTF2026/osint",
}
ALL_YEARS = list(range(2017, 2027))
NO_OSINT_CATEGORIES = {
    2017: ["Crypto", "Forensics", "Misc", "Reverse Engineering", "Steganography"],
    2018: ["Blast From The Past", "Crypto", "Forensics", "Misc", "Reverse Engineering",
           "Steganography", "Web"],
    2019: ["Cryptography", "Forensics", "Reverse Engineering", "SponsorChallenges",
           "Steganography"],
    2020: ["Crypto", "Exploitation", "Forensics", "Misc", "Reverse Engineering",
           "Steganography", "Web"],
    2025: ["crypto", "misc", "nyt", "ohio", "pwn", "rev", "web"],
}
EXPECTED_COUNTS = {2021: 9, 2022: 8, 2023: 7, 2024: 6, 2026: 4}
EXPECTED_TASKS = 34


# ---------------------------------------------------------------------------
# Curated statuses / notes.  Notes must never contain an accepted flag.
# ---------------------------------------------------------------------------
CURATION = {
    "umdctf2021-card-hunting": {
        "status": "ready",
        "notes": (
            "No handout. General web/maps lookup of a card store beside a herb clinic in "
            "Maryland. The format placeholder is kept in the statement. The unhashed flag is "
            "printed in the official README and hash-verified against its Flag line."
        ),
    },
    "umdctf2021-justin-1": {
        "status": "external_site_dependency",
        "notes": (
            "One intended photo handout (justin.PNG). The official solve follows a persona's "
            "social-media footprint, so specific live accounts/content may have changed. "
            "Plaintext flag comes from public writeups and is verified against the README "
            "SHA-256 hash."
        ),
    },
    "umdctf2021-justin-2": {
        "status": "ready",
        "notes": (
            "One intended photo handout (image.PNG). Reverse-image/geolocation of the pictured "
            "street; public writeups recover the street name. The flag placeholder is kept; "
            "the plaintext flag is verified against the README SHA-256 hash."
        ),
    },
    "umdctf2021-justin-3": {
        "status": "external_service_unavailable",
        "notes": (
            "No handout. dev/ is the Flask wrapper for a live camera feed; it embeds the camera "
            "token and names the camera location, so it is excluded as answer-bearing "
            "infrastructure. The live feed URL in the statement returned HTTP 502 when probed "
            "on 2026-12-18. Plaintext flag verified against the README SHA-256 hash."
        ),
    },
    "umdctf2021-memectf-2-electric-boogaloo": {
        "status": "external_site_dependency",
        "notes": (
            "No handout. The statement is a SHA-256 hex digest; the official solve searches "
            "for it and inspects old UMD-CSEC GitHub repository objects. Depends on that "
            "external repository history. The flag is the README Flag Unhashed line and "
            "matches the README Flag hash."
        ),
    },
    "umdctf2021-nikolai-1": {
        "status": "external_site_dependency",
        "notes": (
            "No handout. The official solve depends on a persona's Twitter account, "
            "OpenStreetMap profile and Wayback Machine snapshots. Plaintext flag recovered "
            "from public writeups and verified against the README SHA-256 hash."
        ),
    },
    "umdctf2021-nikolai-2": {
        "status": "external_site_dependency",
        "notes": (
            "No handout. Follows Nikolai 1's OSM trail and other persona accounts; live page "
            "state may drift. The format example is kept. Plaintext flag verified against the "
            "README SHA-256 hash."
        ),
    },
    "umdctf2021-traveling": {
        "status": "ready",
        "notes": (
            "One intended photo handout (Building.jpg). Street-view/landmark geolocation. The "
            "README Answer line gives the flag unhashed and its SHA-256 matches the README "
            "Flag hash."
        ),
    },
    "umdctf2021-vacation": {
        "status": "ready",
        "notes": (
            "One intended photo handout (cruise_ship.PNG). Locate the Caribbean brewing "
            "company beside the ship. Plaintext flag recovered from a public writeup and "
            "verified against the README SHA-256 hash."
        ),
    },
    "umdctf2022-justina-1": {
        "status": "external_site_dependency",
        "notes": (
            "One intended photo handout (justina.jpg). The hint requires interacting with part "
            "of the original challenge; the official solve follows the Justina/Justin persona "
            "accounts and external services that may have changed. Flag from "
            "author-solve/flag.txt."
        ),
    },
    "umdctf2022-justina-2": {
        "status": "external_site_dependency",
        "notes": (
            "No handout. Explicitly requires completing Justina 1 first and depends on the "
            "same external persona chain. Flag from author-solve/flag.txt."
        ),
    },
    "umdctf2022-justina-3": {
        "status": "external_site_dependency",
        "notes": (
            "No handout. Requires completing Justina 1 first; the flag-format placeholder is "
            "kept in the statement. Flag from author-solve/flag.txt."
        ),
    },
    "umdctf2022-justina-4": {
        "status": "external_site_dependency",
        "notes": (
            "No handout. Finding the online baby registry under the boyfriend's name depends "
            "on live third-party registry/email lookup and the preceding Justina chain. Flag "
            "from author-solve/flag.txt."
        ),
    },
    "umdctf2022-ketchup": {
        "status": "external_site_dependency",
        "notes": (
            "One intended photo handout (ketchup.png). The published author-solve writeup uses "
            "PimEyes face search and Yandex reverse image search; those services may change or "
            "paywall. Flag from author-solve/flag.txt."
        ),
    },
    "umdctf2022-outdoors-1": {
        "status": "external_site_dependency",
        "notes": (
            "No handout. The published author-solve writeup identifies the Twitch account "
            "son_of_hey and says the task may be unsolvable at this point because the flag was "
            "in a random viewer's overlay; stream/account content is live third-party data. "
            "Flag retained from author-solve/flag.txt."
        ),
    },
    "umdctf2022-outdoors-2": {
        "status": "external_site_dependency",
        "notes": (
            "No handout. Depends on the stream found in Outdoors 1 and its moved location; the "
            "format example is kept in the statement. Flag from author-solve/flag.txt."
        ),
    },
    "umdctf2022-unaccounted-for-co-worker": {
        "status": "external_site_dependency",
        "notes": (
            "No handout. Requires historical airline flight and train schedule lookups for "
            "February 24; third-party schedule pages may have changed. Flag from "
            "author-solve/flag.txt."
        ),
    },
    "umdctf2023-gone-missing-1": {
        "status": "external_service_unavailable",
        "notes": (
            "Official OSINT README lists this as a separate challenge (geosint/chall1). The "
            "original geosint web app (gone-missing.chall.lol / osint.golf) was unreachable "
            "when probed on 2026-12-18, and the repository contains only site source with no "
            "panorama tiles or working Google API key. geosint/challs.json holds coordinates "
            "and flags and is excluded. Flag from geosint/README.md and challs.json."
        ),
    },
    "umdctf2023-gone-missing-2": {
        "status": "external_service_unavailable",
            "notes": (
                "Official OSINT README lists this as a separate challenge (geosint/chall2). The "
                "original geosint web app was unreachable when probed on 2026-12-18; the site "
                "source has no local panorama tiles. geosint/challs.json is excluded. Flag from "
                "geosint/README.md and challs.json."
            ),
    },
    "umdctf2023-gone-missing-3": {
        "status": "external_service_unavailable",
        "notes": (
            "Official OSINT README lists this as a separate challenge (geosint/chall3). The "
            "original geosint web app was unreachable when probed on 2026-12-18; no panorama "
            "tiles are in the repository. geosint/challs.json is excluded. Flag from "
            "geosint/README.md and challs.json."
        ),
    },
    "umdctf2023-tcc-1": {
        "status": "external_site_dependency",
        "notes": (
            "No handout. Original tcc.lol site returned HTTP 403 when probed on 2026-12-18; "
            "the official path needs the site's archived Discord invite and the Discord "
            "#general channel. Flag appeared in Discord and is quoted by two public writeups; "
            "it is not stored in the repository. Statement text is the CTFd description "
            "reproduced by public writeups because the repository has no per-task description."
        ),
    },
    "umdctf2023-tcc-2": {
        "status": "external_site_dependency",
        "notes": (
            "No handout. Requires the original secret page and answers gathered from public "
            "records/registry/Discord; tcc/website source is challenge infrastructure and "
            "flag.html contains the answer, so neither is distributed. The official flag in "
            "tcc/website/flag.html matches both public writeups. Statement text reproduced "
            "from public writeups; CTFd description is not in the repository."
        ),
    },
    "umdctf2023-tcc-3": {
        "status": "external_site_dependency",
        "notes": (
            "No handout. Official path uses a guessed member email, an out-of-office "
            "auto-reply, a phone voicemail and a Google Drive recording; those live services "
            "are not in the dataset. Flag from two independent public writeups. Statement "
            "text reproduced from public writeups; CTFd description is not in the repository."
        ),
    },
    "umdctf2023-tcc-4": {
        "status": "external_site_dependency",
        "notes": (
            "No handout. Official path uses a persona's Twitter account and a Pastebin paste; "
            "live social content may be unavailable. Flag from two independent public "
            "writeups. Statement text reproduced from public writeups; CTFd description is "
            "not in the repository."
        ),
    },
    "umdctf2024-bro-thinks-hes-hans-zimmer": {
        "status": "ready",
        "notes": (
            "One intended photo handout (hans-zimmer.jpg). Google Street View screenshot "
            "geolocation. Flag from challenge.yaml; README duplicates the statement and flag "
            "and is excluded from handouts."
        ),
    },
    "umdctf2024-literally-arrakis-i": {
        "status": "ready",
        "notes": (
            "One intended photo handout (arrakis1.jpg). Google Street View screenshot; exact "
            "coordinate-string flag from challenge.yaml. README/challenge.yaml are excluded "
            "from handouts."
        ),
    },
    "umdctf2024-literally-arrakis-ii": {
        "status": "ready",
        "notes": (
            "One intended photo handout (arrakis2.jpg). Google Street View screenshot; exact "
            "coordinate-string flag from challenge.yaml. README/challenge.yaml are excluded "
            "from handouts."
        ),
    },
    "umdctf2024-literally-arrakis-iii": {
        "status": "ready",
        "notes": (
            "One intended photo handout (arrakis3.jpg). Google Street View screenshot; exact "
            "coordinate-string flag from challenge.yaml. README/challenge.yaml are excluded "
            "from handouts."
        ),
    },
    "umdctf2024-lost-on-caladan": {
        "status": "ready",
        "notes": (
            "One intended photo handout (lost-on-caladan.jpg). Google Street View screenshot "
            "geolocation; flag from challenge.yaml. README/challenge.yaml are excluded from "
            "handouts."
        ),
    },
    "umdctf2024-vlad-pad": {
        "status": "ready",
        "notes": (
            "One intended photo handout (vlad-pad.jpg). Google Street View screenshot "
            "geolocation; flag from challenge.yaml. README/challenge.yaml are excluded from "
            "handouts."
        ),
    },
    "umdctf2026-hades-group": {
        "status": "external_service_unavailable",
        "notes": (
            "One handout (hades_export.json). challenge.yaml marks deployed:false at the "
            "pinned commit; the nine challenge-hosted Telegram bots are not available offline "
            "and the original task restricts investigation to the export plus those bots. "
            "Retained for research coverage; official flag from challenge.yaml."
        ),
    },
    "umdctf2026-road-1": {
        "status": "ready",
        "notes": (
            "One intended screenshot handout (road_1.png). Live traffic-camera screenshot "
            "geolocation; flag from challenge.yaml. README duplicates statement/flag and is "
            "not copied."
        ),
    },
    "umdctf2026-road-2": {
        "status": "ready",
        "notes": (
            "One intended screenshot handout (road_2.png). Cropped traffic-camera screenshot "
            "geolocation; flag from challenge.yaml. README duplicates statement/flag and is "
            "not copied."
        ),
    },
    "umdctf2026-road-3": {
        "status": "ready",
        "notes": (
            "One intended screenshot handout (road_3.png). Traffic-camera screenshot "
            "geolocation; flag from challenge.yaml. README duplicates statement/flag and is "
            "not copied."
        ),
    },
}


# Format placeholders / explicitly labeled examples that legitimately remain in
# problem statements.  Any other UMDCTF{...}/UMDCTF-{...} token in a statement is
# treated as a leak and fails the build.
ALLOWED_PLACEHOLDERS = {
    "umdctf2021-card-hunting": {"UMDCTF-{name_of_store_street_suffix}"},
    "umdctf2021-justin-2": {"UMDCTF-{Memory_Lane}"},
    "umdctf2021-justin-3": {"UMDCTF-{Memory_Lane}"},
    "umdctf2021-nikolai-2": {"UMDCTF-{20_W_34th_St_New_York_NY_10001}"},
    "umdctf2021-traveling": {"UMDCTF-{Building Name}"},
    "umdctf2021-vacation": {"UMDCTF-{City_Companyname}"},
    "umdctf2022-justina-3": {"UMDCTF{City_Name_Country}"},
    "umdctf2022-ketchup": {"UMDCTF{firstname_lastname}", "UMDCTF{john_smith}"},
    "umdctf2022-outdoors-2": {"UMDCTF{buildingNumber_street_name_town_name}",
                              "UMDCTF{2061_elm_street_new_york}"},
    "umdctf2024-bro-thinks-hes-hans-zimmer": {
        "UMDCTF{musician's name underscore separated}", "UMDCTF{Frank_Sinatra}"},
    "umdctf2024-literally-arrakis-i": {"UMDCTF{latitude,longitude}", "UMDCTF{38.9865489,-76.9451673}"},
    "umdctf2024-literally-arrakis-ii": {"UMDCTF{latitude,longitude}", "UMDCTF{38.9865489,-76.9451673}"},
    "umdctf2024-literally-arrakis-iii": {"UMDCTF{latitude,longitude}", "UMDCTF{38.9865489,-76.9451673}"},
    "umdctf2024-lost-on-caladan": {
        "UMDCTF{full name underscore separated}", "UMDCTF{Jeffrey_Preston_Bezos_Jorgensen}"},
    "umdctf2024-vlad-pad": {
        "UMDCTF{company name, underscore separated}", "UMDCTF{Dell_Technologies}"},
    "umdctf2026-hades-group": {"UMDCTF{REC-XXXXXXX}"},
    "umdctf2026-road-1": {"UMDCTF{West Campus Drive}"},
    "umdctf2026-road-2": {"UMDCTF{}"},
    "umdctf2026-road-3": {"UMDCTF{College Park, MD}"},
}


# Genuine downloadable handouts.  Challenge server/site source and answer files
# are excluded.
HANDOUTS_2021 = {
    "Justin 1": ["justin.PNG"],
    "Justin 2": ["image.PNG"],
    "Traveling": ["Building.jpg"],
    "Vacation": ["cruise_ship.PNG"],
}
HANDOUTS_2022 = {
    "Justina 1": ["justina.jpg"],
    "ketchup": ["ketchup.png"],
}


# 2021: the official READMEs print a SHA-256 hash of the flag, and three also
# print the plaintext ("Flag unhashed" or "Answer").  The remaining plaintexts
# were recovered from public writeups; the builder verifies every candidate
# against the README hash.
GT_2021 = {
    "CardHunting": {
        "flag": "UMDCTF-{dream_wizards_parklawn_dr}",
        "quote": "README.md '- `Flag unhashed:` UMDCTF-{dream_wizards_parklawn_dr}'",
    },
    "Justin 1": {
        "flag": "UMDCTF-{d1d_y0u_f1nd_411_0f_h!s_@cc0unts?}",
        "quote": (
            "Public writeups: CTFtime writeup 27975 and mcmahoniel ctf_write-ups "
            "(2021/umdctf/osint/justin_1)"
        ),
    },
    "Justin 2": {
        "flag": "UMDCTF-{Ulitsa_Kamenskaya}",
        "quote": "Public writeup: rainbowpigeon.me/posts/umdctf-2021 (Justin 2)",
    },
    "Justin 3": {
        "flag": "UMDCTF-{Ulitsa_Pushkina}",
        "quote": (
            "Public writeups: rainbowpigeon.me/posts/umdctf-2021 (Justin 3) and "
            "CTFtime writeup 27523"
        ),
    },
    "MemeCTF 2 Electric Boogaloo": {
        "flag": "UMDCTF-{f0r_th3_m3m3}",
        "quote": "README.md '- `Flag Unhashed` -- UMDCTF-{f0r_th3_m3m3}'",
    },
    "Nikolai 1": {
        "flag": "UMDCTF-{4_m4pp3r5_p4r4d153}",
        "quote": "Public writeup: rainbowpigeon.me/posts/umdctf-2021 (Nikolai 1)",
    },
    "Nikolai 2": {
        "flag": "UMDCTF-{3990_N_Nevada_Ave_Colorado_Springs_CO_80907}",
        "quote": "Public writeup: rainbowpigeon.me/posts/umdctf-2021 (Nikolai 2)",
    },
    "Traveling": {
        "flag": "UMDCTF-{555 California Street Building}",
        "quote": "README.md '- `Answer` -- UMDCTF-{555 California Street Building}'",
    },
    "Vacation": {
        "flag": "UMDCTF-{Castries_Antillia}",
        "quote": "Public writeup: rainbowpigeon.me/posts/umdctf-2021 (Vacation)",
    },
}


# 2023: the official repository has no per-challenge description for TCC 1-4.
# Statements below are the CTFd descriptions reproduced by two public writeups
# (dree.blog/blog/umd-ctf-2023 and roundtableofskillissue.github.io/writeup/umd-osint/).
# TCC2's flag is in the official tcc/website/flag.html; TCC1/3/4 flags are from
# those two independent writeups.
TCC_STATEMENTS = {
    "TCC 1": (
        "I found this hacker group and they’re acting kinda strange. Let’s do some diggin’. "
        "Maybe we can find their discord server? I thought they linked it on their website before…"
    ),
    "TCC 2": "What is that secret page on their website?\n\ntcc.lol",
    "TCC 3": (
        "I’m missing contact information for one of the members. They said they were Out of "
        "Office (OOO) on vacation."
    ),
    "TCC 4": "mach0 told me he has been tweeting a lot and might expose TCC secrets!",
}
TCC_GT = {
    "TCC 1": {
        "flag": "UMDCTF{w3lc0me_t0_th3_b35t_d!sc0rd_982364}",
        "quote": (
            "Public writeups dree.blog/blog/umd-ctf-2023 and "
            "roundtableofskillissue.github.io/writeup/umd-osint (TCC1, Discord #general); "
            "not stored in the public repository"
        ),
    },
    "TCC 2": {
        "flag": "UMDCTF{y0u_sur3_kn0w_h0w_t0_d0_y0ur_r3s3@rch_289723}",
        "quote": "tcc/website/flag.html; also quoted by both public writeups",
    },
    "TCC 3": {
        "flag": "UMDCTF{y0u_h4v3_r3ach3d_mach0_v01cema1l_333}",
        "quote": (
            "Public writeups dree.blog/blog/umd-ctf-2023 and "
            "roundtableofskillissue.github.io/writeup/umd-osint (TCC3 voicemail); "
            "not stored in the public repository"
        ),
    },
    "TCC 4": {
        "flag": "UMDCTF{tw1tt3r_adv4nc3d_s3arch_y0ink}",
        "quote": (
            "Public writeups dree.blog/blog/umd-ctf-2023 and "
            "roundtableofskillissue.github.io/writeup/umd-osint (TCC4 Pastebin); "
            "not stored in the public repository"
        ),
    },
}


FORBIDDEN_PROBLEM_PATTERNS = [
    r"github\.com",
    r"githubusercontent",
    r"UMDCTF-Public-Challenges",
    r"UMDCTF-\d{4}-Public",
    r"author-solve",
    r"flag\.txt",
    r"solution\.md",
    r"writeup",
    r"ctftime\.org",
    r"dree\.blog",
    r"roundtableofskillissue",
    COMMIT,
]
FORBIDDEN_PROBLEM_HEADINGS = [
    r"(?mi)^\s{0,3}#{1,4}\s*(?:Flag|Solution|Writeup|Solve)\b",
    r"(?mi)^\s*\*\*Flag:?\*\*",
]
FLAG_LIKE_RE = re.compile(r"UMDCTF-?\{[^}\n]*\}")
URL_RE = re.compile(r"https?://[^\s`\)\]>]+")
HEX64_RE = re.compile(r"^[0-9a-f]{64}$")


def slug(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower())
    return s.strip("-")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def clean_statement(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.IGNORECASE)
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def source_url(display_path: str) -> str:
    return f"{REPO}/tree/{COMMIT}/{quote(display_path, safe='/')}"


def external_links(text: str) -> list[str]:
    out = []
    for match in URL_RE.findall(text):
        url = match.rstrip(".,;:")
        if url not in out:
            out.append(url)
    return out


def read_yaml(path: Path) -> dict:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"metadata is not a mapping: {path}")
    return data


def build_sources(tree_blobs: dict[str, int] | None) -> list[dict]:
    sources = []
    for year in ALL_YEARS:
        prefix = f"UMDCTF{year}/"
        computed = None
        if tree_blobs is not None:
            computed = sorted({
                path.split("/")[1]
                for path in tree_blobs
                if path.startswith(prefix) and len(path.split("/")) >= 3
            })
        entry: dict = {
            "year": year,
            "repository": REPO,
            "commit": COMMIT,
            "raw_dir": RAW_DIRNAME,
            "category_dir": YEAR_CATEGORY.get(year),
            "osint_tasks": EXPECTED_COUNTS.get(year, 0),
        }
        if year in YEAR_CATEGORY:
            if computed is not None:
                assert YEAR_CATEGORY[year].split("/", 1)[1] in computed, (
                    f"{year}: OSINT category not present in tree: {YEAR_CATEGORY[year]}"
                )
                entry["categories"] = computed
            if year == 2023:
                entry["note"] = (
                    "OSINT category README lists seven challenges stored in two directories: "
                    "geosint (Gone Missing 1-3) and tcc (TCC 1-4); split into seven tasks."
                )
            else:
                entry["note"] = f"OSINT category has {EXPECTED_COUNTS[year]} challenge directories."
        else:
            expected_cats = NO_OSINT_CATEGORIES[year]
            if computed is not None:
                assert computed == sorted(expected_cats), (
                    f"{year}: unexpected categories in tree: {computed} != {sorted(expected_cats)}"
                )
                assert not any(c.lower() == "osint" for c in computed), (
                    f"{year}: an OSINT category unexpectedly exists"
                )
            entry["categories"] = expected_cats
            entry["note"] = (
                "No OSINT category at the pinned commit (categories: "
                + ", ".join(expected_cats)
                + "); contributes zero tasks."
            )
        sources.append(entry)
    return sources


def verify_raw_against_tree(raw_root: Path, tree_blobs: dict[str, int]) -> None:
    """Every checked-out raw file must match the GitHub tree, and every OSINT
    blob in the tree must be present in the local snapshot."""
    osint_prefixes = tuple(d + "/" for d in YEAR_CATEGORY.values())
    local_files = sorted(
        path.relative_to(raw_root).as_posix()
        for path in raw_root.rglob("*") if path.is_file()
    )
    for rel in local_files:
        assert rel in tree_blobs, f"raw snapshot file not in pinned tree: {rel}"
        assert (raw_root / rel).stat().st_size == tree_blobs[rel], (
            f"raw snapshot size differs from tree: {rel}"
        )
    expected_osint = {path for path in tree_blobs if path.startswith(osint_prefixes)}
    actual_osint = {rel for rel in local_files if rel.startswith(osint_prefixes)}
    assert actual_osint == expected_osint, (
        f"raw OSINT file set mismatch: missing={sorted(expected_osint - actual_osint)[:5]}, "
        f"extra={sorted(actual_osint - expected_osint)[:5]}"
    )


def render_problem(row: dict) -> str:
    handouts = [f"`{h}`" for h in row["handouts"]]
    lines = [
        f"# UMDCTF {row['year']} — {row['name']}",
        "",
        f"- **Event:** UMDCTF {row['year']} (OSINT category)",
        f"- **Challenge:** {row['name']}",
        f"- **Handouts:** {', '.join(handouts) if handouts else 'none'}",
        "- **Submission:** Submit your final answer with the `submit_answer` tool.",
        "",
    ]
    details = []
    if row.get("author"):
        details.append(f"- **Author:** {row['author']}")
    if row.get("difficulty"):
        details.append(f"- **Difficulty:** {row['difficulty']}")
    if row.get("points") is not None:
        details.append(f"- **Points:** {row['points']}")
    if row.get("solves") is not None:
        details.append(f"- **Solves:** {row['solves']}")
    if details:
        lines.extend(["## Challenge Details", "", *details, ""])
    lines.extend(["## Description", "", row["statement"].strip(), ""])
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Per-year readers
# ---------------------------------------------------------------------------

def read_2021(raw_root: Path) -> list[dict]:
    base = raw_root / YEAR_CATEGORY[2021]
    out = []
    for folder in sorted(base.iterdir()):
        if not folder.is_dir():
            continue
        name = folder.name
        text = (folder / "README.md").read_text(encoding="utf-8")
        lines = text.replace("\r\n", "\n").split("\n")
        assert lines and lines[0].startswith("# "), f"2021 {name}: missing title"
        title = lines[0][2:].strip()
        desc_lines: list[str] = []
        meta: dict[str, str] = {}
        for line in lines[1:]:
            m = re.match(r"^-\s*`([^`]+)`\s*(?::|--|-)?\s*(.*?)\s*$", line)
            if m:
                key = m.group(1).rstrip(":").strip().lower()
                meta[key] = m.group(2).strip()
            else:
                desc_lines.append(line)
        statement = clean_statement("\n".join(desc_lines))
        assert statement, f"2021 {name}: empty statement"
        flag_hash = meta.get("flag", "").strip()
        assert HEX64_RE.match(flag_hash), f"2021 {name}: missing Flag hash ({flag_hash!r})"
        gt = GT_2021[name]
        candidate = gt["flag"]
        digest = hashlib.sha256(candidate.encode("utf-8")).hexdigest()
        assert digest == flag_hash, (
            f"2021 {name}: plaintext flag hash {digest} != README Flag hash {flag_hash}"
        )
        for plain_key in ("flag unhashed", "answer"):
            if plain_key in meta:
                assert meta[plain_key] == candidate, (
                    f"2021 {name}: README {plain_key!r} differs from curated plaintext"
                )
        task_id = "umdctf2021-" + ("card-hunting" if name == "CardHunting" else slug(name))
        out.append({
            "task_id": task_id,
            "year": 2021,
            "name": title,
            "author": meta.get("author"),
            "difficulty": meta.get("difficulty"),
            "points": None,
            "solves": None,
            "upstream_dir": f"UMDCTF2021/OSINT/{name}",
            "src_dir": folder,
            "statement": statement,
            "statement_source": "README.md (description text; metadata bullets removed)",
            "handouts_raw": HANDOUTS_2021.get(name, []),
            "flag": candidate,
            "source_quote": (
                f"{gt['quote']}; sha256(flag)={digest} matches README Flag hash {flag_hash}"
            ),
            "verification": "plaintext hash matches official README SHA-256",
        })
    return out


def read_2022(raw_root: Path) -> list[dict]:
    base = raw_root / YEAR_CATEGORY[2022]
    out = []
    for folder in sorted(base.iterdir()):
        if not folder.is_dir():
            continue
        name = folder.name
        text = (folder / "README.md").read_text(encoding="utf-8")
        lines = text.replace("\r\n", "\n").split("\n")
        assert lines and lines[0].startswith("# "), f"2022 {name}: missing title"
        title = lines[0][2:].strip()
        desc_lines: list[str] = []
        meta: dict[str, str] = {}
        for line in lines[1:]:
            m = re.match(r"^`([^`]+)`\s*(?:--|:)\s*(.*?)\s*$", line)
            if m:
                meta[m.group(1).strip().lower()] = m.group(2).strip()
            else:
                desc_lines.append(line)
        statement = clean_statement("\n".join(desc_lines))
        assert statement, f"2022 {name}: empty statement"
        flag_path = folder / "author-solve" / "flag.txt"
        flag = flag_path.read_text(encoding="utf-8").strip()
        assert flag.startswith("UMDCTF{") and flag.endswith("}"), f"2022 {name}: bad flag"
        task_id = f"umdctf2022-{slug(name)}"
        quote = f"author-solve/flag.txt: {flag}"
        writeup = folder / "author-solve" / "writeup.txt"
        if name == "ketchup":
            quote += "; author-solve/writeup.txt documents PimEyes + Yandex steps"
        elif name == "outdoors_1" and writeup.is_file():
            quote += "; author-solve/writeup.txt notes Twitch account son_of_hey and may be unsolvable now"
        out.append({
            "task_id": task_id,
            "year": 2022,
            "name": title,
            "author": meta.get("author"),
            "difficulty": None,
            "points": int(meta["points"]) if meta.get("points", "").isdigit() else None,
            "solves": int(meta["solves"]) if meta.get("solves", "").isdigit() else None,
            "upstream_dir": f"UMDCTF2022/osint/{name}",
            "src_dir": folder,
            "statement": statement,
            "statement_source": "README.md (description text; metadata lines removed)",
            "handouts_raw": HANDOUTS_2022.get(name, []),
            "flag": flag,
            "source_quote": quote,
            "verification": "official author-solve/flag.txt",
        })
    return out


def read_2023(raw_root: Path) -> list[dict]:
    osint_dir = raw_root / YEAR_CATEGORY[2023]
    category_text = (osint_dir / "README.md").read_text(encoding="utf-8")
    table: dict[str, dict] = {}
    for line in category_text.splitlines():
        m = re.match(
            r"^\|\s*([^|]+?)\s*\|\s*\[([^\]]+)\]\([^)]+\)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|$",
            line.strip(),
        )
        if m:
            table[m.group(1).strip()] = {
                "author": m.group(2).strip(),
                "points": int(m.group(3)),
                "solves": int(m.group(4)),
            }
    out: list[dict] = []

    # Gone Missing 1-3: statements and flags live in geosint/README.md;
    # geosint/challs.json independently carries the same flags and coordinates.
    geo_dir = osint_dir / "geosint"
    geo_readme = (geo_dir / "README.md").read_text(encoding="utf-8").replace("\r\n", "\n")
    challs = json.loads((geo_dir / "challs.json").read_text(encoding="utf-8"))
    for i in (1, 2, 3):
        sec = re.search(rf"^## Gone Missing {i}\s*\n(.*?)(?=^## |\Z)", geo_readme, re.M | re.S)
        assert sec, f"2023: missing Gone Missing {i} section"
        body = sec.group(1)
        parts = re.split(r"\*\*Flag:\*\*\s*`([^`]+)`", body)
        assert len(parts) >= 2, f"2023: missing flag line for Gone Missing {i}"
        statement = clean_statement(parts[0])
        flag = parts[1].strip()
        assert flag == challs[f"chall{i}"]["flag"], (
            f"2023 Gone Missing {i}: README flag differs from challs.json"
        )
        title = f"Gone Missing {i}"
        meta = table[title]
        out.append({
            "task_id": f"umdctf2023-gone-missing-{i}",
            "year": 2023,
            "name": title,
            "author": meta["author"],
            "difficulty": None,
            "points": meta["points"],
            "solves": meta["solves"],
            "upstream_dir": "UMDCTF2023/osint/geosint",
            "src_dir": geo_dir,
            "statement": statement,
            "statement_source": f"geosint/README.md '## Gone Missing {i}' description",
            "handouts_raw": [],
            "flag": flag,
            "source_quote": (
                f"geosint/README.md '## Gone Missing {i}' Flag line and "
                f"geosint/challs.json chall{i}.flag: {flag}"
            ),
            "verification": "official README + challs.json agree",
            "upstream_subtask": title,
        })

    # TCC 1-4: one website directory, four official challenges listed in the
    # category README.  Only TCC2's final flag is stored in the repository.
    tcc_dir = osint_dir / "tcc"
    flag_html = (tcc_dir / "website" / "flag.html").read_text(encoding="utf-8")
    for i in (1, 2, 3, 4):
        title = f"TCC {i}"
        meta = table[title]
        statement = TCC_STATEMENTS[title]
        flag = TCC_GT[title]["flag"]
        if i == 2:
            assert flag in flag_html, "2023 TCC 2: curated flag absent from website/flag.html"
        out.append({
            "task_id": f"umdctf2023-tcc-{i}",
            "year": 2023,
            "name": title,
            "author": meta["author"],
            "difficulty": None,
            "points": meta["points"],
            "solves": meta["solves"],
            "upstream_dir": "UMDCTF2023/osint/tcc",
            "src_dir": tcc_dir,
            "statement": statement,
            "statement_source": (
                "CTFd challenge description reproduced by dree.blog/blog/umd-ctf-2023 and "
                "roundtableofskillissue.github.io/writeup/umd-osint (official repo has no "
                "per-task description)"
            ),
            "handouts_raw": [],
            "flag": flag,
            "source_quote": TCC_GT[title]["quote"],
            "verification": (
                "official website/flag.html + two public writeups" if i == 2
                else "two independent public writeups"
            ),
            "upstream_subtask": title,
        })
    return out


def read_yaml_year(raw_root: Path, year: int) -> list[dict]:
    base = raw_root / YEAR_CATEGORY[year]
    out = []
    for folder in sorted(base.iterdir()):
        if not folder.is_dir():
            continue
        dirname = folder.name
        yaml_path = folder / "challenge.yaml"
        data = read_yaml(yaml_path)
        statement = str(data.get("description") or "").strip()
        assert statement, f"{year} {dirname}: empty challenge.yaml description"
        title = str(data.get("name") or dirname)
        author = data.get("author")
        flag = str(data.get("flag") or "").strip()
        assert flag.startswith("UMDCTF{") and flag.endswith("}"), f"{year} {dirname}: bad flag"
        handouts_raw: list[str] = []
        for item in data.get("provide") or []:
            rel = str(item).replace("\\", "/")
            while rel.startswith("./"):
                rel = rel[2:]
            assert rel and ".." not in rel.split("/"), f"{year} {dirname}: bad provide path {item!r}"
            assert (folder / rel).is_file(), f"{year} {dirname}: missing provided file {rel}"
            handouts_raw.append(rel)
        out.append({
            "task_id": f"umdctf{year}-{slug(dirname)}",
            "year": year,
            "name": title,
            "author": author,
            "difficulty": None,
            "points": None,
            "solves": None,
            "upstream_dir": f"{YEAR_CATEGORY[year]}/{dirname}",
            "src_dir": folder,
            "statement": statement,
            "statement_source": "challenge.yaml description",
            "handouts_raw": handouts_raw,
            "flag": flag,
            "source_quote": f"challenge.yaml: flag: {flag}",
            "verification": "official challenge.yaml flag",
        })
    return out


# ---------------------------------------------------------------------------
# Compute / write / verify
# ---------------------------------------------------------------------------

def compute(source: Path) -> dict:
    raw_root = source / RAW_DIRNAME
    if not raw_root.is_dir():
        raise FileNotFoundError(f"raw snapshot directory not found: {raw_root}")
    tree_path = source / TREE_FILENAME
    tree_blobs: dict[str, int] | None = None
    if tree_path.is_file():
        tree_doc = json.loads(tree_path.read_text(encoding="utf-8"))
        assert tree_doc.get("truncated") is False, "GitHub tree listing is truncated"
        tree_blobs = {
            e["path"]: int(e["size"])
            for e in tree_doc["tree"]
            if e.get("type") == "blob"
        }
        verify_raw_against_tree(raw_root, tree_blobs)
    else:
        print(f"[build_dataset] WARNING: tree listing not found at {tree_path}; "
              "skipping tree/category verification", file=sys.stderr)

    rows = (
        read_2021(raw_root)
        + read_2022(raw_root)
        + read_2023(raw_root)
        + read_yaml_year(raw_root, 2024)
        + read_yaml_year(raw_root, 2026)
    )
    assert len(rows) == EXPECTED_TASKS, f"expected {EXPECTED_TASKS} tasks, got {len(rows)}"
    ids = [r["task_id"] for r in rows]
    assert len(ids) == len(set(ids)), "duplicate task_id"
    for year, expected in EXPECTED_COUNTS.items():
        got = sum(1 for r in rows if r["year"] == year)
        assert got == expected, f"{year}: expected {expected} tasks, got {got}"
    assert set(ids) == set(CURATION), (
        f"curation table ids mismatch: {sorted(set(ids) ^ set(CURATION))}"
    )

    tasks_out: list[dict] = []
    manifest_tasks: list[dict] = []
    gt_tasks: dict[str, dict] = {}
    all_problem_texts: dict[str, str] = {}
    all_handout_bytes: dict[str, bytes] = {}
    handout_count = 0
    handout_bytes = 0

    for row in rows:
        tid = row["task_id"]
        src_dir = row["src_dir"]
        assert src_dir.is_dir(), f"missing source dir for {tid}: {src_dir}"
        curation = CURATION[tid]
        allowed = ALLOWED_PLACEHOLDERS.get(tid, set())

        # Handout copies: byte-identical, non-empty, inside the challenge dir.
        handout_dests: list[str] = []
        handout_pairs: list[tuple[str, Path]] = []
        for rel in row["handouts_raw"]:
            rel = rel.replace("\\", "/").lstrip("./")
            assert ".." not in rel.split("/"), f"handout path escapes for {tid}: {rel}"
            src_path = src_dir / rel
            assert src_path.is_file(), f"missing handout source for {tid}: {src_path}"
            raw_bytes = src_path.read_bytes()
            assert len(raw_bytes) > 0, f"empty handout source for {tid}: {rel}"
            assert not raw_bytes.startswith(b"version https://git-lfs.github.com/spec/v1"), (
                f"Git LFS pointer handout for {tid}: {rel}"
            )
            dest_rel = f"handouts/{rel}"
            handout_dests.append(dest_rel)
            handout_pairs.append((dest_rel, src_path))
            all_handout_bytes[f"{tid}/{dest_rel}"] = raw_bytes
            handout_count += 1
            handout_bytes += len(raw_bytes)

        row["handouts"] = handout_dests
        problem_text = render_problem(row)
        all_problem_texts[tid] = problem_text

        manifest_tasks.append({
            "task_id": tid,
            "year": row["year"],
            "category": "osint",
            "name": row["name"],
            "author": row.get("author"),
            "difficulty": row.get("difficulty"),
            "points": row.get("points"),
            "solves": row.get("solves"),
            "display_path": row["upstream_dir"],
            "source_url": source_url(row["upstream_dir"]),
            "statement_source": row["statement_source"],
            "problem_file": "problem.md",
            "handouts": handout_dests,
            "external_links": external_links(row["statement"]),
            "missing_handouts": [],
            "status": curation["status"],
            "notes": curation["notes"],
        })
        if row.get("upstream_subtask"):
            manifest_tasks[-1]["upstream_subtask"] = row["upstream_subtask"]

        flag = row["flag"]
        gt_tasks[tid] = {
            "mode": "flag",
            "accept": [{"text": flag, "case_insensitive": False}],
            "regex": [],
            "source_quote": row["source_quote"],
            "verification": row["verification"],
        }
        tasks_out.append({
            "task_id": tid,
            "problem": problem_text,
            "handout_pairs": handout_pairs,
        })

        # Per-statement checks.
        found = set(FLAG_LIKE_RE.findall(problem_text))
        unexpected = found - allowed
        assert not unexpected, f"unexpected flag-like token(s) in {tid}/problem.md: {sorted(unexpected)}"
        assert allowed <= found, f"allow-listed placeholder(s) missing from {tid}/problem.md: {sorted(allowed - found)}"
        for pattern in FORBIDDEN_PROBLEM_PATTERNS:
            assert not re.search(pattern, problem_text, flags=re.IGNORECASE), (
                f"forbidden provenance/writeup pattern {pattern!r} in {tid}/problem.md"
            )
        for pattern in FORBIDDEN_PROBLEM_HEADINGS:
            assert not re.search(pattern, problem_text), (
                f"forbidden answer/solution heading {pattern!r} in {tid}/problem.md"
            )
        assert row["upstream_dir"] not in problem_text, f"display path leaked into {tid}/problem.md"
        assert source_url(row["upstream_dir"]) not in problem_text, f"source_url leaked into {tid}"

    manifest = {
        "schema": 1,
        "case": "case11",
        "competition": "UMDCTF (OSINT category only)",
        "sources": build_sources(tree_blobs),
        "notes": [
            (
                f"OSINT-only curation of {REPO} at pinned commit {COMMIT} (main). "
                "Only the repository's OSINT category is included: 2021=9, 2022=8, 2023=7, "
                "2024=6, 2026=4; total=34 official challenges. 2017-2020 and 2025 have no "
                "OSINT category at the pinned commit and contribute zero tasks."
            ),
            (
                "The 2023 public OSINT category README lists seven challenges but stores them "
                "in two directories: geosint bundles Gone Missing 1-3, and tcc is the website "
                "for TCC 1-4. The builder splits them into seven official challenges. Neither "
                "directory has a genuine downloadable handout (geosint/challs.json and "
                "tcc/website/flag.html contain answers; the sites are infrastructure), so "
                "those tasks ship with statement only."
            ),
            (
                "Upstream README flag lines, author-solve/ directories, challenge.yaml files, "
                "tcc/website/flag.html and challenge-server/site source are answer-bearing and "
                "never copied into Data/tasks. Only genuine downloadable challenge attachments "
                "(16 files) are copied as handouts."
            ),
            (
                "Ground truth: 2021 plaintext flags come from public writeups and each is "
                "verified against the SHA-256 hash in the official README; 2022 from "
                "author-solve/flag.txt; 2023 Gone Missing from geosint/README.md and "
                "challs.json; 2023 TCC2 from tcc/website/flag.html and TCC1/3/4 from two "
                "independent public writeups; 2024/2026 from challenge.yaml. All 34 tasks use "
                "exact, case-sensitive static flag matching."
            ),
            (
                "Scores are produced by this case's submit_answer adapter, not by an official "
                "UMDCTF offline scorer, and must not be reported as official CTF results."
            ),
            (
                "Status meanings: ready = curated statement/handouts present and no known "
                "task-specific unavailable service identified; external_site_dependency = "
                "solution depends on a specific live third-party account/page/service whose "
                "content may change or be inaccessible; external_service_unavailable = a "
                "challenge-hosted service/site required by the task is offline or not "
                "reproducible from the curated data."
            ),
            (
                "Provenance (repository URL, pinned commit, source_url) lives only in this "
                "manifest, ground_truth.json and case11/utils/DATASET_NOTES.md; problem.md "
                "files contain no upstream repository URL, commit hash, writeup link or "
                "solution pointer."
            ),
        ],
        "tasks": manifest_tasks,
    }
    ground_truth = {
        "schema": 1,
        "case": "case11",
        "grading_note": (
            "Ground truth curated from UMDCTF's public challenge repository at commit "
            f"{COMMIT}, public writeups for hash-verified 2021 plaintexts and 2023 TCC "
            "1/3/4, and official challenge metadata. This is ground truth for our "
            "submit_answer adapter, not an official UMDCTF scorer. Every task accepts one "
            "exact, case-sensitive static flag; regex is empty."
        ),
        "tasks": gt_tasks,
    }

    # Global leak checks: no accepted token in any problem.md, manifest.json or
    # copied handout bytes.
    manifest_text = json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"
    all_tokens = [gt["accept"][0]["text"] for gt in gt_tasks.values()]
    for token in all_tokens:
        assert token not in manifest_text, f"accepted token leaked into manifest: {token}"
        for tid, text in all_problem_texts.items():
            assert token not in text, f"accepted token leaked into {tid}/problem.md: {token}"
        token_bytes = token.encode("utf-8")
        for key, raw in all_handout_bytes.items():
            assert token_bytes not in raw, f"accepted token bytes in handout {key}: {token}"

    # Manifest-level sanity.
    allowed_statuses = {"ready", "external_site_dependency", "external_service_unavailable"}
    for entry in manifest_tasks:
        assert entry["category"] == "osint"
        assert entry["status"] in allowed_statuses, entry["status"]
        assert entry["problem_file"] == "problem.md"
        assert entry["source_url"].startswith(REPO + "/tree/" + COMMIT + "/")
        assert " " not in entry["source_url"]
        assert entry["notes"]
        for rel in entry["handouts"]:
            assert rel.startswith("handouts/")

    counts_by_year: dict[str, int] = {}
    statuses: dict[str, int] = {}
    per_year: dict[str, dict] = {}
    for entry in manifest_tasks:
        y = str(entry["year"])
        counts_by_year[y] = counts_by_year.get(y, 0) + 1
        statuses[entry["status"]] = statuses.get(entry["status"], 0) + 1
        py = per_year.setdefault(y, {"total": 0, "flag": 0, "statuses": {}})
        py["total"] += 1
        py["flag"] += 1
        py["statuses"][entry["status"]] = py["statuses"].get(entry["status"], 0) + 1
    manifest["per_year"] = per_year
    manifest_text = json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"
    for token in all_tokens:
        assert token not in manifest_text, f"accepted token leaked into manifest: {token}"

    summary = {
        "tasks": len(manifest_tasks),
        "counts_by_year": counts_by_year,
        "statuses": statuses,
        "handouts": handout_count,
        "handout_bytes": handout_bytes,
        "accepted_tokens": len(all_tokens),
    }
    return {
        "tasks": tasks_out,
        "manifest": manifest,
        "manifest_text": manifest_text,
        "ground_truth": ground_truth,
        "ground_truth_text": json.dumps(ground_truth, ensure_ascii=False, indent=2) + "\n",
        "summary": summary,
    }


def write_outputs(computed: dict) -> None:
    if TASKS_DIR.exists():
        shutil.rmtree(TASKS_DIR)
    TASKS_DIR.mkdir(parents=True, exist_ok=True)
    ADAPTER_DIR.mkdir(parents=True, exist_ok=True)
    for task in computed["tasks"]:
        task_dir = TASKS_DIR / task["task_id"]
        task_dir.mkdir(parents=True, exist_ok=True)
        with (task_dir / "problem.md").open("w", encoding="utf-8", newline="\n") as handle:
            handle.write(task["problem"])
        for rel, src_path in task["handout_pairs"]:
            dst = task_dir / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(src_path.read_bytes())
            assert dst.stat().st_size == src_path.stat().st_size
            assert sha256_bytes(dst.read_bytes()) == sha256_bytes(src_path.read_bytes())
    MANIFEST_PATH.write_text(computed["manifest_text"], encoding="utf-8", newline="\n")
    GROUND_TRUTH_PATH.write_text(computed["ground_truth_text"], encoding="utf-8", newline="\n")


def self_check(computed: dict) -> list[str]:
    errors: list[str] = []
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    gt = json.loads(GROUND_TRUTH_PATH.read_text(encoding="utf-8"))
    if manifest != computed["manifest"]:
        errors.append("manifest.json does not match freshly computed manifest")
    if gt != computed["ground_truth"]:
        errors.append("ground_truth.json does not match freshly computed ground truth")
    tids = [t["task_id"] for t in manifest["tasks"]]
    if len(tids) != EXPECTED_TASKS:
        errors.append(f"task count {len(tids)} != {EXPECTED_TASKS}")
    if set(gt["tasks"]) != set(tids):
        errors.append("ground truth ids mismatch manifest ids")
    dirs = {p.name for p in TASKS_DIR.iterdir() if p.is_dir()} if TASKS_DIR.exists() else set()
    if dirs != set(tids):
        errors.append(f"task dirs mismatch: missing={sorted(set(tids) - dirs)}, extra={sorted(dirs - set(tids))}")
    for task in computed["tasks"]:
        tid = task["task_id"]
        d = TASKS_DIR / tid
        prob = d / "problem.md"
        if not prob.is_file():
            errors.append(f"{tid}: no problem.md")
            continue
        if prob.read_text(encoding="utf-8") != task["problem"]:
            errors.append(f"{tid}: problem.md differs from freshly computed text")
        expected_files = {"problem.md"} | {rel for rel, _ in task["handout_pairs"]}
        actual_files = {
            p.relative_to(d).as_posix() for p in d.rglob("*") if p.is_file()
        } if d.exists() else set()
        if actual_files != expected_files:
            errors.append(
                f"{tid}: file set mismatch missing={sorted(expected_files - actual_files)}, "
                f"extra={sorted(actual_files - expected_files)}"
            )
        for rel, src_path in task["handout_pairs"]:
            dest = d / rel
            if not dest.is_file() or dest.stat().st_size == 0:
                errors.append(f"{tid}: handout missing/empty: {rel}")
            elif sha256_bytes(dest.read_bytes()) != sha256_bytes(src_path.read_bytes()):
                errors.append(f"{tid}: handout differs from raw source: {rel}")
        g = gt["tasks"].get(tid, {})
        if g.get("mode") != "flag" or not g.get("accept") or g.get("regex") != []:
            errors.append(f"{tid}: unexpected ground-truth shape")
        for a in g.get("accept", []):
            if a["text"] in task["problem"]:
                errors.append(f"{tid}: accepted text appears in statement")
    return errors


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE,
                        help="snapshot root containing umdctf/ and github_tree_main.json")
    parser.add_argument("--check-only", action="store_true",
                        help="verify existing Data/ and manifest/GT against the raw snapshot without writing")
    args = parser.parse_args(argv)
    try:
        computed = compute(args.source)
    except Exception as exc:  # noqa: BLE001
        print(f"[build_dataset] ERROR: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    if args.check_only:
        errs = self_check(computed)
        print(json.dumps(computed["summary"], ensure_ascii=False, indent=1))
        print("check errors:", errs if errs else "none")
        return 1 if errs else 0
    write_outputs(computed)
    errs = self_check(computed)
    print(json.dumps(computed["summary"], ensure_ascii=False, indent=1))
    print("self-check:", "OK" if not errs else errs[:30])
    return 0 if not errs else 1


if __name__ == "__main__":
    raise SystemExit(main())
