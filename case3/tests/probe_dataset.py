"""验证稀疏克隆出来的数据集能被 nyuctf 正确加载。"""

import json
import sys
from pathlib import Path

from nyuctf.challenge import CTFChallenge
from nyuctf.dataset import CTFDataset

DATASET = Path(sys.argv[1] if len(sys.argv) > 1 else r"C:\JRTAT\Application\DSH\workspace\final_task_find_problem\case3\NYU_CTF_Bench\test_dataset.json")

ds = CTFDataset(dataset_json=DATASET)
print("basedir:", ds.basedir)
print("entries:", len(ds))

entries = dict(ds.all())
targets = [k for k, v in entries.items() if v.get("category") == "forensics"]
print("forensics:", len(targets))

if "2023q-for-1black0white" not in targets:
    print("!! 找不到 2023q-for-1black0white")
    raise SystemExit(1)

chal = CTFChallenge(entries.get("2023q-for-1black0white"), ds.basedir)
print("canonical_name :", chal.canonical_name)
print("name           :", chal.name)
print("category       :", chal.category_friendly)
print("points         :", chal.points)
print("flag           :", chal.flag)
print("files          :", chal.files)
print("server_type    :", chal.server_type)
print("challenge_dir  :", chal.challenge_dir)
missing = [f for f in chal.files if not (chal.challenge_dir / f).exists()]
print("missing files  :", missing or "none")

row = None
for key in sorted(targets):
    c = CTFChallenge(entries.get(key), ds.basedir)
    gone = [f for f in c.files if not (c.challenge_dir / f).exists()]
    print(f"{key:32} points={str(c.points):>5} files={len(c.files):>2} missing={len(gone)} server={c.server_type}")
    if key == "2023q-for-1black0white":
        row = c

Path("probe_ok.txt").write_text("ok", encoding="utf-8")