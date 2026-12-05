# task_103 · 逐轮轨迹

- 题目：For the 2021 batch shown in the video, which companies announced A-share additional issuance proposals, and what were their stated purposes? Return each company's abbreviated name and corresponding issuance purpose in archive order.
- 期望列：中文名称缩写(text)、增发目的(text)｜order_sensitive=True
- 判定：**FAIL**（relation_mismatch）
- 形状：gold 23×2 → pred 23×2
- 轮数：7（attempt 1 次）；solver 墙钟 129.7s；整题墙钟 363.193s
- token：输入 256,453（缓存命中 214,656）、输出 4,710

## 阶段时间线

| 阶段 | 耗时(s) | 本步发生了什么 |
|---|---|---|
| 复制题目数据到工作目录 | 2.1 |  |
| 视频预处理（抽帧 + ASR + 版面） | 169.5 | [video] ASR transcribe: 106.45s；[video] hiccup generation: 45.20s (14 frames) |
| 视频答案预判（多轮投票） | 27.1 | decision=RECOMPUTE hda=False conf=1.0 |
| 文档相关性判定 | 16.9 | task=task_103 6 doc(s) [5轮投票]: relevant=[], skipped=['A股询价明细', '公司行业划分表', '股东股权变动', '股票月度行情数据', '自由流通股本', '配股大股东认配状况'],… |
| 文档结构化抽取 | 0.3 |  |
| 生成 solver.py 脚手架 | 2.3 |  |
| 表格相关性判定（折叠无关表） | 14.3 | task=task_103 25 judgeable table(s) [5轮投票]: relevant=['a股增发'], skipped=['企业之间参股情况', '公司报告期管理层持股', '利润分配表附注_财务费用', '发行与上… |
| 组装 solver agent | 0.0 |  |
| agent_run.attempt1 | 129.7 |  |

**视频证据**
- [video] extract_frames: 3.57s (14 frames)
- [video] ASR transcribe: 106.45s
- [video] hiccup generation: 45.20s (14 frames)
- 预判结论：decision=RECOMPUTE hda=False conf=1.0

**文档相关性**：task=task_103 6 doc(s) [5轮投票]: relevant=[], skipped=['A股询价明细', '公司行业划分表', '股东股权变动', '股票月度行情数据', '自由流通股本', '配股大股东认配状况'], tally={'股东股权变动': '0/5', '股票月度行情数据': '0/5', '配股大股东认配状况': '1/5', '公司行业划分表': '1/5', '自由流通股本': '1/5', 'A股询价明细': '0/5'}

**表格相关性**：task=task_103 25 judgeable table(s) [5轮投票]: relevant=['a股增发'], skipped=['企业之间参股情况', '公司报告期管理层持股', '利润分配表附注_财务费用', '发行与上市中介机构', '概念所属公司表', '股东股权冻结和质押', '股份回购', '公司主营业务构成', '公司概况', '公司研发投入与产出', '法人配售与战略投资者', '股东户数', '股东持股统计', '股东股权冻结和质押统计', 'a股发行申报企业信息', 'a股配股'…

## 逐轮过程

### 第 1 轮 · 18.3s · read_solver

**本轮动作**：读取当前 solver.py。

**思考节选**：Let me start by reading the solver.py to understand the scaffold.

**调用** `read_solver`：读取 solver.py

**返回**（`read_solver`）：

```text
1:WQ|# this file path is `./workdir/solver.py`
2:SW|from pathlib import Path
3:YX|import pandas as pd
4:KV|
5:JZ|# 数据源统一读取 + SQL 方言归一由共享运行时提供, 与 explore_data 工具同一引擎
6:ZV|# 同一列名归一逻辑 —— 在 explore_data 里验证通过的 SQL, 写进 run_sql 即可执行通过.
7:YJ|from tools_v2.datasource_runtime import build_datasource_state, run_sql as _run_sql
8:KV|
9:KV|
10:SW|## 输入输出路径, 不要修改
11:RJ|input_base = Path('./context')   # use this, don't change
12:VW|output_base = Path('./workdir')  # use this, don't change
13:KV|
14:KV|
15:WM|## 读取数据源 (csv/json/sqlite 全部注册为 DuckDB 视图, 表名见下方 schema 速览)
16:WJ|## 不要修改这两行, 也不要再手写 pd.read_csv / sqlite3 直读原始文件.
17:YY|_state = build_datasource_state(Path('.').resolve())  # task_dir = 当前工作目录
18:…
```

### 第 2 轮 · 29.4s · explore_data

**本轮动作**：用 explore_data 探查数据（2 条查询）。

**思考节选**：Now let me understand the task: "For the 2021 batch shown in the video, which companies announced A-share additional issuance proposals, and what were their stated purposes? Return each company's abbreviated name and corresponding issuance purpose in archive order." The video says: - 归档键 (archive key) = 预案公布日期 (proposal announcement date) - Batch archiving is by the year of 预案公布日期 (announcement date year) - The 2021 batch: FY2021, 预案公布年度 = 2021 - Field extraction config: 公司简称 (company abbreviated name), 增发目的 (issuance purpose), 预计募集资金总额(元), 发行对象, 发行日期起始日 — but selected fields shown were 公司简称 and 增发目的 (checkboxes checked), the rest unchecked/greyed. - Slide 11 "A股增发 — 可选字段列表": 预案公布日期 (归档键),…

**调用** `explore_data`：SQL: SELECT 序号, 公司代码, 中文名称缩写, 所属基金/股票代码, 预案公布日期, 增发目的, 发行日期起始日 FROM df_a股增发 ORDER BY 序号（limit=60）

**调用** `explore_data`：SQL: SELECT YEAR(TRY_CAST(预案公布日期 AS DATE)) AS y, COUNT(*) AS n FROM df_a股增发 GROUP BY 1 ORDER BY 1

**返回**（`explore_data`）：

```text
[sql error] Binder Error: Referenced column "所属基金" not found in FROM clause!
```

**返回**（`explore_data`）：

```text
# explore_data  rows_returned=9/9  elapsed_ms=53
  columns (2): y, n
  row 1: {"y": 2001, "n": 2}
  row 2: {"y": 2004, "n": 4}
  row 3: {"y": 2005, "n": 1}
  row 4: {"y": 2014, "n": 1}
  row 5: {"y": 2015, "n": 4}
  row 6: {"y": 2016, "n": 3}
  row 7: {"y": 2020, "n": 4}
  row 8: {"y": 2021, "n": 23}
  row 9: {"y": 2022, "n": 9}
```

### 第 3 轮 · 9.2s · explore_data

**本轮动作**：用 explore_data 探查数据（1 条查询）。

**思考节选**：The 2021 batch has 23 records. Interesting — slide 5 showed "该批次 4 条记录" but that's probably just a decorative number; the actual data has 23 records for 2021. Video answer pre-judgment says video didn't directly show the final answer, so we compute from data. Let me query the 2021 rows. Need to quote "所属基金/股票代码".

**调用** `explore_data`：SQL: SELECT 序号, 公司代码, 中文名称缩写, "所属基金/股票代码" AS stock_code, 预案公布日期, 增发目的, 发行日期起始日 FROM df_a股增发 WHERE YEAR(TRY_CAST(预案公布日期 AS DATE)) = 2021 ORDER BY 预案公布日期, 序号（limit=50）

**返回**（`explore_data`）：

```text
# explore_data  rows_returned=23/23  elapsed_ms=16
  columns (7): 序号, 公司代码, 中文名称缩写, stock_code, 预案公布日期, 增发目的, 发行日期起始日
  row 1: {"序号": 20, "公司代码": 156943, "中文名称缩写": "金信诺", "stock_code": "300252", "预案公布日期": "2021-01-08 00:00:00", "增发目的": "用于信丰金信诺安泰诺高新技术有限公司年产168万平方米多层线路板(新增108万平米)智能工厂改扩建项目、补充流动资金", "发行日期起始日": null}
  row 2: {"序号": 17, "公司代码": 170672, "中文名称缩写": "康跃科技", "stock_code": "300391", "预案公布日期": "2021-03-10 00:00:00", "增发目的": "用于总部运营中心及信息化建设等", "发行日期起始日": null}
  row 3: {"序号": 5, "公司代码": 1307, "中文名称缩写": "亚星化学", "stock_code": "600319", "预案公布日期": "2021-04-29 00:00:00", "增发目的": "用于补充流动资金", "发行日期起始日": null}
  row 4: {"序号": 22, "公司代码": 1190, "中文名称缩写": "锦州港", "stock_code": "600190", "预案公布日期":…
```

### 第 4 轮 · 15.9s · explore_data

**本轮动作**：用 explore_data 探查数据（2 条查询）。

**思考节选**：23 records for 2021. Note there are two pairs of duplicate companies: 弘信电子 (序号 45, 46 — two different purposes, 2021-06-03) and 华联综超 (序号 37, 38 — two purposes, 2021-08-07). These are distinct proposal records (购买股权 + 募集配套资金), both valid rows. The question: "which companies announced A-share additional issuance proposals, and what were their stated purposes? Return each company's abbreviated name and corresponding issuance purpose in archive order." Since the question asks for the purpose per company and there are two distinct purposes for 弘信电子 and 华联综超, I should keep all 23 rows. If we deduped by company, we'd lose a purpose. The instruction says: 目标列是【实体标识】→ dedupe only when question asks…

**调用** `explore_data`：SQL: SELECT 序号, 中文名称缩写, 预案公布日期, 发行日期起始日, 增发目的 FROM df_a股增发 WHERE 中文名称缩写 = '意华股份' OR YEAR(TRY_CAST(预案公布日期 AS DATE)) = 2022 ORDER BY 预案公布日期（limit=30）

**调用** `explore_data`：SQL: SELECT COUNT(*) AS total, COUNT(DISTINCT 中文名称缩写) AS distinct_names, COUNT(增发目的) AS purpose_nonnull, COUNT(预案公布日期) AS date_nonnull FROM df_a股增发 WHERE YEAR(TRY_CAST(预案公布日期 AS DATE)) = 2021

**返回**（`explore_data`）：

```text
# explore_data  rows_returned=9/9  elapsed_ms=10
  columns (5): 序号, 中文名称缩写, 预案公布日期, 发行日期起始日, 增发目的
  row 1: {"序号": 31, "中文名称缩写": "意华股份", "预案公布日期": "2022-01-07 00:00:00", "发行日期起始日": null, "增发目的": "用于天津光伏支架核心部件生产基地建设项目等"}
  row 2: {"序号": 32, "中文名称缩写": "丰元股份", "预案公布日期": "2022-01-13 00:00:00", "发行日期起始日": null, "增发目的": "用于补充流动资金等"}
  row 3: {"序号": 51, "中文名称缩写": "飞荣达", "预案公布日期": "2022-01-25 00:00:00", "发行日期起始日": null, "增发目的": "用于补充流动资金项目等"}
  row 4: {"序号": 34, "中文名称缩写": "华夏航空", "预案公布日期": "2022-01-25 00:00:00", "发行日期起始日": null, "增发目的": "用于引进4架A320系列飞机等"}
  row 5: {"序号": 36, "中文名称缩写": "崇达技术", "预案公布日期": "2022-01-27 00:00:00", "发行日期起始日": null, "增发目的": "用于珠海崇达电路技术有限公司新建电路板项目(二期)"}
  row 6: {"序号": 35, "…
```

**返回**（`explore_data`）：

```text
# explore_data  rows_returned=1/1  elapsed_ms=13
  columns (4): total, distinct_names, purpose_nonnull, date_nonnull
  row 1: {"total": 23, "distinct_names": 21, "purpose_nonnull": 23, "date_nonnull": 23}
```

### 第 5 轮 · 25.3s · edit_solver

**本轮动作**：改写 solver.py 的查询段。

**思考节选**：Interesting: 意华股份 has 预案公布日期 2022-01-07, not 2022-03-15. The slide 9 date was "--/03-15" — could be 发行日期起始日? It's null in the data. Hmm. Or it could be a different field. Anyway, slide 9 is "相邻批次数据预览" (adjacent batch preview) — a boundary sample, confirming that records from adjacent batches (2022) exist and shouldn't be included. The date "--/03-15" is partially rendered, "批次归属待确认" — it's deliberately ambiguous/distractor. Actually, wait — 意华股份's date is 2022-01-07. Hmm, but the video shows "--/03-15". Maybe it's a distractor with a wrong date, or maybe there is another 意华股份 record elsewhere. Let me check if there are multiple 意华股份 records. The query with OR found only one row for 意华股份 (20…

**调用** `edit_solver`：改写 第 53–56 行；新 SQL: SELECT 中文名称缩写, 增发目的 FROM df_a股增发 WHERE YEAR(TRY_CAST(预案公布日期 AS DATE)) = 2021 ORDER BY 预案公布日期, 序号

**返回**（`edit_solver`）：

```text
Edited ./workdir/solver.py: Replaced 4 line(s) with 11 line(s) at line 53
--- 编辑后该区域最新 行号:hash (可据此继续编辑, 无需 re-read) ---
50:QK|## 进行查询
51:MK|### question: For the 2021 batch shown in the video, which companies announced A-share additional issuance proposals, and what were their stated purposes? Return each company's abbreviated name and corresponding issuance purpose in archive order.
52:YX|### 可用表 (run_sql 内直接用这些名字): 企业之间参股情况, df_企业之间参股情况, 公司报告期管理层持股, df_公司报告期管理层持股, 利润分配表附注_财务费用, df_利润分配表附注_财务费用, 发行与上市中介机构, df_发行与上市中介机构, 概念所属公司表, df_概念所属公司表, 股东股权冻结和质押, df_股东股权冻结和质押, 股份回购, df_股份回购, 公司主营业务构成, df_公司主营业务构成, 公司概况, df_公司概况, 公司研发投入与产出, df_公司研发投入与产出, 法人配售与战略投资者, df_法人配售与战略投资者, 股东户数, df_股东户数, 股东持股统…
```

### 第 6 轮 · 4.6s · run_solver

**本轮动作**：运行 solver.py 并自检产出。

**思考节选**：Now run solver.

**调用** `run_solver`：运行 solver.py（head=10）

**返回**（`run_solver`）：

```text
# run_solver  exit_code=0  elapsed_ms=10716
[run_solver] OK  prediction.csv: rows=23, cols=2
  columns (2): 中文名称缩写, 增发目的
  各列非空数 / 总行数:
    - 中文名称缩写: 23/23
    - 增发目的: 23/23
  前 10 行:
    row 0: {'中文名称缩写': '金信诺', '增发目的': '用于信丰金信诺安泰诺高新技术有限公司年产168万平方米多层线路板(新增108万平米)智能工厂改扩建项目、补充流动资金'}
    row 1: {'中文名称缩写': '康跃科技', '增发目的': '用于总部运营中心及信息化建设等'}
    row 2: {'中文名称缩写': '亚星化学', '增发目的': '用于补充流动资金'}
    row 3: {'中文名称缩写': '锦州港', '增发目的': '用于锦州港第三港池东岸油品化工泊位工程项目等'}
    row 4: {'中文名称缩写': '阿科力', '增发目的': '用于年产1万吨聚醚胺及年产1万吨光学材料(环烯烃单体及聚合物)项目等'}
    row 5: {'中文名称缩写': '立昂技术', '增发目的': '用于立昂云数据(成都)一号基地一期建设项目等'}
    row 6: {'中文名称缩写': '弘信电子', '增发目的': '购买华扬电子100%股权'}
    row 7: {'中文名称缩写': '弘信电子', '增发目的': '募集配套资金用于支付现金对价…
```

### 第 7 轮 · 13.1s · 无工具

**本轮动作**：不再调用工具，直接给出最终回答。

**思考节选**：The solver ran successfully. prediction.csv has 23 rows, 2 columns: 中文名称缩写, 增发目的, all non-null. Let me double-check my interpretation once more against the video: - Slide 1: 预案公布日期是批次归档的主键口径 — system archives by year of 预案公布日期. ✓ - Slide 3: 归档键 = 预案公布日期 (待填写); 参考字段 = 发行日期起始日 (2022-01-01/2022-12-31) — explicitly "参考字段，非归档键". ✓ (trap avoided) - Slide 6: 2021 预案公布年度, FY2021 batch. ✓ - Slide 8: 字段提取配置: 当前批次年度 2021; checked fields: 公司简称, 增发目的 (selected); unchecked: 预计募集资金总额(元), 发行对象, 发行日期起始日. This confirms output = 公司简称 + 增发目的. ✓ - Slide 11: 预案公布日期 (归档键), 增发目的 (输出列). ✓ So output columns = 公司简称(中文名称缩写) + 增发目的. "Return each company's abbreviated name and corresponding issuance purpose in archive o…

**模型输出**：

任务已完成。脚本运行成功，`prediction.csv` 已输出。

## 解题口径与过程

**视频口径（归档规则）**：
- 归档键（批次归档主键）= `预案公布日期`：系统按该字段所属**年度**分批存储，每年形成独立批次档案。
- 视频中的 **2021 年度批次（FY2021）** 对应 `预案公布日期` 年份为 2021 的记录。
- **干扰项排除**：幻灯片 3 中的 `发行日期起始日（2022-01-01 / 2022-12-31）` 被明确标注为“参考字段，非归档键”，因此不能用发行日期区间筛选；边界样本“意华股份”实际是 2022-01-07 的预案（属于相邻的 2022 批次），不应纳入。

**字段选择（来自幻灯片 8 字段提取配置和幻灯片 11 可选字段列表）**：
- 输出列 = 公司简称 `中文名称缩写` 和 `增发目的`（其余字段如预计募集资金总额、发行对象、发行日期起始日均未勾选）。

**行集粒度**：
- `A股增发` 表中 2021 年预案共 **23 条**，`增发目的` 全部非空；同一公司的多份预案（如弘信电子：购买股权和募集配套资金；华联综超：购买创新金属股权和募集配套资金）各有不同目的，作为独立预案记录全部保留，按归档键 `预案公布日期` 升序（archive order）排列。

**最终输出**：`workdir/prediction.csv`，23 行 × 2 列（`中文名称缩写`, `增发目的`），两列均无空值。

## 结果与判分

gold 前 3 行：

```text
中文名称缩写, 增发目的
兔宝宝, 用于公司偿还银行贷款和补充流动资金
亚星化学, 用于补充流动资金
万安科技, 用于补充流动资金等
```

prediction 前 3 行：

```text
中文名称缩写, 增发目的
金信诺, 用于信丰金信诺安泰诺高新技术有限公司年产168万平方米多层线路板(新增108万平米)智能工厂改扩建项目、补充流动资金
康跃科技, 用于总部运营中心及信息化建设等
亚星化学, 用于补充流动资金
```

- evaluator：FAIL / `relation_mismatch`
- error：Prediction does not equal the gold ordered row sequence
