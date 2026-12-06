# DataSpace 21 题逐题分析

## 0. 总表

官方 `task_accuracy = 5/21`（通过的 5 题：58、168、279、328、391）。总墙钟 667 分钟，solver 轮数合计 244。

| 题号 | 结果 | 评测器给的错因 | solver 轮数 | solver 用时 | 一句话 |
|---|---|---|---:|---:|---|
| 35 | FAIL | type_normalization | 15 | 164s | 3 行值全对，日期写成「2004年1月31日」 |
| 58 | **PASS** | — | 11 | 132s | 省名归一 + 金额去单位，6 列不多不少 |
| 103 | FAIL | relation | 7 | 130s | 23 条一条不差，排序用了日期、gold 用序号 |
| 129 | FAIL | row_count | 45 | 937s | 选错了表（限售解禁表 vs 股本结构变动表），省份全错 |
| 168 | **PASS** | — | 7 | 62s | 用「准备金存款 + 库存现金」验算选对了列 |
| 182 | FAIL | column_count | 10 | 218s | 12 只基金对了，多带一列增长率、名称用全称 |
| 196 | FAIL | relation | 9 | 74s | 47 只基金全对，名称列用全称而非证券简称 |
| 200 | FAIL | relation | 8 | 112s | 9 家公司全对，名称列用全称而非简称 |
| 208 | FAIL | column_count | 7 | 70s | 定位到唯一记录，却只回了 record_id 没给两个值 |
| 257 | FAIL | relation | 9 | 79s | 机构分布全对，17 条基金名单来自错误的 PDF 抽取 |
| 259 | FAIL | relation | 12 | 97s | 12962 行全对，名称列用全称而非简称 |
| 279 | **PASS** | — | 15 | 784s | 区分了「持仓行数」和「债券种类数」，选对了基金 |
| 300 | FAIL | row_count | 8 | 531s | 一只基金的值被抽成空值，按阈值过滤时被丢掉 |
| 322 | FAIL | column_count | 10 | 120s | 331 行数值全对，少一列基金简称 |
| 328 | **PASS** | — | 8 | 119s | 先框批次再判空值，4 行刚好 |
| 378 | FAIL | relation | 11 | 162s | 银行业 90 条申报记录只来自 1 家公司，它数了 90 |
| 380 | FAIL | row_count | 11 | 67s | 比 gold 读得更细，把简介里写外籍的 3 人也算上了 |
| 382 | FAIL | column_count | 6 | 50s | 答案 ETF 对，多带了一列均值 |
| 389 | FAIL | type_normalization | 11 | 290s | 50 行数值全对，日期是英文短语、金额带逗号 |
| 391 | **PASS** | — | 6 | 119s | 「最新一条 + 总资产过线」，5 列齐全 |
| 402 | FAIL | type_normalization | 18 | 414s | 口径全对，日期是中文数字、比例带百分号 |

16 道失败题里，只有 129、257、378 三道的「内容」真的算错了；

其余 13 道要么是格式/列数/名称写法不同（35、389、402、196、200、259、182、208、322、382），

要么只差一行或一个排序键（300、103），要么是口径分歧（380）。

## 0.5 先说清楚「数据在哪」

21 题的输入目录结构一样：`context/{doc,csv,json,db}`。但答案的载体分三种，读下面的逐题分析前先分清：

- **真表**：`context/db/sub_db.sqlite`、`context/csv/*.csv`、`context/json/*.json`。这些是现成的表，solver 直接写 SQL 查。
- **叙述型文档**：`context/doc/*.md` 和 `context/doc/*.pdf`。它们**不是表格**，而是一份「报告」——比如 task_300 的 `mf_benchmarkgrowthrate.md` 是 362 段话：前半段说「记录 7 是融通巨潮A/B、代码 161607」，后半段才说「它的日增长率是 2.0%」。要用的时候，baseline 的 `doc_prepare` 阶段会先把这份报告抽成一张表（列名由抽取器生成，是英文短名，如 `dailybenchgr`、`secu_abbr`），solver 再查这张表。
- **混合**：有的题一半在真表、一半在文档，例如 task_129 的省份在文档、股本数据在 sqlite；task_182 的档案在文档、增长率在 sqlite。

所以下文里出现的「表名 / 列名」，如果是文档类，指的是 **doc_prepare 抽出来的表**，不是 input 里现成的表。每题的第一条都会写明它属于哪一类。

## 1. 逐题分析

### task_35 · FAIL（type_normalization）：3 行数值全对，输在日期写法

> * 智能体应该不知道格式。

**题目**：根据文档，中国金融机构人民币信贷收支表中 2004 年已披露的单位存款/企业存款和财政性存款记录分别是多少？请按期末日期升序列出，金额单位为人民币元。

**正解怎么解**：

- 答案在 `context/doc/中国金融机构人民币信贷收支表.pdf`（PDF，**不是表格**）。doc_prepare 把它抽成一张 50 行的表，列名是抽取器起的英文短名：`cutoff_date_final`（期末日期）、`enterprise_deposits`（单位存款/企业存款）、`fiscal_deposits_final`（财政性存款）。solver 查的是这张抽取表。
- 用年份过滤：`WHERE YEAR(cutoff_date_final) = 2004`，正好 3 条（1 月、4 月、12 月）。
- 三列一起输出，日期写成 `2004-01-31` 这种标准格式（行业内叫 ISO 日期），金额保持纯数字。
- gold 是 3×3，值分别是 7015331 / 598893、7587331 / 722349、8467057 / 623617。

**智能体实际怎么走**（15 轮、164 秒）：

- 第 1 轮先看表结构；第 2–4 轮试 `YEAR()` 和日期区间，确认 2004 年只有 3 条。
- 第 5–10 轮它额外去核对了单位：怀疑源数据是「百万元」而不是「元」，于是拿货币当局表的储备货币去对宏观经济数字。这段推理本身没错，但和本题无关。
- 第 11 轮才写 SQL，第 12 轮跑通，第 13–14 轮又回头抽查了 12 行。

**绕远路 / 卡在哪**：

- 真正的错在最后一步：抽取出来的日期列是文本「2004年1月31日」，它原样搬进了结果。
- 值、顺序、行数、列名全对；但评测器要把第一列当日期解析（配置里 `EndDate` 的类型是 `date`），解析不了就整题判失败。
- 题面只说了「按期末日期升序」，没写「格式统一为 YYYY-MM-DD」——但同一批的 58 题反而写了，说明这是出题人的默认约定。

### task_58 · PASS：题面把三条硬约束都写死了，它逐条照做

**题目**：请按资料中的记录顺序，列出各地区、各报告期披露的地区生产总值（GDP）及第一、第二、第三产业增加值，单位为亿元；直接采用各项披露值，缺失项留空。地区使用完整行政区名称，报告期统一为 YYYY-MM-DD。

**正解怎么解**：

- 答案在 `context/doc/ed_grossdomesticproduct.md`（叙述型文档，157 段，**通篇没有表格**）：前一半逐条说「战略单元 1 在首都地区、2000-12-31」，后一半「注入核心经济指标」才给数字（2478.76 亿元等）。抽成表后列名是 `region_name`、`report_date_final`、`gdp`、`first_industry`、`second_industry_final`、`third_industry_final`，共 50 行。
- 要做的三件事：① 金额形如 `2478.76亿元`，去掉「亿元」再转成数字；② 地区别名归一，例如「首都地区 / 首都北京 / 国家首都（北京）」都要写成「北京市」；③ 日期统一成 `YYYY-MM-DD`。
- 输出 6 列、50 行，顺序按文档里的记录顺序（`order_sensitive=True`，评测器逐行比）。

**智能体实际怎么走**（11 轮、132 秒）：

- 第 2–5 轮先摸清地区别名和金额单位（第 2 轮返回 38 行、第 3 轮返回 50 行），再动手写查询。
- 第 6、8 轮两次改 solver；第 9 轮跑通；第 10 轮抽了 5 行核对。

### task_103 · FAIL（relation）：23 条一条不差，排序键选错

**题目**：For the 2021 batch shown in the video, which companies announced A-share additional issuance proposals, and what were their stated purposes? Return each company's abbreviated name and corresponding issuance purpose in archive order.

**正解怎么解**：

- 数据在 `context/db/sub_db.sqlite` 的 `A股增发` 表（**真表**，51 行，字段是中文的「预案公布日期」「增发目的」）。
- 视频里说得很明确：**批次归档键是「预案公布日期」**，系统按这个字段的**年度**分批，2021 批次就是该字段属于 2021 年的记录。
- 2021 年共 23 条，输出「中文名称缩写 + 增发目的」两列。
- 关键细节：gold 的**行序 = 表里的「序号」**（也就是数据装载顺序），不是按日期排。我把 gold 的 23 个公司名对回表里，日期是乱序的，序号是严格 1、5、10、15、17……递增。

**智能体实际怎么走**（7 轮、130 秒）：

- 第 2–4 轮确认了 2021 年有 23 条，还专门排除了「发行日期起始日」这个干扰字段（视频说它是「参考字段、非归档键」）。
- 第 5 轮写 SQL：`WHERE YEAR(预案公布日期)=2021 ORDER BY 预案公布日期, 序号`。
- 第 6 轮跑通，第 7 轮收尾。

**绕远路 / 卡在哪**：

- 它把视频里的「归档键」既当成了**过滤条件**（对），又当成了**排序键**（错）。
- 行集完全正确：23 条一条不差，两列内容也都对。但 `order_sensitive=True` 的题是逐行比对的，第一行 gold 是「兔宝宝」、它是「金信诺」，直接判 0。
- 它没有意识到：「归档顺序」在数据里对应的就是原始序号，而不是日期。

### task_129 · FAIL（row_count）：两张表长得太像，它选错了那张

**题目**：在已给出注册地信息的样本公司中，统计未流通A股股数超过2亿的股本结构变动记录数，并按注册省份分组

**正解怎么解**：

- 这题是混合来源：注册地不在数据库里，而在 `context/doc/lc_stockarchives.md`（叙述型文档，422 行，**没有表格**）——50 家公司各一段，段落里同时给了**A 股代码（6 位数字）**和注册省份。
- 股本数据在 `context/db/sub_db.sqlite` 的 `lc_sharestru`（**真表**，股本结构变动，5450 行）：拿 A 股代码连它的 `SecuCode`，筛 `NonListedShares > 2 亿股`，再按省份分组计数。
- 结果：江苏 7、广东 6、北京 5、山东 4 —— 4 个省、22 条记录，与 gold 完全一致。
- 这篇文档里还有一个陷阱：每段都写了一个「公司编码 / CompanyCode」，但它和数据库里的 `CompanyCode` 对不上（文档里是 207411、1166 这种，库里是 44、45 这种），是干扰项；**能连上的是 A 股代码**。

**智能体实际怎么走**（45 轮、937 秒、590 万输入 token，全批最贵）：

- 前 10 轮在找表、读文档结构；它把文档解析得**完全正确**（50 家公司的省份和 A 股代码都拿到了，还拿简称去和 `lc_coconcept` 对了一遍）。
- 之后它锁定了一张表：`lc_sharesfloatingschedule`（**限售股票解禁时间表**，268 行），用其中的 `NonMarketableAShares > 20000 万股`（等价于 2 亿股）。
- 后面 30 多轮都在这套口径上微调、重跑。

**绕远路 / 卡在哪**：

- 它把「股本结构变动」这张表认成了「限售股票解禁时间表」。两张表都有「未流通 / 非流通 A 股」这类字段，名字和结构都很像，但一张 5450 行、一张 268 行，覆盖的记录完全不同。
- 我用它的口径（限售解禁表 + `NonMarketableAShares > 20000` 万股 + 同一套省份映射）重算，**精确复现出它的结果**：上海 3、天津 3、山东 2、河北 2、北京 1，共 11 条——说明它的连接、解析、阈值逻辑都对，唯一的错就是「选了哪张表」。
- 45 轮里有 30 多轮在这套错误口径上打转，是典型的「方向错了，越努力越远」。它还触发过一次「单次输出 token 超限」的自动重试。

### task_168 · PASS：多做了一步恒等式验算

**题目**：Please list the reserve assets amounts displayed for the available records in the balance sheet of other deposit-taking corporations, following the record order shown in the document.

**正解怎么解**：

- 答案在 `context/doc/其他存款性公司资产负债表.pdf`（PDF，**不是表格**）：抽成表后列名是 `reserve_assets_total`（储备资产）、`reserve_deposits_final`（准备金存款）、`vault_cash_final`（库存现金），共 30 行。
- 要取的是 `reserve_assets_total` 这一列，30 行、纯数字、按文档记录顺序输出。

**智能体实际怎么走**（7 轮、62 秒）：

- 第 1 轮看表结构；第 2–4 轮做了件很关键的事：验证「储备资产」是不是等于「准备金存款 + 库存现金」，用恒等式确认自己没有选错列（30 条记录里误差只有个位数，例如 record 46 是 5,915,910 对 5,915,920）；第 5 轮写；第 6 轮跑通。

### task_182 · FAIL（column_count）：12 只基金算对了，多带一列

**题目**：For the funds that have archive notes, which ones are in the top 10 positions by monthly benchmark growth rate? Include every fund tied at the tenth-position cutoff, and give the investment objective stated in the archive notes.

**正解怎么解**：

- 混合来源：基金档案在 `context/doc/mf_fundarchives.md`（叙述型文档），抽成表后的简称列是 `trade_abbr`、投资目标是 `investment_objective`；月度基准增长率在 `context/db/sub_db.sqlite` 的 `mf_benchmarkgrowthrate`（**真表**，列 `MonthlyBenchGR`）。
- 按 `MonthlyBenchGR` 降序排名，取前 10 名；并列第 10 名的全部保留——这道题的并列很夸张，第 8 名那组有 5 个 0，一直覆盖到第 12 名，所以最终是 12 只。
- 输出 2 列：基金简称（抽取表里的 `trade_abbr`，gold 里叫 `SecuAbbr`）+ 投资目标（`investment_objective`）。

**智能体实际怎么走**（10 轮、218 秒）：

- 第 2–6 轮反复算并列：它先按「排名 ≤ 10」算，发现只有 8 只；再按「值 ≥ 第 10 名的值」算，得到 12 只——这一步它算对了。
- 第 7 轮写 solver，第 8 轮跑通，第 9 轮又回头检查列。

**绕远路 / 卡在哪**：

- 输出成了 3 列：`full_name`（全称）+ `MonthlyBenchGR`（增长率）+ `investment_objective`。
- 多出来的「增长率」是它自己算排名时的中间结果，题面并没有要；名称列也用了全称（gold 要简称）。
- 第 9 轮它自己问过一句「输出列是不是该不一样」，但没有改。12 只基金本身与 gold 完全对得上。

### task_196 · FAIL（relation）：47 只基金全对，名称列取错

> * 题目也没说该不该是全称啊。

**题目**：Among funds with a recorded initial subscription minimum, which funds have the lowest required amount? Return all ties.

**正解怎么解**：

- 数据在 `context/db/sub_db.sqlite` 的 `公募基金概况`（**真表**，1079 行），关键列是「最低认购金额下限(元)」和「证券简称」。
- 取最小值那一档，并列的一共有 47 只基金。
- 输出 1 列：`证券简称`（表里的 `SecuAbbr` 字段，例如「泰达效率」）。

**智能体实际怎么走**（9 轮、74 秒）：

- 第 2–3 轮确认最低档是 1.0 元、并列 47 只；第 5 轮写；第 6 轮跑失败（exit 1）；第 7 轮改；第 8 轮跑通。

**绕远路 / 卡在哪**：

- 47 只基金本身一只不差，问题只出在名称列：它取了「基金中文名称」（泰达宏利效率优选混合型证券投资基金(LOF)），gold 要「证券简称」（泰达效率）。
- 我把它输出的 47 个全称按表映射回简称，结果与 gold **逐行完全一致**。也就是说这题的 0 分，纯粹是「选了哪一列名字」。

### task_200 · FAIL（relation）：9 家公司全对，名称列取错

> * 题目也没说该不该是全称啊。

**题目**：List the companies with a free float ratio of 100%.

**正解怎么解**：

- 数据在 `context/db/sub_db.sqlite` 的 `lc_freefloat`（**真表**，3119 行），关键列 `AdjFreeFloatRatio`（自由流通比例）。
- `WHERE AdjFreeFloatRatio = 100`，按公司去重（同一家公司有多个变更日期，会重复命中），得到 9 家。
- 输出 1 列：`ChiNameAbbr`（公司简称，例如「浙江富润」）。

**智能体实际怎么走**（8 轮、112 秒）：

- 第 2–5 轮比较了三个候选口径：`lc_freefloat.AdjFreeFloatRatio`、`lc_sharestru` 的流通比例、`qt_monthdata` 的 `FloatShare/TotalShare`。它最后选对了 `AdjFreeFloatRatio`，这一步是它比 v0.1 强的地方。

**绕远路 / 卡在哪**：

- 输出用了 `ChiName`（全称，例如「北京数码视讯科技股份有限公司」），并且按全称排序。
- 把它的 9 个全称映射回简称后，集合与 gold **完全相同**（亚泰集团、力源信息、天娱数科、寿仙谷、恒宝股份、数码视讯、江南高纤、浙大网新、浙江富润）。
- 所以它和 196 是同一个病：**内容全对，名字列选错**。

### task_208 · FAIL（column_count）：定位到了唯一记录，却只回了 ID

**题目**：Please list the available records that provide values for China’s wholesale and retail trade industry and the catering industry. Thank you!

**正解怎么解**：

- 答案在 `context/doc/社会消费品零售总额.md`（叙述型文档，164 行，**没有表格**）：抽成表后列名是 `wholesale_retail_sales`（批发零售贸易业）和 `catering_sales`（餐饮业），共 30 行。
- 同时披露这两个值的记录只有 1 条（record 47）。
- 输出 2 列：2110420 和 337370 这两个数值。

**智能体实际怎么走**（7 轮、70 秒）：

- 第 2–3 轮就定位到了唯一合格记录（`rows_returned=1/1` 两次）；第 4 轮写；第 5 轮跑；第 6 轮重读 solver 自检。

**绕远路 / 卡在哪**：

- 它把英文题面里的「list the records」理解成「把记录的编号列出来」，于是只输出一列 `record_id = 47`。
- 第 6 轮它自己犹豫过：「是不是该把值也给出？」（轨迹原文：*Let me consider whether the grader might expect the values too*），但最后没改。
- 题面确实歧义：`records` 既可以指「记录行」，也可以指「记录里的数据项」。gold 选了后者。

### task_257 · FAIL（relation）：机构分布全对，名单来自错误的 PDF 抽取

**题目**：嗨，能展示一下哪些基金获得过奖项吗，并列一下是谁颁发的

**正解怎么解**：

- 答案在 `context/doc/mf_awards.pdf`（PDF）：抽成 `mf_awards` 表后，列名是 `fund_name`（基金）、`rating_agency`（颁奖机构）、`awardee_type`（获奖对象：基金产品/基金经理/基金公司）。
- 筛出「获奖对象是基金产品」的记录，共 17 条；输出「基金名 + 颁奖机构」两列。
- gold 的机构分布：证券时报 7、中国证券报 6、上海证券报社 4。

**智能体实际怎么走**（9 轮、79 秒）：

- 第 2 轮看到抽取表里有 31 条获奖记录；第 4 轮筛出 17 条基金获奖；第 6–7 轮写；第 8 轮跑通。

**绕远路 / 卡在哪**：

- 数量和机构分布完全对（7/6/4），但 17 条基金名单与 gold 对不上——它用的是 `doc_prepare` 从这份 PDF 里抽出来的 31 行表，**抽取阶段就已经错行/漏行**。
- 这类错在轨迹里的特征是：数量对、名单不对。solver 再怎么改 SQL 也救不回来，要修的是「PDF → 表」这一步。
- 这也是本批唯一一道「失败原因不在 solver」的题。

### task_259 · FAIL（relation）：12962 行全对，名称列取错

**题目**：这批基金净值表现记录里，各基金简称对应的设立以来回报率分别是多少？

**正解怎么解**：

- 数据在 `context/csv/mf_netvalueperformancehis.csv`（**真 CSV**，12962 行 × 25 列），要的两列是 `SecuAbbr`（基金简称）和 `RRSinceStart`（设立以来回报率）。
- 12962 行全量输出，不排序、不去重。

**智能体实际怎么走**（12 轮、97 秒）：

- 第 3 轮它专门去看了 `mf_fundarchives` 的字段（那里也有名称列）；第 4–5 轮比较两个名称列；第 6–9 轮写。

**绕远路 / 卡在哪**：

- 它取了 `ChiNameAbbr`（国都多策略混合），gold 要 `SecuAbbr`（国都多策略）。
- 我把它的名称列按表映射回 `SecuAbbr` 后，12962 行与 gold **逐行一致**，回报率数值也全部相等。
- 一个字段之差，12962 行全部作废。这题最能说明「名称列」这批错误的代价。

### task_279 · PASS：区分了「持仓行数」和「债券种类数」

**题目**：我想了解一下数据情况。持仓债券种类最多的基金和经理

**正解怎么解**：

- 数据在 `context/db/sub_db.sqlite` 的 `mf_bondportifoliodetail`（**真表**，债券持仓明细，2893 行）；基金经理在 `context/json/mf_fundmanagernew.json`。
- 关键：统计的是「不同债券代码的个数」`COUNT(DISTINCT BondCode)`，不是持仓明细的行数——同一只债券可能分多笔记录。
- 取种类数最多的基金，再查它的基金经理：博时可转债ETF / 邓欣雨。

**智能体实际怎么走**（15 轮、784 秒，全批最「用功」的一题）：

- 第 1–4 轮找表；第 5 轮一次大表扫描花了 323 秒；
- 第 6–9 轮反复区分「行数」和「种类数」，并核对基金经理字段；
- 第 10、12 轮写；第 13 轮跑通；第 14 轮又验了一遍。

### task_300 · FAIL（row_count）：一只基金的值被抽成空，它按阈值过滤时丢掉了

**题目**：根据视频中系统配置的本日基准增长率准入线，筛选满足条件的基金，并按本日基准增长率由高到低列出基金简称。

**正解怎么解**：

- 答案在 `context/doc/mf_benchmarkgrowthrate.md`（叙述型文档，362 段，**没有表格**）：每段先说「记录 7 是融通巨潮A/B、代码 161607」，紧接着说「本日增长 2.0%、本周 -1.0%…」。抽成表后列名是 `dailybenchgr`（本日基准增长率）、`secu_abbr`（基金简称），共 50 行。
- 视频里配的准入线是「> 0.00%」（智能体在注释里抄下了边界样本：+0.0012% 入选、-0.0008% 不入选，这部分它读对了）。
- 按 `dailybenchgr` 降序输出 `secu_abbr` 一列，gold 50 行。

**智能体实际怎么走**（8 轮、531 秒）：

- 第 1–5 轮找表、试阈值；第 5 轮跑出 49 行；第 6 轮做了一次 335 秒的超长编辑（把 SQL 和口径分析一起写进 solver）；第 7 轮跑通。

**绕远路 / 卡在哪**：

- 抽取表里 `dailybenchgr` 有 49 个数值、1 个空串——空的那个是「华宝港股通A」。
- 它的过滤条件是 `TRY_CAST(NULLIF(TRIM(REPLACE(dailybenchgr,'%','')), '') AS DOUBLE) > 0`：空串先变 NULL，NULL 不满足 `> 0`，这一行就被丢了。
- 它还在注释里专门写了：「华宝港股通A 的 dailybenchgr 为空字符串 → 转换 NULL → 不满足 >0，排除（视频边界预览中的 NaN% 行同口径）」——它**看见了**空值，但把它当成「本来就不该入选」。
- gold 里这只基金是有的，而且排在第 38 行（不是末尾），说明它的真实增长率是个中低值，只是抽取阶段没抽出来。**这题的锅主要在抽取，不在 SQL**；agent 只是没有对「空值行」做兜底。

### task_322 · FAIL（column_count）：331 行数值全对，少一列名称

**题目**：哥，看下LOF基金本周以来基金基准增长率情况

**正解怎么解**：

- 数据在 `context/json/mf_benchmarkgrowthrate.json`（**真 JSON**），本周口径的字段是 `BenchGRForThisWeek`（不是 `WeeklyBenchGR`，两者含义不同）。
- 筛出 LOF 类型的基金，共 331 只。
- 输出 2 列：`SecuAbbr` + `BenchGRForThisWeek`。

**智能体实际怎么走**（10 轮、120 秒）：

- 第 2–6 轮确认 LOF 范围（331 只）和字段选择（它专门比较了 `BenchGRForThisWeek` 和 `WeeklyBenchGR`，选对了）；第 7 轮写；第 8 轮跑；第 9 轮又看了一眼。

**绕远路 / 卡在哪**：

- 只输出了一列数值，没有基金简称。
- 331 行的数值与顺序与 gold 逐行相等，只差名称列。
- 它自己权衡过「要不要带标识」，理由是「331 行只有 10 个不同的值，单列几乎无法区分」——这个理由恰恰说明应该带名称，但它最后选了不带。

### task_328 · PASS：先框批次，再看空值

**题目**：按视频里那个纵向分析批次的口径，找出其中国外净资产和国内信贷都给出明确数值的记录，按记录截止日期列出来。

**正解怎么解**：

- 答案在 `context/doc/ed_chinamoneyandbanking.md`（叙述型文档）：抽成表后列名是 `netabroadassets_final`、`domesticloans_final`。
- 视频给的是一个时间批次：1994–1995 年前后的 4 条记录。
- 条件不是「两列都非空」，而是「先在这个批次里，再看这两列有值」——结果正好 4 行，输出日期 + 两个数值。

**智能体实际怎么走**（8 轮、119 秒）：

- 第 2–5 轮试批次范围和空值判断（第 5 轮得到 4 行）；第 6 轮写；第 7 轮跑通。

### task_378 · FAIL（relation）：90 条申报记录只来自 1 家公司

**题目**：According to the industry sector scope defined in the video, how many companies in that sector have submitted A-share IPO declaration filings?

**正解怎么解**：

- 视频里的行业范围是金融服务下的**银行业**。
- 数据在 `context/json/A股发行申报企业信息.json`（**真 JSON**，3115 条记录，字段是中文的「所属行业/领域」「公司中文名称」）。银行业有 **90 条申报记录**，但都来自**同 1 家公司**（红塔证券）。
- 题面问的是「多少家**公司**」，所以要按公司去重：`COUNT(DISTINCT 公司中文名称)` = 1。

**智能体实际怎么走**（11 轮、162 秒）：

- 第 2–6 轮在申报表、行业表之间找「行业范围」；第 7、9 轮写；第 10 轮跑通。

**绕远路 / 卡在哪**：

- 它数的是「申报记录数」= 90，不是「公司数」。
- 最后一轮它明确纠结过这一点（轨迹原文：*let me revisit the "companies vs filings" decision one final time*），然后还是选了 filings。
- 这题的差距只有「去重」两个字，但题面用了 `companies` 和 `filings` 两个词，确实容易读成「申报了几次」。

### task_380 · FAIL（row_count）：它比 gold 读得更细

**题目**：Find all non-Chinese fund managers.

**正解怎么解**：

- 数据在 `context/db/sub_db.sqlite` 的 `mf_personalinfo`（**真表**，593 人），有一个 `Nationality`（国籍）字段，还有一个 `Background`（个人简介）文本字段。
- 全表 593 人：589 人填「中国」，3 人该字段为空，1 人填「美国」（吴向军）。
- 按这个字段筛，答案就是 1 人：吴向军。

**智能体实际怎么走**（11 轮、67 秒）：

- 第 2–8 轮在人员表里反复找「国籍 / 出生地 / 简介」类字段；第 9 轮写；第 10 轮跑通。

**绕远路 / 卡在哪**：

- 它输出了 4 个人：吴向军 + 何如 + 范冰 + 郑有为。
- 我查了这 3 个人：`Nationality` 字段是空的，但 `Background`（个人简介）里写着「加拿大籍」「新加坡籍」「马来西亚籍」。
- 也就是说，**它把简介里的国籍也读出来了，比 gold 认的结构化字段更细**。gold 只认 `Nationality` 列，所以只算 1 人。
- 这不是 SQL 写错，而是「用哪个字段代表国籍」的口径分歧；从「谁更对」的角度看，很难说它错。

### task_382 · FAIL（column_count）：答案对，多带一列

**题目**：嘿，计算出哪种基金运作方式对应的日回报率均值最大

**正解怎么解**：

- 两种真表配合：`context/db/sub_db.sqlite` 的 `mf_fundarchives.Type`（运作方式：ETF / LOF / 契约型封闭式 / 开放式）+ `context/csv/mf_netvalueperformancehis.csv` 的日回报率。
- 按运作方式分组算均值，取最大的那一组：ETF。
- 只输出 1 列：`Type`。

**智能体实际怎么走**（6 轮、50 秒，全批最快）：

- 第 2–3 轮确认 4 种运作方式和各自均值；第 4 轮写；第 5 轮跑通。

**绕远路 / 卡在哪**：

- 它输出成 2 列：`ETF / 1.5653`。
- 答案本身对（第一列就是 ETF），但题面只问「哪种」，多带的均值列让列数从 1 变 2，直接判失败。

### task_389 · FAIL（type_normalization）：50 行数值全对，格式全错

**题目**：In the balance sheet data of other depository corporations, according to the screening threshold defined in the video, list the end dates along with the corresponding claims on government and claims on central bank amounts for all qualifying records, ordered by time. If the central-bank claim amount is not disclosed for a qualifying record, leave that amount blank.

**正解怎么解**：

- 答案在 `context/doc/ed_otherdepositorycorpbs.md`（英文叙述型文档，594 段，**没有表格**）：抽成表后列名是 `enddate`、`claims_on_government`、`claims_on_central_bank`、`totalassets`。注意 `enddate` 抽出来就是英文短语（`close of the second quarter of 2005`），不是日期。
- 视频里配了一条「总资产严格大于某阈值」的规则；抽取出来的 50 行**全部满足**（总资产在 3,453 万～34,706 万之间），所以这一步没有筛掉任何行。
- 输出 3 列：`EndDate`（标准日期时间）、`ClaimsOnGovernment`、`ClaimsOnCentralBank`，按时间升序，缺失留空。

**智能体实际怎么走**（11 轮、290 秒）：

- 第 2–7 轮反复核阈值（正好 50 行）和 8 个空值位置；第 8 轮写；第 9 轮跑通；第 10 轮又抽查 12 行。

**绕远路 / 卡在哪**：

- 50 行的数值**全部正确**，8 个空值位置也**完全正确**（按 0 起算的第 35、36、37、39、40、41、42、43 行）。
- 但日期是抽取表里的英文原文：`close of the second quarter of 2005`、`September 30th, 2005`；金额保留了千分位 `1,723,780`。
- 评测器要把第一列按日期时间解析、后两列按数字解析，全部失败 → 0 分。这是本批「最冤」的一题。

### task_391 · PASS：列集和 gold 对齐了

**题目**：Show the latest record in the balance sheet of other deposit-taking companies where the total assets exceed 50 million, and list the specific amounts of total assets, total liabilities, net foreign assets, and foreign liabilities.

**正解怎么解**：

- 数据在 `context/db/sub_db.sqlite` 的 `其他存款性公司资产负债表`（**真表**，219 行）。
- 两个条件叠加：先按日期取最新（2022-02-28），再确认这条的总资产确实过 5000 万。
- 输出 5 列：截止日期、总资产、总负债、国外净资产、国外负债。

**智能体实际怎么走**（6 轮、119 秒）：

- 第 1 轮看 schema；第 2–3 轮分别验证「最新」和阈值；第 4 轮写；第 5 轮跑通。

### task_402 · FAIL（type_normalization）：口径全对，日期和百分号没洗

**题目**：Among the 2021 stockholding records, which companies have a disclosed trust-company holding proportion? List the company abbreviation, reporting date, and proportion value from highest to lowest.

**正解怎么解**：

- 答案在 `context/doc/lc_stockholdingst.md`（叙述型文档，340 行，**没有表格**）：抽成表后列名是 `snapshot_date_final`（报告日期）、`trust_companies_hold_prop`（信托公司持股比例）、`fund_abbr`（公司简称）。注意日期抽出来是中文数字（`二零二一年九月三十日`）。
- 视频里给的口径：批次 = 报告日期（`snapshot_date_final`）的年份为 2021；指标 = `trust_companies_hold_prop`；排序 DESC、Top-N 10、输出公司简称。
- 2021 年只有 2 条记录，其中只有海亮股份披露了该字段（丰元股份为空）。
- 输出 1 行 3 列：海亮股份 / 2021-09-30 / 2.3388。

**智能体实际怎么走**（18 轮、414 秒，全批最长之一）：

- 第 2–7 轮核对视频配置；第 8 轮写；第 9 轮跑通；
- 第 10–16 轮它开始反复怀疑题目：「2021 年只有 1 条，是不是我批次搞错了？」于是又去查 2020、2022 年的数据；
- 第 17 轮再跑一次，第 18 轮收尾。

**绕远路 / 卡在哪**：

- 它的口径其实**全对**，1 行 3 列的内容也对；
- 但输出的是抽取表里的原样：日期「二零二一年九月三十日」，比例「2.3388%」。
- 评测器按 `date` 和 `number` 解析，两列都失败 → 0 分。
- 讽刺的是：18 轮里它花了 8 轮怀疑题目，却没有花 1 轮检查输出格式。
