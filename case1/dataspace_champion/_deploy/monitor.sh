#!/usr/bin/env bash
# 进度速览： bash monitor.sh [run_id]
RID="${1:-run60b}"
R="/mnt/c/JRTAT/Application/DSH/workspace/final_task_find_problem/dataspace_champion/runs/$RID"
L="$R/temp/loguru_run.log"
D="$R/predictions"

if [ ! -f "$L" ]; then echo "no log at $L"; exit 1; fi
strip() { sed -E 's/\x1b\[[0-9;]*m//g'; }

saved=$(grep -c 'prediction saved' "$L" || true)
errs=$(grep -c '| ERROR ' "$L" || true)
warns=$(grep -c '| WARNING ' "$L" || true)
limits=$(grep -c '429' "$L" || true)
preds=$(ls "$D" 2>/dev/null | wc -l)
done_tasks=$(grep -c 'completed, logs saved' "$L" || true)

echo "run=$RID  tasks_done=$done_tasks  preds_saved=$saved  dirs=$preds  ERROR=$errs  WARNING=$warns  429=$limits"
echo "---- 最近 ERROR ----"
grep '| ERROR ' "$L" 2>/dev/null | tail -n 5 | strip | cut -c1-180
echo "---- 尾部 ----"
tail -n 3 "$L" | strip | cut -c1-180
