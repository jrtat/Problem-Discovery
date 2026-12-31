#!/usr/bin/env python
"""Stratified, deterministic sampling for KC-Bench.

KC-Bench ships no difficulty labels and no usable split (split_tasks.json has
train=3 / test=1 per domain), so sampling is done by domain-internal strata:

  region            -> Wikidata relation encoded in description.purpose
                       (P19 place-of-birth / P131 located-in / P17 country /
                        P495 country-of-origin / P27 citizenship)
  retail            -> user intent from reason_for_call
                       (order 59 / cancel 19 / refund 10 / other 5);
                       conflict type is email-vs-id for all 93 tasks
  personalAssistant -> conflict type from the first nl_assertion
                       (other 42 / phone 17 / email 15)

Tiers (see plan_sampling_time.md):
  S = 35 tasks, M = 70 tasks, L = all 238 tasks.

Usage:
  python sample_tasks.py --tier M            # print ids
  python sample_tasks.py --tier M --json out.json
"""
from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

DOMAINS = ("region", "retail", "personalAssistant")
DATA = Path(__file__).resolve().parent / "KC-Bench" / "data" / "KC-Bench" / "domains"

SEED = 20261211

# stratum -> how many to draw per tier
PLAN = {
    "region": {
        "P19": {"S": 4, "M": 8},
        "P131": {"S": 3, "M": 5},
        "P17": {"S": 1, "M": 3},
        "P495": {"S": 1, "M": 2},
        "P27": {"S": 1, "M": 2},
    },
    "retail": {
        "order": {"S": 10, "M": 19},
        "cancel": {"S": 3, "M": 6},
        "refund": {"S": 1, "M": 3},
        "other": {"S": 1, "M": 2},
    },
    "personalAssistant": {
        "other": {"S": 5, "M": 11},
        "phone": {"S": 3, "M": 5},
        "email": {"S": 2, "M": 4},
    },
}


def load(domain: str) -> list[dict]:
    return json.loads((DATA / domain / "tasks.json").read_text(encoding="utf-8"))


def region_stratum(task: dict) -> str:
    purpose = (task.get("description") or {}).get("purpose") or ""
    for rel in ("P131", "P19", "P17", "P495", "P27"):
        if rel in purpose:
            return rel
    return "P19"


def retail_stratum(task: dict) -> str:
    reason = (task["user_scenario"]["instructions"].get("reason_for_call") or "").lower()
    if "cancel" in reason:
        return "cancel"
    if "refund" in reason:
        return "refund"
    if any(k in reason for k in ("exchange", "address", "return", "gift")):
        return "other"
    return "order"


def pa_stratum(task: dict) -> str:
    raw = (task["evaluation_criteria"].get("nl_assertions") or [""])[0]
    try:
        inc = (json.loads(raw).get("incorrect_information") or "").lower()
    except Exception:
        inc = raw.lower()
    if "phone" in inc:
        return "phone"
    if "email" in inc:
        return "email"
    return "other"


STRAT = {"region": region_stratum, "retail": retail_stratum, "personalAssistant": pa_stratum}


def sample(tier: str) -> dict[str, list[str]]:
    rng = random.Random(SEED)
    out: dict[str, list[str]] = {}
    for domain in DOMAINS:
        tasks = load(domain)
        if tier == "L":
            # Data quirk: region9 is used by 2 of the 71 tasks and region10 is
            # missing, so "all" is expressed as a whole-domain run instead of an
            # id list (a runner must omit --task-ids in this case).
            out[domain] = ["__ALL__"]
            continue
        else:
            seen: dict[str, int] = {}
            for t in tasks:
                seen[t["id"]] = seen.get(t["id"], 0) + 1
            dup = {k for k, v in seen.items() if v > 1}
            buckets: dict[str, list[str]] = {}
            for t in tasks:
                if t["id"] in dup:
                    continue  # cannot select one of two same-id tasks reliably
                buckets.setdefault(STRAT[domain](t), []).append(t["id"])
            ids = []
            for stratum, quotas in PLAN[domain].items():
                want = quotas[tier]
                pool = sorted(buckets.get(stratum, []), key=lambda s: int("".join(c for c in s if c.isdigit())))
                if want > len(pool):
                    raise SystemExit(f"{domain}/{stratum}: want {want} > pool {len(pool)}")
                ids += rng.sample(pool, want)
        ids.sort(key=lambda s: int("".join(c for c in s if c.isdigit())))
        out[domain] = ids
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tier", choices=["S", "M", "L"], default="S")
    ap.add_argument("--json", type=Path, default=None)
    args = ap.parse_args()

    picked = sample(args.tier)
    total = sum(len(v) for v in picked.values())
    for domain, ids in picked.items():
        print(f"{domain:18s} {len(ids):3d}  {' '.join(ids)}")
    print(f"{'TOTAL':18s} {total:3d}")

    if args.json:
        args.json.write_text(
            json.dumps({"tier": args.tier, "seed": SEED, "domains": picked}, indent=2),
            encoding="utf-8",
        )
        print(f"written: {args.json}")


if __name__ == "__main__":
    main()