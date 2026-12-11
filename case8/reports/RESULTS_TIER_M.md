# Tier M 运行结果（DSH + deepseek-v4.1-flash）

M = S 的 6 个单元 + 4 个新单元（FDA world_development_indicators，Krama environment / wildfire / biomedical），
共 **10 个 T1 单元**、**156 道 T2 题 × 3 个本体条件 = 468 个答案**。
时间：S 档 2026-12-10 20:15–22:32，M 增量 22:32–次日 00:45，合计约 **4 小时 30 分**墙钟（jobs=3）。

## 1. T1 构造（10 个单元全部 ok）

| 单元 | 湖规模 | 墙钟 | EOB 块 |
|---|---|---:|---:|
| fdabench/superstore | 0.5 MB | 9.0 min | 79 |
| fdabench/professional_basketball | 1.3 MB | 17.3 min | 116 |
| kramabench/legal | 0.9 MB / 132 文件 | 34.0 min | 239 |
| kramabench/archeology | 7.5 MB | 14.7 min | 80 |
| bi-bench/151159190 | 23 MB | 12.6 min | 42 |
| bi-bench/101102807 | 13.5 MB | 6.9 min | 31 |
| fdabench/world_development_indicators | 28 MB | 11.7 min | 65 |
| kramabench/environment | 31 MB | 22.8 min | 45 |
| kramabench/wildfire | 32 MB | 27.2 min | 109 |
| kramabench/biomedical | 90 MB | **46.1 min** | 274 |
| **合计** | | **202.3 min**（3 并发 → 约 85 min） | |

官方 11 指标：

| 范围 | Objective | S | M | O | BI | FDA | Krama |
|---|---:|---:|---:|---:|---:|---:|---:|
| **M 全量（10 单元）** | **0.546** | 0.593 | 0.567 | 0.479 | 0.791 | 0.613 | 0.235 |
| M 新增 4 单元 | 0.320 | 0.398 | 0.340 | 0.222 | — | 0.399 | 0.241 |
| S 的 6 单元（对照） | 0.576 | 0.600 | 0.595 | 0.531 | 0.791 | 0.720 | 0.216 |

新增单元明显更难：world_development_indicators 有 26 张表、biomedical 90 MB / 274 个 EOB 块，
把 FDA 从 0.720 拉到 0.613；Krama 因为新增了 3 个单元反而略升到 0.235（legal 的 0 分仍在拖累）。
与论文口径（自动构造上限约 0.59）相比，10 单元 0.546 仍在同一区间。

## 2. T2 使用（156 题 × 3 条件）

| 条件 | BI-Bench | FDABench | KramaBench | Overall | 相对 none | p 值 |
|---|---:|---:|---:|---:|---:|---:|
| none | 100.0 | 76.6 | 83.5 | **81.1** | — | — |
| gold | 100.0 | 85.9 | 95.2 | **91.5** | **+10.5** | **0.0005** |
| pred:dsh-deepseek | 100.0 | 82.8 | 83.3 | **83.5** | +2.4 | 0.455 |

（BI 仅 4 题；FDA 64 题、Krama 88 题。）

与 S 档对比：

| 指标 | S（83 题） | M（156 题） |
|---|---:|---:|
| none | 74.5 | 81.1 |
| gold | 90.4（+15.9，p=0.0004） | 91.5（+10.5，p=0.0005） |
| pred | 78.1（+3.6，p=0.55） | 83.5（+2.4，p=0.455） |

扩样后结论更稳：
1. **gold 的增益显著且稳定**（+10.5，p=0.0005），但幅度从 +15.9 降到 +10.5——原因是 none 基线本身变高
   （新增的 Krama 单元相对好答），不是 gold 变弱；
2. **pred 的增益始终不显著**（+2.4，p=0.455），和论文「自动构造的本体带不来显著下游收益」一致；
3. S 档看到的 Krama negative transfer（pred 72.7 < none 77.6）在 M 档消失（83.3 vs 83.5），
   说明那更多是 6 单元小样本的波动，而不是稳定的负迁移——这点要写进报告时注意措辞。

## 3. 实际耗时

| 阶段 | M 新增 4 单元 | 说明 |
|---|---:|---|
| T1 | 107.8 min 工作量 / 约 46 min 墙钟 | biomedical 46.1 min 是长尾，占满一个 worker |
| T2 none | 77.4 min | 0.9–1.8 min/题 |
| T2 gold | 133.2 min | wildfire gold 74.3 min（异常长尾） |
| T2 pred | 95.0 min | 0.7–5.9 min/题，biomedical 52.6 min |
| **M 增量墙钟** | **约 2 h 13 min** | |
| **S+M 合计** | **约 4 h 30 min** | 10 单元、468 个答案文件 |

修正：全量 M（10 单元从零跑）≈ **4.5 h**，不是之前估的 3–3.5 h。差异主要来自大单元与长尾单元
（legal 34 min、biomedical 46 min、wildfire gold 74 min），并发 3 时它们会独占 worker。

## 4. token

| 组 | 步数 | input | output | cache read |
|---|---:|---:|---:|---:|
| T1 × 4 单元 | 467 | 1.04 M | 0.64 M | 80.5 M |
| T2 none × 73 题 | 272 | 0.55 M | 0.33 M | 21.1 M |
| T2 gold × 73 题 | 267 | 0.60 M | 0.29 M | 25.7 M |
| T2 pred × 73 题 | 271 | 0.63 M | 0.33 M | 24.1 M |
| **M 增量合计** | 1277 | **2.81 M** | **1.59 M** | **151.4 M** |

S+M 合计约 **6.1 M input / 3.4 M output / 300 M cache read（约 309 M 总量）**。

## 5. 产物

```
case8/runs/tier_M/
├── t1/                     # 新增 4 单元
├── t1_all/                 # S+M 合并后的 10 单元（summary.csv + runs/ + scores-11metrics/）
├── t2/                     # 新增 4 单元的三条件
├── t2_all/                 # S+M 合并后的 156 题三条件（eval.jsonl + summary.md）
└── 日志：case8/runs/tier_M_*.log
```

合并脚本：[merge_t2.py](merge_t2.py)（T1 的合并在 `_merge_t1.py`，一次性脚本）。

## 6. 复现

```powershell
$env:QIANWEN_TOKEN_PLAN_PERSONAL_API_KEY = 'sk-sp-...'
# 4 个新单元的 T1
python case8\dsh_t1\run_t1_dsh.py --lake case8\eob-lake `
  --units fdabench:world_development_indicators kramabench:environment kramabench:wildfire kramabench:biomedical `
  --out-dir case8\runs\tier_M\t1 --work-base C:\Users\jrtat\ob-work --jobs 3
# 三条件 T2
python case8\dsh_t2\run_t2_dsh.py --questions case8\OntologyBench-Data\downstream\questions.jsonl `
  --lake case8\eob-lake --gold case8\OntologyBench-Data\gold-ontology --t1-dir case8\runs\tier_M\t1 `
  --ontologies none gold pred:dsh-deepseek --units <同上> --out-dir case8\runs\tier_M\t2 --jobs 3
# 合并 + 评分
python case8\merge_t2.py case8\runs\tier_M\t2_all case8\runs\tier_S\t2 case8\runs\tier_M\t2
python -m eob_t2.evaluate --runs-dir case8\runs\tier_M\t2_all --questions ...\questions.jsonl
python scripts\score_t2_official.py --eval-jsonl case8\runs\tier_M\t2_all\eval.jsonl --baseline none
```

## 7. 局限

1. 10 个单元仍只覆盖 109 个的 9%；BI 只有 2 个单元（4 题），BI 的 100% 不能推广。
2. 仍是单模型、单 harness、单次运行；论文是 4 harness × 4 LLM。
3. 长尾单元会严重拉长墙钟（wildfire gold 74 min），M 档排程要按最慢单元预留。
4. `pred` 的本体来自本机 T1，因此 pred 的分数同时包含构造与使用误差，与 paper 的 self 条件同义。
