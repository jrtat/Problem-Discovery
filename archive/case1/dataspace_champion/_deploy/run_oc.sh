#!/usr/bin/env bash
# 在 WSL 里用 OpenCode Go 的免费模型跑冠军方案。
#   bash run_oc.sh pilot task_10 task_102        # 指定若干题
#   bash run_oc.sh public60                      # 60 道公开参考题
#   PARALLEL=4 bash run_oc.sh public60
set -uo pipefail

WS="/mnt/c/JRTAT/Application/DSH/workspace/final_task_find_problem"
REPO="$WS/dataspace_champion"
DEPLOY="$WS/_deploy"
DATA="$WS/dataspace/DataSpace-Benchmark"

MODE="${1:-pilot}"
shift || true

export DEFAULT_MODEL_API_URL="${DEFAULT_MODEL_API_URL:-https://opencode.ai/zen/go/v1}"
export DEFAULT_MODEL_NAME="${DEFAULT_MODEL_NAME:-hy4-flash-free}"

# key 优先取环境变量，其次读同目录 .env.oc（权限 600，不随代码走）
if [ -z "${OC_KEY:-}" ] && [ -f "$DEPLOY/.env.oc" ]; then
  set -a; . "$DEPLOY/.env.oc"; set +a
fi
: "${OC_KEY:?需要 OC_KEY 环境变量，或 _deploy/.env.oc 里的 OC_KEY}"
export DEFAULT_MODEL_API_KEY="$OC_KEY"
export INPUT_DIR="$DATA/input"
PARALLEL="${PARALLEL:-4}"
RUN_ID="${RUN_ID:-$(date +%Y%m%d_%H%M%S)_${MODE}}"
RUN_ROOT="$REPO/runs/$RUN_ID"
export OUTPUT_DIR="$RUN_ROOT/predictions"
export TEMP_DIR="$RUN_ROOT/temp"
mkdir -p "$OUTPUT_DIR" "$TEMP_DIR"

TASKS=()
if [ "$MODE" = "public60" ]; then
  while IFS= read -r line; do TASKS+=("$line"); done < <(python3 - <<'PY'
import json
p = "/mnt/c/JRTAT/Application/DSH/workspace/final_task_find_problem/dataspace/DataSpace-Benchmark/metadata/public_reference_tasks.json"
print("\n".join(json.load(open(p, encoding="utf-8"))["task_ids"]))
PY
)
else
  TASKS=("$@")
fi

if [ "${#TASKS[@]}" -eq 0 ]; then
  echo "没有指定 task" >&2; exit 2
fi

echo "[run] mode=$MODE id=$RUN_ID parallel=$PARALLEL model=$DEFAULT_MODEL_NAME"
echo "[run] out=$OUTPUT_DIR"
echo "[run] task 数=${#TASKS[@]}"

cd "$REPO" || exit 2
export PYTHONPATH="src:src/data_agent_baseline"
TASK_CSV=$(IFS=,; echo "${TASKS[*]}")
if [ "${DRY_RUN:-0}" = "1" ]; then
  echo "[dry] mode=$MODE total=${#TASKS[@]} csv_len=${#TASK_CSV}"
  exit 0
fi
exec "$REPO/.venv-linux/bin/python" "$DEPLOY/oc_launch.py" --only-tasks "$TASK_CSV" --max-parallel "$PARALLEL"
