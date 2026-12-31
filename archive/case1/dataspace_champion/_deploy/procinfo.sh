#!/usr/bin/env bash
# 进程体检： bash procinfo.sh [pid]
PID="${1:-}"
if [ -z "$PID" ]; then
  PID=$(pgrep -f 'oc_launch.py --only-tasks' | head -1)
fi
echo "pid=$PID"
[ -d "/proc/$PID" ] || { echo "进程不存在"; exit 1; }

echo "--- CPU / 内存 ---"
ps -o pid,pcpu,pmem,etimes,stat -p "$PID" --no-headers

echo "--- 前 5 个热点线程状态（R=跑 S=睡 D=不可中断） ---"
for t in /proc/$PID/task/*; do
  st=$(awk '{print $3}' "$t/stat" 2>/dev/null)
  nm=$(cat "$t/comm" 2>/dev/null)
  echo "$st $nm"
done | sort | uniq -c | sort -rn | head -8

echo "--- 打开的网络连接 ---"
ss -tnp 2>/dev/null | grep "pid=$PID" | head -5

echo "--- 最近修改的文件（工作目录） ---"
R="/mnt/c/JRTAT/Application/DSH/workspace/final_task_find_problem/dataspace_champion/runs/run60ds-merged/temp"
find "$R" -type f -newermt '-3 minutes' 2>/dev/null | tail -5
