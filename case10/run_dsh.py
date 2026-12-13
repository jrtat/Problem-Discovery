"""Run SMMBench questions through the DSH headless agent, one question per session.

Pipeline per question:
  1. workspace is already prepared by prep_cluster.py (sources/, images/, questions/, tools/)
  2. spawn `dsh headless --json "<prompt>"` with cwd = workspace
  3. collect NDJSON events (usage, tool calls), parse answers/<qid>.json
  4. score the choice against the gold letter

Usage:
  python run_dsh.py --cluster cluster_61                 # all its questions
  python run_dsh.py --cluster cluster_61 --limit 1       # smoke test
  python run_dsh.py --cluster cluster_61 --indices 0,2   # specific ones
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
DSH_CLI = r"C:\JRTAT\Application\DSH\deepseek-harness\apps\cli"
DSH_HOME = os.path.join(HERE, "dsh_home")
CREDS = os.path.expanduser(r"~\.dsh\.credentials.yaml")
LOCAL_KEY = os.path.join(HERE, "_secrets", "tokenplan.key")
CC_KEY = os.path.join(HERE, "_secrets", "commandcode.key")
NODE = "node"
PATCH_FILE = ""  # set by --patch; injected into every headless invocation
partial_path = ""  # per-question JSONL appended as results land

PROMPT_TEMPLATE = """你是一个数据分析 agent。当前工作目录里有一组来源文件（`sources/*.json`，每个文件是一段独立对话，带 timestamp / sender_name / content_type），
若干图片（`images/`），以及一道题（`questions/{qid}.md`）。

题目文件已经告诉你问题和候选选项。请完成：

1. 读题目，先判断需要什么证据（人物、时间、数字、图片内容、工具调用参数等）。
2. 用 shell / python / grep 在 `sources/` 里搜索。注意：**解题需要的证据通常分散在 ≥2 个不同来源里**，单看一个来源往往不够；
   同一事实可能同时存在**过时或错误的证据**（例如旧年份、旧号码、被推翻的说法），需要用时间戳和上下文判断哪条更可信。
3. {vision_block}
4. 证据够了就作答。

输出要求（必须做）：把结果写进 `answers/{qid}.json`，格式严格为
{{"qid": "{qid}", "choice": "B", "confidence": "high|medium|low", "evidence": ["来源文件名 + 大致轮次/时间戳", "..."], "rationale": "一句话"}}
其中 `choice` 只用 A/B/C/D 的大写字母。最后再在回复正文里输出一行：<answer>B</answer>

约束：不要修改 `sources/` 和 `images/`；不要联网（除 vlm_ask.py 外）；整题尽量在 40 次工具调用内完成。
"""

VISION_BLOCK_VLM = """图片无法直接阅读。要看图，调用：
   `python tools/vlm_ask.py --image images/<文件名> --prompt "<你想问的具体问题>"`
   可以多次调用、换不同问法，也可以先用 python/PIL 裁切局部再问。"""

VISION_BLOCK_CAPTION = """图片无法直接阅读，但每个 image turn 自带 `caption` 字段（已由 gpt-4.1 生成，覆盖主体、版式、可见文字、图表坐标轴）。
直接用 python/grep 读 `caption` 即可，**不要**调用任何视觉模型；`images/` 目录里的原图只用于核对文件名。"""

FC_PROMPT_TEMPLATE = """你是一个工具调用 agent。当前工作目录里有：
- `sources/*.json`：若干独立对话来源（带 timestamp / sender_name / content_type / caption）
- `images/`：图片
- `questions/{qid}.md`：题目
- `tools/function_call_tools.txt`：**候选工具清单**（函数名、参数名、默认参数），只能从中选工具

这道题要求你输出一个**精确的工具调用计划**（function call），不是选择题。步骤：

1. 读题，判断需要哪些工具、哪些参数；参数值往往要从对话里挖出来（公园代码、商品关键词、人名等）。
2. 用 shell / python / grep 在 `sources/` 里找证据。证据常分散在 ≥2 个来源；同一事实可能有**过时或错误**的版本，按时间戳判断哪条更新。
3. 需要看图时调用：`python tools/vlm_ask.py --image images/<文件名> --prompt "<具体问题>"`。
4. 参数必须与工具清单里的参数名一致（大小写按清单），能用默认参数的不要自己编。

输出要求（必须做）：把结果写进 `answers/{qid}.json`，格式严格为
{{"qid": "{qid}", "calls": [{{"step": 1, "calls": [{{"name": "<工具名>", "arguments": {{...}}}}]}}], "rationale": "一句话"}}
- 只有一个 step 时写 `{{"step": 1, ...}}`；同一 step 可以放多个调用。
- 最后在回复正文里再输出一次：`<answer>{{"calls": [...]}}</answer>`

约束：不要修改 `sources/` 和 `images/`；只能使用清单里的工具名；尽量 40 次工具调用内完成。
"""


def _env() -> dict[str, str]:
    env = dict(os.environ)
    env["DSH_HOME"] = DSH_HOME
    key = _reference_key()
    if key:
        env["QIANWEN_TOKEN_PLAN_PERSONAL_API_KEY"] = key
    cc = _commandcode_key()
    if cc:
        env["COMMANDCODE_API_KEY"] = cc
    proxy = "http://127.0.0.1:7897"
    env.setdefault("SMMBENCH_PROXY", proxy)
    env.setdefault("HTTPS_PROXY", proxy)
    env.setdefault("HTTP_PROXY", proxy)
    return env


def _reference_key() -> str | None:
    """Read the token-plan key: case-local file first, then the DSH store (never logged)."""
    try:
        if os.path.isfile(LOCAL_KEY):
            key = open(LOCAL_KEY, encoding="utf-8").read().strip()
            if key:
                return key
    except Exception:
        pass
    try:
        import yaml
        refs = yaml.safe_load(open(CREDS, encoding="utf-8"))["refs"]
        return refs.get("QIANWEN_TOKEN_PLAN_PERSONAL_API_KEY")
    except Exception:
        return os.environ.get("QIANWEN_TOKEN_PLAN_PERSONAL_API_KEY")


def _commandcode_key() -> str | None:
    """Command Code GOAT key: case-local file, then the DSH credential store."""
    try:
        if os.path.isfile(CC_KEY):
            key = open(CC_KEY, encoding="utf-8").read().strip()
            if key:
                return key
    except Exception:
        pass
    try:
        import yaml
        refs = yaml.safe_load(open(CREDS, encoding="utf-8"))["refs"]
        return refs.get("COMMANDCODE_API_KEY")
    except Exception:
        return os.environ.get("COMMANDCODE_API_KEY")


_GOLD_CACHE: dict[str, list[dict]] = {}


def gold_of(cluster: str, index: int) -> dict:
    """Gold record for one question, read from the dataset (never from the workspace)."""
    if cluster not in _GOLD_CACHE:
        path = os.path.join(HERE, "SMMBench-main", "Dataset", "Samples", cluster, "QA_sample.json")
        try:
            _GOLD_CACHE[cluster] = json.load(open(path, encoding="utf-8"))
        except Exception:
            _GOLD_CACHE[cluster] = []
    samples = _GOLD_CACHE[cluster]
    s = samples[index] if index < len(samples) else {}
    mc = s.get("multi_choice_QA") or {}
    gi = mc.get("multi_choice_QA_answer")
    return {
        "letter": "ABCD"[gi] if isinstance(gi, int) and gi < 4 else None,
        "answer": s.get("answer"),
        "category": s.get("category"),
    }


def run_one(ws: str, qid: str, timeout_s: int, mode: str = "vlm") -> dict:
    vision = VISION_BLOCK_CAPTION if mode == "caption" else VISION_BLOCK_VLM
    if mode == "fc":
        prompt = FC_PROMPT_TEMPLATE.format(qid=qid)
    else:
        prompt = PROMPT_TEMPLATE.format(qid=qid, vision_block=vision)
    cmd = [NODE, os.path.join(DSH_CLI, "lib", "bin.js"), "headless", "--json",
           "--permission-mode", "workspace-write", "--approval-policy", "never", prompt]
    if PATCH_FILE:
        cmd[3:3] = ["--patch", PATCH_FILE]
    t0 = time.time()
    proc = subprocess.run(cmd, cwd=ws, env=_env(), capture_output=True, text=True,
                          timeout=timeout_s, encoding="utf-8", errors="replace")
    dur = time.time() - t0

    events = []
    for line in proc.stdout.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError:
            pass

    # keep the raw event stream: the only way to explain a failed question later
    ev_dir = os.path.join(ws, "..", "..", "logs", os.path.basename(os.path.normpath(ws)))
    os.makedirs(ev_dir, exist_ok=True)
    with open(os.path.join(ev_dir, f"{qid}.jsonl"), "w", encoding="utf-8") as f:
        for ev in events:
            f.write(json.dumps(ev, ensure_ascii=False) + "\n")
    with open(os.path.join(ev_dir, f"{qid}.stderr.txt"), "w", encoding="utf-8") as f:
        f.write(proc.stderr or "")

    usage = {"inputTokens": 0, "outputTokens": 0, "cacheReadTokens": 0}
    tool_calls = 0
    final_text = ""
    error = None
    for ev in events:
        if ev.get("type") == "status" and isinstance(ev.get("usage"), dict):
            for k in usage:
                usage[k] += int(ev["usage"].get(k) or 0)
        if ev.get("type") == "tool_call":
            tool_calls += 1
        if ev.get("type") == "final":
            final_text = ev.get("text") or ""
            reason = ev.get("reason") or {}
            if reason.get("kind") == "error":
                error = (reason.get("error") or {}).get("message")

    answer_path = os.path.join(ws, "answers", f"{qid}.json")
    choice = None
    calls = None
    if os.path.isfile(answer_path):
        try:
            payload = json.load(open(answer_path, encoding="utf-8")) or {}
            choice = payload.get("choice")
            calls = payload.get("calls")
        except Exception:
            choice = None
            calls = None
    if mode == "fc" and calls is None and final_text:
        import re
        m = re.search(r"<answer>(.*?)</answer>", final_text, re.S)
        if m:
            try:
                raw = json.loads(m.group(1).strip())
                calls = raw.get("calls", raw) if isinstance(raw, dict) else raw
            except Exception:
                calls = None
    if not choice and final_text:
        import re
        m = re.search(r"<answer>\s*\(?([A-Da-d])\)?\s*</answer>", final_text)
        if m:
            choice = m.group(1).upper()
        if not choice:  # last resort: a bare letter / "(C)" anywhere in the final message
            m = re.search(r"\b\(?([A-D])\)\b", final_text)
            if m:
                choice = m.group(1).upper()

    return {
        "qid": qid,
        "choice": (choice or "").strip().upper()[:1] or None,
        "calls": calls,
        "error": error,
        "exit_code": proc.returncode,
        "seconds": round(dur, 1),
        "tool_calls": tool_calls,
        "usage": usage,
        "tail": (proc.stderr or "")[-400:] if proc.returncode not in (0, 1) else "",
    }


def _prep_workspace(cluster: str, work_dir: str) -> str:
    """Build (or rebuild) one cluster workspace; returns its path."""
    ws = os.path.abspath(os.path.join(HERE, work_dir, cluster))
    manifest = os.path.join(ws, "manifest.json")
    if os.path.isfile(manifest):
        return ws
    subprocess.run([sys.executable, os.path.join(HERE, "prep_cluster.py"),
                    "--cluster", cluster, "--out", work_dir],
                   check=True, capture_output=True, text=True)
    return ws


def run_manifest(args) -> int:
    """Run exactly the (cluster, index) items listed in a sample manifest."""
    with open(args.manifest, encoding="utf-8") as f:
        man = json.load(f)
    out = args.out or os.path.join(HERE, "runs", f"dsh_{os.path.basename(args.manifest)}")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    global partial_path
    partial_path = out + ".partial.jsonl"
    # a previous attempt's per-question results, so --skip-done can reuse them
    run_results: dict[str, dict] = {}
    if os.path.isfile(partial_path):
        for line in open(partial_path, encoding="utf-8"):
            line = line.strip()
            if not line:
                continue
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            run_results[r.get("qid")] = r
        print(f"[resume] {len(run_results)} results already recorded", flush=True)
    items = man["items"]
    by_cluster: dict[str, set[int]] = {}
    for it in items:
        by_cluster.setdefault(it["cluster"], set()).add(int(it["index"]))

    print(f"[manifest] {os.path.basename(args.manifest)}: "
          f"{len(items)} questions over {len(by_cluster)} clusters", flush=True)
    workspaces = {}
    for cluster in sorted(by_cluster):
        ws = _prep_workspace(cluster, args.work)
        tools = os.path.join(ws, "tools")
        os.makedirs(tools, exist_ok=True)
        shutil.copy2(os.path.join(HERE, "vlm_ask.py"), os.path.join(tools, "vlm_ask.py"))
        workspaces[cluster] = ws
        print(f"[prep] {cluster}: {len(by_cluster[cluster])} questions", flush=True)

    # build the global task list (question-level), preserving manifest order
    tasks_meta = []
    for it in items:
        cluster, index = it["cluster"], int(it["index"])
        qid = f"{cluster}_{index:03d}"
        meta_path = os.path.join(workspaces[cluster], "questions", f"{qid}.json")
        if not os.path.isfile(meta_path):
            print(f"[warn] missing question meta {meta_path}", flush=True)
            continue
        meta = json.load(open(meta_path, encoding="utf-8"))
        tasks_meta.append((workspaces[cluster], meta))

    def task(pair) -> dict:
        ws, m = pair
        qid = m["qid"]
        ans = os.path.join(ws, "answers", f"{qid}.json")
        if os.path.exists(ans):
            if args.skip_done:
                try:
                    prev = json.load(open(ans, encoding="utf-8"))
                except Exception:
                    prev = None
                if prev and (prev.get("choice") or prev.get("calls")):
                    print(f"[skip] {qid} already answered", flush=True)
                    rr = run_results.get(qid, {})
                    gold = gold_of(m["qid"].rsplit("_", 1)[0], int(m["index"]))
                    return {**rr, "qid": qid, "cluster": m["qid"].rsplit("_", 1)[0],
                            "category": m.get("category"), "gold_letter": gold["letter"],
                            "choice": prev.get("choice"), "calls": prev.get("calls"),
                            "correct": (bool(prev.get("choice") == gold["letter"])
                                        if m.get("category") != "Function_Call" else None),
                            "seconds": rr.get("seconds", 0), "tool_calls": rr.get("tool_calls", 0),
                            "usage": rr.get("usage", {"inputTokens": 0, "outputTokens": 0, "cacheReadTokens": 0}),
                            "error": None, "exit_code": 0, "tail": "", "skipped": True}
            os.remove(ans)
        gold = gold_of(m["qid"].rsplit("_", 1)[0], int(m["index"]))
        print(f"[run] {qid} ({m['category']})", flush=True)
        run_mode = "fc" if m.get("category") == "Function_Call" or args.fc else args.mode
        try:
            r = run_one(ws, qid, args.timeout, run_mode)
        except subprocess.TimeoutExpired:
            r = {"qid": qid, "choice": None, "calls": None, "error": "timeout", "exit_code": -1,
                 "seconds": args.timeout, "tool_calls": 0,
                 "usage": {"inputTokens": 0, "outputTokens": 0, "cacheReadTokens": 0}, "tail": ""}
        if run_mode == "fc":
            r["correct"] = None
        else:
            r["correct"] = bool(r["choice"] and r["choice"] == gold["letter"])
        r.update({"cluster": m["qid"].rsplit("_", 1)[0], "category": m.get("category"),
                  "gold_letter": gold["letter"]})
        with open(partial_path, "a", encoding="utf-8") as f:   # survives a crash
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
        print(f"      -> {qid} {r['choice'] or r.get('calls') and 'calls'} "
              f"gold={gold['letter']} {r['seconds']}s tools={r['tool_calls']}", flush=True)
        return r

    if args.jobs > 1:
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as pool:
            results = list(pool.map(task, tasks_meta))
    else:
        results = [task(p) for p in tasks_meta]

    # de-duplicate: a crash-resumed manifest may hold a qid twice
    seen_qids: set[str] = set()
    uniq = []
    for r in results:
        if r["qid"] in seen_qids:
            continue
        seen_qids.add(r["qid"])
        uniq.append(r)
    results = uniq
    summary = {
        "manifest": args.manifest,
        "mode": args.mode,
        "questions": len(results),
        "correct": sum(1 for r in results if r.get("correct")),
        "scored": sum(1 for r in results if r.get("correct") is not None),
        "seconds_total": round(sum(r["seconds"] for r in results), 1),
        "tokens_in": sum(r["usage"]["inputTokens"] for r in results),
        "tokens_out": sum(r["usage"]["outputTokens"] for r in results),
        "cache_read": sum(r["usage"]["cacheReadTokens"] for r in results),
        "results": results,
    }
    with open(out, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in summary.items() if k != "results"}, ensure_ascii=False, indent=1))
    print(f"[out] {out}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cluster", default="")
    ap.add_argument("--manifest", default="",
                    help="sample manifest (runs/sample_*.json); runs exactly those (cluster,index) items")
    ap.add_argument("--work", default="work")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--indices", default="")
    ap.add_argument("--timeout", type=int, default=1800)
    ap.add_argument("--jobs", type=int, default=1, help="parallel DSH sessions")
    ap.add_argument("--retries", type=int, default=1,
                    help="re-run a question when the agent finished without a usable answer")
    ap.add_argument("--mode", choices=["vlm", "caption"], default="vlm",
                    help="how the agent handles images: call vlm_ask.py, or read the shipped caption")
    ap.add_argument("--fc", action="store_true",
                    help="Function-Call items: ask for a JSON tool-call plan instead of a letter")
    ap.add_argument("--patch", default="",
                    help="extra profile overlay (e.g. cc.patch.yml to switch provider)")
    ap.add_argument("--tag", default="", help="suffix added to the output file name")
    ap.add_argument("--skip-done", action="store_true",
                    help="keep questions that already have a written answer (resume)")
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    global PATCH_FILE
    PATCH_FILE = os.path.abspath(args.patch) if args.patch else ""

    if args.manifest:
        return run_manifest(args)
    if not args.cluster:
        raise SystemExit("give --cluster NAME or --manifest FILE")

    ws = os.path.abspath(os.path.join(HERE, args.work, args.cluster))
    if not os.path.isdir(ws):
        raise SystemExit(f"workspace not found: {ws} (run prep_cluster.py first)")

    # the agent needs the VLM helper inside its workspace
    tools = os.path.join(ws, "tools")
    os.makedirs(tools, exist_ok=True)
    shutil.copy2(os.path.join(HERE, "vlm_ask.py"), os.path.join(tools, "vlm_ask.py"))

    qdir = os.path.join(ws, "questions")
    metas = []
    for name in sorted(os.listdir(qdir)):
        if name.endswith(".json"):
            metas.append(json.load(open(os.path.join(qdir, name), encoding="utf-8")))
    if args.indices:
        want = {int(x) for x in args.indices.split(",") if x.strip()}
        metas = [m for m in metas if m["index"] in want]
    if args.limit:
        metas = metas[: args.limit]

    def task(m: dict) -> dict:
        qid = m["qid"]
        ans = os.path.join(ws, "answers", f"{qid}.json")
        if os.path.exists(ans):
            os.remove(ans)
        print(f"[run] {qid} ({m['category']}, {m['n_options']} options)", flush=True)
        try:
            run_mode = "fc" if args.fc else args.mode
            r = run_one(ws, qid, args.timeout, run_mode)
        except subprocess.TimeoutExpired:
            r = {"qid": qid, "choice": None, "error": "timeout", "exit_code": -1,
                 "seconds": args.timeout, "tool_calls": 0,
                 "usage": {"inputTokens": 0, "outputTokens": 0, "cacheReadTokens": 0}, "tail": ""}
        def _vacuous(res: dict) -> bool:
            return not res.get("calls") if run_mode == "fc" else not res.get("choice")

        attempt = 0
        while _vacuous(r) and attempt < args.retries:
            attempt += 1
            print(f"      !! {qid} produced no answer (error={r['error']}); retry {attempt}", flush=True)
            if os.path.exists(os.path.join(ws, "answers", f"{qid}.json")):
                os.remove(os.path.join(ws, "answers", f"{qid}.json"))
            try:
                r2 = run_one(ws, qid, args.timeout, run_mode)
            except subprocess.TimeoutExpired:
                r2 = {"qid": qid, "choice": None, "error": "timeout", "exit_code": -1,
                      "seconds": args.timeout, "tool_calls": 0,
                      "usage": {"inputTokens": 0, "outputTokens": 0, "cacheReadTokens": 0}, "tail": ""}
            for k in ("seconds", "tool_calls"):
                r2[k] = round(r.get(k, 0) + r2.get(k, 0), 1) if k == "seconds" else r.get(k, 0) + r2.get(k, 0)
            for k in r["usage"]:
                r2["usage"][k] = r["usage"][k] + r2["usage"][k]
            r2["attempts"] = attempt + 1
            r = r2
        r["gold_letter"] = m.get("gold_letter")
        r["category"] = m.get("category")
        if run_mode == "fc":
            r["correct"] = None  # graded later by score.py with the official matcher
        else:
            r["correct"] = bool(r["choice"] and r["choice"] == m.get("gold_letter"))
        print(f"      -> {qid} choice={r['choice']} gold={r['gold_letter']} "
              f"ok={r['correct']} {r['seconds']}s tools={r['tool_calls']} "
              f"tok_in={r['usage']['inputTokens']}", flush=True)
        return r

    if args.jobs > 1:
        with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as pool:
            results = list(pool.map(task, metas))
    else:
        results = [task(m) for m in metas]

    out = args.out or os.path.join(HERE, "runs", f"dsh_{args.cluster}_{args.mode}.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    summary = {
        "cluster": args.cluster,
        "mode": "function_call" if args.fc else args.mode,
        "note": ("Function_Call rows are left unscored here; run score.py to grade them "
                 "with the official matcher") if args.fc else "",
        "questions": len(results),
        "correct": sum(1 for r in results if r["correct"]),
        "scored": sum(1 for r in results if r["correct"] is not None),
        "accuracy": (round(sum(1 for r in results if r["correct"]) /
                           max(1, sum(1 for r in results if r["correct"] is not None)), 4)
                     if results else 0.0),
        "seconds_total": round(sum(r["seconds"] for r in results), 1),
        "tokens_in": sum(r["usage"]["inputTokens"] for r in results),
        "tokens_out": sum(r["usage"]["outputTokens"] for r in results),
        "cache_read": sum(r["usage"]["cacheReadTokens"] for r in results),
        "results": results,
    }
    with open(out, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in summary.items() if k != "results"}, ensure_ascii=False, indent=1))
    print(f"[out] {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
