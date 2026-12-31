#!/usr/bin/env bash
# 60 道公开题分片并行跑，跑完把预测/日志合并成一份。
#   bash run_shards.sh              # 默认 3 片 × 2 并发
#   SHARDS=4 PARALLEL=2 bash run_shards.sh
set -uo pipefail

WS="/mnt/c/JRTAT/Application/DSH/workspace/final_task_find_problem"
REPO="$WS/dataspace_champion"
DEPLOY="$WS/_deploy"
DATA="$WS/dataspace/DataSpace-Benchmark"

if [ -f "$DEPLOY/.env.oc" ]; then set -a; . "$DEPLOY/.env.oc"; set +a; fi
: "${OC_KEY:?需要 OC_KEY}"

SHARDS="${SHARDS:-3}"
PARALLEL="${PARALLEL:-2}"
BASE_RUN="${BASE_RUN:-run60s}"
MODEL="${DEFAULT_MODEL_NAME:-hy4-flash-free}"
WORK="/tmp/shard_$$"
mkdir -p "$WORK"

python3 - "$DATA/metadata/public_reference_tasks.json" "$SHARDS" "$WORK" <<'PY'
import json, sys
from pathlib import Path
src, n, out = Path(sys.argv[1]), int(sys.argv[2]), Path(sys.argv[3])
ids = json.loads(src.read_text(encoding="utf-8"))["task_ids"]
for i in range(n):
    (out / f"group{i + 1}.txt").write_text(",".join(ids[i::n]), encoding="utf-8")
print(f"[shards] total={len(ids)} shards={n}")
PY

echo "[shards] parallel=$PARALLEL model=$MODEL"

pids=()
for ((i = 1; i <= SHARDS; i++)); do
  RID="${BASE_RUN}${i}"
  ROOT="$REPO/runs/$RID"
  GROUP=$(cat "$WORK/group${i}.txt")
  mkdir -p "$ROOT/predictions" "$ROOT/temp"
  echo "[shards] start $RID -> ${GROUP:0:60}... (${#GROUP} chars)"
  (
    cd "$REPO" || exit 2
    export INPUT_DIR="$DATA/input"
    export OUTPUT_DIR="$ROOT/predictions"
    export TEMP_DIR="$ROOT/temp"
    export PYTHONPATH="src:src/data_agent_baseline"
    export DEFAULT_MODEL_API_URL="${DEFAULT_MODEL_API_URL:-https://opencode.ai/zen/go/v1}"
    export DEFAULT_MODEL_API_KEY="$OC_KEY"
    export DEFAULT_MODEL_NAME="$MODEL"
    export OMP_NUM_THREADS=4
    exec "$REPO/.venv-linux/bin/python" "$DEPLOY/oc_launch.py" \
      --only-tasks "$GROUP" --max-parallel "$PARALLEL"
  ) >"$ROOT/run.log" 2>&1 &
  pids+=($!)
done

echo "[shards] 等待全部完成 ..."
for p in "${pids[@]}"; do wait "$p"; echo "[shards] pid $p exit=$?"; done

# ---- 合并 ----
MERGED="$REPO/runs/${BASE_RUN}-merged"
mkdir -p "$MERGED/predictions" "$MERGED/temp/logs"
for ((i = 1; i <= SHARDS; i++)); do
  ROOT="$REPO/runs/${BASE_RUN}${i}"
  [ -d "$ROOT/predictions" ] && cp -a "$ROOT/predictions/." "$MERGED/predictions/" 2>/dev/null
  [ -d "$ROOT/temp/logs" ] && cp -a "$ROOT/temp/logs/." "$MERGED/temp/logs/" 2>/dev/null
done

python3 - "$REPO" "$BASE_RUN" "$SHARDS" <<'PY'
import json, sys
from pathlib import Path
repo, base, n = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3])
rows, total = [], {}
for i in range(1, n + 1):
    p = repo / "runs" / f"{base}{i}" / "temp" / "logs" / "token_summary.json"
    if not p.exists():
        continue
    d = json.loads(p.read_text(encoding="utf-8"))
    rows += d.get("per_task", [])
    for k, v in (d.get("total") or {}).items():
        if isinstance(v, (int, float)):
            total[k] = total.get(k, 0) + v
out = repo / "runs" / f"{base}-merged" / "temp" / "logs" / "token_summary.json"
out.write_text(json.dumps({"per_task": rows, "total": total}, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"[shards] merged {len(rows)} task rows -> {out}")
PY

echo "[shards] done. 预测目录: $MERGED/predictions"
