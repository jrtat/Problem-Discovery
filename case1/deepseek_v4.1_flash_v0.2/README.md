# DataSpace Benchmark · deepseek-v4.1-flash（v0.2，reasoning_effort=max）

本目录是 **v0.1（`../deepseek_v4.1_flash/`）失败题的一次定向重跑**：题目集合、评测口径、baseline 完全一致，唯一变量是
**solver 的推理强度从默认档提到 `max`**，并改用「逐题独立进程」的执行方式（可断点续跑）。

题号（21 题，即 v0.1 的 0 分全集）：

> 35、58、103、129、168、182、196、200、208、257、259、279、300、322、328、378、380、382、389、391、402

## 结果速览

| 指标 | v0.1 | v0.2 |
|---|---:|---:|
| task_accuracy（官方 evaluator） | **0/21 = 0.0000** | **5/21 = 0.2381** |
| 通过题 | — | 168、279、328、391、58 |
| 总墙钟（逐题累加） | 895.5 min | 667.2 min（-25.5%） |
| solver 轮数合计 | 109 | 244（×2.24） |
| 输入 token / 输出 token | 3.21M / 58.9K | 13.31M / 284.3K |

一句话结论：**max 档把「想一步就写 SQL」变成「先验证口径、再写 SQL、再自检」**，代价是输入 token ×4.1、轮数 ×2.2；
5 道题因此从「形状/类型不对」变成完全正确，但另有 4 道题在「列数/行数」上仍然错，且错误形态与 v0.1 高度重合（见 `ANALYSIS.md`）。

## 运行配置

| 项 | 值 |
|---|---|
| baseline | `dataspace_champion`（pydantic-ai 1.107.0 + pydantic-deep 0.3.17，未改流程） |
| 模型 | `deepseek-v4.1-flash`（OpenCode Go 网关 `https://opencode.ai/inference/go/openai/v1`） |
| 推理强度 | solver `openai_reasoning_effort = max`（`SOLVER_REASONING_EFFORT=max`） |
| 采样 | temperature 默认；每条 prompt 请求头带 `x-opencode-session` 以复用会话缓存 |
| 并发 | 6 个 worker，**一题一进程**（`TEMP_DIR` 独立），失败题不阻塞队列 |
| 时间 | 2026-12-05 15:30:47 → 17:42:41（约 2h12m；中途机器异常关机一次，见「事故与恢复」） |
| 评测 | 官方 `dataspace_evaluator/evaluation/evaluate.py`，21 题 config 子集，`task_accuracy` |

## 目录结构

```
deepseek_v4.1_flash_v0.2/
├── README.md                     # 本文件：配置、结果、复现方式
├── REPORT.md                     # 官方 evaluator 的逐题判定（失败题含 gold/pred 形状与首个不一致单元格）
├── ANALYSIS.md                   # 归因分析：5 道通过题做对了什么、16 道失败题错在哪、成本结构
├── per_task.csv                  # 机器可读明细（passed / error_code / 形状 / 用时 / 轮数 / token / 首差异）
├── evaluation_summary.json       # evaluator 原始输出
├── comparison_v01_v02.md         # 与 v0.1 的逐题对照（错误码迁移、用时/轮数/token）
├── agent_traces/                 # ★ 每题一份逐轮轨迹（本版新增）
│   ├── README.md                 #   索引：结果 / 轮数 / solver 墙钟 / 整题墙钟
│   ├── task_35.md … task_402.md  #   阶段时间线 + 每轮「动作 / 思考 / 工具调用 / 返回 / 收尾结论」
│   └── task_35.json …            #   同内容的机器可读版（已脱敏）
├── Consistency Problem/          # 题面口径与 gold 约定不一致的题（评测「一致性」问题）
│   ├── README.md                 #   汇总表 + 分类
│   ├── task_35.md … task_402.md  #   逐题证据、双方口径、可判定性讨论
│   └── Warning.md                #   方法论边界：这些结论能说明什么、不能说明什么
└── predictions/task_N/prediction.csv   # 21 题最终产物（原样保存，供复核）
```

`agent_traces/task_N.md` 是本次新增的核心材料：它把 `solver_allmsg.*.json` 里「请求/响应交替」的消息流还原成
**第 N 轮做了什么**——调用了哪个工具、SQL 是什么、返回了什么、模型这一轮在想什么、最后给出的结论是什么，
并在开头附上**阶段时间线**（视频/文档相关性/文档结构化/表格相关性/agent 各花多少秒）和**阶段决策**
（哪些文档/表格被判为相关、视频走了哪条分支）。

## 如何复现

```bash
# 1) 仓库与依赖（Linux/WSL，Python 3.14 venv 已就绪）
cd dataspace_champion

# 2) 单题（调试）
INPUT_DIR=.../DataSpace-Benchmark/input \
OUTPUT_DIR=.../runs/<run>/predictions/<task> \
TEMP_DIR=/home/jrtat/ds_v02/temp_<run>_<task> \
SOLVER_REASONING_EFFORT=max \
python zz_agent_v2.py --task-id task_35 --model deepseek-v4.1-flash ...

# 3) 整批（6 worker，一题一进程）
bash _deploy/v02/run_v02_resume.sh <run_id> _deploy/v02/tasks_resume.txt 6

# 4) 汇总日志 + 官方评测 + 生成轨迹
python _deploy/v02/collect_v02.py <run_id>
python _deploy/v02/report_v02.py --run runs/<run_id> --tasks <21 题> --out-dir <本目录>
python _deploy/v02/make_traces.py --run runs/<run_id> --out <本目录>/agent_traces ...
```

## 事故与恢复（影响面说明）

1. **15:27 机器异常关机**：当时整批（4 shard × 2 并发，跑在共享 `TEMP` 上）已跑 1h15m，只有 `task_196` 落了盘。
   关机后 `TEMP` 在 ext4 上仍在，其余任务的中间产物全部作废。
2. **改为「一题一进程 + 断点续跑」重跑**（`run_v02_resume.sh`）：每题独立 `TEMP`，已有 `prediction.csv` 的题直接跳过。
   `task_196` 的产物从旧 run 复制过来，因此它**没有本轮 token 记录**（`per_task.csv` 里该行 token 为空），
   但轨迹、轮数、用时都从它自己的日志里恢复了。
3. **产物目录多套一层**：per-task 运行器早期把 `OUTPUT_DIR` 指到了 `predictions/task_X`，
   而 baseline 内部还会再拼一次 `task_id`，导致部分题的 `prediction.csv` 落到 `predictions/task_X/task_X/`，
   另有 3 题（168/279/389）在保存瞬间目录被清理而抛出 `FileNotFoundError`。
   最终由 `collect_v02.py` 统一拍平 + 从各自 `workdir/prediction.csv` 回填，**21 题产物齐全**，
   但 168/279/389 的 `timing.json`/`token_summary.json` 缺失，用时由日志首末时间戳兜底、token 由日志里的 `attempt stats` 兜底
   （`per_task.csv` 中这三行的 elapsed 为估算值，已在此说明）。
4. 评测 **没有** 因为上述问题丢题：21 题全部进入 evaluator，不存在「无 prediction 记为失败」的题。