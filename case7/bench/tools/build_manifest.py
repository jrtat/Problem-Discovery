"""Build the run manifest for the offline hard subset of DataClawBench.

Scans the extracted repo for tasks/*.md, keeps `hard` tasks whose category is
not `international_comparison` (those 14 need the web), copies the task files
and their gold JSON into bench/, and writes manifest.json.
"""
from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

import yaml

BENCH = Path(__file__).resolve().parents[1]  # ...\case7\bench
ROOT = BENCH.parent                       # ...\case7


def find_repo() -> Path:
    for p in BENCH.iterdir():
        if p.is_dir() and (p / "assets").is_dir() and (p / "tasks").is_dir():
            return p
    raise SystemExit("repo not found: extract the DataClaw tarball under bench/")


def parse_task(md: Path) -> dict:
    text = md.read_text(encoding="utf-8", errors="replace")
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.S)
    if not m:
        raise ValueError(f"no front matter: {md}")
    head = yaml.safe_load(m.group(1))
    body = text[m.end():]
    prompt = ""
    pm = re.search(r"##\s*Prompt\s*\n(.*?)(?:\n##\s|$)", body, re.S)
    if pm:
        prompt = pm.group(1).strip()
    return {
        "id": head["id"],
        "name": head.get("name", ""),
        "category": head["category"],
        "level": head.get("level") or _level_from_path(md),
        "grading_type": head.get("grading_type", "llm_judge"),
        "timeout_seconds": head.get("timeout_seconds", 1200),
        "gold_file": head.get("gold_file", ""),
        "workspace_files": [w["source"] for w in (head.get("workspace_files") or []) if isinstance(w, dict)],
        "prompt": prompt,
    }


def _level_from_path(md: Path) -> str:
    m = re.search(r"_(easy|medium|hard)_", md.name)
    return m.group(1) if m else "?"


def main() -> None:
    repo = find_repo()
    tasks_dir = repo / "tasks"
    raw_out = BENCH / "tasks" / "raw"
    gold_out = BENCH / "gold"
    raw_out.mkdir(parents=True, exist_ok=True)
    gold_out.mkdir(parents=True, exist_ok=True)

    rows: list[dict] = []
    skipped_web = 0
    for md in sorted(tasks_dir.glob("task_*.md")):
        t = parse_task(md)
        if t["level"] != "hard":
            continue
        if t["category"] == "international_comparison":
            skipped_web += 1
            continue
        gold_src = repo / "assets" / t["gold_file"] if t["gold_file"] else None
        if gold_src and gold_src.is_file():
            shutil.copy2(gold_src, gold_out / f"{t['id']}.json")
        shutil.copy2(md, raw_out / f"{t['id']}.md")
        rows.append(t)

    manifest = {
        "source_repo": str(repo),
        "database_dir": str(repo / "assets" / "database"),
        "rule": "hard tasks, category != international_comparison",
        "task_count": len(rows),
        "skipped_international": skipped_web,
        "tasks": rows,
    }
    out = BENCH / "tasks" / "manifest.json"
    out.write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")

    cats: dict[str, int] = {}
    for r in rows:
        cats[r["category"]] = cats.get(r["category"], 0) + 1
    print(f"tasks: {len(rows)}  skipped(international): {skipped_web}")
    for k, v in sorted(cats.items()):
        print(f"  {k}: {v}")
    print("manifest:", out)
    missing_gold = [r["id"] for r in rows if not (gold_out / f"{r['id']}.json").is_file()]
    if missing_gold:
        print("MISSING GOLD:", missing_gold)


if __name__ == "__main__":
    sys.exit(main())