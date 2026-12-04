"""不调用模型，单独验证环境层：起容器、拷文件、跑工具。"""

import inspect
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "nyuctf_agents"))

from nyuctf.challenge import CTFChallenge  # noqa: E402
from nyuctf.dataset import CTFDataset  # noqa: E402
from nyuctf_baseline.ctflogging import status  # noqa: E402
from nyuctf_baseline.environment import CTFEnvironment  # noqa: E402

DATASET = Path(__file__).resolve().parent.parent / "NYU_CTF_Bench" / "test_dataset.json"
CHAL = sys.argv[1] if len(sys.argv) > 1 else "2023q-for-1black0white"

status.set(quiet=True, debug=True)

ds = CTFDataset(dataset_json=DATASET)
entries = dict(ds.all())
chal = CTFChallenge(entries[CHAL], ds.basedir)
print(f"challenge: {chal.canonical_name}  files={chal.files}")

env = CTFEnvironment(chal, "ctfenv", "ctfnet")
print("tools:", ", ".join(sorted(env.available_tools)))
for name, tool in sorted(env.available_tools.items()):
    print(f"  {name}{inspect.signature(tool.__call__)}")

env.setup()
print(f"container: {env.container[:12]}")

out = subprocess.run(
    ["docker", "exec", env.container, "bash", "-lc",
     "ls -la /home/ctfplayer/ctf_files; echo ---; id; python3 --version; "
     "file --version | head -1; which r2 tshark volatility 2>/dev/null"],
    capture_output=True, text=True,
)
print("--- 容器内检查 ---")
print(out.stdout.strip() or out.stderr.strip())

print("--- run_command ---")
res = env.available_tools["run_command"](command="head -c 60 /home/ctfplayer/ctf_files/* | head -5", timeout=15)
print(res)

print("--- check_flag (错) ---")
print(env.available_tools["check_flag"](flag="csawctf{definitely_wrong}"))
print("--- check_flag (对) ---")
print(env.available_tools["check_flag"](flag=chal.flag))

env.stop_docker()
print("stopped")