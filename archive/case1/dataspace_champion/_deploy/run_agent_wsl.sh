#!/usr/bin/env bash
# 在 WSL 里跑冠军 agent。
#   bash ../_deploy/run_agent_wsl.sh                       # 全量 410 个任务
#   bash ../_deploy/run_agent_wsl.sh --only-tasks task_10 task_102
#   bash ../_deploy/run_agent_wsl.sh --max-parallel 2
#
# 需要先填好模型服务（环境变量或 ../.env）：
#   DEFAULT_MODEL_API_URL=http://host:port/v1
#   DEFAULT_MODEL_API_KEY=...
#   DEFAULT_MODEL_NAME=...
set -uo pipefail

REPO="/mnt/c/JRTAT/Application/DSH/workspace/final_task_find_problem/dataspace_champion"
DATA="/mnt/c/JRTAT/Application/DSH/workspace/final_task_find_problem/dataspace/DataSpace-Benchmark"

cd "$REPO" || { echo "repo 不存在: $REPO"; exit 2; }

# 可选：从 ../_deploy/.env 读取模型配置
if [ -f "$(dirname "$0")/.env" ]; then
  set -a; . "$(dirname "$0")/.env"; set +a
fi

: "${DEFAULT_MODEL_API_URL:?请设置 DEFAULT_MODEL_API_URL（OpenAI 兼容 /v1 地址）}"
: "${DEFAULT_MODEL_API_KEY:?请设置 DEFAULT_MODEL_API_KEY}"
: "${DEFAULT_MODEL_NAME:?请设置 DEFAULT_MODEL_NAME}"

export INPUT_DIR="${INPUT_DIR:-$DATA/input}"
RUN_ID="${RUN_ID:-$(date +%Y%m%d_%H%M%S)}"
export OUTPUT_DIR="${OUTPUT_DIR:-$REPO/runs/$RUN_ID/predictions}"
export TEMP_DIR="${TEMP_DIR:-$REPO/runs/$RUN_ID/temp}"
mkdir -p "$OUTPUT_DIR" "$TEMP_DIR"

echo "[run] INPUT_DIR = $INPUT_DIR"
echo "[run] OUTPUT_DIR= $OUTPUT_DIR"
echo "[run] TEMP_DIR  = $TEMP_DIR"
echo "[run] model     = $DEFAULT_MODEL_NAME @ $DEFAULT_MODEL_API_URL"

export PYTHONPATH="src:src/data_agent_baseline"
exec "$REPO/.venv-linux/bin/python" src/data_agent_baseline/zz_agent_v2.py "$@"
