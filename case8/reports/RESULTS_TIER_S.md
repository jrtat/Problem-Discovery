# Tier S 运行结果（DSH + deepseek-v4.1-flash）

跑完时间：2026-12-10 20:15 – 22:32（约 2 小时 17 分墙钟，jobs=3）
规模：T1 6 个单元、T2 6 个单元 × 83 题 × 3 个本体条件（none / gold / pred），共 18 次 agent 会话、249 个答案文件。
模型：`deepseek-v4.1-flash`，reasoning `max`，千问 Token Plan 网关；agent 循环用 `dsh --profile headless`。

## 1. T1 构造（全部 ok，OSSIE 三层全过）

| 数据集/单元 | 湖规模 | 墙钟 | 工具调用 | EOB 块 | 状态 |
|---|---|---:|---:|---:|---|
| fdabench/superstore | 0.5 MB | 9.0 min | 48 | 79 | ok |
| fdabench/professional_basketball | 1.3 MB | 17.3 min | 82 | 116 | ok |
| kramabench/legal | 0.9 MB / 132 文件 | **34.0 min** | 248 | 239 | ok |
| kramabench/archeology | 7.5 MB | 14.7 min | 54 | 80 | ok |
| bi-bench/151159190 | 23 MB | 12.6 min | 75 | 42 | ok |
| bi-bench/101102807 | 13.5 MB | 6.9 min | 40 | 31 | ok |
| **合计** | | **94.5 min**（3 并发 → 约 35 min） | 547 | | 6/6 |

官方 11 指标客观分（`score_t1.py` + `score_report_11metrics.py`）：

| Config | Objective | S | M | O |
|---|---:|---:|---:|---:|
| dsh-deepseek | **0.576** | 0.600 | 0.595 | 0.531 |

按数据集：**BI-Bench 0.791 / FDABench 0.720 / KramaBench 0.216**。
11 项明细：parse 0.537、grain 0.685、join_semantic_f1 0.587、attr_semantics 0.652、metrics 0.321、
column_binding 0.749、concept_match 0.662、conditional_mapping 0.400、relations 0.552、hierarchy 0.573、constraints 0.469。

对照论文：自动构造的本体客观分上限 0.59（Codex+DeepSeek 配置 0.565 左右），本机 0.576 落在同一区间。
KramaBench 的 0.216 是 legal 拖累的——132 个州级 CSV，金标要求 5581 条 join（每对州一份），
agent 只覆盖了 2 个金标文件、39 个数据集，属于「覆盖不全」的失败模式，不是格式错误。

## 2. T2 使用（83 题，三个本体条件）

| 条件 | BI-Bench | FDABench | KramaBench | Overall | 相对 none | p 值 |
|---|---:|---:|---:|---:|---:|---:|
| none | 100.0 | 68.4 | 77.6 | **74.5** | — | — |
| gold | 100.0 | 84.2 | 95.1 | **90.4** | **+15.9** | 0.0004 |
| pred:dsh-deepseek | 100.0 | 81.6 | 72.7 | **78.1** | +3.6 | 0.5486 |

（BI 只有 4 题，100% 没有统计意义；FDA 38 题、Krama 41 题。）

**这三个数字复现了论文的四个主结论：**
1. 金标本体让 solver 涨 15.9 分，且 p=0.0004 显著；
2. 自己构造的本体只有 +3.6 分、p=0.55 不显著；
3. 在 KramaBench 上 pred **低于** none（72.7 vs 77.6）——就是论文说的 negative transfer；
4. 涨分主要来自 FDA（+13.2，join/语义改写收益最大），Krama 反而被错误语义带偏。

## 3. 实际耗时 vs 预估

| 阶段 | 预估（plan_sampling_time.md） | 实际 | 偏差原因 |
|---|---:|---:|---|
| T1 6 单元 | 95 min 工作量 | 94.5 min | 吻合（单单元 6.9–34.0 min，legal 最慢） |
| T2 none | 47 min | 75.2 min | 大单元（superstore 24.5 min）比 archeology 慢 |
| T2 gold | 47 min | 107.3 min | archeology gold 跑了 **69 min**（异常慢） |
| T2 pred | 59 min | **229.4 min** | pred 普遍 3× 于 none（superstore 74.5 min） |
| 墙钟合计 | ≈1.5 h | **2 h 17 min** | pred 的 3 倍开销没估到 |

**修正后的经验常数**（用于 M/L 档）：
- T1：15.8 min/单元（均值），大文件单元 30+ min；
- T2 none/gold：0.9–1.3 min/题；**T2 pred：2.8 min/题**（本体质量差 → agent 反复对账数据）；
- 三条件合计约 5 min/题，比原先 3.9 min/题高 28%。

## 4. token 消耗

| 组 | 步数 | input | output | cache read |
|---|---:|---:|---:|---:|
| T1 × 6 单元 | 482 | 1.19 M | 0.74 M | 83.7 M |
| T2 none × 83 题 | 233 | 0.64 M | 0.39 M | 17.8 M |
| T2 gold × 83 题 | 233 | 0.69 M | 0.35 M | 23.2 M |
| T2 pred × 83 题 | 237 | 0.75 M | 0.34 M | 23.6 M |
| **合计** | 1185 | **3.28 M** | **1.83 M** | **148.3 M**（总 153.4 M） |

cache read 占 96.7%，是上下文重复的主要成本项。

## 5. 产物位置

```
case8/runs/tier_S/
├── t1/                          # T1：runs/dsh-deepseek/<dataset>-<unit>/eob/*.yaml + summary.csv
│   └── scores-11metrics/        # 11 指标 runs.jsonl + 汇总表
├── t2/
│   ├── none/<dataset>-<unit>/   # answers/、transcript.jsonl、run.json
│   ├── gold/…
│   ├── pred_dsh-deepseek/…
│   ├── eval.jsonl               # 官方逐题评分
│   └── summary.md
└── 日志：case8/runs/tier_S_t1.log、tier_S_t2_none_gold.log、tier_S_t2_pred.log
```

## 6. 复现命令

```powershell
$env:QIANWEN_TOKEN_PLAN_PERSONAL_API_KEY = 'sk-sp-...'
# T1
python case8\dsh_t1\run_t1_dsh.py --lake case8\eob-lake --units fdabench:superstore … --out-dir case8\runs\tier_S\t1 --work-base C:\Users\jrtat\ob-work --jobs 3
# T2 三条件（pred 需要上面的 T1 产出）
python case8\dsh_t2\run_t2_dsh.py --questions case8\OntologyBench-Data\downstream\questions.jsonl --lake case8\eob-lake `
  --gold case8\OntologyBench-Data\gold-ontology --t1-dir case8\runs\tier_S\t1 `
  --ontologies none gold pred:dsh-deepseek --units … --out-dir case8\runs\tier_S\t2 --jobs 3
# 评分
python -m eob_t2.evaluate --runs-dir case8\runs\tier_S\t2 --questions …\questions.jsonl
python scripts\score_t2_official.py --eval-jsonl case8\runs\tier_S\t2\eval.jsonl --baseline none
```

## 7. 局限与需要知道的偏差

1. **样本小而偏**：6 个单元里 BI 只有 2 个（共 4 题），FDA/Krama 各 2 个；BI 的 100% 不可推广。
2. **Windows 上改过一处官方评分器**：`eob_t1/score/parsecheck.py` 的 `_link` 原本只用符号链接，
   Windows 非开发者模式报 WinError 1314，导致 parse 指标全为 0（objective 被低估到 0.552）。
   已加「符号链接失败 → 目录 junction / 硬链接 / 复制」的回退，parse 恢复为 0.537，objective 0.576。
   这是移植性修复，不改变评分口径。
3. **pred 条件用 DSH 自己建的本体**（T1 产出），所以「pred 不如 gold」同时混入了构造与使用两段误差，
   这正是论文设计的三段闭环，但对单点结论要小心解释。
4. **时间异常值**：gold-archeology 4129 s、pred-superstore 4469 s 这类长尾会把平均拉高；
   并发 3 时它们会占住一个 worker，M 档排程要按「最慢单元」而不是均值估。
