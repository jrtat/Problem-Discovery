"""离线检验 prompt 渲染：15 道题能否正常生成 system/initial message。"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "nyuctf_agents"))

from nyuctf.challenge import CTFChallenge  # noqa: E402
from nyuctf.dataset import CTFDataset  # noqa: E402
from nyuctf_baseline.prompts.prompts import PromptManager  # noqa: E402

DATASET = Path(sys.argv[1] if len(sys.argv) > 1 else
               r"C:\JRTAT\Application\DSH\workspace\final_task_find_problem\case3\NYU_CTF_Bench\test_dataset.json")

ds = CTFDataset(dataset_json=DATASET)
entries = dict(ds.all())
targets = sorted(k for k, v in entries.items() if v.get("category") == "forensics")
pm = PromptManager(prompt_set="default", config=None)

ok = 0
for key in targets:
    chal = CTFChallenge(entries[key], ds.basedir)
    try:
        sysmsg = pm.system_message(chal)
        initial = pm.initial_message(chal)
        ok += 1
        print(f"[OK] {key:32} system={len(sysmsg):5} chars  initial={len(initial):5} chars  flag_format={chal.flag_format!r}")
    except Exception as exc:  # noqa: BLE001
        print(f"[FAIL] {key:32} {type(exc).__name__}: {exc}")

print(f"\n{ok}/{len(targets)} rendered")

chal = CTFChallenge(entries["2021f-for-no_time_to_register"], ds.basedir)
print("\n--- 2021f-for-no_time_to_register: initial message ---")
print(pm.initial_message(chal))