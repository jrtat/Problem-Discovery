# 明天继续：deepseek-v4.1-flash 剩下的 4 题

## 现状（2026-11-28 02:15）

- `run60ds1` / `run60ds3`：各 20 题全部跑完
- `run60ds2`：16/20 完成，剩 **task_361、task_389、task_402、task_85**（都卡在 `fanout_struct` 文档结构化阶段，其中 task_361 已跑 162 分钟），按你的要求手工停止
- 已有结果：49 题产出 `prediction.csv`，官方 task_accuracy **27/60 = 45.0%**
  - 7 题是 agent 多次 attempt 失败、fallback 也没写出（task_102/111/23/24/279/300/312）

## 继续跑这 4 题

`.env.oc` 里已经是 `DEFAULT_MODEL_NAME=deepseek-v4.1-flash`，且 `RUN_ID` 指到已经合并的目录，所以新结果会直接落进同一份，不会覆盖已有 56 题：

```bash
wsl -d Ubuntu
export RUN_ID=run60ds-merged
bash /mnt/c/JRTAT/Application/DSH/workspace/final_task_find_problem/_deploy/run_oc.sh \
     pilot task_361 task_389 task_402 task_85
```

> 注意：`run_oc.sh` 的 `pilot` 分支接受空格分隔的多题（内部会拼成逗号串再传给 `--only-tasks`，
> 因为 `zz_agent_v2.py` 的 `--only-tasks` 只认逗号分隔的单个字符串）。

如果想把 4 题分开跑（避免互相拖累），可以起 4 个进程，每个一题，各自 `RUN_ID` 不同，最后再合并：

```bash
for t in task_361 task_389 task_402 task_85; do
  RUN_ID=ds_$t bash .../_deploy/run_oc.sh pilot $t &
done
wait
```

## 跑完后重新出报告

```bash
cd /mnt/c/JRTAT/Application/DSH/workspace/final_task_find_problem

# 1) 官方评测 + 逐题明细（会自动探测 gold 目录，gold 现在叫 output_hy_preview）
python _deploy/report.py --run dataspace_champion/runs/run60ds-merged

# 2) 逐题归因（verdicts_ds.json 里是这一次的判定，新跑完的 4 题补进去即可）
python _deploy/make_analysis.py --run dataspace_champion/runs/run60ds-merged \
    --model "deepseek-v4.1-flash（开源权重，付费档）" --verdicts _deploy/verdicts_ds.json

# 3) 和上一轮对比
python _deploy/compare_runs.py \
    --a dataspace_champion/runs/run60s-merged/per_task.csv --a-name hy4-flash-free \
    --b dataspace_champion/runs/run60ds-merged/per_task.csv --b-name deepseek-v4.1-flash \
    --out dataspace_champion/runs/run60ds-merged

# 4) 归档到 output 文件夹
cp dataspace_champion/runs/run60ds-merged/{ANALYSIS.md,REPORT.md,COMPARISON.md,per_task.csv,evaluation_summary.json} \
   dataspace/DataSpace-Benchmark/output_deepseek_v41_flash/
cp -r dataspace_champion/runs/run60ds-merged/predictions/. \
   dataspace/DataSpace-Benchmark/output_deepseek_v41_flash/predictions/
```

## 观察到的差异（供参考）

| | hy4-flash-free | deepseek-v4.1-flash |
|---|---|---|
| 官方 60 分母 | 32/60 = 53.3% | 27/60 = 45.0% |
| 剔除 4 个手工停止题 | 30/56 = 53.6% | 27/56 = 48.2% |
| 只看 ds 有产出的 49 题 | 25/49 = 51.0% | **27/49 = 55.1%** |
| 单题墙钟中位数 | 674s | 1,406s |
| 单题墙钟最大 | 2,840s | 11,799s |
| 单题输入 token 均值 | ~26 万 | ~16 万 |

也就是说：**ds 只要跑完，命中的题更多（55.1% vs 51.0%），但它更容易在 doc-heavy 的题上跑不完/不产出**，这才是总分的差距来源。

## 那个 `--only-tasks` 的坑（已踩过两次）

`zz_agent_v2.py:839` 的 `--only-tasks` 是**逗号分隔的单字符串**：`--only-tasks a,b,c`。
传成 `--only-tasks a b c` 只会认第一个，另外两个被 argparse 丢掉。用 `run_oc.sh` / `run_shards.sh` 就不会踩。
