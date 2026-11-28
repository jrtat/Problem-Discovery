#!/usr/bin/env bash
# WSL(Ubuntu) 侧的部署脚本：安装 uv、同步依赖到 .venv-linux、验证关键模块。
# 用法： wsl.exe -d Ubuntu -- bash /mnt/c/.../_deploy/setup_wsl.sh
set -uo pipefail

REPO="/mnt/c/JRTAT/Application/DSH/workspace/final_task_find_problem/dataspace_champion"
UV_VERSION="0.13.10"
GH_MIRROR="https://ghproxy.net/https://github.com"

cd "$REPO" || { echo "REPO NOT FOUND: $REPO"; exit 2; }

# ---------- 1. uv ----------
if ! command -v uv >/dev/null 2>&1; then
  echo "==> 下载 uv ${UV_VERSION}"
  mkdir -p "$HOME/.local/bin" "$HOME/uvdl"
  cd "$HOME/uvdl" || exit 2
  URL="${GH_MIRROR}/astral-sh/uv/releases/download/${UV_VERSION}/uv-x86_64-unknown-linux-gnu.tar.gz"
  curl -fsSL --retry 3 --max-time 300 -o uv.tar.gz "$URL" || { echo "uv download FAILED"; exit 3; }
  tar -xzf uv.tar.gz
  find . -name uv -type f -perm -u+x -exec cp {} "$HOME/.local/bin/uv" \;
  chmod +x "$HOME/.local/bin/uv"
fi
export PATH="$HOME/.local/bin:$PATH"
echo "==> uv: $(uv --version)"

# ---------- 2. 同步依赖 ----------
cd "$REPO" || exit 2
echo "==> uv sync (python=$(python3 -V 2>&1))"
export UV_LINK_MODE=copy
export UV_PROJECT_ENVIRONMENT=.venv-linux
export UV_PYTHON_DOWNLOADS=never      # 用系统 python3，不去 github 下解释器
uv sync --python python3 2>&1 | tail -20
SYNC_RC=${PIPESTATUS[0]}
echo "SYNC_RC=$SYNC_RC"

# ---------- 3. 验证 ----------
PY="$REPO/.venv-linux/bin/python"
echo "==> 关键模块导入检查"
"$PY" - <<'PY'
import importlib, sys
mods = ["pandas","numpy","pyarrow","duckdb","polars","pymupdf","av",
        "faster_whisper","pydantic_ai","openai","opencc","xxhash","fitz"]
bad = []
for m in mods:
    try:
        importlib.import_module(m)
        print(f"OK      {m}")
    except Exception as e:
        bad.append(m); print(f"FAIL    {m} :: {type(e).__name__}: {e}")
print("BAD:", bad)
sys.exit(1 if bad else 0)
PY
echo "IMPORT_RC=$?"

echo "==> agent --help"
cd "$REPO" && PYTHONPATH="src:src/data_agent_baseline" "$PY" src/data_agent_baseline/zz_agent_v2.py --help 2>&1 | tail -15
echo "HELP_RC=${PIPESTATUS[0]}"
