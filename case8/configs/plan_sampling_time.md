# OntologyBench 抽样方案与时间估算

写于 2026-12-10 19:30，基于本机实测（两个标定 pilot）+ 论文官方口径（Table 11 / Table 23）。
结论先行：**全量不能跑；建议先跑 S 档（6 个单元，约 1.5 小时墙钟），确认链路后再上 M 档（10 个单元，约 2.5 小时）。**

## 0. 现在的部署状态

| 项 | 状态 |
|---|---|
| 代码仓库 `case8/OntologyBench` | ✅ 已 clone（depth 1） |
| 数据包 `case8/OntologyBench-Data` | ✅ 14,021 文件 / 287 MB（gold-ontology 4 个数据集、predicted-ontologies、questions.jsonl、evaluation、splits） |
| 脱敏数据湖 `case8/eob-lake` | ⏳ 构建中（目标 13.35 GB / 2748 文件；BI-Bench 3.54 GB 完成、KramaBench 0.62 GB 完成、FDABench 正在解压 BIRD、RelBench 待跑） |
| DSH 无头模式 + deepseek-v4.1-flash | ✅ 冒烟通过（写文件、跑 python、退出码 0） |
| T1 驱动 `dsh_t1/run_t1_dsh.py` | ✅ 跑通一个单元，官方 11 指标评分器可评 |
| T2 驱动 `dsh_t2/run_t2_dsh.py` | ✅ 跑通一个单元，官方 `eob_t2.evaluate` + `score_t2_official` 可评 |
| Python 依赖 | ✅ duckdb 2.0.1 补装；pandas/pyarrow/scipy/sklearn/openpyxl/jsonschema/yaml 均就绪 |

## 1. 两个标定实验（实测，不是估算）

| 标定 | 单元 | 条件 | 结果 | 墙钟 | 规模 |
|---|---|---|---|---|---|
| T1 | kramabench/archeology（5 文件 / 7.5 MB） | — | `ok`，66 个 EOB 块、0 错误、OSSIE 三层全过 | **953 s = 15.9 min** | 115 步、121 次工具调用 |
| T2 | kramabench/archeology（11 题，easy 6 / hard 5） | `none` | 11/11 有答案，官方分 **63.6%**（7/11 通过） | **853 s = 14.2 min → 77.6 s/题** | 52 步、51 次工具调用 |

token 消耗（从 `--json` 事件流累加，单位 k）：

| 标定 | input | output | cache read | 折合每题/单元 |
|---|---|---|---|---|
| T1 × 1 单元 | 205 | 119 | 13,156 | 119k 输出/单元 |
| T2 × 11 题 | 138 | 103 | 3,230 | 9.4k 输出/题 |

### 与论文口径的差距

| 指标 | 论文（Codex + DeepSeek-V4.1-Flash） | 本机（DSH + 同模型） | 倍数 |
|---|---|---|---|
| T1 每单元 | 4.6 min，46.4k 输出 | 15.9 min，119k 输出 | 3.5× / 2.6× |
| T2 每题（none） | 30.6 s，4.31k 输出 | 77.6 s，9.4k 输出 | 2.5× / 2.2× |
| T2 每题（gold） | 31.0 s | 未测（按 none 同量级估） | — |
| T2 每题（self=pred） | 38.7 s（+26.6%） | 未测（按 +25% 估） | — |

慢的原因不是模型，是**每一轮都要把工具定义和上下文重发**（cache read 已占总量 90%+），
以及 DSH 的 agent 循环更保守（多读几遍数据、多写几行检查代码）。这个倍数要直接进估算。

## 2. 题目的结构与抽样约束

- T1：109 个单元（BI-Bench 83、FDABench 10、RelBench 10、KramaBench 6）。
- T2：311 题，只分布在 **99 个单元**（BI 83、FDABench 10、KramaBench 6）；**RelBench 没有 T2 题**。
- T2 三个条件：`none`（不给本体）、`gold`（金标）、`pred`（自己建的本体）。
  **`pred` 依赖 T1 产出**，所以 T1 的抽样必须覆盖 T2 要跑 `pred` 的单元。
- 题量高度不均：FDABench 的 world_development_indicators 26 题、superstore 19、professional_basketball 19；
  KramaBench legal 30 题；而 BI-Bench 83 个单元里绝大多数只有 1 题。
- 单题也是「一个单元一次会话」地跑（一个 DSH 进程答该单元全部题），
  所以**每单元题数越多，单进程越久、上下文越长**；建议每单元最多取 8 题（超出按固定种子抽样）。

## 3. 三档抽样

lake 体积来自官方 manifest（`lake_build/manifest.jsonl` 的 size 汇总），题数来自 `questions.jsonl`。

| 档 | 单元数 | 组成 | T2 原始题数 | **每单元≤8 题后** | lake 体积 |
|---|---|---:|---|---:|---:|
| **S** | 6 | FDA: superstore, professional_basketball；Krama: legal, archeology；BI: 151159190, 101102807 | 83 | **36** | 47 MB |
| **M** | 10 | S + FDA world_development_indicators + Krama environment, wildfire, biomedical | 156 | **68** | 227 MB |
| **L** | 16 | M + FDA app_store, movielens + Krama astronomy + BI 120119190, 168073359 + RelBench rel-f1（只做 T1） | 196 | **96** | 778 MB |

选择理由：
- 三个有 T2 的数据集全覆盖（BI / FDA / Krama），每个至少 2 个单元；
- 题量大的单元（superstore、wdi、legal、wildfire）保证 T2 样本量；
- 避开 5.17 GB 的 rel-amazon、1.9 GB 的 rel-ratebeer、682 MB 的 rel-stack——T1 里它们只会拖垮 copytree 和 agent 读取，收益低；
- 保留一个 RelBench 单元（rel-f1，0.8 MB）只为 T1 的四数据集覆盖性。

## 4. 时间估算

公式：
```
T1 = 单元数 × 15.9 min
T2 = 题数 × 77.6 s × 3 个条件（pred 按 ×1.25 计）
总工作量 = T1 + T2 + 评分（每单元 1–2 min）
墙钟 = 总工作量 / 并发数（建议 3）
```

| 档 | T1 工作量 | T2 单条件 | T2 三条件合计 | 总工作量（串行） | **墙钟 @3 并发** |
|---|---:|---:|---:|---:|---:|
| S（≤8 题） | 95 min | 47 min | 141 min | 3.9 h | **≈ 1.5 h** |
| M（≤8 题） | 159 min | 88 min | 264 min | 7.0 h | **≈ 2.5 h** |
| L（≤8 题） | 254 min | 124 min | 372 min | 10.4 h | **≈ 3.8 h** |
| S（不设题上限） | 95 min | 107 min | 322 min | 7.0 h | ≈ 2.6 h |
| M（不设题上限） | 159 min | 202 min | 605 min | 12.7 h | ≈ 4.5 h |
| L（不设题上限） | 254 min | 253 min | 760 min | 16.9 h | ≈ 5.6 h |

几个必须知道的修正项：
- **大单元惩罚**：15.9 min 是 archeology（7.5 MB / 5 文件）的数。world_development_indicators（28 MB SQLite、26 题）、
  astronomy（506 MB / 1538 文件）、superstore（19 题）会明显更久；上表对 L 档偏乐观，打 1.3–1.5 倍更稳。
- **T2 三个条件不是简单的 ×3**：`none` 与 `gold` 可以并行（互不依赖），`pred` 必须等 T1 完成。
  实际排程建议：
  ```
  阶段 A（并行）：T1 全部单元  ‖  T2-none  ‖  T2-gold
  阶段 B（并行）：T2-pred（用 T1 的 eob 产出）
  ```
  这样 S 档墙钟约 1.5 h，M 档约 2.5 h（已含此排程）。
- **评分时间**：T1 的 11 指标评分（含 parse check，要在 lake 上执行预测的 SQL）每单元 1–2 min；
  主观 v2 评分（6,360 项 × 2 裁判）不在本次预算内，先不跑。
- **lake 构建**：目前还剩 FDABench 导出 + RelBench 下载（约 2 GB），预计 20:30–21:00 全部完成；
  构建本身不影响上面的人工估算，但如果要等它才能跑大单元，需把等待时间算进去。

## 5. 成本估算（token）

按上表折算（1 题 ≈ 9.4k 输出 / 315k 总 token；1 个 T1 单元 ≈ 119k 输出 / 13.4M 总 token）：

| 档 | T1 输出 | T2 输出（3 条件） | 合计输出 | 合计总 token |
|---|---:|---:|---:|---:|
| S（≤8 题） | 0.71 M | 1.02 M | **1.7 M** | ≈ 92 M |
| M（≤8 题） | 1.19 M | 1.92 M | **3.1 M** | ≈ 165 M |
| L（≤8 题） | 1.90 M | 2.71 M | **4.6 M** | ≈ 245 M |

token 套餐按额度计费时，上表的总 token 才是要盯的数字（cache read 占 90%+，通常折扣最大）。

## 6. 建议的执行顺序

1. **先等 lake 建完**（FDABench + RelBench 是最后两块），再用 `--verify-only` 复核一遍；
   注意 Windows 上 verify 会把所有文件报成 `extra`（路径分隔符 `/` vs `\` 的显示 bug），
   只看 `sha256 identical` 是否等于文件总数即可（KramaBench 已实测 1742/1742 全等）。
2. **S 档试跑**：6 个单元，T1 + T2-none + T2-gold 并行，`--jobs 3`，约 1.5 h。
   检查：T1 是否 `ok`（format_error 会让 `pred` 直接 fallback）、T2 答案是否齐全、分数是否合理。
3. **补 T2-pred**：用 T1 产出跑第三条件（约 45 min）。
4. 若 S 档结果可信，再按 M 档扩到 10 个单元。
5. 全程 `--jobs 3`；不要超过 4（同一 key 并发过高容易触发限流，且本机磁盘在 D 盘、copytree 会互相拖慢）。

## 7. 已知风险与未测项

| 项 | 影响 | 处理 |
|---|---|---|
| D 盘的 DSH 沙箱 ACL 失败（`SetNamedSecurityInfoW Win32 5`） | 在 `D:\DSH\...` 里跑 pwsh 会失败 | 已改为把 work 目录放到 `C:\Users\jrtat\ob-work`（runner 的 `--work-base`），答案再回拷到 D 盘 |
| 大单元耗时未标定 | L 档估算偏乐观 | 先跑 S 档，拿到 superstore/wdi 的真实耗时可修正 |
| 每单元题数越多上下文越长 | 单题成本上升 | 每单元 ≤8 题 |
| `pred` 依赖 T1 成功 | format_error 时 `pred` 退回 `none` | T1 结束先看 `summary.csv` 的 status 分布 |
| 千问 token-plan 并发/额度未知 | 并发过高可能 429 | 从 jobs=3 起，观察失败率再调 |
| 官方 Windows 兼容性 | `build_lake.py`/评分器的部分脚本是 POSIX 写法 | 已实测 T1/T2 评分在 Windows 可跑；`gold_tools/validate_gold.sh` 是 bash，需换等价 python 调用 |

## 8. 一句话回答「大概要多久」

- 想先看个结果：**S 档 6 个单元、约 1.5 小时**（T1 + 三条件 T2，3 并发）。
- 想要能写进报告的规模：**M 档 10 个单元、约 2.5 小时**。
- 想接近论文的覆盖面：**L 档 16 个单元、约 4 小时**（且要按 1.4 倍修正大单元）。
- 全量 109 单元 + 311 题 × 3 条件 ≈ **35–40 小时**（串行），不建议。

## 9. S 档实测后的修正（2026-12-10 22:32）

S 档（6 单元 / 83 题 / 3 条件）实际跑了 **2 h 17 min 墙钟**，比原估 1.5 h 长 50%。修正：

- T1：**15.8 min/单元**（均值，range 6.9–34.0）；原估 15.9 是准的。
- T2 none/gold：**0.9–1.3 min/题**；原估 1.29 略高。
- T2 pred：**2.8 min/题**（3 倍于 none）——原估只给了 ×1.25，这是主要偏差。
- 三条件合计约 **5 min/题**，M 档 68 题 × 3 条件 + 10 单元 T1 ≈ 8.3 h 串行，3 并发约 **3–3.5 h**（长尾单元会占住 worker，不要按均值排）。

结果细节见 [`RESULTS_TIER_S.md`](RESULTS_TIER_S.md)。

## 10. M 档实测（2026-12-11 00:45）

10 单元 / 156 题 / 3 条件全部跑完，**S+M 合计 4 h 30 min**（S 2 h 17 + M 增量 2 h 13）。
原估 3–3.5 h 偏乐观，原因是长尾单元：T1 biomedical 46 min、T2 gold wildfire 74 min、
T2 pred biomedical 53 min，并发 3 时会独占 worker。

- T1：10/10 ok，Objective **0.546**（新增 4 单元单独只有 0.320，wdi/environment/wildfire/biomedical 明显更难）
- T2：none **81.1** → gold **91.5**（+10.5，p=0.0005）→ pred **83.5**（+2.4，p=0.455）
- 与 S 档一致：gold 显著、pred 不显著；S 档看到的 Krama negative transfer 在扩样后消失

细节见 [`RESULTS_TIER_M.md`](RESULTS_TIER_M.md)。若还要扩到 L 档（16 单元），按 4.5 h 的 M 再线性外推 ≈ 6–7 h。
