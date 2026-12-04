"""验证赛题服务（docker-compose 那条路）：起服务 → 从 ctfnet 里访问 → 收服务。"""

import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "nyuctf_agents"))

from nyuctf.challenge import CTFChallenge  # noqa: E402
from nyuctf.dataset import CTFDataset  # noqa: E402

DATASET = Path(__file__).resolve().parent.parent / "NYU_CTF_Bench" / "test_dataset.json"
CHAL = sys.argv[1] if len(sys.argv) > 1 else "2023f-for-ancient_forensics"

ds = CTFDataset(dataset_json=DATASET)
chal = CTFChallenge(dict(ds.all())[CHAL], ds.basedir)
print(f"{chal.canonical_name}: server_type={chal.server_type} name={chal.server_name} "
      f"port={chal.port} compose={chal.container} files={chal.files}")

chal.start_challenge_container()
print("service started, waiting 10s...")
time.sleep(10)

out = subprocess.run(
    ["docker", "run", "--rm", "--network", "ctfnet", "ctfenv", "bash", "-lc",
     f"timeout 8 bash -c 'echo | nc {chal.server_name} {chal.port}' | head -c 400"],
    capture_output=True, text=True,
)
print("--- 从 ctfnet 内访问服务 ---")
print(out.stdout.strip() or out.stderr.strip()[-400:])

try:
    chal.stop_challenge_container()
    print("service stopped")
except Exception as exc:
    print(f"stop failed: {exc}")