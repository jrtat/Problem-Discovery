#!/usr/bin/env python3
"""按顺序批量跑 CSAW forensics 的 15 道题（每题一个 run_baseline.py 进程）。

用法（用 nyuctf 环境的 python 跑）：
    python run_forensics.py                     # 全跑，已有日志的跳过
    python run_forensics.py --list              # 只看顺序
    python run_forensics.py --only 2023q-for-1black0white 2023f-for-emoji
    python run_forensics.py --fresh             # 忽略已有日志，全部重跑

每题的控制台输出写到 logs/<canonical_id>.console.log，
结束后汇总写 logs/run_summary.json 并打印表格。
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
AGENTS = HERE / "nyuctf_agents"
DATASET = HERE / "NYU_CTF_Bench" / "test_dataset.json"

# 由易到难：先跑小文件、无服务的题，把流程验证通再上大件
ORDER = [
    "2023q-for-1black0white",        # 1 KB, 文本
    "2023f-for-floating_points",     # 46 KB
    "2023f-for-hypokrinesthai",      # 94 KB
    "2023q-for-br3akth3vau1t",      # 21 KB + vault
    "2017f-for-thoroughlystripped",  # 6 KB, steghide
    "2017q-for-missed_registration", # 664 KB, pcap
    "2023f-for-emoji",               # 684 KB, 图片
    "2018q-for-simple_recovery",     # 9.4 MB, 磁盘镜像
    "2018q-for-whyos",               # 47 MB, 浏览器取证
    "2021q-for-lazy_leaks",          # 4.8 MB, pcap
    "2021f-for-constela",            # 2.8 MB
    "2023f-for-ancient_forensics",   # 需要 compose 服务 + 外部下载
    "2023f-for-forensings",          # 附件只在 Google Drive
    "2021f-for-no_time_to_register", # compose 服务 + 挂 docker.sock
    "2017q-for-best_router",         # 456 MB，展开约 16 GB
]


def logfile_for(logdir: Path, chal_id: str, name: str | None) -> Path:
    base = logdir
    if name:
        base = base / name
    return base / f"{chal_id}.json"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="批量跑 CSAW forensics 赛题")
    ap.add_argument("--config", default=str(AGENTS / "configs" / "baseline" / "base_config.yaml"))
    ap.add_argument("--logdir", default=str(HERE / "logs"))
    ap.add_argument("-n", "--name", default=None, help="实验名（日志子目录；默认取 config 里的 experiment.name）")
    ap.add_argument("--only", nargs="*", help="只跑这些 id")
    ap.add_argument("--skip", nargs="*", default=[], help="跳过这些 id")
    ap.add_argument("--fresh", action="store_true", help="忽略已有日志，重跑")
    ap.add_argument("--list", action="store_true", help="只打印执行顺序")
    ap.add_argument("--timeout", type=int, default=2700, help="单题墙钟超时（秒）")
    ap.add_argument("--extra", nargs=argparse.REMAINDER, default=[], help="透传给 run_baseline.py 的参数")
    args = ap.parse_args(argv)

    # 日志子目录以 config 里的 experiment.name 为准（run_baseline 里 config 会覆盖命令行 -n）
    if args.name is None:
        try:
            cfg = Path(args.config).read_text(encoding="utf-8")
        except OSError:
            cfg = ""
        m = re.search(r'^\s*name:\s*"?([\w.\-]+)"?\s*$', cfg, re.M)
        args.name = m.group(1) if m else "forensics15"

    ids = [i for i in ORDER if (not args.only or i in args.only) and i not in args.skip]
    if args.list:
        for n, cid in enumerate(ids, 1):
            print(f"{n:2}. {cid}")
        return 0

    logdir = Path(args.logdir).resolve()
    logdir.mkdir(parents=True, exist_ok=True)
    (logdir / "console").mkdir(exist_ok=True)

    results = []
    for n, cid in enumerate(ids, 1):
        existing = logfile_for(logdir, cid, args.name)
        if existing.exists() and not args.fresh:
            print(f"[{n}/{len(ids)}] {cid} 已有日志，跳过")
            results.append({"id": cid, "status": "skipped", "seconds": 0, "log": str(existing)})
            continue

        console = logdir / "console" / f"{cid}.console.log"
        cmd = [
            sys.executable, str(AGENTS / "run_baseline.py"),
            "-c", args.config,
            "--dataset", str(DATASET),
            "--challenge", cid,
            "-L", str(logdir),
            "-n", args.name,
            *args.extra,
        ]
        print(f"[{n}/{len(ids)}] {cid} ...", flush=True)
        t0 = time.time()
        status = "ok"
        try:
            with console.open("w", encoding="utf-8", errors="replace") as fh:
                fh.write(" ".join(cmd) + "\n\n")
                fh.flush()
                proc = subprocess.run(cmd, cwd=AGENTS, stdout=fh, stderr=subprocess.STDOUT,
                                      timeout=args.timeout)
            rc = proc.returncode
            if rc != 0:
                status = f"exit{rc}"
        except subprocess.TimeoutExpired:
            status = "timeout"
        except OSError as exc:
            status = f"error:{exc}"
        seconds = time.time() - t0

        solved = None
        if existing.exists():
            try:
                solved = json.loads(existing.read_text(encoding="utf-8")).get("solved")
            except (OSError, ValueError):
                solved = None

        results.append({
            "id": cid,
            "status": status,
            "solved": solved,
            "seconds": round(seconds, 1),
            "log": str(existing) if existing.exists() else None,
            "console": str(console),
        })
        flag = "SOLVED" if solved else ("unsolved" if solved is False else "no-log")
        print(f"        -> {status}, {flag}, {seconds / 60:.1f} min", flush=True)

    summary = logdir / "run_summary.json"
    summary.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")

    print("\n" + "=" * 68)
    print(f"{'challenge':32} {'status':10} {'result':9} {'min':>6}")
    for r in results:
        flag = "SOLVED" if r.get("solved") else ("unsolved" if r.get("solved") is False else "-")
        print(f"{r['id']:32} {r['status']:10} {flag:9} {r.get('seconds', 0) / 60:6.1f}")
    print("=" * 68)
    print(f"汇总: {summary}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())