# OntologyBench（DSH）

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
├── configs/                # run.ps1（一条流水线）+ 抽样依据与耗时估算
├── logs/                   # 原始轨迹（40 份 JSON，含每轮的 system/user/assistant/tool）
├── reports/                # 渲染后的轨迹（40 份 Markdown）+ INDEX.md + 结果与轨迹说明
├── results/                # 评分产物：eval.jsonl、11 指标分、T1 的本体 YAML、T2 的 answers
├── docs/                   # 题目清单（311 题索引）+ 论文正文
├── DEPLOY_NOTES.md         # 复现须知：Windows 修复、供应商差异、已知坑
├── DATA.md                 # 数据湖与数据包怎么重建
├── LOCAL_ASSETS.md         # 本地资产在哪（数据湖、数据包、原始运行树不入库但保留）
└── _artifacts/             # 本地资产（.gitignore 排除，见 LOCAL_ASSETS.md）
```

数据湖（13.4 GB）与 HF 数据包（287 MB）**不入库**，但**本地保留在 `_artifacts/`**：
看题目与数据源的位置见 [`LOCAL_ASSETS.md`](LOCAL_ASSETS.md)，其中的 156 题已整理成
[`docs/QUESTIONS.md`](docs/QUESTIONS.md)；删了要重建按 [`DATA.md`](DATA.md)。

## 1. `OntologyBench/` —— 基准本体

109 个企业数据单元，来自四个公开来源，每个单元配一份人工校验、可执行的金标本体（Apache Ossie 三层：S/M/O，加 EOB 扩展）：

| 来源 | 单元数 | 形态 | 本仓库是否用到 T2 |
|---|---:|---|---|
| BI-Bench | 83 | Power BI 工程导出的 CSV | 用（2 个单元，4 题） |
| FDABench | 10 | BIRD SQLite 导出为 Parquet | 用（3 个单元，64 题） |
| KramaBench | 6 | 多格式数据湖（CSV/xlsx/npz/二进制） | 用（5 个单元，88 题） |
| RelBench | 10 | 关系库 Parquet | 未用（无 T2 题） |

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

# 网关：仓库这批结果走千问 Token Plan（OpenAI 兼容端点，直接可用）
$env:QIANWEN_TOKEN_PLAN_PERSONAL_API_KEY = 'sk-sp-...'

# 也可换成 Command Code（不是 OpenAI 兼容端点，必须装插件，见 DEPLOY_NOTES §4）
# $env:COMMANDCODE_API_KEY = 'user_...'
```

`~/.dsh/profiles/headless/cordis.patch.yml` 里指定 provider 与模型
（千问：`qianwen-token-plan-personal` / `deepseek-v4.1-flash`；Command Code：`commandcode` / `deepseek/deepseek-v4.1-flash`），
`reasoningEffort: max`。

### 2.2 建湖与取数据

见 [`DATA.md`](DATA.md)，两步：`build_lake.py --lite`（约 1 小时）+ `snapshot_download`（约 1 小时）。

### 2.3 跑题

```powershell
# 一条流水线：T1 → T2(none,gold) → T2(pred) → 评分，10 个单元
powershell -File configs\run.ps1

# 换网关/换并发
powershell -File configs\run.ps1 -T1Jobs 3 -T2Jobs 4
$env:DSH_PROVIDER = 'commandcode'; $env:DSH_MODEL = 'deepseek-v4.1-flash'
```

产物布局与官方一致，所以官方评分器可直接吃：`results/t1/eob/<dataset>-<unit>/*.yaml`
与 `results/t2/{runs,answers}/<condition>/<dataset>-<unit>/`。

**中断恢复**：`run.json` 是每个 run 的最后一步写入，因此「有 `run.json` = 该 run 完整」，可保留不重跑；
没有 `run.json` 的 work 目录删掉重跑即可。

### 2.4 看轨迹

```powershell
# 会话存储（zstd）→ 纯 JSONL（DSH 的 transcript.jsonl 每字符串截断 8 KiB，这里不截断）
node agents\dsh_traj\dump_sessions.mjs $env:USERPROFILE\.dsh\sessions _artifacts\_sessions case8-t2
# JSONL → logs/*.json + reports/*.md
python agents\dsh_traj\make_case_logs.py --runs runs\t2\none --sessions _artifacts\_sessions `
  --out-logs logs\none --out-reports reports\none `
  --questions _artifacts\OntologyBench-Data\downstream\questions.jsonl --eval results\t2\eval.jsonl
# 生成索引
python agents\dsh_traj\make_index.py . --title "OntologyBench（DSH）"
```

## 3. 运行结果

模型全程 `deepseek-v4.1-flash`，reasoning `max`；agent 循环是 `dsh --profile headless`，一个单元一次会话。
**10 个单元 / 156 题 / 3 个本体条件**，单元选取理由见 [`configs/plan_sampling_time.md`](configs/plan_sampling_time.md)。

### 3.1 T1 本体构造

10/10 单元 `ok`（OSSIE 三层校验全过、check_eob 0 errors），合计 202.3 分钟（jobs=3）。

| Config | Objective | S | M | O | BI-Bench | FDABench | KramaBench |
|---|---:|---:|---:|---:|---:|---:|---:|
| dsh-deepseek | **0.546** | 0.593 | 0.567 | 0.479 | 0.791 | 0.613 | 0.235 |

论文里自动构造本体的客观分上限是 0.59（Codex + DeepSeek 配置约 0.565），本仓库落在同一区间。

KramaBench 的 0.235 被 `legal` 拖累：132 个州级 CSV，金标要求 5581 条 join（每对州一份），
agent 只覆盖了 2 个金标文件、39 个数据集——是「覆盖不全」而不是格式错误。

### 3.2 T2 下游使用

| 本体条件 | BI-Bench | FDABench | KramaBench | Overall | 相对 none | p 值 |
|---|---:|---:|---:|---:|---:|---:|
| none（不给本体） | 100.0 | 76.6 | 83.5 | **81.1** | — | — |
| gold（金标本体） | 100.0 | 85.9 | 95.2 | **91.5** | **+10.5** | **0.0005** |
| pred（自建本体） | 100.0 | 82.8 | 83.3 | **83.5** | +2.4 | 0.455 |

（BI-Bench 只有 2 个单元、4 题，100% 没有统计意义；FDABench 64 题、KramaBench 88 题。）

结论与论文一致：**金标本体显著为正**（增益主要在 KramaBench +11.7、FDABench +9.3），
**自建本体不显著**，且 FDABench 上 pred 比 none 低 1.9——错误语义会抵消收益。

逐题看，gold 救回 19 题（superstore 的 bird162/163/171、professional_basketball 的 bird383、archeology 的 4 题等），
拖累 2 题——后一组就是论文说的 negative transfer。pred 只救回 10 题、拖累 6 题，净 +4。

### 3.3 轨迹

`logs/` 与 `reports/` 各 40 份，覆盖 10 次 T1 构造与 30 次 T2 答题，合计 2,462 轮、2,739 次工具调用。

- `logs/<组>/<key>.json`：`messages` 里是 `[时间戳, {role, content}]`，assistant 带 `reasoning` 与 `tool_calls`
  参数，tool 是**完整未截断**的返回（这批里最长一条 60,554 字符）。
- `reports/<组>/<key>.md`：元信息 → 任务 → 交付答案表 → 判分表（含参考答案/交付值/判分说明）→ 逐轮「思考 / →工具 / ↳ 返回」。
- `reports/INDEX.md` 是索引；`reports/RESULTS.md` 是结果细节；`reports/TRAJECTORIES.md` 是轨迹说明与再生成命令。

## 4. 与官方 baseline 的关系

官方提供 12 个配置：`claude` / `codex` 两个 CLI × 3 个模型，加 OGDA、NVIDIA auto-ontology 专用构建器。
它们的共性是「把 agent 当成一个能读写文件的 CLI 子进程」，通过 `eob_t1/methods/agent_cli.py` 适配。

本仓库不改评分，只换适配层：`agents/run_t1_dsh.py`、`agents/run_t2_dsh.py` 直接复用官方的
`prepare_workdir` / `_prepare_work` 与 `eob_t2.evaluate`，只把「启动 claude/codex」换成「启动 `dsh --profile headless`」。
因此 `results/` 下的产物能被 `score_t1.py`、`score_t2_official.py` 原样评分。

论文的可比数字（Codex + DeepSeek-V4.1-Flash）：T1 每单元 4.6 分钟、46.4k 输出；T2 每题 30.6 秒（none）。
本机 DSH 慢 2.5–3.5 倍（T1 20.2 分钟/单元、T2 约 60 秒/题），主要花在每轮重发上下文（cache read 占 96%）。

## 5. 已知限制

1. 10/109 单元、156/311 题；BI 只有 2 个单元共 4 题，BI 的 100% 不宜推广；RelBench 只有 T1 结论。
2. 单模型、单 harness、单次运行；论文是 4 harness × 4 LLM。
3. `pred` 的本体来自本机 T1，所以 pred 的分数同时含「构造误差」与「使用误差」，与论文的 self 条件同义。
4. 长尾单元会严重拉长墙钟（biomedical 46 min、legal 34 min），并发排程要按最慢单元预留。
5. 原始 HTTP 请求体没有逐字节留存，每步请求由会话状态重建。
