# OntologyBench Tier L 执行报告（16 单元 / 198 题 / 3 条件）

- 运行时间：2026-12-11 16:11 – 2026-12-12 00:06（约 7 小时 55 分，含两次中断后的续跑）
- 规模：T1 16 个单元；T2 15 个单元 × 198 题 × 3 个本体条件（none / gold / pred）= 594 个答案
- T1 模型路由：千问 Token Plan（`qianwen-token-plan-personal`，`deepseek-v4.1-flash`，effort=max）
- T2 模型路由：Command Code Goat 套餐（`commandcode`，`deepseek/deepseek-v4.1-flash`，effort=max）
- agent 循环：`dsh --profile headless`，每次会话一个单元、一个条件

> T1 在额度中断前已完整跑完，按要求原样保留（15/16 与新增单元全部 ok）；T2 换到 Command Code 后整体重跑。

## 1. 结果总览

### T1 本体构造（官方 11 指标客观分）

| 范围 | Objective | S | M | O | BI | FDA | RelBench | Krama |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **16 单元** | **0.545** | 0.624 | 0.575 | 0.435 | 0.781 | 0.551 | 0.704 | 0.144 |

11 项明细：parse 0.366、grain 0.745、join_semantic_f1 0.722、attr_semantics 0.629、metrics 0.388、
column_binding 0.652、concept_match 0.637、conditional_mapping 0.167、relations 0.432、hierarchy 0.413、constraints 0.461。

16/16 单元 `ok`（OSSIE 三层全过、check_eob 0 errors），总 agent 时间 323 分钟（3 并发，墙钟 2 小时 02 分）。
最慢：biomedical 70.1 min（90 MB / 421 个 EOB 块）、world_development_indicators 43.4 min、legal 31.2 min。

### T2 下游任务利用（198 题）

| 本体条件 | BI-Bench | FDABench | KramaBench | Overall | 相对 none | p 值 |
|---|---:|---:|---:|---:|---:|---:|
| none（不给本体） | 90.0 | 85.4 | 87.2 | **86.6** | — | — |
| gold（金标） | 90.0 | 87.6 | 96.3 | **92.1** | **+5.5** | **0.0110** |
| pred（自建） | 90.0 | 83.1 | 91.4 | **87.6** | +1.1 | 0.5460 |

- **gold 显著为正**（p=0.011），把 KramaBench 从 87.2 拉到 96.3（+9.1），FDA 小幅 +2.2，BI 无变化（只有 10 题）。
- **pred 不显著**（+1.1，p=0.546），FDA 反而低 2.3，说明自建本体的错误语义会抵消部分收益。
- 与论文结论一致：金标本体有真实增益，自动构造的本体带不来显著收益。

## 2. 逐单元通过数（none → gold → pred）

| 数据集 | 单元 | none | gold | pred |
|---|---|---:|---:|---:|
| bi-bench | 101102807 | 1/1 | 1/1 | 1/1 |
| bi-bench | 120119190 | 1/2 | 1/2 | 1/2 |
| bi-bench | 151159190 | 3/3 | 3/3 | 3/3 |
| bi-bench | 280113507 | 4/4 | 4/4 | 4/4 |
| fdabench | app_store | 9/12 | 10/12 | 9/12 |
| fdabench | movielens | 13/13 | 12/13 | 12/13 |
| fdabench | professional_basketball | 15/19 | 14/19 | 15/19 |
| fdabench | superstore | 16/19 | **19/19** | 15/19 |
| fdabench | world_development_indicators | 23/26 | 23/26 | 23/26 |
| kramabench | archeology | 7/11 | **11/11** | 9/11 |
| kramabench | astronomy | 9/11 | 9/11 | 10/11 |
| kramabench | biomedical | 8/9 | 8/9 | 7/9 |
| kramabench | environment | 18/19 | 19/19 | 18/19 |
| kramabench | legal | 27/30 | **30/30** | 29/30 |
| kramabench | wildfire | 17/19 | 17/19 | 17/19 |

失败题数：none 27（FDA 13 / Krama 13 / BI 1）、gold 17（FDA 11 / Krama 5 / BI 1）、pred 25（FDA 15 / Krama 9 / BI 1）。

## 3. gold 的条件作用（逐题证据）

**被 gold 救回的 14 题**（none 答错、给金标后答对），典型原因都是「语义/口径没猜对」：

| 题 | none 的答案 | 金标答案 | 说明 |
|---|---|---|---|
| fdabench/superstore/fdabench_bird162 | 384.86 | 739.0306 | 选错聚合口径 |
| fdabench/superstore/fdabench_bird163 | 26 | 80 | 过滤条件漏了 |
| fdabench/superstore/fdabench_bird176 | 182 | 466 | 同上 |
| fdabench/app_store/fdabench_bird238 | 1256.65 | 1111.xx | 聚合列选错 |
| fdabench/professional_basketball/fdabench_bird373 | Chicago Bulls | UTA | 时间窗口读错 |
| kramabench/archeology/hard-2 | 50.25 | 49.75 | 插值方式不同 |
| kramabench/archeology/easy-4 | 207878.88 | 142618.43 | 单位/范围错 |
| kramabench/legal/hard-14 | list F1=0 | 5 项清单 | 漏项 |

**被 gold 拖累的 4 题**：movielens/bird126（97.687 → 95.756）、professional_basketball/bird359 与 bird383
（行数 17/96 vs 金标 95/699，本体把「按球队聚合」误当「按球员」）、astronomy/easy-4（字符串 token F1 0.382）。
这与论文的 negative transfer 现象同型，但只占 4/198。

## 4. 与 S / M 档的对比

| 档位 | 单元 | 题数 | T1 Objective | none | gold | pred | gold 增益 p |
|---|---:|---:|---:|---:|---:|---:|---:|
| S | 6 | 83 | 0.576 | 74.5 | 90.4 | 78.1 | 0.0004 |
| M | 10 | 156 | 0.546 | 81.1 | 91.5 | 83.5 | 0.0005 |
| **L** | **16** | **198** | **0.545** | **86.6** | **92.1** | **87.6** | **0.0110** |

- 样本越大，none 基线越高（题目整体偏易 + 单元里题多时 agent 更稳），gold 的**绝对**增益随之收窄，
  但**方向与显著性稳定**：gold 一直显著为正，pred 一直不显著。
- T1 客观分稳定在 0.545–0.576 区间，与论文「自动构造 ≤0.59」一致。

## 5. 轨迹与执行报告（参照 case3 的 logs / reports）

每一轮的真实输入输出都已保存，并已渲染成两套产物：

```
runs/tier_L/_traj/
├── logs/{build,none,gold,pred}/<dataset>-<unit>[__<condition>].json   # 61 份，33.5 MB
└── reports/{build,none,gold,pred}/<...>.md                            # 61 份，7.6 MB
```

- **logs JSON**：`args`（单元/条件/模型/provider/session）、`messages`（`[时间戳, {role, content}]`，
  含 system / user / assistant（text+reasoning+tool_calls）/ tool（完整返回））、`usage`（逐步 token）、
  `start_time`/`end_time`/`runtime`、`answers`、`graded`。
- **reports Markdown**：元信息表 → 任务提示 → 交付答案表 → 判分表（通过/得分/参考答案/交付/判分说明）→
  完整过程（每步的思考、`→ 工具名` + 参数、`↳ 工具返回`；超长返回折叠并注明去 logs 取全文）。

数据来源：`~/.dsh/sessions/<cwd-slug>/<session-…>/session.v4.jsonl.zstd`（zstd 压缩的完整事件流），
用 [`dsh_traj/dump_sessions.mjs`](dsh_traj/dump_sessions.mjs) 解压为 JSONL，
[`dsh_traj/make_case_logs.py`](dsh_traj/make_case_logs.py) 渲染成 logs/reports。
与 runner 自带的 `transcript.jsonl` 相比，会话存储**不截断**（单事件最大 33 万字符；transcript 的每个字符串上限 8 KiB）。

## 6. 复现

```powershell
$env:COMMANDCODE_API_KEY = 'user_...'
# T1（本次已用千问跑完，如需重跑）
powershell -File case8\run_tier_L.ps1
# T2 三条件 + 评分（可单独跑）
powershell -File case8\run_tier_L_t2.ps1
# 中断后只补缺的条件
powershell -File case8\run_tier_L_t2_resume.ps1 -Conditions gold,'pred:dsh-deepseek'
# 轨迹导出
node case8\dsh_traj\dump_sessions.mjs $env:USERPROFILE\.dsh\sessions case8\runs\_sessions case8-t2
python case8\dsh_traj\make_case_logs.py --runs case8\runs\tier_L\t2\none --sessions case8\runs\_sessions `
  --out-logs case8\runs\tier_L\_traj\logs\none --out-reports case8\runs\tier_L\_traj\reports\none `
  --questions case8\OntologyBench-Data\downstream\questions.jsonl --eval case8\runs\tier_L\t2\eval.jsonl
```

## 7. 局限

1. 16/109 单元（T2 覆盖 198/311 题），BI 只有 4 个单元共 10 题，BI 的 90% 不宜推广。
2. T1 与 T2 走了不同供应商（千问 / Command Code），同一 `deepseek-v4.1-flash` 但网关侧可能有差异；
   `pred` 条件因此混入了跨网关的构造-使用差异。
3. `bi-bench/168073359` 被列在候选里但**主动排除**：千问网关对该单元的文本（残疾率统计表）
   返回 `400 data_inspection_failed`，重试三次均确定性失败，已用同数据集 `bi-bench/280113507` 替换。
4. 单模型、单 harness、单次运行；论文是 4 harness × 4 LLM。
5. 轨迹的 `request/header` 与逐步 `assistant/message` 完整，但**原始 HTTP 请求体**未单独留存
   （每步请求由会话状态重建，不是逐字节抓包）。
