#!/usr/bin/env python3
"""Build the DIVER OSINT CTF (case4) benchmark dataset from the pinned official writeups clone.

Usage:
    python Benchmarks/case4/utils/build_dataset.py [--source <diverwriteups clone>]

The builder is deterministic and only writes under Benchmarks/case4/.
It never copies raw READMEs or solution-only screenshots into agent-visible task files.
"""
from __future__ import annotations

import argparse
import json
import posixpath
import re
import shutil
import sys
import textwrap
from collections import Counter, OrderedDict
from pathlib import Path

CASE_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = CASE_ROOT / "Data"
TASKS_DIR = DATA_DIR / "tasks"
ADAPTER_DIR = CASE_ROOT / "Adapter"
GT_PATH = ADAPTER_DIR / "ground_truth.json"
MANIFEST_PATH = DATA_DIR / "manifest.json"
NOTES_PATH = CASE_ROOT / "utils" / "DATASET_NOTES.md"

DEFAULT_SOURCE = Path(r"C:\BenchmarksStore\_osint_clone_tmp\diverwriteups")
REPO_URL = "https://github.com/diver-osint-ctf/writeups"
COMMIT = "7c3d1782331490b4a8ecc50dcfc31794d7b15092"
COMMIT_SHORT = "7c3d17823314"
YEARS = [2024, 2025, 2026]
EXPECTED_COUNTS = {2024: 35, 2025: 41, 2026: 52}
DEFAULT_TOLERANCE_M = 100.0

# ---------------------------------------------------------------------------
# Curated ground truth
# ---------------------------------------------------------------------------

# Flag tasks with multiple official tokens, aliases, or non-default case handling.
# Simple single-token flag tasks are extracted from the official 解法 section.
FLAG_OVERRIDES = {
    "diver2024__geo__imagetrack": [
        ("Diver24{郷土料理からす}", False),
        ("Diver24{Karasu}", False),
    ],
    "diver2024__geo__island": [
        ("Diver24{18}", False),
        ("Diver24{19}", False),
    ],
    "diver2024__history__promoter": [
        ("Diver24{1627/11/13}", False),
        ("Diver24{1627/12/20}", False),
    ],
    "diver2024__introduction__246": [
        ("Diver24{前田}", False),
        ("Diver24{Maeda}", False),
    ],
    "diver2024__introduction__ad_directiare": [
        ("Diver24{4400}", False),
        ("Diver24{4895}", False),
    ],
    "diver2024__military__osprey1": [
        ("Diver24{12-0065_GUNDAM22}", True),
    ],
    "diver2024__investigation_request__mapper": [
        ("Diver24{2023-02-06 09:46}", False),
    ],
    "diver2024__transportation__italy": [
        ("Diver24{Alidaunia_13:45:46_1600}", True),
    ],
    "diver2025__geo__Afghanistan": [
        ("Diver25{Forward Operating Base Bostick_2009-04-16}", False),
        ("Diver25{Camp Bostick_2009-04-16}", False),
    ],
    "diver2025__geo__elevator": [
        ("Diver25{20230810_20241124_8019-148}", False),
        ("Diver25{20230810_20241124_8019148}", False),
    ],
    "diver2025__hardware__UART": [
        ("Diver25{U7_45_46}", False),
    ],
    "diver2025__history__bridge": [
        ("Diver25{澱川橋梁}", False),
        ("Diver25{澱川橋りょう}", False),
    ],
    "diver2025__history__internment": [
        ("Diver25{1946-12-10_4_Rushworth_Victoria}", True),
        ("Diver25{1946-12-10_4_Tatura_Victoria}", True),
        ("Diver25{1946-12-10_3_Tatura_Victoria}", True),
    ],
    "diver2025__introduction__louvre": [
        ("Diver25{Xirrus Inc.}", False),
        ("Diver25{Xirrus Inc}", False),
        ("Diver25{Xirrus}", False),
        ("Diver25{Hewlett Packard Enterprise}", False),
    ],
    "diver2025__transportation__next_train": [
        ("Diver25{品川駅}", False),
        ("Diver25{Shinagawa Station}", False),
    ],
    "diver2025__transportation__platform": [
        ("Diver25{牛浜駅}", False),
        ("Diver25{Ushihama Station}", False),
    ],
    "diver2026__company__arctic": [
        ("U51909DL2002PTC114202", False),
        ("Diver26{U51909DL2002PTC114202}", False),
    ],
    "diver2026__hardware__yonezu1": [
        ("Diver26{WHILL}", False),
        ("Diver26{WHILL Inc.}", False),
    ],
    "diver2026__history__39": [
        ("Diver26{フェローバギィ}", False),
        ("Diver26{フェロー・バギィ}", False),
        ("Diver26{Fellow Buggy}", False),
    ],
    "diver2026__history__tuition": [
        ("Diver26{97.50DEM}", False),
        ("Diver26{97.5DEM}", False),
    ],
    "diver2026__introduction__owner": [
        ("Diver26{Australia}", False),
        ("Diver26{Commonwealth of Australia}", False),
    ],
    "diver2026__misc__buyout": [
        ("Diver26{Le Dolphin's Grand Paradiso}", False),
        ("Diver26{Gianpiero's bed and breakfast}", False),
    ],
    "diver2026__introduction__8pm": [
        ("Diver26{1137349515}", False),
    ],
}

# Coordinate-answer tasks: task_id -> (lat, lon, tolerance_m, source_quote, tolerance_is_adopted)
COORDS = {
    "diver2025__geo__advertisement": (
        59.942886, 30.278628, 100.0,
        "駅名を元に Google Maps やストリートビューを使って探すと、`59.942886, 30.278628` 付近に記事の写真と一致した場所が見つかります。",
        True,
    ),
    "diver2025__geo__hole": (
        39.404831, 114.163865, 100.0,
        "これより、この駐機場の中程にある誘導路上の 39.404831, 114.163865 付近が Flag となります。許容範囲は広く設定してありますが、空港内の全く別の場所が示された場合は不正解としています。",
        True,
    ),
    "diver2025__geo__Talentopolis": (
        3.737577, 8.796551, 30.0,
        "これより、上図で示した地点（3.737577, 8.796551）から半径 30m の範囲を正解としています。",
        False,
    ),
    "diver2025__introduction__bx": (
        35.7183, 139.7809, 100.0,
        "Google Maps で検索すると、`35.7183, 139.7809` 付近にある教会であることが分かります。この座標を Google Maps の衛星画像から確認すると、横に \"BX\" と書かれた看板があることが分かり、ここの座標が Flag となります。",
        True,
    ),
    "diver2025__introduction__night_accident": (
        1.3482, 103.8486, 100.0,
        "これより、座標を特定できます。 `1.3482, 103.8486`",
        True,
    ),
    "diver2025__transportation__sanction": (
        42.2271, 130.2826, 100.0,
        "これより、 42.2271, 130.2826 近傍が Flag となります。",
        True,
    ),
    "diver2026__crypto__druk": (
        26.9100, 89.9167, 230.0,
        "Flag設定座標: **26.9100, 89.9167**（許容誤差: 230m）",
        False,
    ),
    "diver2026__geo__evacuation": (
        36.708083, -107.986156, 30.0,
        "Flag設定座標: **36.708083, -107.986156**（許容誤差: 30m）",
        False,
    ),
    "diver2026__geo__F3": (
        33.871795, 130.808788, 50.0,
        "設定座標: 33.871795, 130.808788（許容誤差: 50m）",
        False,
    ),
    "diver2026__geo__houses": (
        34.54261, 135.79655, 20.0,
        "Flag地点: **34.54261, 135.79655**（許容誤差: 20m）",
        False,
    ),
    "diver2026__introduction__arcade": (
        25.0368, 121.5680, 30.0,
        "Flag設定座標: **25.0368, 121.5680**（許容誤差: 30m）",
        False,
    ),
    "diver2026__introduction__excited": (
        32.74816002242103, -97.0860440184075, 20.0,
        "Flag 設定値: 32.74816002242103, -97.0860440184075 （許容誤差: 20m）",
        False,
    ),
    "diver2026__introduction__where": (
        37.5424, 127.0570, 30.0,
        "Flag設定座標: **37.5424, 127.0570**（許容誤差: 30m）",
        False,
    ),
    "diver2026__military__0802": (
        22.90369, 96.42216, 100.0,
        "以上の情報を踏まえると、空爆地点はほとんど特定できるため、チャッピン警察署周辺の幹線道路沿いの建物を確認していくと、`22.90369, 96.42216`の建物配置がこれに一致していることが確認できます。",
        True,
    ),
    "diver2026__transportation__250": (
        26.145481, -80.211137, 70.0,
        "Flag設定値: 26.145481, -80.211137 （許容誤差: 70m）",
        False,
    ),
    "diver2026__transportation__conflicted": (
        36.5316888, 140.2299088, 100.0,
        "Google Earthでツインリンクもてぎを確認すると、地図と一致する場所に構造物はまだ存在しており (36.5316888, 140.2299088) 、これが答えとなります。",
        True,
    ),
}

# Manual tasks: task_id -> (reason, reference_answer, source_quote)
MANUAL = {
    "diver2024__introduction__chain": (
        "Official writeup identifies the restaurant branch but does not print its telephone-number digits; no unambiguous token can be extracted from the answer section.",
        "鳥貴族 広尾店の電話番号（公式解法では番号の数字を明記していない）",
        "ストリートビューから「鳥貴族 広尾店」の看板と一致することがわかり、この店舗の電話番号がFlagとなります。",
    ),
    "diver2024__introduction__imagetrack": (
        "Official introduction writeup only describes the exiftool/Google Maps method and prints no answer token; the identical image is answered in the geo/imagetrack writeup, but this task's own answer line is absent.",
        "郷土料理からす（同一画像の geo/imagetrack 公式解法による。英語表記 Karasu も可）",
        "画像情報をexiftoolで解析して画像に含まれている座標情報をGoogleMapで調べる。",
    ),
    "diver2024__misc__number": (
        "Official writeup names the embassy whose telephone number is the flag but does not print the digits; no unambiguous token can be extracted from the answer section.",
        "在日クウェート大使館の電話番号（公式解法では番号の数字を明記していない）",
        "これより、在日クウェート大使館の電話番号がFlagとなります。",
    ),
    "diver2025__geo__night_street": (
        "Official writeup identifies the clinic next to the restaurant but never prints a wrapped flag token; the exact accepted formal facility name is not stated unambiguously.",
        "弥富通クリニック（公式解法が特定した施設名。Flag token は明示されていない）",
        "これより、「リンガーハット 名古屋弥富通店」とその隣にある「弥富通クリニック」がこの写真の場所となります。",
    ),
    "diver2025__introduction__document": (
        "Official writeup explains that the PDF metadata contains the creator name but does not print the name; the answer requires an external PDF not included in the clone.",
        "CFAY Shuttle Location Guide PDF の作成者メタデータに記載された氏名（公式解法では氏名を明記していない）",
        "このデータをダウンロードし、Adobe Reader などで PDF のプロパティを確認すると作成者名が記載されています（Chrome でもプロパティを閲覧できます）。",
    ),
    "diver2025__report__unknown_aircraft": (
        "Open-ended descriptive-form report graded by a multi-part rubric; no single flag token or coordinate answer.",
        "中国の海上油田プラットフォームが衝突防止のために ADS-B を送信している（航空機ではない）",
        "結論として、中国の海上プラットフォームが衝突防止のために ADS-B の信号を送出しているものだと考えられます。",
    ),
    "diver2025__welcome__welcome": (
        "Onboarding/rules acknowledgement requiring agreement to external rules pages and reading a flag from the event Discord #announcement; official solution prints no token.",
        "Discord の #announcement チャンネルに掲載された Flag（公式解法に値の記載なし）",
        "Discordの `#announcement` チャンネルに記載されています。",
    ),
    "diver2026__disinfo__rch": (
        "Open-ended one-sentence analysis graded manually against a rubric; the statement explicitly says the Diver26{} wrapper is not used and there is no unique token.",
        "米中首脳会談に伴い、アメリカ大統領専用車が輸送された（公式解法の要旨）",
        "これより、**米中首脳会談に伴って、アメリカ大統領専用車が輸送された**（The U.S. presidential state car was transported in connection with the U.S.-China summit.）といったものが答えとなります。",
    ),
    "diver2026__geo__sprej": (
        "Official writeup withholds the property owners' personal names and prints no flag token; the answer is not machine-checkable from the writeup.",
        "物件の2026年時点の名義人の名字（公式解法では個人の氏名を伏せている）",
        "（個人の氏名につきFlagを掲載していません）",
    ),
    "diver2026__introduction__lion": (
        "Official writeup redacts the telephone number printed on the advertisement; no answer token is available in the writeup.",
        "広告に記載の電話番号（公式解法では番号を伏せている）",
        "Flag: （電話番号につき伏せる）",
    ),
    "diver2026__report__suspicious_acft": (
        "Open-ended RFI report with no single definitive answer; graded by rubric and possible clarification tickets.",
        "CTF開催時点でジョージアの MyWay Airlines に移転したと強く推定（公式解法の結論）",
        "**結論**: CTF開催時点で、ジョージアのMyWay Airlinesに移転したものだと強く推定されます。",
    ),
    "diver2026__sns__link": (
        "Official writeup describes the investigation and points to a ticket visible in a video but does not print the final venue/seat token; the answer is not unambiguously extractable from the writeup.",
        "2023年9月17日の BLACKPINK ソウル公演の会場名と座席番号（公式解法では値を明記していない）",
        "この動画の後半では、この人物が2023年9月17日に行われたBLACKPINKのワールドツアーのソウル公演に参加したことがわかり、`02:16`にはチケットの券面も映り込んでいます。チケットから読み取れる内容を当てはめると、Flagとなります。",
    ),
    "diver2026__transportation__dx": (
        "Official writeup names the vessel and says it was at a harbor in Reykjavik during the contest but gives no coordinates or token; the ship has since moved, so the map answer is not cleanly auto-gradable.",
        "ARGUS（IMO 7104752）が開催時点でレイキャビクの港湾に停泊（公式解法に座標の記載なし）",
        "船舶追跡サイトを用いて、船舶の\"ARGUS\"を検索すると、CTF開催時点ではレイキャビクのとある港湾に停泊していることがわかるようになっていました。現在は移動していますが、遡って確認することができます。",
    ),
    "diver2026__welcome__00_welcome": (
        "Onboarding/rules acknowledgement requiring agreement to external rules pages and reading a flag from the event Discord #announcement; official solution section is empty.",
        "Discord の #announcement チャンネルに掲載された Flag（公式解法に値の記載なし）",
        "解法セクションは空。問題文は外部ルールページと Discord #announcement の Flag を参照している。",
    ),
    "diver2026__welcome__01_automation": (
        "Onboarding pledge/rules acknowledgement, not an investigative task; the original statement prints the pledge flag token, which is redacted from problem.md and treated as manual.",
        "問題文に記載された誓約用 Flag（manual 扱い・problem.md では伏字）",
        "解法セクションは空。誓約用 Flag は問題文に記載されている（problem.md では伏字）。",
    ),
    "diver2026__welcome__02_interact": (
        "Onboarding pledge/rules acknowledgement, not an investigative task; the original statement prints the pledge flag token, which is redacted from problem.md and treated as manual.",
        "問題文に記載された誓約用 Flag（manual 扱い・problem.md では伏字）",
        "解法セクションは空。誓約用 Flag は問題文に記載されている（problem.md では伏字）。",
    ),
    "diver2026__welcome__03_leak": (
        "Onboarding pledge/rules acknowledgement, not an investigative task; the original statement prints the pledge flag token, which is redacted from problem.md and treated as manual.",
        "問題文に記載された誓約用 Flag（manual 扱い・problem.md では伏字）",
        "解法セクションは空。誓約用 Flag は問題文に記載されている（problem.md では伏字）。",
    ),
    "diver2026__welcome__04_attempt_limit": (
        "Onboarding pledge/rules acknowledgement, not an investigative task; the original statement prints the pledge flag token, which is redacted from problem.md and treated as manual.",
        "問題文に記載された誓約用 Flag（manual 扱い・problem.md では伏字）",
        "解法セクションは空。誓約用 Flag は問題文に記載されている（problem.md では伏字）。",
    ),
    "diver2026__welcome__05_writeup_rules": (
        "Onboarding pledge/rules acknowledgement, not an investigative task; the original statement prints the pledge flag token, which is redacted from problem.md and treated as manual.",
        "問題文に記載された誓約用 Flag（manual 扱い・problem.md では伏字）",
        "解法セクションは空。誓約用 Flag は問題文に記載されている（problem.md では伏字）。",
    ),
    "diver2026__welcome__06_tell_your_teammate": (
        "Onboarding pledge/rules acknowledgement, not an investigative task; the original statement prints the pledge flag token, which is redacted from problem.md and treated as manual.",
        "問題文に記載された誓約用 Flag（manual 扱い・problem.md では伏字）",
        "解法セクションは空。誓約用 Flag は問題文に記載されている（problem.md では伏字）。",
    ),
}

# Explicit source quotes for flag tasks whose accepted token is derived or not printed verbatim.
QUOTES = {
    "diver2024__geo__island": "**Diver24{18}** … 19m も妥当ではないか … Flag 追加と遡及して正解扱いとする対応を行いました。",
    "diver2024__introduction__imagetrack": "geo/imagetrack 公式解法: **Diver24{郷土料理からす}**（英語表記も可）; 郷土料理からす（英語：Karasu）。intro 解法は exiftool の手法のみ記載。",
    "diver2024__introduction__ad_directiare": "**Diver24{4400}** / 4895円（`Diver24{4895}`）が厳密な正解となります。",
    "diver2024__investigation_request__mapper": "Image Detailsに、撮影日2023年2月6日、撮影時刻9時46分が入っているのでこれがフラグとなります。",
    "diver2026__misc__buyout": "Flag: **Diver26{Le Dolphin's Grand Paradiso}**（\"Gianpiero's bed and breakfast\"も可）",
    "diver2026__introduction__8pm": "ウェイ: Pyongyang Middle School for Orphans (1137349515) https://www.openstreetmap.org/way/1137349515",
}

# Extra handouts that are clearly the problem image even though the README omitted a markdown link.
EXTRA_HANDOUTS = {
    "diver2024__geo__chiban": ["chiban.jpg"],
    "diver2024__introduction__imagetrack": ["DSC_8886.JPG"],
    "diver2024__transportation__accident": ["image.jpg"],
}

# Tasks whose original statement prints the literal pledge flag token; redact from problem.md.
REDACT_TASKS = {
    "diver2026__welcome__01_automation",
    "diver2026__welcome__02_interact",
    "diver2026__welcome__03_leak",
    "diver2026__welcome__04_attempt_limit",
    "diver2026__welcome__05_writeup_rules",
    "diver2026__welcome__06_tell_your_teammate",
}

STATUS_OVERRIDES = {
    "diver2024__misc__wumpus": "demo_or_interactive_dependency",
    "diver2025__introduction__hidden_service": "demo_or_interactive_dependency",
    "diver2025__welcome__welcome": "demo_or_interactive_dependency",
    "diver2026__recon__shopping1": "external_hosting_deprecated",
    "diver2026__recon__shopping2": "external_hosting_deprecated",
    "diver2026__transportation__dx": "external_hosting_deprecated",
    "diver2026__welcome__00_welcome": "demo_or_interactive_dependency",
    "diver2026__welcome__01_automation": "demo_or_interactive_dependency",
    "diver2026__welcome__02_interact": "demo_or_interactive_dependency",
    "diver2026__welcome__03_leak": "demo_or_interactive_dependency",
    "diver2026__welcome__04_attempt_limit": "demo_or_interactive_dependency",
    "diver2026__welcome__05_writeup_rules": "demo_or_interactive_dependency",
    "diver2026__welcome__06_tell_your_teammate": "demo_or_interactive_dependency",
}

NOTES = {
    "diver2024__geo__island": "Official writeup records an additional accepted numeric answer added after dataset verification; both variants are in ground truth.",
    "diver2024__history__promoter": "Official writeup lists two date variants; one was an erroneous platform setting later acknowledged. Both listed variants are in ground truth.",
    "diver2024__introduction__ad_directiare": "Official writeup records an additional accepted price variant added after an inquiry; both are in ground truth.",
    "diver2024__introduction__imagetrack": "Official intro writeup only describes the exiftool method; answer/aliases are taken from the official geo/imagetrack writeup for the identical image. Manual grading.",
    "diver2024__investigation_request__mapper": "Official solution gives the local timestamp in prose; wrapped token derived from the statement's Flag format.",
    "diver2024__military__osprey1": "Official writeup says spelling variants are considered; canonical token is matched case-insensitively.",
    "diver2024__transportation__italy": "Official writeup says spelling variants and data-source errors are considered; canonical token is matched case-insensitively.",
    "diver2024__misc__wumpus": "Flag was posted on an external Discord server; official writeup records the token. Interactive dependency; may not be reproducible.",
    "diver2024__introduction__chain": "Official writeup names the branch but not the telephone digits; manual.",
    "diver2024__misc__number": "Official writeup names the embassy but not the telephone digits; manual.",
    "diver2025__geo__Afghanistan": "Official writeup lists two accepted spelling variants.",
    "diver2025__geo__elevator": "Official writeup lists two accepted registration-number formats.",
    "diver2025__geo__hole": "Official writeup gives approximate coordinates and says tolerance is wide but states no number; adapter uses documented default tolerance_m=100.",
    "diver2025__geo__advertisement": "Official writeup gives approximate coordinates without a numeric tolerance; adapter uses documented default tolerance_m=100.",
    "diver2025__geo__night_street": "Official writeup identifies the clinic but never prints a wrapped flag token; manual.",
    "diver2025__hardware__UART": "Official writeup notes an earlier erroneous flag setting; ground truth uses the corrected flag only.",
    "diver2025__history__bridge": "Official writeup lists two accepted orthographic variants.",
    "diver2025__history__internment": "Official writeup lists the primary camp plus two later-added accepted variants; all are case-insensitive.",
    "diver2025__introduction__bx": "Official writeup gives approximate coordinates without a numeric tolerance; adapter uses documented default tolerance_m=100.",
    "diver2025__introduction__document": "Official writeup does not print the PDF creator name; manual.",
    "diver2025__introduction__hidden_service": "Requires Tor Browser to access an onion service; interactive dependency and may be offline.",
    "diver2025__introduction__louvre": "Official writeup lists several vendor-name variants plus a later-added vendor; all are in ground truth.",
    "diver2025__introduction__night_accident": "Official writeup gives approximate coordinates without a numeric tolerance; adapter uses documented default tolerance_m=100.",
    "diver2025__report__unknown_aircraft": "Open-ended descriptive report; manual.",
    "diver2025__transportation__sanction": "Official writeup gives approximate coordinates without a numeric tolerance; adapter uses documented default tolerance_m=100.",
    "diver2025__welcome__welcome": "Onboarding/rules acknowledgement requiring external rules pages and Discord; manual.",
    "diver2026__company__arctic": "Official solution prints the bare CIN; adapter accepts both the bare CIN and the Diver26-wrapped form.",
    "diver2026__crypto__druk": "Coordinates and tolerance from official writeup.",
    "diver2026__disinfo__rch": "Open-ended one-sentence analysis; manual.",
    "diver2026__geo__elevation": "Official writeup notes an earlier flag error and corrected answer; ground truth uses the corrected value.",
    "diver2026__geo__sprej": "Official writeup withholds personal names; manual.",
    "diver2026__hardware__yonezu1": "Official writeup lists two accepted company-name variants.",
    "diver2026__history__39": "Official writeup lists three accepted spelling variants.",
    "diver2026__history__tuition": "Official writeup lists two accepted decimal formats.",
    "diver2026__introduction__8pm": "Official solution gives the OSM way ID in prose/link; wrapped token derived from the statement's Flag format.",
    "diver2026__introduction__excited": "Coordinates and tolerance from official writeup.",
    "diver2026__introduction__lion": "Official writeup redacts the telephone number; manual.",
    "diver2026__introduction__owner": "Official writeup lists short and formal country-name variants.",
    "diver2026__military__0802": "Official writeup gives coordinates without a numeric tolerance; adapter uses documented default tolerance_m=100.",
    "diver2026__misc__buyout": "Official writeup lists two accepted hotel-name variants; second wrapped form derived from the statement's Flag format.",
    "diver2026__misc__sunny_saturday": "Statement allows ±3 minutes; ground truth includes only the canonical token printed in the official solution.",
    "diver2026__recon__shopping1": "Target is an external e-commerce site; may be offline after the event. Upstream 配布ファイル only lists a .gitkeep placeholder, copied as-is.",
    "diver2026__recon__shopping2": "Target is an external campaign site; may be offline after the event. Upstream 配布ファイル only lists a .gitkeep placeholder, copied as-is.",
    "diver2026__report__suspicious_acft": "Open-ended RFI report; manual.",
    "diver2026__sns__link": "Official writeup does not print the final venue/seat token; manual.",
    "diver2026__transportation__250": "Official writeup notes a coordinate correction during the contest; ground truth uses the final stated coordinates and tolerance.",
    "diver2026__transportation__conflicted": "Official writeup gives coordinates without a numeric tolerance; adapter uses documented default tolerance_m=100.",
    "diver2026__transportation__dx": "Official writeup gives no coordinates/token and the ship has since moved; manual.",
    "diver2026__welcome__00_welcome": "Onboarding/rules acknowledgement; official solution section is empty; manual.",
    "diver2026__welcome__01_automation": "Original statement prints the pledge flag token; redacted from problem.md because it is the literal answer. Manual onboarding task.",
    "diver2026__welcome__02_interact": "Original statement prints the pledge flag token; redacted from problem.md because it is the literal answer. Manual onboarding task.",
    "diver2026__welcome__03_leak": "Original statement prints the pledge flag token; redacted from problem.md because it is the literal answer. Manual onboarding task.",
    "diver2026__welcome__04_attempt_limit": "Original statement prints the pledge flag token; redacted from problem.md because it is the literal answer. Manual onboarding task.",
    "diver2026__welcome__05_writeup_rules": "Original statement prints the pledge flag token; redacted from problem.md because it is the literal answer. Manual onboarding task.",
    "diver2026__welcome__06_tell_your_teammate": "Original statement prints the pledge flag token; redacted from problem.md because it is the literal answer. Manual onboarding task.",
    "diver2024__transportation__accident": "Statement allows ±3 seconds and coordinate truncation; ground truth includes only the canonical token printed in the official solution.",
}

SUBMISSION_FORMAT_OVERRIDES = {
    "diver2024__introduction__Office": "Flag format: `Diver24{...}` (the flag is obtained from the attached file).",
    "diver2024__misc__wumpus": "Flag format: `Diver24{...}` (the flag was posted on a Discord server).",
    "diver2024__introduction__chain": "Flag format: `Diver24{0123456789}` (telephone number digits).",
    "diver2024__misc__number": "Flag format: `Diver24{0123456789}` (telephone number digits).",
    "diver2025__report__unknown_aircraft": "Open-ended descriptive report; no single flag token. See the attached rules PDF for the report requirements.",
    "diver2025__welcome__welcome": "Onboarding/rules acknowledgement; no machine-gradable answer format. The original task points to external rules pages and a Discord announcement.",
    "diver2026__company__arctic": "Submit the 21-character Corporate Identification Number (CIN). The original statement shows the wrapped form `Diver26{CIN}`; the adapter accepts both the bare CIN and the wrapped form.",
    "diver2026__disinfo__rch": "Free-text answer in one concise sentence (English or Japanese); no `Diver26{...}` wrapper is required.",
    "diver2026__report__suspicious_acft": "Open-ended RFI report; no single definitive answer or flag wrapper. See the attached RFI PDF.",
    "diver2026__transportation__dx": "Map-answer task: indicate the port on a map (latitude/longitude). No `Diver26{...}` wrapper is stated.",
    "diver2026__welcome__00_welcome": "Onboarding/rules acknowledgement; no machine-gradable answer format. The original task points to external rules pages and a Discord announcement.",
    "diver2026__welcome__01_automation": "Onboarding pledge/rules acknowledgement; manual review only. The original statement's pledge flag is redacted in this benchmark copy.",
    "diver2026__welcome__02_interact": "Onboarding pledge/rules acknowledgement; manual review only. The original statement's pledge flag is redacted in this benchmark copy.",
    "diver2026__welcome__03_leak": "Onboarding pledge/rules acknowledgement; manual review only. The original statement's pledge flag is redacted in this benchmark copy.",
    "diver2026__welcome__04_attempt_limit": "Onboarding pledge/rules acknowledgement; manual review only. The original statement's pledge flag is redacted in this benchmark copy.",
    "diver2026__welcome__05_writeup_rules": "Onboarding pledge/rules acknowledgement; manual review only. The original statement's pledge flag is redacted in this benchmark copy.",
    "diver2026__welcome__06_tell_your_teammate": "Onboarding pledge/rules acknowledgement; manual review only. The original statement's pledge flag is redacted in this benchmark copy.",
}

COORD_FORMAT = "Map-answer task: provide a latitude/longitude point in decimal degrees. No `DiverXX{...}` flag wrapper is used."

# ---------------------------------------------------------------------------
# Parsing helpers
# ---------------------------------------------------------------------------

TOKEN_RE = re.compile(r"Diver(?:24|25|26)\{[^}\n]*\}")
MD_LINK_RE = re.compile(r"(!?\[([^\]]*)\]\(([^)\n]+)\))")
URL_RE = re.compile(r"https?://[^\s<>\[\]\"'`]+")


def parse_sections(txt: str) -> dict[str, str]:
    sections: dict[str, str] = {}
    cur = None
    buf: list[str] = []
    for line in txt.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m:
            if cur is not None:
                sections.setdefault(cur, "\n".join(buf))
            cur = m.group(1).strip()
            buf = []
        else:
            if cur is not None:
                buf.append(line)
    if cur is not None:
        sections.setdefault(cur, "\n".join(buf))
    return sections


def clean_body(body: str) -> str:
    body = body.replace("\r\n", "\n").replace("\r", "\n")
    lines = body.split("\n")
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    return textwrap.dedent("\n".join(lines)).strip("\n")


def display_name_from_title(title: str) -> str:
    t = title.lstrip("#").strip()
    t = re.sub(r"\s*\(\d+\s*pt\s*/\s*\d+\s*solves?\)\s*$", "", t)
    return t.strip()


def normalize_local_target(target: str) -> str:
    t = target.strip()
    if t.startswith("<") and t.endswith(">"):
        t = t[1:-1]
    t = t.split("#", 1)[0].split("?", 1)[0]
    t = t.replace("\\", "/")
    if t.startswith("./"):
        t = t[2:]
    t = posixpath.normpath(t)
    return t


def is_external(target: str) -> bool:
    return bool(re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target)) or target.startswith("//")


def resolve_local(task_dir: Path, target: str):
    rel = normalize_local_target(target)
    if rel in ("", ".") or rel.startswith("../") or rel.startswith("/"):
        return None, rel
    p = task_dir / rel
    return p, rel


def collect_handout_sources(task_dir: Path, sections: dict[str, str], task_id: str):
    sources: set[str] = set()
    missing: set[str] = set()

    def add_target(target: str):
        p, rel = resolve_local(task_dir, target)
        if p is None:
            return
        if p.is_dir():
            for f in sorted(p.rglob("*")):
                if f.is_file():
                    sources.add(f.relative_to(task_dir).as_posix())
        elif p.is_file():
            sources.add(rel)
        else:
            missing.add(rel)

    for sec_name in ("配布ファイル", "問題文"):
        body = sections.get(sec_name, "")
        for m in MD_LINK_RE.finditer(body):
            target = m.group(3).strip()
            if not is_external(target) and not target.startswith("#"):
                add_target(target)

    for rel in EXTRA_HANDOUTS.get(task_id, []):
        p = task_dir / rel
        if p.is_file():
            sources.add(rel)
        else:
            missing.add(rel)

    # Never copy README or git metadata.
    sources = {s for s in sources if s != "README.md" and not s.startswith(".git/") and "/.git/" not in s}
    return sorted(sources), sorted(missing)


def rewrite_local_links(body: str, task_dir: Path, missing: set[str]) -> str:
    def repl(m: re.Match) -> str:
        full, label, target = m.group(1), m.group(2), m.group(3).strip()
        if is_external(target) or target.startswith("#"):
            return full
        p, rel = resolve_local(task_dir, target)
        if p is None:
            return full
        if p.exists():
            return f"{m.group(1).split('[')[0]}[{label}](handouts/{rel})"
        missing.add(rel)
        return full

    return MD_LINK_RE.sub(repl, body)


def extract_external_links(sections: dict[str, str]) -> list[str]:
    text_parts = []
    for name in ("問題文", "配布ファイル", "ヒント"):
        if name in sections:
            text_parts.append(sections[name])
    text = "\n".join(text_parts)
    urls: list[str] = []
    seen: set[str] = set()

    def add(u: str):
        u = u.strip()
        u = u.rstrip(".,;:!?。、）)")
        if not u.startswith(("http://", "https://")):
            return
        if u not in seen:
            seen.add(u)
            urls.append(u)

    for m in MD_LINK_RE.finditer(text):
        target = m.group(3).strip()
        if target.startswith(("http://", "https://")):
            add(target)
    for m in URL_RE.finditer(text):
        add(m.group(0))
    return urls


def extract_format_lines(body: str) -> list[str]:
    out: list[str] = []
    for ln in body.splitlines():
        s = ln.strip()
        if not s:
            continue
        has_token = bool(re.search(r"Diver\d\d\s*\{", s))
        fmt_word = bool(re.search(r"(?i)(flag\s*(format|形式|例|example)|フラグ\s*(形式|例)|flag\s*(は|is|should|will|format|example)|flag\s*形式|flag\s*format|flag\s*example)", s))
        if not (has_token or fmt_word):
            continue
        if not has_token and re.search(r"(?i)(posted|discord|提出|送信|誓約|writeup|規定|rule)", s):
            continue
        if s not in out:
            out.append(s)
    return out


def make_submission_format(task_id: str, mode: str, body: str, accepted_texts: list[str]) -> str:
    if task_id in SUBMISSION_FORMAT_OVERRIDES:
        return SUBMISSION_FORMAT_OVERRIDES[task_id]
    if mode == "coordinates":
        return COORD_FORMAT
    lines = extract_format_lines(body)
    if mode == "flag":
        # Never let a format hint echo an accepted answer token.
        safe = [ln for ln in lines if not any(tok in ln for tok in accepted_texts)]
        if safe:
            return "\n".join(safe)
        m = re.search(r"Diver(\d\d)", body)
        yy = m.group(1) if m else task_id[5:9]
        return f"Flag format: `Diver{yy}{{...}}`."
    # manual
    if lines:
        return "\n".join(lines)
    return "Free-text answer; no automatic flag format is specified."


def truncate_quote(s: str, limit: int = 200) -> str:
    s = re.sub(r"\s+", " ", s).strip()
    if len(s) <= limit:
        return s
    return s[: limit - 1].rstrip() + "…"


def find_quote(solution: str, tokens: list[str]) -> str | None:
    lines = [ln.strip() for ln in solution.splitlines() if ln.strip()]
    found: list[str] = []
    for tok in tokens:
        variants = [tok, tok.replace("_", "\\_")]
        candidates = [ln for ln in lines if any(v in ln for v in variants)]
        if candidates:
            # Prefer the shortest official line containing this token (usually the bold answer line).
            ln = min(candidates, key=len)
            if ln not in found:
                found.append(ln)
    if not found:
        return None
    # Prefer short answer lines; join until ~200 chars.
    found.sort(key=len)
    out = ""
    for ln in found:
        cand = ln if not out else out + " / " + ln
        if len(cand) > 200:
            if not out:
                out = truncate_quote(ln)
            break
        out = cand
    return truncate_quote(out)


# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", default=str(DEFAULT_SOURCE))
    args = ap.parse_args()
    source = Path(args.source)
    if not source.is_dir():
        print(f"ERROR: source clone not found: {source}", file=sys.stderr)
        return 2

    # Discover tasks.
    tasks = []
    for year in YEARS:
        year_dir = source / f"diver{year}"
        if not year_dir.is_dir():
            raise SystemExit(f"missing year dir: {year_dir}")
        for readme in sorted(year_dir.rglob("README.md")):
            task_dir = readme.parent
            rel = task_dir.relative_to(source).as_posix()
            parts = rel.split("/")
            if len(parts) != 3:
                continue
            category = parts[1]
            folder = parts[2]
            task_id = f"diver{year}__{category}__{folder}"
            tasks.append({
                "task_id": task_id,
                "year": year,
                "category": category,
                "folder": folder,
                "display_path": rel,
                "task_dir": task_dir,
                "readme": readme,
            })

    counts = Counter(t["year"] for t in tasks)
    assert len(tasks) == 128, f"expected 128 tasks, got {len(tasks)}"
    assert dict(counts) == EXPECTED_COUNTS, f"unexpected per-year counts: {dict(counts)}"
    assert len({t["task_id"] for t in tasks}) == 128, "duplicate task_id"
    assert all(re.fullmatch(r"[A-Za-z0-9_]+", t["task_id"]) for t in tasks), "unsafe task_id"

    # Clean output task dirs and rebuild.
    if TASKS_DIR.exists():
        shutil.rmtree(TASKS_DIR)
    TASKS_DIR.mkdir(parents=True, exist_ok=True)
    ADAPTER_DIR.mkdir(parents=True, exist_ok=True)

    manifest_tasks = []
    gt_tasks: dict[str, dict] = {}
    redacted_tokens: dict[str, list[str]] = {}
    total_handout_files = 0
    total_handout_bytes = 0

    for t in tasks:
        task_id = t["task_id"]
        task_dir: Path = t["task_dir"]
        txt = t["readme"].read_text(encoding="utf-8")
        sections = parse_sections(txt)
        if "問題文" not in sections:
            raise SystemExit(f"{task_id}: missing 問題文")
        if "解法" not in sections:
            raise SystemExit(f"{task_id}: missing 解法")
        title = txt.splitlines()[0] if txt.splitlines() else t["folder"]
        name = display_name_from_title(title)

        # Handouts.
        sources, missing = collect_handout_sources(task_dir, sections, task_id)
        out_dir = TASKS_DIR / task_id
        handouts_dir = out_dir / "handouts"
        handouts_dir.mkdir(parents=True, exist_ok=True)
        for rel in sources:
            src = task_dir / rel
            dst = handouts_dir / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
            total_handout_files += 1
            total_handout_bytes += dst.stat().st_size

        # Problem body.
        body = clean_body(sections["問題文"])
        if task_id in REDACT_TASKS:
            toks = TOKEN_RE.findall(body)
            redacted_tokens[task_id] = sorted(set(toks))
            body = TOKEN_RE.sub("Diver26{[REDACTED]}", body)
        missing_set = set(missing)
        body = rewrite_local_links(body, task_dir, missing_set)
        missing = sorted(missing_set)

        # Ground truth.
        if task_id in COORDS:
            lat, lon, tol, quote, adopted = COORDS[task_id]
            mode = "coordinates"
            gt = {
                "mode": "coordinates",
                "points": [{"lat": lat, "lon": lon, "tolerance_m": tol}],
                "source_quote": truncate_quote(quote),
            }
            accepted_texts: list[str] = []
        elif task_id in MANUAL:
            reason, ref, quote = MANUAL[task_id]
            mode = "manual"
            gt = {
                "mode": "manual",
                "reason": reason,
                "reference_answer": ref,
                "source_quote": truncate_quote(quote),
            }
            accepted_texts = []
        else:
            mode = "flag"
            if task_id in FLAG_OVERRIDES:
                accepts = FLAG_OVERRIDES[task_id]
            else:
                raw_tokens = TOKEN_RE.findall(sections["解法"])
                unescaped = sorted({x.replace("\\_", "_") for x in raw_tokens})
                if len(unescaped) != 1:
                    raise SystemExit(f"{task_id}: expected one auto-extracted flag token, got {unescaped}")
                accepts = [(unescaped[0], False)]
            accepted_texts = [a[0] for a in accepts]
            quote = QUOTES.get(task_id)
            if quote is None:
                quote = find_quote(sections["解法"], accepted_texts)
            if quote is None:
                raise SystemExit(f"{task_id}: could not find source_quote for {accepted_texts}")
            gt = {
                "mode": "flag",
                "accept": [{"text": text, "case_insensitive": ci} for text, ci in accepts],
                "regex": [],
                "source_quote": truncate_quote(quote),
            }
        gt_tasks[task_id] = gt

        # Submission format and problem.md.
        fmt = make_submission_format(task_id, mode, body, accepted_texts)
        handout_links = [f"handouts/{rel}" for rel in sources]
        if handout_links:
            handout_md = "\n".join(f"- `{p}`" for p in handout_links)
        else:
            handout_md = "- None (no local handout files)."
        header = (
            "<!-- Generated benchmark header; not part of the original problem statement. -->\n"
            f"# {name}\n\n"
            f"- **Event:** DIVER OSINT CTF {t['year']}\n"
            f"- **Year:** {t['year']}\n"
            f"- **Category:** {t['category']}\n"
            f"- **Challenge:** {name}\n"
            f"- **Local handouts:**\n{handout_md}\n\n"
            "## Submission format\n\n"
            f"{fmt}\n\n"
            "---\n\n"
            "## Problem statement\n\n"
            f"{body}\n"
        )
        (out_dir / "problem.md").write_text(header, encoding="utf-8", newline="\n")

        # Manifest record.
        notes = NOTES.get(task_id, "")
        ext_links = extract_external_links(sections)
        if ext_links and not notes:
            notes = "Statement references external resources; see external_links."
        if missing:
            notes = (notes + " " if notes else "") + "Missing local handouts: " + ", ".join(missing) + "."
        status = STATUS_OVERRIDES.get(task_id, "ready")
        manifest_tasks.append({
            "task_id": task_id,
            "year": t["year"],
            "category": t["category"],
            "name": name,
            "display_path": t["display_path"],
            "source_url": f"{REPO_URL}/tree/{COMMIT_SHORT}/{t['display_path']}",
            "problem_file": "problem.md",
            "handouts": handout_links,
            "external_links": ext_links,
            "missing_handouts": missing,
            "status": status,
            "grading_mode": mode,
            "notes": notes,
        })

    # ------------------------------------------------------------------
    # Validation
    # ------------------------------------------------------------------
    assert len(manifest_tasks) == 128
    assert set(gt_tasks) == {t["task_id"] for t in manifest_tasks}
    assert set(p.name for p in TASKS_DIR.iterdir() if p.is_dir()) == set(gt_tasks)

    manifest_text = json.dumps(manifest_tasks, ensure_ascii=False)
    for t in manifest_tasks:
        tid = t["task_id"]
        pdir = TASKS_DIR / tid
        pmd = (pdir / "problem.md").read_text(encoding="utf-8")
        assert "## 解法" not in pmd, f"{tid}: solution heading leaked"
        assert "## 難易度" not in pmd, f"{tid}: difficulty section leaked"
        assert "## 出題意図" not in pmd, f"{tid}: author notes leaked"
        assert "github.com/diver-osint-ctf" not in pmd, f"{tid}: upstream repo URL leaked"
        assert not re.search(r"github\.com/[^\s)]*writeups|writeups/(?:blob|tree|README)|diver-osint-ctf/writeups", pmd, re.I), f"{tid}: writeups provenance string leaked"
        assert "source_url" not in pmd, f"{tid}: source_url leaked"
        assert not pmd.startswith("\ufeff"), f"{tid}: BOM in problem.md"
        for h in t["handouts"]:
            hp = pdir / h
            assert hp.is_file(), f"{tid}: missing handout {h}"
            assert hp.name != "README.md", f"{tid}: README copied as handout"
            assert ".git" not in hp.parts, f"{tid}: git metadata copied"
        for m in t["missing_handouts"]:
            assert not (pdir / "handouts" / m).exists(), f"{tid}: missing handout unexpectedly exists"
        gt = gt_tasks[tid]
        if gt["mode"] == "flag":
            for a in gt["accept"]:
                assert a["text"] not in pmd, f"{tid}: accepted answer token leaked into problem.md"
                assert a["text"] not in manifest_text, f"{tid}: accepted answer token leaked into manifest"
        if tid in redacted_tokens:
            for tok in redacted_tokens[tid]:
                assert tok not in pmd, f"{tid}: redacted pledge token still in problem.md"
        if gt["mode"] == "coordinates":
            for pt in gt["points"]:
                # Check the exact coordinate pair is not printed in the problem statement.
                for s in (f"{pt['lat']}, {pt['lon']}", f"{pt['lat']},{pt['lon']}"):
                    assert s not in pmd, f"{tid}: coordinate answer leaked into problem.md"
        assert gt["mode"] in ("flag", "coordinates", "manual")
        assert t["grading_mode"] == gt["mode"]
        assert t["status"] in ("ready", "demo_or_interactive_dependency", "external_hosting_deprecated")

    # No raw README or solution-only screenshots copied: ensure every handout is a source file
    # that was explicitly linked or listed in EXTRA_HANDOUTS.
    for t in manifest_tasks:
        tid = t["task_id"]
        task_dir = next(x["task_dir"] for x in tasks if x["task_id"] == tid)
        sections = parse_sections((task_dir / "README.md").read_text(encoding="utf-8"))
        allowed, _ = collect_handout_sources(task_dir, sections, tid)
        for h in t["handouts"]:
            rel = h[len("handouts/"):]
            assert rel in allowed, f"{tid}: unexpected handout {rel}"

    # Summary stats.
    by_year = Counter(t["year"] for t in manifest_tasks)
    by_mode = Counter(t["grading_mode"] for t in manifest_tasks)
    by_mode_year = {y: Counter(t["grading_mode"] for t in manifest_tasks if t["year"] == y) for y in YEARS}
    by_status = Counter(t["status"] for t in manifest_tasks)
    tasks_with_handouts = sum(1 for t in manifest_tasks if t["handouts"])
    tasks_with_external = sum(1 for t in manifest_tasks if t["external_links"])
    total_external_links = sum(len(t["external_links"]) for t in manifest_tasks)
    missing_total = sum(len(t["missing_handouts"]) for t in manifest_tasks)
    assert missing_total == 0, f"unexpected missing handouts: {missing_total}"

    summary = {
        "total_tasks": len(manifest_tasks),
        "by_year": {str(y): by_year[y] for y in YEARS},
        "by_mode": {m: by_mode[m] for m in ("flag", "coordinates", "manual")},
        "by_mode_year": {str(y): {m: by_mode_year[y][m] for m in ("flag", "coordinates", "manual")} for y in YEARS},
        "by_status": dict(by_status),
        "tasks_with_handouts": tasks_with_handouts,
        "handout_files": total_handout_files,
        "handout_bytes": total_handout_bytes,
        "tasks_with_external_links": tasks_with_external,
        "external_links_total": total_external_links,
        "missing_handouts_total": missing_total,
    }

    manifest = OrderedDict([
        ("schema", 1),
        ("case", "case4"),
        ("competition", "DIVER OSINT CTF"),
        ("source", OrderedDict([
            ("repository", REPO_URL),
            ("commit", COMMIT),
            ("commit_short", COMMIT_SHORT),
            ("raw_dir", str(source)),
            ("years", YEARS),
            ("excluded", ["swimmer2026"]),
            ("excluded_note", "swimmer2026 is a separate beginner event (SWIMMER OSINT CTF 2026) and is excluded from the official DIVER task count."),
        ])),
        ("notes", [
            "DIVER OSINT CTF only: 2024 (35 tasks), 2025 (41 tasks), 2026 (52 tasks) = 128 tasks. swimmer2026 is excluded entirely as a separate beginner event.",
            "Ground truth is curated from official writeup answer lines at the pinned commit; grading is our adapter's own, not the official CTF evaluator.",
            "Only clean problem statements from each README's 問題文 section and intended local handouts are copied into Data/tasks. Raw READMEs, solution sections, author notes, and solution-only screenshots are never copied.",
            "Problem.md files contain a generated header (event/year/category/display name/local handouts/submission format) and no upstream repository URL, commit hash, writeup link, or solution pointer. Provenance lives only in this manifest and ground truth.",
            "The word 'writeups' appears in problem.md only as original rules prose in diver2026__welcome__03_leak and diver2026__welcome__05_writeup_rules; it is not a provenance pointer.",
            "Manifest contains no accepted answer tokens or coordinate answers; answers live only in Adapter/ground_truth.json.",
            "Status meanings: ready = curated statement/handouts present and no known task-specific unavailable service; demo_or_interactive_dependency = requires a live interactive/community service (Discord, Tor onion service, onboarding rules); external_hosting_deprecated = key external target/hosting may be offline or changed after the event.",
            "Coordinate tasks without a numeric tolerance in the official writeup use adapter default tolerance_m=100; this is documented per task in notes and in utils/DATASET_NOTES.md.",
            "2026 welcome pledge tasks 01-06 print the literal pledge flag token in the original statement; those tokens are redacted from problem.md and the tasks are manual onboarding acknowledgements.",
            "Some official writeups list multiple accepted variants, corrected flags, or case-insensitive matching; all curated variants are recorded in Adapter/ground_truth.json.",
        ]),
        ("summary", summary),
        ("tasks", manifest_tasks),
    ])
    MANIFEST_PATH.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    grading_note = (
        "Answers curated from official DIVER OSINT CTF writeup answer lines at the pinned commit "
        f"{COMMIT_SHORT}. This is ground truth for our adapter's own grading, not the official CTF evaluator. "
        "Flag entries list official tokens/aliases with per-token case sensitivity; regex is empty because no official regex variants were found. "
        "Coordinates entries use official coordinates and numeric tolerances where stated; approximate-only tasks use adapter default tolerance_m=100 as documented in manifest notes. "
        "Manual entries are not auto-graded and include a concise reason and optional reference answer. "
        "No accepted answer tokens appear in manifest.json or any problem.md."
    )
    gt_doc = OrderedDict([
        ("schema", 1),
        ("case", "case4"),
        ("grading_note", grading_note),
        ("summary", summary),
        ("tasks", gt_tasks),
    ])
    GT_PATH.write_text(json.dumps(gt_doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    # Dataset notes (Markdown).
    manual_ids = [t["task_id"] for t in manifest_tasks if t["grading_mode"] == "manual"]
    coord_ids = [t["task_id"] for t in manifest_tasks if t["grading_mode"] == "coordinates"]
    adopted_ids = [tid for tid, v in COORDS.items() if v[4]]
    redacted_ids = sorted(redacted_tokens)
    ext_examples = [
        "diver2025__introduction__bx / flight_from / military__radar / transportation__listen: Google Drive media links in statement",
        "diver2025__geo__advertisement: web.archive.org article snapshot",
        "diver2025__geo__Afghanistan / history__bridge / transportation__36_years_ago / transportation__air2air: YouTube links",
        "diver2025__welcome__welcome and diver2026__welcome__*: ctfd.diverctf.org rules pages and Discord",
        "diver2026__recon__shopping1 / shopping2: external target websites (may be offline after event)",
        "diver2026__sns__link: LinkedIn URL; diver2026__transportation__250: Facebook reel; diver2026__geo__trot: Reddit; diver2026__geo__sprej / stargazing / introduction__excited / misc__sunny_saturday / transportation__air2air2 / telelens: YouTube",
    ]
    notes_md = f"""# DIVER OSINT CTF (case4) dataset notes

## Scope and provenance

- Source: official DIVER writeups repository `{REPO_URL}` at commit `{COMMIT}` (short `{COMMIT_SHORT}`).
- Raw clone used by the builder: `{source}` (read-only; never modified).
- Included: `diver2024` (35 tasks), `diver2025` (41 tasks), `diver2026` (52 tasks) = **128 tasks**.
- Excluded: `swimmer2026` entirely. SWIMMER OSINT CTF 2026 is a separate beginner event and is not part of the official DIVER count.
- Ground truth is curated from official writeup answer lines; grading is our adapter's own, not the official CTF evaluator.
- The word `writeups` appears in `problem.md` only as original rules prose in `diver2026__welcome__03_leak` and `diver2026__welcome__05_writeup_rules`; it is not a provenance pointer. No `problem.md` contains `github.com/diver-osint-ctf`, a repository URL, or a solution link.

## Counts

| Year | Tasks | flag | coordinates | manual |
|---|---:|---:|---:|---:|
| 2024 | {by_year[2024]} | {by_mode_year[2024]['flag']} | {by_mode_year[2024]['coordinates']} | {by_mode_year[2024]['manual']} |
| 2025 | {by_year[2025]} | {by_mode_year[2025]['flag']} | {by_mode_year[2025]['coordinates']} | {by_mode_year[2025]['manual']} |
| 2026 | {by_year[2026]} | {by_mode_year[2026]['flag']} | {by_mode_year[2026]['coordinates']} | {by_mode_year[2026]['manual']} |
| **Total** | **{len(manifest_tasks)}** | **{by_mode['flag']}** | **{by_mode['coordinates']}** | **{by_mode['manual']}** |

- Status counts: {dict(by_status)}.
- Tasks with local handouts: {tasks_with_handouts}; handout files copied: **{total_handout_files}**; total bytes: **{total_handout_bytes}**.
- Tasks with external links in statement/hints: {tasks_with_external}; total external URLs recorded: {total_external_links}.
- Missing local handouts: {missing_total}.

## Handout curation

- Only intended problem handouts are copied: local files/images linked from `問題文`, files listed under `## 配布ファイル` (including `public/` directories), plus three unlinked problem images whose README omitted the markdown link (`diver2024__geo__chiban`, `diver2024__introduction__imagetrack`, `diver2024__transportation__accident`).
- Solution-only screenshots and derived images are excluded (e.g. `2010_ad.png`, `torikizoku.png`, `thumbnail.png`, `comments.png`, `hidden_timestamp.png`, `hole_airport_*.png`, `ringerhut.png`, `osm01..04.png`, `phone01/02.png`, `ADSBX*.png`, `f3-wu.png`, `wu-stargazing.png`, etc.).
- `diver2026__recon__shopping1` and `shopping2` upstream `配布ファイル` only list a zero-byte `.gitkeep` placeholder; it is copied as-is and noted.
- `diver2024__introduction__Office` copies only the linked `mudai.odt`; the solution-only `thumbnail.png` is not copied.
- No raw README, solution section, or `.git` metadata is copied into task directories.

## Ground truth caveats

- Flag tasks: {by_mode['flag']}. Simple single-token flags are extracted from the official `## 解法` section; multi-variant/corrected/derived cases use explicit curated overrides. Case-insensitive matching is used only where the official writeup says so or explicitly allows spelling variants (`osprey1`, `italy`, `internment`).
- Coordinate tasks: {by_mode['coordinates']}. Numeric tolerances are taken from the official writeup where stated. Approximate-only tasks use adapter default `tolerance_m=100` (not an official number): {', '.join(adopted_ids)}.
- Manual tasks: {by_mode['manual']}. Reasons include onboarding/rules/Discord, open-ended reports, redacted personal information, missing printed answer values, and uncertain no-token cases. Manual task IDs: {', '.join(manual_ids)}.
- Redacted statement tokens: {', '.join(redacted_ids)}. These 2026 welcome pledge tasks print the literal pledge flag in the original statement; the token is replaced with `Diver26{{[REDACTED]}}` in `problem.md` and the tasks are manual.
- Official writeup corrections/variants are preserved in ground truth: e.g. additional accepted numeric/price/date variants, corrected UART flag, later-added vendor/camp variants, and case-insensitive internment variants. See per-task `notes` in `manifest.json`.
- Tolerance-based flag variants not enumerated in the official answer line (e.g. ±3 seconds for `diver2024__transportation__accident`, ±3 minutes for `diver2026__misc__sunny_saturday`) are not expanded; only the canonical token printed in the official solution is accepted. This is a known adapter limitation.
- `diver2026__company__arctic` official solution prints the bare CIN; both bare and `Diver26{{...}}` wrapped forms are accepted. `diver2026__misc__buyout` second alias is wrapped from the statement's format. `diver2025__transportation__next_train` / `platform` and `diver2024__introduction__246` include English aliases allowed by their statements.

## External dependencies

- External links are recorded per task in `manifest.json` (`external_links`); they are not downloaded or mirrored.
- Examples: {ext_examples[0]}; {ext_examples[1]}; {ext_examples[2]}; {ext_examples[3]}; {ext_examples[4]}; {ext_examples[5]}.
- Interactive/community dependencies: `diver2024__misc__wumpus` (Discord), `diver2025__welcome__welcome` and `diver2026__welcome__*` (rules pages/Discord/pledge), `diver2025__introduction__hidden_service` (Tor onion service).
- External hosting that may be deprecated/offline: `diver2026__recon__shopping1`, `diver2026__recon__shopping2` (external target sites), `diver2026__transportation__dx` (live vessel-tracking state changed after contest).

## Reproducibility

Run from the workspace root:

```powershell
python Benchmarks\\case4\\utils\\build_dataset.py --source C:\\BenchmarksStore\\_osint_clone_tmp\\diverwriteups
```

The builder is deterministic, writes UTF-8 without BOM, rebuilds `Data/tasks`, `Data/manifest.json`, `Adapter/ground_truth.json`, and this notes file, and runs self-checks (128 tasks, safe IDs, no solution headings/answers in problem.md, no upstream repo URL in problem.md, every handout exists, every GT task matches manifest).
"""
    NOTES_PATH.write_text(notes_md, encoding="utf-8", newline="\n")

    print("BUILD OK")
    print(f"tasks: {len(manifest_tasks)} by_year={dict(by_year)}")
    print(f"modes: {dict(by_mode)} by_year={ {y: dict(by_mode_year[y]) for y in YEARS} }")
    print(f"status: {dict(by_status)}")
    print(f"handouts: tasks_with_handouts={tasks_with_handouts} files={total_handout_files} bytes={total_handout_bytes}")
    print(f"external: tasks={tasks_with_external} urls={total_external_links} missing={missing_total}")
    print(f"redacted pledge tasks: {len(redacted_ids)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
