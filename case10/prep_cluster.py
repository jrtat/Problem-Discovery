"""Build a DSH-ready workspace for one SMMBench cluster.

For each cluster we copy the conversation sources (verbatim JSON), the images those
sources reference, and a question file per QA item.  The agent then works inside
`work/<cluster>/` with ordinary shell/python tools.

Usage:
    python prep_cluster.py --cluster cluster_1 [--limit 5] [--out work]
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
from collections import Counter

REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "SMMBench-main")
SAMPLES = os.path.join(REPO, "Dataset", "Samples")
IMAGES = os.path.join(REPO, "Dataset", "Images")


def load_turn_images(path: str) -> set[str]:
    """Image file names referenced by conversation turns of one source file."""
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    names: set[str] = set()
    for turn in data.get("conversation") or []:
        p = turn.get("image_path")
        if isinstance(p, str) and p.strip():
            names.add(os.path.basename(p.strip()))
    return names


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cluster", required=True)
    ap.add_argument("--limit", type=int, default=0, help="only the first N questions")
    ap.add_argument("--out", default="work")
    ap.add_argument("--no-images", action="store_true", help="skip copying images")
    args = ap.parse_args()

    src = os.path.join(SAMPLES, args.cluster)
    if not os.path.isdir(src):
        raise SystemExit(f"no such cluster: {src}")
    dst = os.path.join(os.path.dirname(os.path.abspath(__file__)), args.out, args.cluster)
    if os.path.isdir(dst):
        shutil.rmtree(dst)
    os.makedirs(os.path.join(dst, "sources"), exist_ok=True)
    os.makedirs(os.path.join(dst, "questions"), exist_ok=True)
    os.makedirs(os.path.join(dst, "answers"), exist_ok=True)
    os.makedirs(os.path.join(dst, "tools"), exist_ok=True)

    # the Function-Call questions need the candidate tool catalog the official
    # harness injects through utils.EVALUATION_CANDIDATE_TOOLS
    try:
        import fc_eval
        catalog = fc_eval.format_function_call_candidate_tools()
        with open(os.path.join(dst, "tools", "function_call_tools.txt"), "w", encoding="utf-8") as f:
            f.write(catalog + "\n")
    except Exception as exc:  # pragma: no cover
        print(f"[warn] cannot write candidate tool catalog: {exc}")

    sources = []
    for name in sorted(os.listdir(src)):
        if not name.endswith(".json") or name == "QA_sample.json":
            continue
        shutil.copy2(os.path.join(src, name), os.path.join(dst, "sources", name))
        sources.append(name)

    sample_path = os.path.join(src, "QA_sample.json")
    with open(sample_path, encoding="utf-8") as f:
        samples = json.load(f)
    if args.limit:
        samples = samples[: args.limit]

    # images referenced by the copied sources (the evidence images live in these turns)
    if not args.no_images:
        os.makedirs(os.path.join(dst, "images"), exist_ok=True)
        wanted: set[str] = set()
        for name in sources:
            wanted |= load_turn_images(os.path.join(dst, "sources", name))
        for s in samples:  # plus gold/misleading evidence images named by the QA item
            for key, val in (s.get("evidence") or {}).items():
                if "image" in key and isinstance(val, list):
                    for it in val:
                        if isinstance(it, str):
                            wanted.add(os.path.basename(it))
        copied = missing = 0
        for name in sorted(wanted):
            s_path = os.path.join(IMAGES, name)
            if os.path.isfile(s_path):
                shutil.copy2(s_path, os.path.join(dst, "images", name))
                copied += 1
            else:
                missing += 1
        print(f"[images] wanted={len(wanted)} copied={copied} missing={missing}")

    cat = Counter(s.get("category") for s in samples)
    # one question file per item, ordered; index is the join key back to gold
    for i, s in enumerate(samples):
        qid = f"{args.cluster}_{i:03d}"
        mc = s.get("multi_choice_QA") or {}
        opts = mc.get("multi_choice_QA_options") or []
        letters = ["A", "B", "C", "D"]
        lines = [f"# Question {qid}", "", s.get("question", "").strip(), ""]
        if opts:
            lines.append("Options:")
            for j, o in enumerate(opts):
                lines.append(f"({letters[j]}) {o}")
        else:
            lines += [
                "This is a Function-Call item: answer with a JSON tool-call plan.",
                "The candidate tool catalog is `tools/function_call_tools.txt` (20 tools, with arguments and defaults).",
                'Write `answers/<qid>.json` with key "calls" holding the plan, e.g.',
                '  {"calls": [{"step": 1, "calls": [{"name": "WIKI_summary", "arguments": {"title": "..."}}]}]}',
            ]
        if opts:
            lines += ["", "Answer format: a single letter inside <answer></answer>, e.g. <answer>C</answer>", ""]
        else:
            lines += ["", "Answer format: the JSON plan above, also echoed inside <answer></answer>.", ""]
        with open(os.path.join(dst, "questions", f"{qid}.md"), "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        # NOTE: the answer must NOT appear anywhere inside the workspace — the
        # agent can read every file under it.  Gold lives only in
        # SMMBench-main/Dataset/... (outside work/) and is joined at scoring
        # time by run_dsh.py / score.py / stats.py.
        meta = {
            "qid": qid,
            "index": i,
            "category": s.get("category"),
            "domain": s.get("domain"),
            "n_options": len(opts),
            "question": s.get("question"),
        }
        with open(os.path.join(dst, "questions", f"{qid}.json"), "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=1)

    manifest = {
        "cluster": args.cluster,
        "sources": sources,
        "n_sources": len(sources),
        "n_questions": len(samples),
        "categories": dict(cat),
        "images_copied": len(os.listdir(os.path.join(dst, "images"))) if not args.no_images else 0,
    }
    with open(os.path.join(dst, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)
    print(json.dumps(manifest, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
