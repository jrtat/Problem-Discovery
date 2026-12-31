# 为什么是这 10 个单元

全量是 109 个单元 / 311 道题 / 3 个本体条件，串行跑约 35–40 小时。本仓库取 10 个单元、156 题，
覆盖三个有 T2 题的数据集，兼顾「题量」与「湖的形态」。

## 1. 基准的结构约束

- **T1**：109 个单元（BI-Bench 83、FDABench 10、RelBench 10、KramaBench 6）。
- **T2**：311 题，只分布在 **99 个单元**——RelBench 的 10 个库**没有 T2 题**。
- **T2 三个条件**里 `pred` 依赖 T1 产出，所以 T1 的抽样必须覆盖要跑 `pred` 的单元。
- 题量高度不均：`world_development_indicators` 26 题、`legal` 30 题、`superstore` 19 题，
  而 BI-Bench 的 83 个单元里绝大多数只有 1 题。
- 一个单元一次会话，题越多单次越久、上下文越长，所以设了「每单元最多 8 题」的上限
  （本批取的单元里只有 wdi 26 题超了，实际未截断，保留全量）。

## 2. 选中的 10 个单元

| 数据集 | 单元 | 湖规模 | T2 题数 | 选它的理由 |
|---|---|---|---:|---|
| FDABench | superstore | 0.5 MB | 19 | 题量最大的 FDA 单元之一，SQLite 导出 |
| FDABench | professional_basketball | 1.3 MB | 19 | 同上，且有多表连接 |
| FDABench | world_development_indicators | 28 MB | 26 | 全基准题量最大的单元，多表宽表 |
| KramaBench | legal | 0.9 MB / 132 文件 | 30 | 题量最大；132 个州级 CSV 是「覆盖不全」的压力测试 |
| KramaBench | archeology | 7.5 MB | 11 | 小湖 + xlsx，作为对照 |
| KramaBench | environment | 31 MB | 19 | 中等规模多格式 |
| KramaBench | wildfire | 32 MB | 19 | 同上，含地理数据 |
| KramaBench | biomedical | 90 MB | 9 | 最大的 Krama 湖，87 个文件 |
| BI-Bench | 151159190 | 23 MB | 3 | 较大的 Power BI 工程 |
| BI-Bench | 101102807 | 13.5 MB | 1 | 中等 Power BI 工程 |

lake 体积数据来自官方 `lake_build/manifest.jsonl` 的 size 汇总，题数来自 `questions.jsonl`。

未选的：RelBench 10 个库（无 T2 题，且 rel-amazon 5.2 GB、rel-ratebeer 1.9 GB 会把 copytree 和 agent 读取拖死）；
BI-Bench 另外 79 个单元（多数只有 1 题，边际信息量低）。

## 3. 耗时与成本（实测，不是估算）

| 阶段 | 单单元/单题 | 依据 |
|---|---|---|
| T1 构造 | 20.2 min/单元（6.9–46.1） | 10 个单元合计 202.3 min，jobs=3 |
| T2 none | 1.0 min/题 | 156 题合计 152.6 min |
| T2 gold | 1.5 min/题 | 156 题合计 240.5 min |
| T2 pred | 2.1 min/题 | 156 题合计 324.4 min |

token：T1 约 2.23 M input / 1.38 M output / 164 M cache read；
T2 每条件约 1.2–1.4 M input / 0.6–0.7 M output / 39–49 M cache read。
cache read 占 96%，是主要成本项——每轮都要重发工具定义与上下文。

**外推全量**：109 单元 T1 + 311 题 × 3 条件 ≈ 35–40 小时串行（jobs=3 约 12–14 小时），
token 约 6 倍于本批。这个量级不适合一次性跑完，所以先取 10 个单元做闭环。

## 4. 这套采样的偏差

1. **BI-Bench 被严重低估**：10 个单元里只占 2 个、共 4 题，BI 的 100% 通过率没有统计意义。
2. **RelBench 完全没有 T2**：本仓库对 RelBench 的结论只覆盖 T1（0.704），未测下游。
3. **题多的大单元被保留**：wdi 26 题、legal 30 题，它们的失败模式会主导整体分数。
4. **单次运行**：没有做种子复跑，无法区分「本体质量」与「单次波动」。
