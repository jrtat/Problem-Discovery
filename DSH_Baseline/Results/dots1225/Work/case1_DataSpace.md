## 错因汇总

### 错因1：输出schema/形态不符


### 错因2：关键范围识别错误（少找或找错数据源）


### 错因3：筛选范围错误（没有按照要求的口径进行筛选）


### 错因4：

| A. 输出schema/形态不符 |  20 |
| B. 字段/值选择错误      |   4 |                                                                                                                                                       |
| C. 筛选/排序/口径理解错误  |   5 |                                                                                                                                                |
| D. 数据源/字段定位错误    |   2 |                                                                                                                                                                          |
| E. 未完成/超时/未提交    |   2 |                                                                                                                                                                                  |

## 错例

### task_43

#### 题目

请按本周以来基金基准增长幅度从高到低列出排名前10的基金及其投资目标；若第10名增长幅度并列，保留所有并列基金，并列项按资料中的记录顺序输出。

#### 正确执行流程（from LLM）

- 读题：按“本周以来基金基准增长幅度”降序列前 10 基金及其投资目标；第 10 名并列则全部保留，并列项按资料记录顺序输出。
- 定位字段：`mf_benchmarkgrowthrate.json` 的 `BenchGRForThisWeek`；基金名称用 `ChiName`（与 gold 一致）；投资目标在 `mf_fundarchives.csv` 的 `InvestTarget`（按 InnerCode/SecuCode 关联）。
- 排序与并列：按 BenchGRForThisWeek 数值降序；取第 10 名的阈值，包含所有 >=/== 该阈值并列项；并列项保持源记录顺序。
- 输出：列 `ChiName,InvestTarget`，写 `predictions/prediction.csv`。

#### 基线实际执行流程（from LLM）

- T1-T4：列目录，读 knowledge.md，查看 DB 表。
- T5-T9：预览 fundarchives.csv / benchmarkgrowthrate.json，解析 JSON 结构与记录数（599 条），统计 BenchGRForThisWeek 分布并确认 top10+并列逻辑。
- T10：读取 fundarchives.csv 列与行数。
- T11：python 脚本合并 benchmarkgrowthrate 与 fundarchives，按 BenchGRForThisWeek 降序并处理并列，生成 prediction.csv。
- T12-T15：核对输出行列数、复核并列逻辑、查看结果文件。最终写出 12 行数据（含表头 13 行）。

#### 错因（from LLM）

**错因：输出列名/表头不匹配（语义列正确但字段名偏离金标）**。

#### 分析

让“列出排名前10的基金及其投资目标”，基线把“基金基准增长幅度”也保留了。

具体原因是：基线在“算出结果”后没有做“按题目要求收口输出”的投影/整理，直接把查询/处理过程里的表落盘了。

> 错因1

### task_44

#### 题目

Report the drug names administered at the latest treatment timestamp on record for patient 025-44842, ordered by ascending treatment ID.

#### 正确执行流程（from LLM）

- 读题：找 patient 025-44842 在记录中“最新 treatment timestamp”那一刻被给予的 drug names，按 treatment/记录 ID 升序。
- 定位患者：`doc/patient.md` 映射 025-44842 → patientunitstayid 2602861。
- 定位“drug names administered ... treatment timestamp”：`csv/medication.csv` 有 drugname、drugstarttime（给药时间）；DB `treatment` 表是 treatmentname/treatmenttime（治疗/处置名称）——语义上“drug names administered”更对应 medication/drugname。应在 medication 记录中筛该患者最新时间戳的药物名，按 ID 升序。
- 输出仅 `drugname` 列。

#### 基线实际执行流程（from LLM）

- T1：`ls -la /workspace/context/`，看到 `csv/`、`db/`、`doc/`。
- T2：列出三个子目录文件，确认有 `diagnosis.csv`/`lab.csv`/`medication.csv`、`sub_db.sqlite`、`intakeoutput.md`/`patient.md`。
- T3-T5：查看 SQLite 表（`.tables`、`.schema`、`sqlite_master`），确认有 `treatment/cost/allergy/microlab/vitalperiodic`，并看到 `treatment` 表含 `treatmentid, patientunitstayid, treatmentname, treatmenttime`。
- T6：预览三个 CSV 表头/前几行（识别出 medication 是 drug 给药记录；treatment 在 DB 中）。
- T7：读取 `doc/patient.md`，定位到“025-44842 -> patientunitstayid 2602861”。
- T8：SQL 查询该患者全部 treatment，按 `treatmenttime DESC, treatmentid`：查到 9 条，其中最新时间 `2105-12-30 15:00:00` 有 4 条（12133/12137/12138/12141）。
- T9：再次精确查询最新时间点 4 条并按 `treatmentid` 升序，结果与金标行完全一致。
- T10-T11：创建 `predictions/` 目录。写出 `prediction.csv`，内容为 **两列**：`treatmentid,treatmentname` + 4 行数据（把 treatmentid 也写进去了）。
- T12：用 python/csv 校验文件（确认 5 行、2 列、可读）；随后给出总结，声称“包含所有请求的行/列”。

#### 错因（from LLM）

**错因类别：输出 schema/形态不符（多保留了排序辅助列）**

#### 分析

题目只要了“drug names（that administered at the latest treatment timestamp on record for patient 025-44842）”，基线把“treatmentid”也保留了。

具体原因是：基线在“算出结果”后没有做“按题目要求收口输出”的投影/整理，直接把查询/处理过程里的表落盘了。

> 错因1

### task_48

#### 题目

According to the video, return the ICD-9 short titles of the procedures in the reporting range for the senior cohort.

#### 正确执行流程（from LLM）

- 读题：按视频定义的 senior cohort 与 reporting range，返回该范围内 procedures 的 ICD-9 short titles。
- 看视频提取参数：senior cohort 边界、reporting range 规则（last included / first excluded 或等价规则）。
- 计算：用 `PROCEDURES_ICD.csv` 关联 `ADMISSIONS.csv`（按 SUBJECT_ID/HADM_ID）得到年龄，筛选 senior cohort（>=60）；统计各 ICD9 频次，按视频规则确定 reporting range（>= last included 阈值 114，对应 3893/9604/966）。
- 映射名称：从 `db/sub_db.sqlite` `D_ICD_PROCEDURES` 查 ICD9_CODE 对应 SHORT_TITLE。
- 输出：仅 `SHORT_TITLE` 列（3 行），写 `predictions/prediction.csv`。

#### 基线实际执行流程（from LLM）

- T1-T6：列目录/读 knowledge.md/看 csv-doc-json-db/video；预览 PROCEDURES_ICD/PATIENTS/ADMISSIONS；查 D_ICD_PROCEDURES/D_LABITEMS schema（曾因路径错报 sqlite unable to open database）。
- T7-T16：确认 ffmpeg/ffprobe 可用，抽帧（77+ 帧），用 read_image 查看关键帧（frame_0001/0010/0040/0077/0020/0055），从视频读到 senior cohort=age>=60、Last included=ICD9 966 count 114、First excluded=ICD9 9671 count 106。
- T17-T24：检查 ADMISSIONS/PATIENTS 字段，查 D_ICD_PROCEDURES 名称，用 pandas 合并 PROCEDURES_ICD+ADMISSIONS 计算全体/老年 cohort 的计数（确认 3893/9604/966 在 senior cohort 计数 181/126/114，9671=106）。
- T25-T29：计算 reporting range（>=114）得到 3893/9604/966，并 join D_ICD_PROCEDURES 取 SHORT_TITLE；中间有几次 pandas merge/列选择报错后修正。
- T30-T34：写 `predictions/prediction.csv`，内容为 `ICD9_CODE,SHORT_TITLE,COUNT` 三列共 3 行数据，验证 shape 后结束。final_text 也给出了含 ICD9_CODE/SHORT_TITLE/COUNT 的表格。

#### 错因（from LLM）

错因类别：输出列超出要求（多余辅助列）

#### 分析

题目要求输出的是“the ICD-9 short titles of the procedures”（SHORT_TITLE），基线多输出了“ICD9_CODE、COUNT”这两列。

基线在“算出结果”后没有做“按题目要求收口输出”的投影/整理，直接把查询/处理过程里的表落盘了。

> 错因1

### task_87

#### 题目

For patient 031-3355, was the collection time of the blood, venipuncture culture linked to the current stay earlier than the admission time for that visit?

#### 正确执行流程（from LLM）

  - 读题：针对 patient 031-3355，“current stay/visit”的 admission time 与 “blood, venipuncture culture linked to the current stay” 的 collection time 比较，问 collection time 是否早于 admission time。
  - 定位患者当前住院：在 `db/sub_db.sqlite` `patient` 表按 uniquepid='031-3355' 查 patientunitstayid/hospitaladmittime（或题意对应的 admission time）。
  - 定位培养标本采集时间：在 `microlab` 表按 patientunitstayid 且 culturesite='blood, venipuncture' 查 culturetakentime。
  - 比较时间并输出布尔答案：2105-12-21 14:02:00 < 2105-12-27 11:02:00 → Yes。按 gold schema 输出单列 `Was collected before admission`。

#### 基线实际执行流程（from LLM）

- T1-T4：列目录，读 knowledge.md，预览 diagnosis/treatment/vitalperiodic csv。
- T5-T8：查 DB 表；看 lab/patient schema；查询 patient 表得 031-3355（patientunitstayid 3140572, hospitaladmittime 2105-12-27 11:02:00）。
- T9-T12：先看 lab 表 labname（无培养采集时间），转查 microlab schema/记录，定位 culturesite='blood, venipuncture'、culturetakentime=2105-12-21 14:02:00。
- T13-T16：写 `predictions/prediction.csv`（表头 `patientid,collectiontime,admissiontime,earlier_than_admission`，值 `031-3355,2105-12-21 14:02:00,2105-12-27 11:02:00,yes`），python 校验矩形后结束。final_text 给出结论 yes。

#### 错因（from LLM）

错因类别：输出 schema 不匹配（列名/列数/值格式与金标不一致）。

#### 分析

题目只要求输出一行一列（不含表头），内容为“yes”，基线多输出了“patientid、collectiontime、admissiontime”三列。

基线在“算出结果”后没有做“按题目要求收口输出”的投影/整理，直接把查询/处理过程里的表落盘了。

> 错因1

### task_103

#### 题目

For the 2021 batch shown in the video, which companies announced A-share additional issuance proposals, and what were their stated purposes? Return each company's abbreviated name and corresponding issuance purpose in archive order.

#### 正确执行流程（from LLM）

- 读 `TASK.md`，明确需要：2021 batch（视频所示）、A 股增发预案公司简称+增发目的、按 archive order。
- 抽帧/OCR 查看 `video/briefing.mp4`，确认“预案公布日期是批次归档的主键口径”、当前批次年度 2021。
- 在 `sub_db.sqlite` 定位 `A股增发` 表，核对字段（中文名称缩写、预案公布日期、增发目的、序号）。
- 筛选 2021 年预案公布日期记录，按归档顺序（序号）排序取两列。
- 将结果写为 `predictions/task_103/prediction.csv`（UTF-8、表头、完整 23 行）。

#### 基线实际执行流程（from LLM）

- `ls` 查看 context 目录结构（csv/db/doc/json/video）。
- 用 `ffmpeg` 抽帧、`pytesseract/tesseract` 对视频帧 OCR（多次尝试，部分并行 OCR 超时被杀，后改为逐帧/抽样）；识别到“A股增发项目管理系统/预案公布日期是批次归档的主键口径/2021 预案公布年度”等。
- `sqlite3 ... .tables` / `.schema A股增发`；执行 `SELECT ... WHERE 预案公布日期 LIKE '2021%' ORDER BY 序号`（得到 23 条，顺序即金标顺序）；又执行 `ORDER BY 预案公布日期` 对比，并查了月度分布、意华股份样本等。
- 最终 Python 脚本写 `predictions/prediction.csv`，SQL 为 `ORDER BY 预案公布日期, 序号`，表头写成 `公司简称,增发目的`，共 23 行；随后校验 CSV。

#### 错因（from LLM）

**错因类别：排序依据理解错误（归档顺序）+ 输出表头字段名不一致（次要）**

#### 分析

两个错因，其中一个是老生常谈的多输出列的问题。

另一个是排序依据出错，基线在视频中看到了“A股增发项目管理系统/预案公布日期是批次归档的主键口径/2021 预案公布年度”的表述。
他把这个表述当作是“要按照预案公布日期排序”的意思，但实际是按照序号排序。

我问智能体能不能推断出来要按照序号排序，以下是结论：
1. 题目用词是 “archive order（归档顺序）”，没说按日期。题目已经单独给了时间条件“2021 batch shown in the video”；“archive order”更像记录在档案里的顺序，而不是再按公布日期排一次。
2. 视频那句的语义是“归档分批口径”，不是“排序口径”。OCR 到的是“预案公布日期是批次归档的主键口径”——“主键口径/分批存储”解决的是“哪条算 2021 批次”（筛选条件），基线其实已经用它做对了筛选（预案公布日期 LIKE '2021%'）。筛选键和展示顺序不是一回事。
3. 表结构里 序号 就是档案序号/主键（A股增发.序号 INTEGER PRIMARY KEY）。同一年记录的 序号 并不按日期递增（如 序号1=2021-11-23，序号20=2021-01-08，序号17=2021-03-10），说明它是档案自身编号；“archive order”最直接对应的就是这个字段。

> 

### task_123

#### 题目

请问发生过募集金额超过100亿的股票配售记录吗？总共有几次

#### 正确执行流程（from LLM）

- 读题：判断“股票配售记录”“募集金额超过100亿”“总共有几次”。
- 检索 context 中与“配售/募集金额”相关的数据：`lc_ashareplacement.pdf`、`lc_largeshsubscription.csv`、DB `lc_ashareseasonednewissue`、JSON 等。
- 在 `lc_ashareplacement.pdf` 中提取各档案的实际募集资金总额，筛选 > 10,000,000,000 元的记录并计数（得到 4）。
- 按评测要求输出单列 `配售记录数量`、值 `4` 的矩形 CSV 到 `predictions/task_123/prediction.csv`。

#### 基线实际执行流程（from LLM）

- 列举 context/csv、db、doc、json。
- 查看 `lc_largeshsubscription.csv`、`lc_sharefp*.csv` 表头；查看 DB 表与 `lc_ashareseasonednewissue` schema/样例。
- 查询 `lc_ashareseasonednewissue` 中金额 > 100000000000 的记录（无结果），并查最大 PlannedProceeds/SNIProceeds。
- 用 `pdftotext` 提取 `lc_ashareplacement.pdf`，grep “募集金额/亿元”等，解析金额并排序确认 >100亿的 4 条（档案116/117/120/125）。
- 写出 `predictions/prediction.csv`，内容为两列：`是否发生过,总次数` / `是,4`。

#### 错因（from LLM）

**错因类别：输出格式/列 schema 不符合评测要求（多列）**。

#### 分析

题目问“是否发生过？总共有几次”，但标准答案只有一列（含几次）

基线同时回答了“是否发生过”和“一共有几次”

我觉得基线像回答两列也很正常，问了一下智能体能不能推导出应该只回答一列，回答如下：
- 第二问已经包含第一问的信息。“总共有几次”给出 4，就已经隐含回答了“是否发生过”（4>0 即发生过）；再单独出一列“是否发生过/是”是冗余信息。
- 题目要求的是“完整请求的关系（relation）”而不是逐问作答。这里最小且完整的关系就是一个统计结果：配售记录数量 = 4。
- 减少无依据列。题目没要求输出“是否发生过”这个字段名；基线自己造 是否发生过/总次数 两列，属于自加字段。
感觉说服力不强。

> 

### task_128

#### 题目

Which distinct companies had at least one stock issuance underwritten by a single institution for more than 50 million shares? Return them in the order they first appear in the underwriting records.

#### 正确执行流程（from LLM）

- 读题：单一机构承销某次股票发行超过 5000 万股（>50,000,000 shares）；返回 distinct 公司，按首次出现顺序。
- 在 DB 找承销记录表 `lc_issueandlistagent`，确认 `UnderwritingVol` 字段。
- SQL 筛选 `UnderwritingVol > 50000000 ORDER BY id`，按首次出现顺序对公司去重。
- 输出列应为公司简称（与 gold/config `ChiNameAbbr` 对齐）到 `predictions/task_128/prediction.csv`。

#### 基线实际执行流程（from LLM）

- 查看 context/DB schema，定位 `lc_issueandlistagent`（4529 行，35 行有承销量）。
- 执行 `SELECT ... WHERE UnderwritingVol IS NOT NULL AND UnderwritingVol > 50000000 ORDER BY id;`，得到锦州港/湖南天雁 4 条。
- 写出 `predictions/prediction.csv`：

```csv
  company
  锦州港股份有限公司
  湖南天雁机械股份有限公司
```

#### 错因（from LLM）

**错因类别：字段/列选择错误（返回全称而非简称）**。

#### 分析

标准答案给的是简称，基线给出了全称。

我问智能体应该怎么推导出需要给简称，回答如下：
这题有一定歧义（题目只说 “companies”，没写 full name / abbreviated name），但基线可以这样提高选对概率：
- 先看 schema 里同一实体有哪些“名字列”。lc_issueandlistagent 里同时有 ChiName（中文全称，如“锦州港股份有限公司”）和 ChiNameAbbr（中文简称，如“锦州港”）；题目没说“全称”，就不能默认选全称。
- 优先用证券/公司数据里的规范简称字段。在这套 A 股数据里，ChiNameAbbr/简称是列表结果里更常用的公司标识；“公司名称/companies”在不特别强调“全称”时，通常对应简称。
- 看样本值对齐题意。题目只要“which companies…”，返回紧凑标识（锦州港、湖南天雁）比冗长法定全称更符合这类结果表习惯；如果题目要全称，一般会说 full name / 公司全称 / 公司中文名称。
- 输出列也尽量贴近字段语义。基线最后写成了 company + 全称值，相当于自己选了一个泛化字段名；更稳的做法是直接选 ChiNameAbbr 并确认值形态。
我感觉解释的很牵强。

> 

### task_129

#### 题目

在已给出注册地信息的样本公司中，统计未流通A股股数超过2亿的股本结构变动记录数，并按注册省份分组

#### 正确执行流程（from LLM）

- 读题：限定“已给出注册地信息的样本公司”；统计条件“未流通A股股数超过2亿”；对象“股本结构变动记录数”；分组“注册省份”。
- 从 `lc_stockarchives.md` 解析样本公司及其注册省份（含“注册地位于**XX省/市**”的条目）和对应 CompanyCode。
- 在 `lc_sharestru` 中筛选这些 CompanyCode 且 `NonListedShares > 200000000` 的记录。
- 按注册省份分组计数，输出 `注册省份,股本结构变动记录数`。

#### 基线实际执行流程（from LLM）

- 浏览 DB schema（lc_sharestru/lc_actualcontroller/...），确认 `lc_sharestru.NonListedShares`。
- 查询 `NonListedShares > 200000000`（134 条，30 家公司）；也对比了 `lc_freefloat.csv`（InactiveFloats）与 DB。
- 发现题目要求“注册省份”后，未去解析 `lc_stockarchives.md` 的注册地信息；而是用公司名称前缀/地名启发式推断省份（如“上海/宁波/山东/广东/广西/江苏/浙/贵州/重庆/青岛…”映射），并对这些名称前缀公司计数。
- 最终输出 8 行：`上海,8 / 山东,10 / 广东,11 / 广西,5 / 江苏,16 / 浙江,15 / 贵州,4 / 重庆,8`（列名 `注册省份,记录数`）。

#### 错因（from LLM）

**错因类别：样本范围/数据源约束遗漏 + 分组字段构造错误（启发式猜省份）**

#### 分析

基线漏掉了题目的样本范围约束。 题目明确限定“在已给出注册地信息的样本公司中…”。“已给出注册地信息”对应的是 lc_stockarchives.md 里明确写了注册地/省份的那些档案公司（样本）；基线没读这个文档，反而把范围扩大成“所有公司名带地名前缀的公司”（基线用公司名前缀启发式猜省份），导致多出上海/广西/浙江/贵州/重庆，也把山东/广东/江苏的公司集合算大了（22 条变 77 条）。

> 错因2

### task_140

#### 题目

Do you have information on the number of listed companies registered in Shanxi Province?

#### 正确执行流程（from LLM）

- 读题：统计注册在 Shanxi Province（山西省）的上市公司数量。
- 在 `lc_stockarchives.csv` 按 `State=='山西省'` 过滤并计数（或等价 DB/JSON 来源）。
- 输出单列 `Listed Company Count`、值 `4` 的 CSV。

#### 基线实际执行流程（from LLM）

- 从 `result.json`/`outcome.json` 可见：基线完成了任务并产出 `prediction.csv`（34 次工具调用，265s，exit_code 0）。
- 预测内容：`Province,Number_of_Listed_Companies` / `山西省,4`（数值正确）。

#### 错因（from LLM）

错因类别：输出格式/列 schema 不符合评测要求（多列）

#### 分析

题目只让列数量，但基线多打了省份（题目里都有好吧......）

> 错因1

### task_168

#### 题目

Please list the reserve assets amounts displayed for the available records in the balance sheet of other deposit-taking corporations, following the record order shown in the document.

#### 正确执行流程（from LLM）

- 读题：列出“其他存款性公司资产负债表”可用记录中的储备资产金额，按文档记录顺序。
- 解析 `doc/其他存款性公司资产负债表.pdf`，定位储备资产字段及各记录值。
- 仅输出一列 `储备资产`，按文档顺序写入 `predictions/task_168/prediction.csv`。

#### 基线实际执行流程（from LLM）

- 从 `result.json` 可见：12 次工具调用、13 步、108s 完成，产出 prediction.csv。
- 预测内容：两列 `record,reserve_assets`，30 行；数值与金标完全一致（1473950…21307300），且顺序一致；额外增加了 `record` 序号列（8,12,14,19,...,215）。

#### 错因（from LLM）

**错因类别：输出格式/列 schema 不符合评测要求（多余列）**。

#### 分析

题目只要输出“reserve assets”，基线多输出了 record 列（像是源文档里的记录序号）。

> 错因1

### task_182

#### 题目

For the funds that have archive notes, which ones are in the top 10 positions by monthly benchmark growth rate? Include every fund tied at the tenth-position cutoff, and give the investment objective stated in the archive notes.

#### 正确执行流程（from LLM）

- 读题：限定“有 archive notes 的基金”；按月度基准增长率 top10，含并列第10 cutoff；返回基金简称 + archive notes 中的投资目标。
- 从 `mf_fundarchives.md` / 概况表确定哪些基金有 archive notes 及其 InvestTarget/SecuAbbr。
- 从基准收益率数据取月度基准增长率排名（含并列第10）。
- 输出两列 `SecuAbbr,InvestTarget`。

#### 基线实际执行流程（from LLM）

- `ls` / `find` 浏览 `context/`（csv/db/doc/json/knowledge.md）并列出全部文件。
- 读取 `doc/mf_fundarchives.md`（从头及 offset 316、623）理解档案备注结构，提取带 archive notes 的评估单元/InnerCode；另读了 `doc/mf_personalinfo.md`（与本题无关）。
- `head` 预览全部 `csv/*.csv` 表头；`sqlite3 .tables` 查看 `db/sub_db.sqlite` 表。
- 先在错误工作目录执行 `sqlite3 sub_db.sqlite ".schema ..."` 失败（`unable to open database file`），改用绝对路径查看 `mf_benchmarkgrowthrate` schema、抽样 10 行、计数（1048 行）。
- 将从档案中整理出的 49 个 InnerCode 硬编码进 SQL，查询这些基金的 `InnerCode,ChiName,MonthlyBenchGR` 并按月度基准增长率降序；另查 distinct InnerCode 确认覆盖。
- 用 Python/pandas 对这 49 只基金按 `MonthlyBenchGR` 降序排名，取第 10 位阈值（0.0）并保留并列，得到 12 只基金。
- 用 Python 正则多次尝试从 `mf_fundarchives.md` 的“投资授权/投资目标”段落抽取各评估单元投资目标文本（中间一次 regex 编译报错，后改为按“评估单元 **N**”分段匹配“投资目标...”），将目标文本与 12 只基金按 InnerCode/单元号关联。
- 生成 `predictions/prediction.csv`（4 列：`InnerCode,ChiName,MonthlyBenchGR,InvestmentObjective`，12 行数据），再用 csv 模块校验矩形性/列数/行数并 `ls -la` 确认文件存在。未再按金标 schema 收敛列名与列集合。

#### 错因（from LLM）

**错因类别：输出格式/列 schema 不符合评测要求（多列且字段名/字段选择不对）**

#### 分析

题目要求是“funds”和“the investment objective stated in the archive notes”。

基线额外输出了两列：InnerCode、MonthlyBenchGR。

除此之外，标准答案是名称是简称，基线用的是全程。

> 错因1、

### task_184

#### 题目

What are the funds and fund investment scopes with benchmark growth rate greater than 0 on the current day?

#### 正确执行流程（from LLM）

- 读题：基金 + 基金投资范围；条件为“benchmark growth rate greater than 0 on the current day”。
- 在 `公募基金最新基准收益率` 定位“本日基金基准增长率(%)”字段；在 `公募基金概况` 定位“基金简称/基金投资范围”。
- 关联两表，过滤 `本日基金基准增长率(%) > 0`。
- 输出 `基金简称,基金投资范围` 两列完整结果。

#### 基线实际执行流程（from LLM）

- `ls` 浏览 `context/`（csv/db/doc/json/video）并预览各 csv 表头；`sqlite3 .tables` 查看 DB 表。
- 先在错误工作目录查 `公募基金最新基准收益率` schema 失败（`unable to open database file`），改用绝对路径获取 `公募基金最新基准收益率`、`公募基金概况` schema。
- 查询基准收益率样本；统计 `本日基金基准增长率(%) > 0` 时先因 `%` 未加引号报语法错误，修正后得到 374 条。
- 尝试关联 `公募基金概况` 取投资范围时先选错列名（`b.中文名称` 不存在）报错，改为 `b.基金中文名称` 后成功；确认 374 条增长>0 基金在概况表均可匹配。
- 用 SQL 将“本日基金基准增长率(%)>0”的基金与 `公募基金概况` 按基金内部编码 join，导出 `基金中文名称,基金投资范围` 到 `/tmp/raw_result.csv`（375 行含表头），检查行数/唯一性后复制为 `predictions/prediction.csv`。
- 做了匹配校验（中间因 DB 路径/列名问题得到一次误判 Match False，修正后确认 374 条完全匹配、最小增长率 1.0）并做最终文件校验。输出使用了 `基金中文名称`（全称）而非金标要求的 `基金简称`，且列名未对齐。

#### 错因（from LLM）

**错因类别：字段选择错误（使用基金中文名称/全称而非基金简称）+ 列名不匹配**。

#### 分析

错因与task128类似，标答选的是简称，基线选的是全称，其他地方没错。

### task_196

#### 题目

Among funds with a recorded initial subscription minimum, which funds have the lowest required amount? Return all ties.

#### 正确执行流程（from LLM）

- 读题：找“有记录的初始认购最低金额（initial subscription minimum）”的基金中，最低金额的是哪些，平局全返回。
- 在 `context/` 中定位含“认购/最低/申购”信息的文件：`grep` 发现仅 `db/sub_db.sqlite` 命中；打开库查看表，`公募基金概况` 含 `最低认购金额下限(元)`（“认购”对应 initial subscription，区别于“申购”purchase）。
- 查询非空最小值：`MIN(最低认购金额下限(元)) WHERE ... IS NOT NULL` 得 1.0；再取所有等于 1.0 的记录（并列）。
- 按评测要求组织输出：只输出金标列 `证券简称`（1 列），UTF-8 矩形 CSV，表头一行 + 47 行数据，写入 `predictions/prediction.csv` 并核验文件名/可读性/完整性。

#### 基线实际执行流程（from LLM）

- `ls context` → `find` 列文件 → `grep subscription/minimum/申购/最低/initial`（仅命中 sqlite）;
- 打开 sqlite 列表/看 `公募基金概况` schema → 计数 1079 → 按 `最低认购金额下限(元)` 分组（首次因括号未转义报错，修正后成功）;
- 查最小值 1.0 的 47 条 → 导出 CSV（含 `基金中文名称,证券简称,证券代码,最低认购金额下限(元)` 4 列）→ 校验矩形/行数 → 结束。

#### 错因（from LLM）

**错因类别：输出列不符合金标 schema（多余列 / column_count_mismatch）。**

#### 分析

题目只要“funds”，而我们的题目多输出了“基金中文名称,证券简称,证券代码,最低认购金额下限”，其中“证券简称”与标答对上了

> 错因1（但如果只让留一行，大概率我觉得基线会留全称）

### task_200

#### 题目

List the companies with a free float ratio of 100%.

#### 正确执行流程（from LLM）

- 读题：列出 free float ratio 为 100% 的公司。
- 浏览 `context/`（csv/db/doc/json）定位“free float ratio”字段：`db/sub_db.sqlite` 中表 `lc_freefloat` 含 `AdjFreeFloatRatio`，语义直接匹配。
- 查询 `WHERE AdjFreeFloatRatio = 100.0`，按公司去重（同一公司可能多日期记录），确认 9 家。
- 按评测要求只输出金标列 `ChiNameAbbr`（1 列），写 `predictions/prediction.csv`（UTF-8、矩形、表头+9 行），校验后结束。

#### 基线实际执行流程（from LLM）

- 步骤：`ls/find` 浏览 → 预览各 CSV/JSON 头 → 打开 sqlite 列表/看 `lc_freefloat` schema → `SELECT * ... LIMIT 5` 查看数据；
- `COUNT(*) WHERE AdjFreeFloatRatio=100.0` 得 71 条记录 → `SELECT DISTINCT CompanyCode,ChiName,ChiNameAbbr,SecuCode ...` 得 9 家；
- 按公司+日期复核 → 导出 CSV（4 列：`CompanyCode,ChiName,ChiNameAbbr,SecuCode`）→ python 校验矩形 → 结束。共 13 次工具调用，56.2s，exit 0。
- 产出：`predictions/task_200/prediction.csv`（10 行=1 表头+9 数据，4 列）。9 家公司与金标完全一致。

#### 错因（from LLM）

**错因类别：输出列不符合金标 schema（多余列 / column_count_mismatch）**。

#### 分析

题目要求列的是companies（“ChiNameAbbr”）。

基线实际列了：“CompanyCode,ChiName,ChiNameAbbr,SecuCode”

> 错因1

### task_208

#### 题目

Please list the available records that provide values for China’s wholesale and retail trade industry and the catering industry. Thank you!

#### 正确执行流程（from LLM）

- 读题：列出“提供了中国批发零售贸易业和餐饮行业数值”的可用记录（available records）。
- 在 `context/` 全文检索“批发零售/餐饮/wholesale/retail/catering”等；发现 `doc/社会消费品零售总额.md` 命中。
- 阅读该 md，区分哪些记录“提供”了这两项数值、哪些明确“未提供”：只有记录 47 给出两项具体数值（2110420、337370）。
- 按金标 schema 输出：仅 2 列 `批发零售贸易业,餐饮业`，1 行数据 `2110420.0,337370.0`（数值匹配即可），写入 `predictions/prediction.csv` 并校验。

#### 基线实际执行流程（from LLM）

- 步骤：`ls` 浏览各子目录 → grep “wholesale/retail/catering/批发/零售/餐饮” 定位到 `doc/社会消费品零售总额.md` 等；
- 读取该 md（发现记录 47 给出批发零售贸易业 2,110,420 与餐饮业 337,370，其他记录标注未提供）；
- 又查看 GDP CSV/DB 表结构做交叉确认（DB/CSV 无该分项列）→ 用 python 构造 CSV 写出。共 24 次工具调用，70.3s，exit 0。
- 产出：`predictions/task_208/prediction.csv` 内容为：`序号,批发零售贸易业(百万元),餐饮业(百万元),其他行业(百万元)` / `47,2110420,337370,77130`（4 列 1 行）。数值核心正确，且识别出了唯一记录。

#### 错因（from LLM）

**错因类别：输出列不符合金标 schema（多余列 + 列名不匹配 / column_count_mismatch）。**

#### 分析

题目要求的是“批发零售贸易业,餐饮业”。

基线实际输出的是“序号,批发零售贸易业(百万元),餐饮业(百万元),其他行业(百万元)”。

> 错因1

### task_215

#### 题目

在这份基金基准增长率资料里，按一年基金基准增长率从高到低排，前十名基金及其基金经理分别是谁？

#### 正确执行流程（from LLM）

- 读题：在“基金基准增长率资料”里按“一年基金基准增长率”降序取前十，给出基金及其基金经理。
- 定位资料：`doc/mf_benchmarkgrowthrate.pdf` 是题面点名文件；解析出每只基金的“一年/最近一年基准增长率”。
- 按一年基准增长率从高到低排序取前 10。
- 用 `csv/mf_fundmanagernew.csv`（或库中对应表）按基金代码/简称关联出基金经理姓名。
- 按金标 schema 输出 2 列 `SecuAbbr,Manager`（证券简称用金标口径的简称，如“鹏华低碳ETF”），保持降序，共 10 行，写入 `predictions/prediction.csv` 并校验。

#### 基线实际执行流程（from LLM）

- 步骤：浏览 context → 从 `mf_benchmarkgrowthrate.pdf` 提取“最近一年基准增长率”（按基线自述，条目 78–788 有该字段，906–1040 仅有年初以来数据故跳过）
- 按一年基准增长率降序取前 10 → 用 `csv/mf_fundmanagernew.csv` 按证券代码匹配基金经理 → 写 CSV。
- 产出：`predictions/task_215/prediction.csv`，3 列 `基金名称,基金经理,一年基金基准增长率(基点)`，10 行。10 个基金与经理与金标一一对应、顺序正确（鹏华中证内地低碳经济主题ETF/闫冬/21.0 … 万家行业优选混合型(LOF)/黄兴亮/-12.0）。

#### 错因（from LLM）

**错因类别：输出列/字段形态不符合金标 schema（多余列 + 列名/简称形态不匹配 / column_count_mismatch）。**

#### 分析

题目要求输出“基金及其基金经理”（SecuAbbr,Manager），基线实际输出“基金名称,基金经理,一年基金基准增长率(基点)”

除此之外，标准答案中的是基金简称，实际输出的是基金全称。

> 错因1、

### task_257

#### 题目

嗨，能展示一下哪些基金获得过奖项吗，并列一下是谁颁发的

#### 正确执行流程（from LLM）

- 读题：问“哪些基金获得过奖项”，并列“谁颁发的”——主体限定为基金（产品），输出基金+颁发机构。
- 定位来源：浏览 context，`doc/mf_awards.pdf` 文件名/内容与“奖项/颁发”直接匹配（DB 中无 awards 表）。
- 解析 PDF，筛选获奖主体为基金产品的记录（排除基金公司、基金经理类奖项）。
- 按金标 schema 输出 2 列 `Fund,AppraisalOrg`，共 17 行（去重/规范名称按金标口径），写 `predictions/prediction.csv` 并校验。

#### 基线实际执行流程（from LLM）

- 步骤：浏览 context → 打开并解析 `doc/mf_awards.pdf`；
- 将 PDF 中全部 30 条奖项记录抽取为结构化 CSV（含奖项记录编号/评选机构/机构代码/奖项名称/授予年份/获奖主体类型/获奖基金名称/基金代码/基金经理/从业人员代码/基金管理公司/公司代码，共 12 列）→ 写出并校验。
- 产出：`predictions/task_257/prediction.csv`（31 行=1 表头+30 数据，12 列）。包含了基金公司、基金经理、投资基金三类获奖主体的全部记录，而非仅“基金获得过奖项”的记录。

#### 错因（from LLM）

**错因类别：筛选范围错误（未限定为“基金”获奖主体）+ 输出列不符合金标 schema（column_count_mismatch）。**

#### 分析

错因1（范围/口径理解错误）：没按“基金”过滤主体类型。 题目问的是“哪些基金获得过奖项…”，金标只包含基金产品（17 条 投资基金）。
基线把同一份奖项名单里的基金公司奖、基金经理奖也一起算进来了，导致行数从 17 膨胀到 30。

错因2（输出 schema 不符）：把明细表整表导出，而不是题目要求的关系。 
题目要的是“基金 + 谁颁发的”两项信息（对应 Fund,AppraisalOrg）；基线输出了 12 列明细（含编号、代码、年份、主体类型、经理、公司等），既多列又列名不对。

> 错因1、

### task_259

#### 题目

这批基金净值表现记录里，各基金简称对应的设立以来回报率分别是多少？

#### 正确执行流程（from LLM）

- 读题：从“基金净值表现记录”里取“各基金简称对应的设立以来回报率”。
- 定位来源：`csv/mf_netvalueperformancehis.csv` 文件名与“净值表现记录”完全匹配；查看表头确认存在简称列与 `RRSinceStart`。
- 选择正确的简称字段：对照金标语义/常见字段，`SecuAbbr` 是证券简称（如“国都多策略”），`ChiNameAbbr` 是中文名称缩写（如“国都多策略混合”）；题目要“基金简称”，且评测 gold 列名为 `SecuAbbr`，应取 `SecuAbbr`。
- 导出 2 列（`SecuAbbr,RRSinceStart`）共 12962 行，写 `predictions/prediction.csv` 并校验。

#### 基线实际执行流程（from LLM）

- 步骤：`ls` 浏览 → 预览 `mf_netvalueperformancehis.csv` 表头（看到含 `ChiNameAbbr,SecuAbbr,...,RRSinceStart`）；
- 用 python 读取 CSV，取 `ChiNameAbbr` 与 `RRSinceStart` 两列写出 `predictions/prediction.csv`（表头写成 `基金简称,设立以来回报率`）
- 校验行数 12962+表头。共 9 次工具调用，45.9s，exit 0。
- 产出：`predictions/task_259/prediction.csv`（12963 行=1 表头+12962 数据，2 列）。回报率数值与源一致，但基金简称列取的是 `ChiNameAbbr`（如“国都多策略混合”）而非 `SecuAbbr`（“国都多策略”）。

#### 错因（from LLM）

**错因类别：字段选取错误（简称列选错：ChiNameAbbr vs SecuAbbr）**。

#### 分析

题目要求找的是“基金简称”（列名为 SecuAbbr（证券简称））。

基线实际找的是 ChiNameAbbr（中文名称缩写）这一列。

> 

### task_263

#### 题目

Find funds whose three-year benchmark growth rate is positive.

#### 正确执行流程（from LLM）

- 读题：找“三年基准增长率为正”的基金。
- 在 `context/` 搜索“三年/基准/增长率”，定位到 `db/sub_db.sqlite` 的 `公募基金最新基准收益率` 表（字段含 `三年基金基准增长率(%)`）。
- SQL 过滤 `WHERE "三年基金基准增长率(%)" > 0`，得到 306 行。
- 按金标 schema 仅输出 `基金简称` 1 列，写 `predictions/prediction.csv` 并校验。

#### 基线实际执行流程（from LLM）

- 步骤：浏览 context → grep “三年/基准/增长率”定位 csv/json/db → sqlite 列表发现 `公募基金最新基准收益率`;
- 查看 schema/样本 → `COUNT(*) WHERE "三年基金基准增长率(%)" > 0` 得 306 → 将整表所有 24 列（含 306 行）导出为 CSV。
- 产出：`predictions/task_263/prediction.csv`（307 行=1 表头+306 数据，24 列，含序号/编码/名称/各期基准增长率等全字段）。筛选条件与行集正确。

#### 错因（from LLM）

**错因类别：输出列不符合金标 schema（全表导出、未投影到目标列 / column_count_mismatch）。**

#### 分析

题目只要求“Funds”。

基线输出了24列：序号,基金内部编码,中文名称,中文名称缩写,基金简称,基金代码,...,三年基金基准增长率(%),...,基金成立以来基准年化增长率(%)。

> 错因1

### task_279

#### 题目

我想了解一下数据情况。持仓债券种类最多的基金和经理

#### 正确执行流程（from LLM）

- 读题：找“持仓债券种类最多的基金和经理”。
- 定位债券持仓：`mf_bondportifoliodetail`（db）含 BondCode/BondAbbr/基金标识；`mf_keystockportfolio.json` 是股票持仓，不适用。
- 按基金统计去重债券种类数：`COUNT(DISTINCT BondCode)` 分组，取最大者（博时可转债ETF，288 种）。
- 关联基金经理：在 `json/mf_fundmanagernew.json` 中查该基金的现任经理（邓欣雨）。
- 按金标 schema 输出 2 列 `SecuAbbr,Manager`，1 行，写 `predictions/prediction.csv` 并校验。

#### 基线实际执行流程（from LLM）

- 步骤：浏览 context → 查看 `mf_keystockportfolio.json`（确认是股票持仓）→ 查 sqlite 表列表，定位 `mf_bondportifoliodetail`；
- 查 schema/样本 → 按基金分组 `COUNT(DISTINCT BondCode)` 排序，得博时中证可转债及可交换债券ETF 288 种第一；
- 在 `mf_fundmanagernew.json` 查该基金经理得到邓欣雨（并核验唯一）→ 写 CSV。共 16 次工具调用，73.3s，exit 0。
- 产出：`predictions/task_279/prediction.csv`，3 列 `基金名称,基金经理,持仓债券种类数`，1 行：`博时中证可转债及可交换债券交易型开放式指数证券投资基金,邓欣雨,288`。核心事实完全正确。

#### 错因（from LLM）

**错因类别：输出列/字段形态不符合金标 schema（多余列 + 基金名称形态不匹配 / column_count_mismatch）。**

#### 分析

题目要求输出“基金和经理”（SecuAbbr,Manager）。

基线实际输出了“基金名称,基金经理,持仓债券种类数”。

并且标答里面“SecuAbbr”是简称，基线回答是全称。

> 错因1、

### task_298

#### 题目

How many companies in Jiangsu Province have a free float ratio of 100%?

#### 正确执行流程（from LLM）

- 读 `TASK.md`，明确问题是“江苏省、自由流通比重100%、公司数量”。
- 在 `context/csv/公司概况.csv` 中筛选 `省份=="江苏省"`，得到江苏公司集合（公司代码/名称）。
- 在 `context/json/自由流通股本.json`（records）中筛选 `自由流通比例(归档后)(%) == 100`。
- 将两者按公司代码（或公司名称）关联，取江苏且比例100%的公司并去重计数。
- 按评测要求输出 1 列 `Company Count`、1 行数值 `2` 的矩形 CSV 到 `predictions/prediction.csv` 并校验。

#### 基线实际执行流程（from LLM）

- 列出 `context/` 与子目录文件；预览 `公司概况.csv` 表头与样本；预览 `自由流通股本.json` 结构。
- 用 python 统计自由流通比例分布与 100% 记录（71 条，9 家公司）；再与 `公司概况.csv` 关联得到省份，识别出江苏省 2 家（恒宝股份有限公司、江苏江南高纤股份有限公司）。
- 进一步检查了“最新记录是否为100%”（发现最新不是100%）、日行情日期范围、股东股权变动/股本结构变动等，最终仍按“曾出现100%记录”的公司去重得到 2 家。
- 将结果写为 `predictions/prediction.csv`，但内容为明细表：
  `公司中文名称,省份,自由流通比例(归档后)(%),股本变动日期`（2 行数据）。
- 自检后提交（`result.json` 显示 exit_code=0，grade column_count_mismatch）。

#### 错因（from LLM）

**错因类别：输出模式/列名不匹配（把计数题答成明细表）**。

#### 分析

### 

#### 题目

#### 正确执行流程（from LLM）

#### 基线实际执行流程（from LLM）

#### 错因（from LLM）

#### 分析

###

#### 题目

#### 正确执行流程（from LLM）

#### 基线实际执行流程（from LLM）

#### 错因（from LLM）

#### 分析

###

#### 题目

#### 正确执行流程（from LLM）

#### 基线实际执行流程（from LLM）

#### 错因（from LLM）

#### 分析

###

#### 题目

#### 正确执行流程（from LLM）

#### 基线实际执行流程（from LLM）

#### 错因（from LLM）

#### 分析
