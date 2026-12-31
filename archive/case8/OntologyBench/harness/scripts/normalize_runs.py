"""Backfill trajectory.jsonl and run.json usage_norm for finished claude / codex runs.

  python scripts/normalize_runs.py <run_subdir>
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eob_t1 import trajectory  # noqa: E402

for run in sorted((ROOT / "runs" / sys.argv[1]).glob("*/*/run.json")):
    d = run.parent
    if not (d / "cli-info.json").exists():
        continue
    info = json.loads((d / "cli-info.json").read_text())
    rec = json.loads(run.read_text())
    norm = trajectory.write(d, info.get("cli"), rec["result"].get("seconds"))
    rec["usage_norm"] = norm
    run.write_text(json.dumps(rec, indent=1, ensure_ascii=False))
    print(d.parent.name, d.name, {k: norm[k] for k in ("input_total", "cache_hit_rate", "output_total",
                                                       "reasoning_or_thinking", "turns", "tool_calls_total", "steps")})
