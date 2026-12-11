"""Build reports/RESULTS.md from the manifest, the scored outputs, and run-meta.

Everything that describes the run comes from bench/output/*/official_score.json and
bench/state/run-meta.json. Never hardcode numbers or narrative from a
particular round: a stale sentence next to fresh numbers is worse than none.

Usage:
    python bench/tools/report_final.py
"""
from __future__ import annotations

import json
import sys
import time
from collections import Counter
from pathlib import Path

CASE = Path(__file__).resolve().parents[2]
BENCH = CASE / "bench"
MANIFEST = json.loads((BENCH / "tasks" / "manifest.json").read_text(encoding="utf-8"))
OUT = BENCH / "output"
LOGS = CASE / "logs"          # per-task round logs (<id>.json), written by export_rounds.py
REPORTS = BENCH / "reports"
META = BENCH / "state" / "run-meta.json"
CATS = ["comprehensive_decision", "hypothesis_verification", "industry_planning", "risk_assessment"]
TOTAL = len(MANIFEST["tasks"])
N_FILES = sorted({len(t["workspace_files"]) for t in MANIFEST["tasks"]})

ROUTE_NOTE = {
    "json": "整段答案就是合法 JSON",
    "array-regex": "从正文里抽出数组再比",
    "single-number": "正文里只有一个数字",
    "exact-text": "文本归一化后完全一致",
    "multi-number": "正文里有多个数字，无法确定取哪个",
    "need-judge": "确定性比对判不出来",
    "empty": "没有最终答案",
}


def steps_of(task_id: str) -> int:
    """Tool calls in one task's round log (agent → tool)."""
    p = LOGS / f"{task_id}.json"
    if not p.is_file():
        return 0
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return 0
    n = 0
    for item in d.get("messages") or []:
        if isinstance(item, list) and len(item) == 2 and isinstance(item[1], dict):
            n += len(item[1].get("tool_calls") or [])
    return n


def load_meta() -> dict:
    if not META.is_file():
        return {}
    try:
        return json.loads(META.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def cell(value, limit: int) -> str:
    s = str(value if value is not None else "").replace("\n", " ").replace("|", "\\|")
    return s if len(s) <= limit else s[: limit - 1] + "…"


def pct(a: int, b: int) -> str:
    return "—" if not b else f"{a / b:.1%}"


def build() -> str:
    rows: list[tuple[dict, dict | None]] = []
    for t in MANIFEST["tasks"]:
        d = OUT / t["id"]
        off_p, run_p = d / "official_score.json", d / "run.json"
        if not off_p.is_file():
            rows.append((t, None))
            continue
        rec = json.loads(off_p.read_text(encoding="utf-8"))
        rec["judge"] = {"match": rec.get("score"), "reason": rec.get("notes", "")}
        if run_p.is_file():
            run = json.loads(run_p.read_text(encoding="utf-8"))
            for k in ("answer", "gold", "elapsed_s", "timed_out", "started_at"):
                rec.setdefault(k, run.get(k))
        rec["grade_route"] = "official-judge"
        rows.append((t, rec))
    done = [(t, r) for t, r in rows if r]
    missing = [t for t, r in rows if not r]

    if not done:
        return (
            "# DataClawBench 离线 hard 子集 · DSH baseline 结果\n\n"
            "## 状态\n\n"
            f"`bench/output` 里没有任何 `official_score.json`（题集共 {TOTAL} 道，manifest 未变）。\n"
            "这一轮还没开跑，或者刚被清空。跑完 `run_dsh.py` 后再执行本脚本。\n"
        )

    meta = load_meta()
    invocations = meta.get("invocations") or []
    last = invocations[-1] if invocations else {}
    # Judging is done by grade_official.py; the judge model is recorded per task.
    judge_models = sorted({
        json.loads((OUT / t["id"] / "official_score.json").read_text(encoding="utf-8")).get("judge_model", "?")
        for t, _ in done
    })
    judge_on = True
    judge_cfg = {"model": ", ".join(judge_models), "by": "grade_official.py"}
    models = sorted({str(i.get("model") or "?") for i in invocations})
    providers = sorted({str(i.get("provider") or "?") for i in invocations})

    correct = sum(1 for _, r in done if r.get("score") == 1.0)
    # Acc is the mean of the per-task scores (the official rubric may award partial credit).
    acc = sum(float(r.get("score") or 0) for _, r in done) / len(done) if done else 0.0
    routes = Counter((r.get("grade_route") or "?") for _, r in done)
    judged = [(t, r) for t, r in done if r.get("judge")]
    judge_mismatch = [(t, r) for t, r in judged if (r["judge"] or {}).get("match") == 0]
    judge_error = [
        (t, r) for t, r in judged
        if not isinstance((r["judge"] or {}).get("match"), (int, float))
        or not 0 <= (r["judge"] or {}).get("match") <= 1
    ]
    timed = [t for t, r in done if r.get("timed_out")]
    empty = [t for t, r in done if not str(r.get("answer") or "").strip()]
    wrong = [(t, r) for t, r in done if r.get("score") != 1.0]
    avg_s = sum((r.get("elapsed_s") or 0) for _, r in done) / max(len(done), 1)
    avg_steps = sum(steps_of(t["id"]) for t, _ in done) / max(len(done), 1)

    out: list[str] = []
    add = out.append

    add("# DataClawBench 离线 hard 子集 · DSH baseline 结果\n")
    add(
        f"> 由 `bench/tools/report_final.py` 从 `bench/output/*/official_score.json` 生成于 "
        f"{time.strftime('%Y-%m-%d %H:%M')}；本文件不含手写结论。\n"
    )

    # ---- 一句话：只陈述可算出来的事实 ----
    summary = f"题集共 {TOTAL} 道，已完成 **{len(done)} 道**，判对 **{correct} 道**，Acc **{acc:.1%}**。"
    if missing:
        summary += f"未完成 {len(missing)} 道（清单见第 6 节）。"
    if len(models) > 1:
        summary += f"本轮跨 {len(models)} 个模型（{'、'.join(models)}），分段结论不可直接合并。"
    add("## 一句话\n")
    add(summary + "\n")

    # ---- 实验设置 ----
    add("## 实验设置\n")
    add("| 项 | 值 |")
    add("|---|---|")
    add(f"| 题集 | hard 且 category != international_comparison，共 {TOTAL} 道 |")
    add(f"| 数据 | DataClaw `assets/database`，每题只拷 manifest 指定的 {'/'.join(map(str, N_FILES))} 个文件 |")
    if invocations:
        main = max(invocations, key=lambda i: (i.get("n_tasks") or 0, i.get("at") or ""))
        add(f"| 作答模型 | {'、'.join(models)} |")
        endpoints = sorted({str(i.get("base_url") or i.get("provider") or "?") for i in invocations})
        add(f"| 端点 | {'、'.join(endpoints)} |")
        add(f"| profile patch | {'、'.join(sorted({str(i.get('patch') or '?') for i in invocations}))} |")
        add(
            f"| 运行参数 | 主轮并行 {main.get('parallel', '?')}，单题上限 {main.get('timeout', '?')} 秒；"
            f"共 {len(invocations)} 次调用 |"
        )
    else:
        add("| 作答模型 / 端点 / 参数 | 未记录（缺 `bench/state/run-meta.json`） |")
    add("| Harness | DSH headless `--json`，每题独立 cwd = `tmp/<task_id>` |")
    add("| 沙箱 | workspace-write，工作区即题目录 |")
    add("| 工具面 | shell(pwsh) + 文件读写 + glob/grep；禁 web、subagent、jobs、workflow、todo、goal、skill、ask-user |")
    add(
        f"| 判分 | **官方口径**：`grade_official.py` 逐字复刻 `_build_judge_prompt`（section 解析、"
        f"Expected Behavior、LLM Judge Rubric 全部按官方来），judge 模型 `{judge_cfg.get('model')}` |"
    )
    add("")

    if len(invocations) > 1:
        add("### 作答调用记录\n")
        add("> 仅记录作答（DSH headless）的调用；判分是独立的第二步，见上表「判分」行。\n")
        add("| 时间 | patch | 题数 | 并行 |")
        add("|---|---|---|---|")
        for inv in invocations:
            add(
                f"| {inv.get('at', '?')} | {inv.get('patch', '?')} | {inv.get('n_tasks', '?')} | "
                f"{inv.get('parallel', '?')} |"
            )
        add("")

    # ---- 主结果 ----
    add("## 主结果\n")
    add("| 指标 | 值 |")
    add("|---|---|")
    add(f"| 完成 | {len(done)} / {TOTAL}（{len(done) / TOTAL:.0%}） |")
    add(f"| 正确 | {correct} |")
    add(f"| Acc | **{acc:.1%}** |")
    add(f"| 平均耗时 | {avg_s:.0f} 秒/题 |")
    add(f"| 平均工具调用 | {avg_steps:.0f} 步/题 |")
    add(f"| 走 judge 的题 | {len(judged)} 道（judge 判不匹配 {len(judge_mismatch)}，judge 调用失败 {len(judge_error)}） |")
    add(f"| 超时 / 空答案 | {len(timed)} / {len(empty)} 道 |")
    add("")

    # ---- 分类别 ----
    add("## 分类别\n")
    add("| 类别 | 总题数 | 完成 | 正确 | Acc（分母=完成） | 平均耗时 |")
    add("|---|---|---|---|---|---|")
    for cat in CATS:
        rs = [(t, r) for t, r in done if t["category"] == cat]
        total = sum(1 for t in MANIFEST["tasks"] if t["category"] == cat)
        if not total:
            continue
        c = sum(1 for _, r in rs if r.get("score") == 1.0)
        el = sum((r.get("elapsed_s") or 0) for _, r in rs) / max(len(rs), 1)
        add(f"| {cat} | {total} | {len(rs)} | {c} | {pct(c, len(rs))} | {el:.0f}s |")
    add("")

    # ---- 逐题 ----
    add("## 逐题\n")
    add("| task | 类别 | 分 | 判定 | 步数 | 秒 | 模型答案 | 金标 |")
    add("|---|---|---|---|---|---|---|---|")
    for t, r in done:
        short = t["id"].split("_")[1] + "_" + t["id"].split("_")[-1]
        add(
            f"| {short} | {t['category']} | {r.get('score')} | {r.get('grade_route', '')} | "
            f"{steps_of(t['id'])} | {r.get('elapsed_s')} | `{cell(r.get('answer'), 40)}` | "
            f"`{cell(json.dumps(r.get('gold'), ensure_ascii=False), 48)}` |"
        )
    add("")

    # ---- 判定路径 ----
    add("## 判定路径分布\n")
    add("| 路径 | 题数 | 说明 |")
    add("|---|---|---|")
    for route, n in routes.most_common():
        add(f"| {route} | {n} | {ROUTE_NOTE.get(route, '')} |")
    add("")

    # ---- 判失败的题（人工复核用） ----
    add("## 未判对的题（人工复核用）\n")
    if not wrong:
        add("无：全部判对。\n")
    else:
        add("| task | 判定 | 模型答案 | 金标 | 备注 |")
        add("|---|---|---|---|---|")
        for t, r in wrong:
            note = ""
            j = r.get("judge") or {}
            if j.get("match") == 0 and j.get("reason"):
                note = "judge: " + cell(j["reason"], 60)
            elif j.get("match") is None and j.get("reason"):
                note = "judge 失败: " + cell(j["reason"], 60)
            elif r.get("score_note"):
                note = cell(r["score_note"], 60)
            elif r.get("timed_out"):
                note = "超时"
            add(
                f"| {t['id'].split('_')[1]}_{t['id'].split('_')[-1]} | {r.get('grade_route', '')} | "
                f"`{cell(r.get('answer'), 40)}` | "
                f"`{cell(json.dumps(r.get('gold'), ensure_ascii=False), 48)}` | {note} |"
            )
        add("")

    # ---- 未完成 ----
    add("## 未完成\n")
    if not missing:
        add(f"无：{TOTAL} 道全部有 `official_score.json`。\n")
    else:
        add(f"共 {len(missing)} 道（`--resume` 会只补这些）：\n")
        for t in missing:
            add(f"- {t['id']}")
        add("")

    # ---- 限制 ----
    add("## 限制\n")
    sample = (
        f"- **样本**：完成 {len(done)}/{TOTAL}。分类别 Acc 的分母是已完成数，"
        + ("未完成的类别不能外推。" if missing else "题目全量完成。")
    )
    limits = [
        sample,
        "- **单轮无重复**：没有多次采样，无法估计方差；",
        "- **只算 Acc**：官方还有 EE、GPR、TPE 三项过程指标，本轮未实现；",
        "- **工具面比官方窄**：官方 OpenClaw 容器给的是 shell + 文件；这里禁了 web 和子代理，没有 Docker 级隔离；",
        "- **与论文表 4 不可比**：模型、工具面、判分实现都不同，本表只用于 DSH 自身的横向对照。",
    ]
    if len(models) > 1:
        limits.append(
            f"- **跨模型/端点**：本轮有 {len(invocations)} 次调用、{len(models)} 个模型（{'、'.join(models)}），"
            "不同段的成绩不能当作同一配置下的样本。"
        )
    if not judge_on and routes.get("need-judge"):
        limits.append(
            f"- **judge 未开启**：{routes['need-judge']} 道需要 judge 的题被直接记 0，"
            "这是“未判”而不是“判错”，Acc 偏低。"
        )
    out.extend(limits)
    add("")

    # ---- 复现 ----
    add("## 复现\n")
    if invocations:
        patch = last.get("patch") or "ark.patch.yml"
        key_env = judge_cfg.get("key_env") or "ARK_PLAN_API_KEY"
        cmd = (
            f"$env:{key_env}='<key>'\n"
            f"python bench\\tools\\run_dsh.py --patch {patch} "
            f"--parallel {main.get('parallel', 3)} --timeout {main.get('timeout', 1200)} --resume"
        )
        if judge_on:
            cmd += (
                f" `\n  --judge-url \"{judge_cfg.get('url')}\" "
                f"--judge-model {judge_cfg.get('model')} --judge-key-env {key_env}"
            )
        add("```powershell")
        add(cmd)
        add("python bench\\tools\\summarize.py")
        add("python bench\\tools\\report_final.py")
        add("```")
        add("")
        add("`--resume` 只补缺 `run.json` 的题；换模型/换 patch/换数据后必须清空 `output`、`logs`、`log`、`report`、`state` 再跑。")
    else:
        add("缺 `bench/state/run-meta.json`，无法还原当时的命令。标准命令见 HANDOFF §3.3。")
    add("")

    return "\n".join(out)


def main() -> int:
    out = REPORTS / "RESULTS.md"
    if not any(OUT.glob("*/official_score.json")) and out.is_file():
        print(
            f"refusing: no official_score.json under {OUT} but {out} already exists "
            "(delete it yourself if you want the empty stub)",
            file=sys.stderr,
        )
        return 1
    md = build()
    REPORTS.mkdir(parents=True, exist_ok=True)
    out.write_text(md, encoding="utf-8")
    print("written", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
