# 结果（10 个单元 / 156 题 / 3 个本体条件）

- 模型：`deepseek-v4.1-flash`，reasoning `max`；agent 循环 `dsh --profile headless`
- 规模：T1 10 个单元；T2 10 个单元 × 156 题 × 3 条件（none / gold / pred）= 468 个答案
- 选中这 10 个单元的理由见 [`../configs/plan_sampling_time.md`](../configs/plan_sampling_time.md)

## 1. T1 本体构造（官方 11 指标客观分）

| 单元 | 湖规模 | 墙钟 | EOB 块 |
|---|---|---:|---:|
| fdabench/superstore | 0.5 MB | 9.0 min | 79 |
| fdabench/professional_basketball | 1.3 MB | 17.3 min | 116 |
| fdabench/world_development_indicators | 28 MB | 11.7 min | 65 |
| kramabench/legal | 0.9 MB / 132 文件 | 34.0 min | 239 |
| kramabench/archeology | 7.5 MB | 14.7 min | 80 |
| kramabench/environment | 31 MB | 22.8 min | 45 |
| kramabench/wildfire | 32 MB | 27.2 min | 109 |
| kramabench/biomedical | 90 MB | 46.1 min | 274 |
| bi-bench/151159190 | 23 MB | 12.6 min | 42 |
| bi-bench/101102807 | 13.5 MB | 6.9 min | 31 |
| **合计** | | **202.3 min** | |

10/10 单元 `ok`（OSSIE 三层校验全过、check_eob 0 errors）。

| Config | Objective | S | M | O |
|---|---:|---:|---:|---:|
| dsh-deepseek | **0.546** | 0.593 | 0.567 | 0.479 |

按数据集：**BI-Bench 0.791 / FDABench 0.613 / KramaBench 0.235**。

11 项明细：parse 0.561、grain 0.746、join_semantic_f1 0.568、attr_semantics 0.569、metrics 0.379、
column_binding 0.713、concept_match 0.637、conditional_mapping 0.378、relations 0.494、hierarchy 0.462、constraints 0.481。

论文里自动构造本体的客观分上限是 0.59（Codex + DeepSeek 配置约 0.565），本仓库落在同一区间。

KramaBench 的 0.235 被 `legal` 拖累：132 个州级 CSV，金标要求 5581 条 join（每对州一份），
agent 只覆盖了 2 个金标文件、39 个数据集——是「覆盖不全」而不是格式错误。

## 2. T2 下游任务利用（156 题）

| 本体条件 | BI-Bench | FDABench | KramaBench | Overall | 相对 none | p 值 |
|---|---:|---:|---:|---:|---:|---:|
| none（不给本体） | 100.0 | 76.6 | 83.5 | **81.1** | — | — |
| gold（金标本体） | 100.0 | 85.9 | 95.2 | **91.5** | **+10.5** | **0.0005** |
| pred（自建本体） | 100.0 | 82.8 | 83.3 | **83.5** | +2.4 | 0.455 |

（BI-Bench 只有 4 个单元、10 题，100% 没有统计意义；FDABench 64 题、KramaBench 88 题。）

结论与论文一致：

1. **金标本体显著为正**（+10.5，p=0.0005），增益主要在 KramaBench（+11.7）与 FDABench（+9.3）；
2. **自建本体不显著**（+2.4，p=0.455），FDABench 上 pred 比 none 低 1.9——错误语义会抵消收益；
3. KramaBench 上 pred 与 none 基本打平（83.3 vs 83.5），说明自建本体没能把语义补对。

逐题看，gold 救回 19 题、拖累 2 题，净 +17 题。救回的都是「语义/口径没猜对」：superstore 的 bird162/163/171
（聚合口径、正负号）、professional_basketball 的 bird383（按球队 vs 按球员）、wdi 的 bird92（国家别名归并）；
拖累的是 wdi 的 bird66（金标把朝鲜写成 Korea）和 legal 的 hard-16。后一组就是论文说的 negative transfer。

pred 相比之下只救回 10 题、拖累 6 题，净 +4——自建本体把一部分原本能答对的题带偏了。

## 3. 单元级通过数

| 数据集 | 单元 | none | gold | pred |
|---|---|---:|---:|---:|
| bi-bench | 101102807 | 1/1 | 1/1 | 1/1 |
| bi-bench | 151159190 | 3/3 | 3/3 | 3/3 |
| fdabench | superstore | 13/19 | **18/19** | 16/19 |
| fdabench | professional_basketball | 13/19 | 14/19 | 15/19 |
| fdabench | world_development_indicators | 23/26 | 23/26 | 22/26 |
| kramabench | legal | 25/30 | 28/30 | 26/30 |
| kramabench | archeology | 7/11 | **11/11** | 4/11 |
| kramabench | environment | 18/19 | 19/19 | 18/19 |
| kramabench | wildfire | 17/19 | 18/19 | 17/19 |
| kramabench | biomedical | 6/9 | 8/9 | 8/9 |

失败题数：none 30、gold 13、pred 26。

## 4. 耗时与 token

| 阶段 | 单单元/单题 | 说明 |
|---|---|---|
| T1 构造 | 20.2 min/单元（6.9–46.1） | biomedical（90 MB）、legal（132 文件）、wildfire 最慢 |
| T2 none | 1.0 min/题 | 与单元规模、题数正相关 |
| T2 gold | 1.5 min/题 | — |
| T2 pred | 2.1 min/题 | 本体质量差时会反复回数据对账 |

token（从会话事件累加）：

| 组 | 步数 | input | output | cache read |
|---|---:|---:|---:|---:|
| T1 × 10 单元 | 949 | 2.23 M | 1.38 M | 164.1 M |
| T2 none × 156 题 | 505 | 1.19 M | 0.72 M | 39.0 M |
| T2 gold × 156 题 | 500 | 1.29 M | 0.64 M | 49.1 M |
| T2 pred × 156 题 | 508 | 1.38 M | 0.67 M | 47.8 M |
| **合计** | 2,462 | **6.09 M** | **3.42 M** | **300.0 M** |

cache read 占总量 96%：每轮都要重发工具定义与上下文，这是主要成本项。

## 5. 产物

```
results/
├── t1/
│   ├── summary.csv              # 10 个单元的状态、墙钟、工具调用数
│   ├── scores-11metrics/        # 官方 11 指标逐单元记录
│   └── eob/<dataset>-<unit>/    # agent 产出的三层 OSSIE YAML
├── t2/
│   ├── eval.jsonl               # 468 行逐题判分（156 题 × 3 条件）
│   ├── summary.md               # 官方汇总
│   ├── runs/<条件>/<单元>/run.json
│   └── answers/<条件>/<单元>/    # 交付的 json / csv
logs/    {build,none,gold,pred}/  # 40 份完整轨迹（每轮 system/user/assistant/tool）
reports/ {build,none,gold,pred}/  # 40 份可读轨迹 + INDEX.md
```

## 6. 复现

```powershell
$env:QIANWEN_TOKEN_PLAN_PERSONAL_API_KEY = 'sk-sp-...'
powershell -File configs\run.ps1          # T1 → T2 三条件 → 评分，10 个单元
```

`configs\run.ps1` 的单元表就是这 10 个；换网关时设 `DSH_PROVIDER` / `DSH_MODEL` 与对应 key。

## 7. 局限

1. 10/109 个单元、156/311 道题；BI 只有 2 个单元共 4 题，BI 的 100% 不能推广。
2. 单模型、单 harness、单次运行；论文是 4 harness × 4 LLM。
3. `pred` 的本体来自本机 T1，所以 pred 的分数同时含「构造误差」与「使用误差」，与论文的 self 条件同义。
4. 长尾单元会严重拉长墙钟（biomedical 46 min、legal 34 min），并发排程要按最慢单元预留。
5. 轨迹的 `request/header` 与逐步 `assistant/message` 完整，但原始 HTTP 请求体未逐字节留存。
