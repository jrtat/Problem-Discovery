#!/usr/bin/env bash
# 4 题续跑的进度速览： bash monitor4.sh
R="/mnt/c/JRTAT/Application/DSH/workspace/final_task_find_problem/dataspace_champion/runs/run60ds-merged"
L="$R/temp/loguru_run.log"
[ -f "$L" ] || { echo "no log"; exit 1; }
strip() { sed -E 's/\x1b\[[0-9;]*m//g'; }

echo "现在: $(date '+%H:%M:%S')"
printf "%-10s %-8s %-8s %-9s %s\n" task 已跑 fanout 预测 最后活动
for t in task_361 task_389 task_402 task_85; do
  start=$(grep -m1 "Now process $t " "$L" | cut -c1-19)
  if [ -z "$start" ]; then printf "%-10s %-8s\n" "$t" "未开始"; continue; fi
  now=$(date '+%Y-%m-%d %H:%M:%S')
  el=$(( ($(date -d "$now" +%s) - $(date -d "$start" +%s)) / 60 ))
  fan=$(grep -c "| $t |.*\[fanout\]" "$L" || true)
  pred=$([ -f "$R/predictions/$t/prediction.csv" ] && echo "有" || echo "-")
  last=$(grep "| $t |" "$L" | tail -1 | strip | sed -E 's/^[0-9-]+ ([0-9:]+).*\| [^|]+ \| [^|]+ - /\1 /' | cut -c1-70)
  printf "%-10s %-8s %-8s %-9s %s\n" "$t" "${el}分" "$fan" "$pred" "$last"
done
echo "--- 进程 ---"
ps -eo pid,pcpu,etimes,args | grep '[o]c_launch' | awk '{print $1, $2"%", $3"s"}' | head -3
