#!/usr/bin/env python3
"""Write INDEX.md for one tier's exported trajectories.

  python make_index.py <traj-dir> --title "Tier L" [--note "…"]

Reads <traj-dir>/logs and <traj-dir>/reports (groups: build, none, gold, pred).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

GROUPS = [("build", "T1 本体构造", False), ("none", "T2 · 无本体", True),
          ("gold", "T2 · 金标本体", True), ("pred", "T2 · 自建本体", True)]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("traj", help="trajectory root (contains logs/ and reports/)")
    ap.add_argument("--title", required=True)
    ap.add_argument("--note", default="")
    a = ap.parse_args()

    root = Path(a.traj)
    out = [f"# 轨迹索引（{a.title}）", ""]
    out.append("每份 `<组>/<key>.md` 是逐轮轨迹（本文件所在目录），`logs/<组>/<key>.json` 是同名完整记录"
               "（`messages` 里保留每轮的 system / user / assistant（含 reasoning 与工具参数）/ tool 返回）。")
    out.append("")
    if a.note:
        out += [a.note, ""]

    total = 0
    for group, label, graded in GROUPS:
        rep = root / "reports" / group
        if not rep.is_dir():
            continue
        files = sorted(f for f in rep.iterdir() if f.suffix == ".md")
        out += [f"## {label}（{len(files)} 份）", ""]
        if graded:
            out += ["| 单元 | 报告 | 轮数 | 工具调用 | 通过 | 用时(min) |", "|---|---|---:|---:|---:|---:|"]
        else:
            out += ["| 单元 | 报告 | 轮数 | 工具调用 | 用时(min) |", "|---|---|---:|---:|---:|"]
        for f in files:
            rec = json.loads((root / "logs" / group / (f.stem + ".json")).read_text(encoding="utf-8"))
            ar = rec["args"]
            calls = sum(len(m.get("tool_calls") or []) for _, m in rec["messages"])
            wall = (ar.get("wall_seconds") or 0) / 60
            total += 1
            unit = f"{ar['dataset']}/{ar['unit']}"
            if graded:
                gs = rec.get("graded") or {}
                ok = sum(1 for r in gs.values() if r.get("passed"))
                out.append(f"| {unit} | [md]({group}/{f.name}) | {rec['rounds']} | {calls} | {ok}/{len(gs)} | {wall:.1f} |")
            else:
                out.append(f"| {unit} | [md]({group}/{f.name}) | {rec['rounds']} | {calls} | {wall:.1f} |")
        out.append("")

    out.append(f"共 {total} 份轨迹。")
    index = root / "reports" / "INDEX.md"
    index.parent.mkdir(parents=True, exist_ok=True)
    index.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"{index}: {total} entries")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
