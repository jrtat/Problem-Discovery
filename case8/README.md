# OntologyBench（HKUST KnowComp）——用 DSH 跑 T1 构造与 T2 使用

> 这个基准考的不是「会不会写 SQL」，而是「脱敏之后还能不能自己把表读对、把键连对」。
> 金标本体确实有用（+5.5 分，显著），自己建的本体基本没用（+1.1，p=0.55）。

论文：[OntologyBench: Benchmarking How Agents Construct, Utilize, and Refine Ontologies for Enterprise Data](https://arxiv.org/abs/2612.10226)（arXiv:2612.10226，2026-12-07）
代码：[HKUST-KnowComp/OntologyBench](https://github.com/HKUST-KnowComp/OntologyBench)（Apache-2.0）
数据：[Eason-nuo/OntologyBench](https://huggingface.co/datasets/Eason-nuo/OntologyBench)（CC BY-NC-SA 4.0）

目录：

```
case8/
├── OntologyBench/          # 官方基准代码（lake_build / harness / gold_tools），Apache-2.0
├── agents/                 # 本仓库的 DSH 适配器（替代官方的 claude / codex CLI 适配）
│   ├── run_t1_dsh.py       # T1：让 dsh 在 sandbox 里产出三层 OSSIE + EOB 本体
│   ├── run_t2_dsh.py       # T2：让 dsh 在 lake 上答题，复用官方 _prepare_work 与评分器
│   └── dsh_traj/           # 轨迹导出：会话存储 → logs JSON + reports Markdown
├── configs/                # 分档流水线（S/L）、T2 续跑、合并、抽样与耗时估算
├── logs/                   # 原始轨迹（125 份 JSON，含每轮的 system/user/assistant/tool）
├── reports/                # 渲染后的轨迹（Markdown，人读用，与 logs/ 一一对应）+ 三档索引
├── results/                # 评分产物：eval.jsonl、11 指标分、T1 的本体 YAML、T2 的 answers
├── docs/                   # 论文正文（口径核对用）
└── DEPLOY_NOTES.md         # 复现须知：Windows 修复、供应商差异、已知坑
```

数据湖（13.4 GB）与 HF 数据包（287 MB）**不入库**，按 [`DATA.md`](DATA.md) 重建。

## 1. `OntologyBench/` —— 基准本体

109 个企业数据单元，来自四个公开来源，每个单元配一份人工校验、可执行的金标本体（Apache Ossie 三层：S/M/O，加 EOB 扩展）：

| 来源 | 单元数 | 形态 | 本仓库是否用到 T2 |
|---|---:|---|---|
| BI-Bench | 83 | Power BI 工程导出的 CSV | 用（4 个单元，10 题） |
| FDABench | 10 | BIRD SQLite 导出为 Parquet | 用（5 个单元，89 题） |
| KramaBench | 6 | 多格式数据湖（CSV/xlsx/npz/二进制） | 用（6 个单元，99 题） |
| RelBench | 10 | 关系库 Parquet | 只做 T1（无 T2 题） |

三个阶段：**T1 构造**（只给脱敏 lake，从零建本体）、**T2 使用**（给 none / gold / pred 三种本体条件答 311 题）、
**T3 修复**（用训练集失败反馈改本体）。本仓库做了 T1 与 T2，T3 未跑。

评分：T1 是 11 项按列锚定的客观指标（S 5 / M 3 / O 3）+ 主观 v2；T2 是各来源官方指标（BI/FDA 精确执行、Krama 连续分）+ 配对置换检验。

> 原始数据湖不随包分发，要用 `lake_build/build_lake.py` 从四个上游重建；`--lite` 跳过 3 个最大单元。
> 本仓库用的就是 `--lite`（13.4 GB / 2748 文件），见 `DEPLOY_NOTES.md` §2。

## 2. 运行方法

### 2.1 环境

```powershell
# Python 依赖（评分器需要 duckdb；lake_build 需要 pyarrow/numpy）
python -m pip install pyarrow numpy duckdb pandas openpyxl scipy scikit-learn pyyaml jsonschema requests huggingface_hub

# DSH 无头模式：一个 headless profile，provider 走 commandcode 插件
#   探针 provider 直连 endpoint 会被 403 upgrade_required 拒，必须用插件
$env:COMMANDCODE_API_KEY = 'user_...'
```

`~/.dsh/profiles/headless/package.json` 需要 `@mars-sea/dsh-commandcode-provider` 这个 bundle，
模型选 `deepseek/deepseek-v4.1-flash`，`reasoningEffort: max`。

### 2.2 建湖与取数据

见 [`DATA.md`](DATA.md)，两步：`build_lake.py --lite`（约 1 小时）+ `snapshot_download`（约 1 小时）。

### 2.3 跑题

```powershell
# 一条流水线：T1 → T2(none,gold) → T2(pred) → 评分
powershell -File configs\run_tier_L.ps1

# 只跑 T2 三条件（T1 已有时）
powershell -File configs\run_tier_L_t2.ps1

# 中断后只补缺的条件（按 run.json 判断，有 run.json 即该 run 完整，保留不重跑）
powershell -File configs\run_tier_L_t2_resume.ps1 -Conditions gold,'pred:dsh-deepseek'
```

产物布局与官方一致，所以官方评分器可直接吃：`results/<tier>/t1/runs/dsh-deepseek/<dataset>-<unit>/eob/*.yaml`
与 `results/<tier>/t2/<condition>/<dataset>-<unit>/{run.json,answers/}`。

### 2.4 看轨迹

```powershell
# 会话存储（zstd）→ 纯 JSONL（DSH 的 transcript.jsonl 每字符串截断 8 KiB，这里不截断）
node agents\dsh_traj\dump_sessions.mjs $env:USERPROFILE\.dsh\sessions _artifacts\_sessions case8-t2
# JSONL → logs/*.json + reports/*.md
python agents\dsh_traj\make_case_logs.py --runs <run 树> --sessions _artifacts\_sessions `
  --out-logs logs\tier_L\none --out-reports reports\tier_L\none `
  --questions _artifacts\OntologyBench-Data\downstream\questions.jsonl --eval results\tier_L\t2\eval.jsonl
# 生成索引
python agents\dsh_traj\make_index.py reports\tier_L --title "Tier L"
```

## 3. 运行结果

模型全程 `deepseek-v4.1-flash`，reasoning `max`；agent 循环是 `dsh --profile headless`，一个单元一次会话。
三档递进：S（6 单元 / 83 题）→ M（10 单元 / 156 题）→ L（16 单元 / 198 题）。

### 3.1 T1 本体构造

| 档位 | 单元 | Objective | S | M | O | 用时 |
|---|---:|---:|---:|---:|---:|---:|
| S | 6 | 0.576 | 0.600 | 0.595 | 0.531 | 95 min |
| M | 10 | 0.546 | 0.593 | 0.567 | 0.479 | 159 min |
| **L** | **16** | **0.545** | 0.624 | 0.575 | 0.435 | 323 min |

按数据集（L 档）：BI-Bench 0.781 / FDABench 0.551 / RelBench 0.704 / KramaBench 0.144。
16/16 单元都是 `ok`（OSSIE 三层校验全过、check_eob 0 errors）；论文里自动构造的上限是 0.59，本仓库落在区间内。

KramaBench 的低分集中在 `legal`：132 个州级 CSV，金标要求 5581 条 join，agent 只覆盖了 2 个金标文件。

### 3.2 T2 下游使用

| 档位 | 题数 | none | gold | pred | gold 增益 | p |
|---|---:|---:|---:|---:|---:|---:|
| S | 83 | 74.5 | 90.4 | 78.1 | +15.9 | 0.0004 |
| M | 156 | 81.1 | 91.5 | 83.5 | +10.5 | 0.0005 |
| **L** | **198** | **86.6** | **92.1** | **87.6** | **+5.5** | **0.0110** |

分数据集（L 档）：

| 条件 | BI-Bench | FDABench | KramaBench | Overall |
|---|---:|---:|---:|---:|
| none | 90.0 | 85.4 | 87.2 | 86.6 |
| gold | 90.0 | 87.6 | 96.3 | 92.1 |
| pred | 90.0 | 83.1 | 91.4 | 87.6 |

结论与论文一致：**金标本体稳定显著为正**（Krama +9.1、FDA +2.2），**自建本体不显著**（pred 的 FDA 反而低 2.3）。
扩样后 gold 的绝对增益从 +15.9 收窄到 +5.5，原因是 none 基线本身随题量变高，不是 gold 变弱。

逐题看，gold 救回 14 题（如 superstore 的 bird162/163/176、archeology 的 4 题、legal 的清单题），
拖累 4 题（movielens 1 题、professional_basketball 2 题把「按球队」误当「按球员」、astronomy 1 题）——
后一组就是论文说的 negative transfer。

### 3.3 轨迹

`logs/` 与 `reports/` 各 125 份，覆盖三档全部运行（S 24 / M 40 / L 61），合计 7,493 轮、8,229 次工具调用。

| 档位 | logs | reports | 轮数 | 工具调用 |
|---|---:|---:|---:|---:|
| S | 24 | 24 | 1,185 | 1,371 |
| M | 40 | 40 | 2,462 | 2,739 |
| L | 61 | 61 | 3,846 | 4,119 |

- `logs/<tier>/<组>/<key>.json`：`messages` 里是 `[时间戳, {role, content}]`，assistant 带 `reasoning` 与 `tool_calls`
  参数，tool 是**完整未截断**的返回（实测最长一条 60,554 字符）。
- `reports/<tier>/<组>/<key>.md`：元信息 → 任务 → 交付答案表 → 判分表（含参考答案/交付值/判分说明）→ 逐轮「思考 / →工具 / ↳ 返回」。
- `reports/<tier>/INDEX.md` 是索引；`reports/tier_L/REPORT_TIER_L.md` 是 L 档整批执行报告；
  `reports/TRAJECTORIES.md` 是三档总览与再生成命令。

> M 档是「完整 10 单元视图」，其中 6 个单元与 S 档是同一批运行（M 档当时只增量跑了新增 4 个单元）；
> 去重后的真实运行数是 S 24 + M 16 + L 61 = 101 次。

## 4. 与官方 baseline 的关系

官方提供 12 个配置：`claude` / `codex` 两个 CLI × 3 个模型，加 OGDA、NVIDIA auto-ontology 专用构建器。
它们的共性是「把 agent 当成一个能读写文件的 CLI 子进程」，通过 `eob_t1/methods/agent_cli.py` 适配。

本仓库不改评分，只换适配层：`agents/run_t1_dsh.py`、`agents/run_t2_dsh.py` 直接复用官方的
`prepare_workdir` / `_prepare_work` 与 `eob_t2.evaluate`，只把「启动 claude/codex」换成「启动 `dsh --profile headless`」。
因此 `results/` 下的产物能被 `score_t1.py`、`score_t2_official.py` 原样评分。

论文的可比数字（Codex + DeepSeek-V4.1-Flash）：T1 每单元 4.6 分钟、46.4k 输出；T2 每题 30.6 秒（none）。
本机 DSH 慢 2.5–3.5 倍（T1 15.8 分钟/单元、T2 77.6 秒/题），主要花在每轮重发上下文（cache read 占 96%）。

## 5. 已知限制

1. 16/109 单元、198/311 题；BI 只有 4 个单元共 10 题，BI 的 90% 不宜推广。
2. T1 与 S/M 档的 T2 走千问 Token Plan，L 档的 T2 走 Command Code；同一 `deepseek-v4.1-flash`，
   但 `pred` 条件因此混入了跨网关的构造-使用差异。
3. `bi-bench/168073359`（残疾率统计表）会被千问网关以 `400 data_inspection_failed` 确定性拒收，
   改用同数据集的 `bi-bench/280113507`。
4. 单模型、单 harness、单次运行；论文是 4 harness × 4 LLM。
5. 原始 HTTP 请求体没有逐字节留存，每步请求由会话状态重建。
