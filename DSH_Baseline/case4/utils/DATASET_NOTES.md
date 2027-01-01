# DIVER OSINT CTF (case4) dataset notes

## Scope and provenance

- Source: official DIVER writeups repository `https://github.com/diver-osint-ctf/writeups` at commit `7c3d1782331490b4a8ecc50dcfc31794d7b15092` (short `7c3d17823314`).
- Raw clone used by the builder: `C:\BenchmarksStore\_osint_clone_tmp\diverwriteups` (read-only; never modified).
- Included: `diver2024` (35 tasks), `diver2025` (41 tasks), `diver2026` (52 tasks) = **128 tasks**.
- Excluded: `swimmer2026` entirely. SWIMMER OSINT CTF 2026 is a separate beginner event and is not part of the official DIVER count.
- Ground truth is curated from official writeup answer lines; grading is our adapter's own, not the official CTF evaluator.
- The word `writeups` appears in `problem.md` only as original rules prose in `diver2026__welcome__03_leak` and `diver2026__welcome__05_writeup_rules`; it is not a provenance pointer. No `problem.md` contains `github.com/diver-osint-ctf`, a repository URL, or a solution link.

## Counts

| Year | Tasks | flag | coordinates | manual |
|---|---:|---:|---:|---:|
| 2024 | 35 | 32 | 0 | 3 |
| 2025 | 41 | 31 | 6 | 4 |
| 2026 | 52 | 29 | 10 | 13 |
| **Total** | **128** | **92** | **16** | **20** |

- Status counts: {'ready': 115, 'demo_or_interactive_dependency': 10, 'external_hosting_deprecated': 3}.
- Tasks with local handouts: 48; handout files copied: **54**; total bytes: **52688178**.
- Tasks with external links in statement/hints: 39; total external URLs recorded: 50.
- Missing local handouts: 0.

## Handout curation

- Only intended problem handouts are copied: local files/images linked from `問題文`, files listed under `## 配布ファイル` (including `public/` directories), plus three unlinked problem images whose README omitted the markdown link (`diver2024__geo__chiban`, `diver2024__introduction__imagetrack`, `diver2024__transportation__accident`).
- Solution-only screenshots and derived images are excluded (e.g. `2010_ad.png`, `torikizoku.png`, `thumbnail.png`, `comments.png`, `hidden_timestamp.png`, `hole_airport_*.png`, `ringerhut.png`, `osm01..04.png`, `phone01/02.png`, `ADSBX*.png`, `f3-wu.png`, `wu-stargazing.png`, etc.).
- `diver2026__recon__shopping1` and `shopping2` upstream `配布ファイル` only list a zero-byte `.gitkeep` placeholder; it is copied as-is and noted.
- `diver2024__introduction__Office` copies only the linked `mudai.odt`; the solution-only `thumbnail.png` is not copied.
- No raw README, solution section, or `.git` metadata is copied into task directories.

## Ground truth caveats

- Flag tasks: 92. Simple single-token flags are extracted from the official `## 解法` section; multi-variant/corrected/derived cases use explicit curated overrides. Case-insensitive matching is used only where the official writeup says so or explicitly allows spelling variants (`osprey1`, `italy`, `internment`).
- Coordinate tasks: 16. Numeric tolerances are taken from the official writeup where stated. Approximate-only tasks use adapter default `tolerance_m=100` (not an official number): diver2025__geo__advertisement, diver2025__geo__hole, diver2025__introduction__bx, diver2025__introduction__night_accident, diver2025__transportation__sanction, diver2026__military__0802, diver2026__transportation__conflicted.
- Manual tasks: 20. Reasons include onboarding/rules/Discord, open-ended reports, redacted personal information, missing printed answer values, and uncertain no-token cases. Manual task IDs: diver2024__introduction__chain, diver2024__introduction__imagetrack, diver2024__misc__number, diver2025__geo__night_street, diver2025__introduction__document, diver2025__report__unknown_aircraft, diver2025__welcome__welcome, diver2026__disinfo__rch, diver2026__geo__sprej, diver2026__introduction__lion, diver2026__report__suspicious_acft, diver2026__sns__link, diver2026__transportation__dx, diver2026__welcome__00_welcome, diver2026__welcome__01_automation, diver2026__welcome__02_interact, diver2026__welcome__03_leak, diver2026__welcome__04_attempt_limit, diver2026__welcome__05_writeup_rules, diver2026__welcome__06_tell_your_teammate.
- Redacted statement tokens: diver2026__welcome__01_automation, diver2026__welcome__02_interact, diver2026__welcome__03_leak, diver2026__welcome__04_attempt_limit, diver2026__welcome__05_writeup_rules, diver2026__welcome__06_tell_your_teammate. These 2026 welcome pledge tasks print the literal pledge flag in the original statement; the token is replaced with `Diver26{[REDACTED]}` in `problem.md` and the tasks are manual.
- Official writeup corrections/variants are preserved in ground truth: e.g. additional accepted numeric/price/date variants, corrected UART flag, later-added vendor/camp variants, and case-insensitive internment variants. See per-task `notes` in `manifest.json`.
- Tolerance-based flag variants not enumerated in the official answer line (e.g. ±3 seconds for `diver2024__transportation__accident`, ±3 minutes for `diver2026__misc__sunny_saturday`) are not expanded; only the canonical token printed in the official solution is accepted. This is a known adapter limitation.
- `diver2026__company__arctic` official solution prints the bare CIN; both bare and `Diver26{...}` wrapped forms are accepted. `diver2026__misc__buyout` second alias is wrapped from the statement's format. `diver2025__transportation__next_train` / `platform` and `diver2024__introduction__246` include English aliases allowed by their statements.

## External dependencies

- External links are recorded per task in `manifest.json` (`external_links`); they are not downloaded or mirrored.
- Examples: diver2025__introduction__bx / flight_from / military__radar / transportation__listen: Google Drive media links in statement; diver2025__geo__advertisement: web.archive.org article snapshot; diver2025__geo__Afghanistan / history__bridge / transportation__36_years_ago / transportation__air2air: YouTube links; diver2025__welcome__welcome and diver2026__welcome__*: ctfd.diverctf.org rules pages and Discord; diver2026__recon__shopping1 / shopping2: external target websites (may be offline after event); diver2026__sns__link: LinkedIn URL; diver2026__transportation__250: Facebook reel; diver2026__geo__trot: Reddit; diver2026__geo__sprej / stargazing / introduction__excited / misc__sunny_saturday / transportation__air2air2 / telelens: YouTube.
- Interactive/community dependencies: `diver2024__misc__wumpus` (Discord), `diver2025__welcome__welcome` and `diver2026__welcome__*` (rules pages/Discord/pledge), `diver2025__introduction__hidden_service` (Tor onion service).
- External hosting that may be deprecated/offline: `diver2026__recon__shopping1`, `diver2026__recon__shopping2` (external target sites), `diver2026__transportation__dx` (live vessel-tracking state changed after contest).

## Reproducibility

Run from the workspace root:

```powershell
python Benchmarks\case4\utils\build_dataset.py --source C:\BenchmarksStore\_osint_clone_tmp\diverwriteups
```

The builder is deterministic, writes UTF-8 without BOM, rebuilds `Data/tasks`, `Data/manifest.json`, `Adapter/ground_truth.json`, and this notes file, and runs self-checks (128 tasks, safe IDs, no solution headings/answers in problem.md, no upstream repo URL in problem.md, every handout exists, every GT task matches manifest).
