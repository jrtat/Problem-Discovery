# 60 题逐题分析 · deepseek-v4.1-flash（开源权重，付费档）

- 官方 **task_accuracy = 29/60 = 0.4833**
- 产出预测 60/60（missing_prediction 7 个）
- 总轮数 262；输入 token 7,505,315；输出 token 118,865
- 单题墙钟中位数 1613s

## 失败类型分布

| error_code | 数量 | 含义 |
|---|---|---|
| (pass) | 29 |  |
| column_count_mismatch | 9 | 列数不符（多带或少带列） |
| missing_prediction | 7 |  |
| relation_mismatch | 7 | 行列都对，值/口径不对 |
| row_count_mismatch | 4 | 行数不符（过滤/去重/LIMIT） |
| type_normalization_failed | 4 | 按类型解析失败（单位/日期格式） |

其中 **11/31 个失败题形状（行列数）完全正确**，只是值/口径对不上。

## missing_prediction（7 题）

### 1. task_102 — 未产出预测：agent 多次 attempt 失败，fallback solver 也没写出
- **问题**：根据视频中展示的公募基金奖项记录，共有多少家不同的基金公司曾获得过奖项？
- **期望列**：不同获奖基金公司数(number)｜order_sensitive=False
- **形状**：gold 1×1 → pred 无输出

### 2. task_111 — 未产出预测：doc_prepare 单步耗时 8442s，最终 attempt 失败
- **问题**：在当前资料中，哪些基金既能确定基金类别，又满足视频绩效看板所定义的设立以来年化回报准入线？请按基金类别统计数量。
- **期望列**：基金类别(text), 基金数量(number)｜order_sensitive=False
- **形状**：gold 1×2 → pred 无输出

### 3. task_23 — 未产出预测：agent 多次 attempt 失败
- **问题**：According to the rights issue review dashboard shown in the video, in which years did the featured retail company conduct share placements, and what was the raised amount for each year?
- **期望列**：配股年度(number), 募集资金总额(元)(number)｜order_sensitive=False
- **形状**：gold 2×2 → pred 无输出

### 4. task_24 — 未产出预测：agent 多次 attempt 失败
- **问题**：根据视频中展示的评奖看板所定义的基金公司持续回报评选口径，统计该奖项的历年获奖记录总数。
- **期望列**：历年获奖记录总数(number)｜order_sensitive=False
- **形状**：gold 1×1 → pred 无输出

### 5. task_279 — 未产出预测：agent 多次 attempt 失败
- **问题**：我想了解一下数据情况。持仓债券种类最多的基金和经理
- **期望列**：SecuAbbr(text), Manager(text)｜order_sensitive=False
- **形状**：gold 1×2 → pred 无输出

### 6. task_300 — 未产出预测：agent 多次 attempt 失败
- **问题**：根据视频中系统配置的本日基准增长率准入线，筛选满足条件的基金，并按本日基准增长率由高到低列出基金简称。
- **期望列**：SecuAbbr(text)｜order_sensitive=True
- **形状**：gold 50×1 → pred 无输出

### 7. task_312 — 未产出预测：agent 多次 attempt 失败
- **问题**：根据视频中货币当局资产负债表系统展示的总资产准入阈值，查询满足该准入条件的所有记录的外汇金额、货币黄金金额和其他国外资产。
- **期望列**：Forex(number), MoneyAndGold(number), OtherForeignAssets(number)｜order_sensitive=False
- **形状**：gold 242×3 → pred 无输出

## relation_mismatch（7 题）

### 1. task_103 — 内容错：行数 23 一致，但选出的公司/增发目的与视频口径不同（与上一轮同样的错）
- **问题**：For the 2021 batch shown in the video, which companies announced A-share additional issuance proposals, and what were their stated purposes? Return each company's abbreviated name and corres
- **期望列**：中文名称缩写(text), 增发目的(text)｜order_sensitive=True
- **形状**：gold 23×2 → pred 23×2
- **gold 前 2 行**：`兔宝宝 / 用于公司偿还银行贷款和补充流动资金 ; 亚星化学 / 用于补充流动资金`
- **pred 前 2 行**：`金信诺 / 用于信丰金信诺安泰诺高新技术有限公司年产168万平方米多层线路板(… ; 康跃科技 / 用于总部运营中心及信息化建设等`

### 2. task_166 — 算错：QDII 管理规模超 200 亿的基金经理数 3 → 22（阈值/单位口径错）
- **问题**：How many fund managers have a QDII management scale exceeding RMB 20 billion?
- **期望列**：Fund Manager Count(number)｜order_sensitive=False
- **形状**：gold 1×1 → pred 1×1
- **gold 前 2 行**：`3`
- **pred 前 2 行**：`22`

### 3. task_196 — 口径错：要证券简称，模型给了基金中文全称（与上一轮同样的错）
- **问题**：Among funds with a recorded initial subscription minimum, which funds have the lowest required amount? Return all ties.
- **期望列**：证券简称(text)｜order_sensitive=False
- **形状**：gold 47×1 → pred 47×1
- **gold 前 2 行**：`泰达效率 ; 大成恒生中小A`
- **pred 前 2 行**：`泰达宏利效率优选混合型证券投资基金(LOF) ; 大成恒生综合中小型股指数证券投资基金(QDII-LOF)A类`

### 4. task_257 — 选错数据：选出的基金/颁奖机构与 gold 不同（奖项口径没对上）
- **问题**：嗨，能展示一下哪些基金获得过奖项吗，并列一下是谁颁发的
- **期望列**：Fund(text), AppraisalOrg(text)｜order_sensitive=False
- **形状**：gold 17×2 → pred 17×2
- **gold 前 2 行**：`天治中国制造2025 / 证券时报 ; 工银瑞信文体产业股票 / 证券时报`
- **pred 前 2 行**：`天治中国制造2025 / 证券时报 ; 景顺长城鼎益混合（LOF） / 中国证券报`

### 5. task_259 — 口径错：12962 行行数完全一致，但「基金简称」列取成全称
- **问题**：这批基金净值表现记录里，各基金简称对应的设立以来回报率分别是多少？
- **期望列**：SecuAbbr(text), RRSinceStart(number/percentage_points)｜order_sensitive=False
- **形状**：gold 12962×2 → pred 12962×2
- **gold 前 2 行**：`国都多策略 / 89.2512 ; 国都量化 / -21.070000000000004`
- **pred 前 2 行**：`国都多策略混合 / 89.2512 ; 国都量化精选混合 / -21.070000000000004`

### 6. task_378 — 算错：视频定义的行业范围内 IPO 申报公司数 1 → 90（视频口径没采用）
- **问题**：According to the industry sector scope defined in the video, how many companies in that sector have submitted A-share IPO declaration filings?
- **期望列**：Company Count(number)｜order_sensitive=False
- **形状**：gold 1×1 → pred 1×1
- **gold 前 2 行**：`1`
- **pred 前 2 行**：`90`

### 7. task_58 — 行序/行映射错：中段地区错位（与上一轮同样的错）；数值格式不是问题
- **问题**：请按资料中的记录顺序，列出各地区、各报告期披露的地区生产总值（GDP）及第一、第二、第三产业增加值，单位为亿元；直接采用各项披露值，缺失项留空。地区使用完整行政区名称，报告期统一为 YYYY-MM-DD。
- **期望列**：Province(text), EndDate(date), GDP（亿元）(number), PrimaryIndustryGDP（亿元）(number), SecondIndustryGDP（亿元）(number), ThirdIndustryGDP（亿元）(number)｜order_sensitive=True
- **形状**：gold 50×6 → pred 50×6
- **gold 前 2 行**：`北京市 / 2000-12-31 / 2478.76 ; 海南省 / 2000-12-31 / 518.48`
- **pred 前 2 行**：`北京市 / 2000-12-31 / 2478.76 ; 海南省 / 2000-12-31 / 518.48`

## row_count_mismatch（4 题）

### 1. task_129 — 分组边界错：按省分组 gold 4 省 / 模型 5 省
- **问题**：在已给出注册地信息的样本公司中，统计未流通A股股数超过2亿的股本结构变动记录数，并按注册省份分组
- **期望列**：注册省份(text), 股本结构变动记录数(number)｜order_sensitive=False
- **形状**：gold 4×2 → pred 5×2
- **gold 前 2 行**：`北京市 / 5 ; 山东省 / 4`
- **pred 前 2 行**：`上海市 / 3 ; 北京市 / 1`

### 2. task_18 — 行数不符：gold 3 行 / 模型 4 行
- **问题**：请按资料中的记录顺序，列出有十年累计回报率记录的基金简称及十年累计回报率（%）。
- **期望列**：基金简称(text), 十年累计回报率(%)(number/percentage_points)｜order_sensitive=True
- **形状**：gold 3×2 → pred 4×2
- **gold 前 2 行**：`交银稳健A / 166.097944 ; 广发行业A / 216.829262`
- **pred 前 2 行**：`交银稳健A / 166.097944 ; 广发行业A / 216.829262`

### 3. task_380 — 行数不符：非中国籍基金经理 gold 1 人 / 模型 4 人
- **问题**：Find all non-Chinese fund managers.
- **期望列**：ChineseName(text)｜order_sensitive=False
- **形状**：gold 1×1 → pred 4×1
- **gold 前 2 行**：`吴向军`
- **pred 前 2 行**：`吴向军 ; 何如`

### 4. task_398 — 行数不符：gold 18 行 / 模型 13 行（漏记录）
- **问题**：According to the circulating-share float threshold and grouping depth configured in the video, how many company records meet that threshold, grouped by second-level industry? List each secon
- **期望列**：Second-Level Industry(text), Record Count(number)｜order_sensitive=False
- **形状**：gold 18×2 → pred 13×2
- **gold 前 2 行**：`专用设备制造业 / 5 ; 互联网和相关服务 / 1`
- **pred 前 2 行**：`计算机、通信和其他电子设备制造业 / 7 ; 软件和信息技术服务业 / 4`

## column_count_mismatch（9 题）

### 1. task_133 — 多带列：gold 1 列，模型给了 2 列
- **问题**：What is the full term for screening for diphtheria?
- **期望列**：LONG_TITLE(text)｜order_sensitive=False
- **形状**：gold 1×1 → pred 1×2
- **gold 前 2 行**：`screening examination for diphthe…`
- **pred 前 2 行**：`screening examination for diphthe… / v743`

### 2. task_182 — 多带列：gold 2 列，模型给了 3 列
- **问题**：For the funds that have archive notes, which ones are in the top 10 positions by monthly benchmark growth rate? Include every fund tied at the tenth-position cutoff, and give the investment 
- **期望列**：SecuAbbr(text), InvestTarget(text)｜order_sensitive=False
- **形状**：gold 12×2 → pred 12×3
- **gold 前 2 行**：`招商富时中国A / 追求对标的指数的有效跟踪，力争年跟踪误差不超过4%。 ; 浦银沪港深 / 力争将日均跟踪偏离度绝对值控制在0.4%以内，年跟踪误差控制在5%…`
- **pred 前 2 行**：`招商富时中国A-H50指数型证券投资基金(LOF)A类 / 13.0 / 追求对标的指数的有效跟踪 ; 华宝中证银行交易型开放式指数证券投资基金 / 5.0 / 追求跟踪偏离度和跟踪误差的最小化`

### 3. task_200 — 多带列：只要 ChiNameAbbr，多输出 ChiName 全称
- **问题**：List the companies with a free float ratio of 100%.
- **期望列**：ChiNameAbbr(text)｜order_sensitive=False
- **形状**：gold 9×1 → pred 9×2
- **gold 前 2 行**：`浙江富润 ; 江南高纤`
- **pred 前 2 行**：`亚泰集团 / 吉林亚泰(集团)股份有限公司 ; 力源信息 / 武汉力源信息技术股份有限公司`

### 4. task_208 — 少带列：要两个行业数值，只回了 1 列
- **问题**：Please list the available records that provide values for China’s wholesale and retail trade industry and the catering industry. Thank you!
- **期望列**：批发零售贸易业(number), 餐饮业(number)｜order_sensitive=False
- **形状**：gold 1×2 → pred 1×1
- **gold 前 2 行**：`2110420.0 / 337370.0`
- **pred 前 2 行**：`47`

### 5. task_322 — 少带列：要 SecuAbbr + 增长率，只回增长率一列
- **问题**：哥，看下LOF基金本周以来基金基准增长率情况
- **期望列**：SecuAbbr(text), BenchGRForThisWeek(number/percentage_points)｜order_sensitive=False
- **形状**：gold 331×2 → pred 331×1
- **gold 前 2 行**：`博时主题 / -1.0 ; 南方积配 / -1.0`
- **pred 前 2 行**：`-1.0 ; -1.0`

### 6. task_328 — 列数不符：gold 3 列 / 模型 2 列
- **问题**：按视频里那个纵向分析批次的口径，找出其中国外净资产和国内信贷都给出明确数值的记录，按记录截止日期列出来。
- **期望列**：EndDate(datetime), NetAbroadAssets(number), DomesticLoans(number)｜order_sensitive=False
- **形状**：gold 4×3 → pred 4×2
- **gold 前 2 行**：`1994-12-31 00:00:00 / 506400.0 / 4124380.0 ; 1995-06-30 00:00:00 / 503290.0 / 4604080.0`
- **pred 前 2 行**：`506400.0 / 4124380.0 ; 503290.0 / 4604080.0`

### 7. task_382 — 多带列：只问运作方式，多回一列数值
- **问题**：嘿，计算出哪种基金运作方式对应的日回报率均值最大
- **期望列**：Type(text)｜order_sensitive=False
- **形状**：gold 1×1 → pred 1×2
- **gold 前 2 行**：`ETF`
- **pred 前 2 行**：`ETF / 1.5653`

### 8. task_391 — 列集合错：漏列且多列
- **问题**：Show the latest record in the balance sheet of other deposit-taking companies where the total assets exceed 50 million, and list the specific amounts of total assets, total liabilities, net 
- **期望列**：截止日期(datetime), 总资产(number), 总负债(number), 国外净资产(number), 国外负债(number)｜order_sensitive=False
- **形状**：gold 1×5 → pred 1×4
- **gold 前 2 行**：`2022-02-28 00:00:00 / 350308189.0 / 350308189.0`
- **pred 前 2 行**：`350308189.0 / 350308189.0 / 7696198.0`

### 9. task_48 — 多带列：gold 1 列，模型给了 3 列
- **问题**：According to the cohort stratification boundary and report scope configuration shown in the video, what are the most frequently performed procedures for patients in the senior cohort that fa
- **期望列**：SHORT_TITLE(text)｜order_sensitive=False
- **形状**：gold 3×1 → pred 3×3
- **gold 前 2 行**：`venous cath nec ; insert endotracheal tube`
- **pred 前 2 行**：`3893 / venous cath nec / 181 ; 9604 / insert endotracheal tube / 126`

## type_normalization_failed（4 题）

### 1. task_168 — 单位后缀：数字后加「元」→ 归一化失败（与上一轮同样的错）
- **问题**：Please list the reserve assets amounts displayed for the available records in the balance sheet of other deposit-taking corporations, following the record order shown in the document.
- **期望列**：储备资产(number)｜order_sensitive=True
- **形状**：gold 30×1 → pred 30×1
- **gold 前 2 行**：`1473950 ; 1678320`
- **pred 前 2 行**：`1,473,950元 ; 1,678,320元`

### 2. task_35 — 日期格式：「2004年1月31日」非 ISO → 失败（与上一轮同样的错）
- **问题**：根据文档，中国金融机构人民币信贷收支表中 2004 年已披露的单位存款/企业存款和财政性存款记录分别是多少？请按期末日期升序列出，金额单位为人民币元。
- **期望列**：EndDate(date), 单位存款/企业存款(number), 财政性存款(number)｜order_sensitive=True
- **形状**：gold 3×3 → pred 3×3
- **gold 前 2 行**：`2004-01-31 / 7015331.0 / 598893.0 ; 2004-04-30 / 7587331.0 / 722349.0`
- **pred 前 2 行**：`2004年1月31日 / 7015331.0 / 598893.0 ; 2004年4月30日 / 7587331.0 / 722349.0`

### 3. task_389 — 内容全对但日期写成英文描述：'close of the second quarter of 2005' / 'September 30th, 2005' → 类型归一化失败（写成 ISO 就 PASS）
- **问题**：In the balance sheet data of other depository corporations, according to the screening threshold defined in the video, list the end dates along with the corresponding claims on government an
- **期望列**：EndDate(datetime), ClaimsOnGovernment(number), ClaimsOnCentralBank(number)｜order_sensitive=True
- **形状**：gold 50×3 → pred 50×3
- **gold 前 2 行**：`2005-06-30 00:00:00 / 1723780 / 1914570 ; 2005-09-30 00:00:00 / 1848500 / 2138030`
- **pred 前 2 行**：`close of the second quarter of 20… / 1,723,780 / 1,914,570 ; September 30th, 2005 / 1,848,500 / 2,138,030`

### 4. task_402 — 数值全对但日期写成中文数字：'二零二一年九月三十日' → 类型归一化失败（写成 2021-09-30 就 PASS）
- **问题**：Among the 2021 stockholding records, which companies have a disclosed trust-company holding proportion? List the company abbreviation, reporting date, and proportion value from highest to lo
- **期望列**：ChiNameAbbr(text), EndDate(date), TrustCompaniesHoldPropA_percent(number/percentage_points)｜order_sensitive=False
- **形状**：gold 1×3 → pred 1×3
- **gold 前 2 行**：`海亮股份 / 2021-09-30 / 2.3388`
- **pred 前 2 行**：`海亮股份 / 二零二一年九月三十日 / 2.3388%`

## evaluator 容忍度实测

| 写法 | 结果 | 结论 |
|---|---|---|
| 数字加千分位 `1,473,950` | **PASS** | 千分位容错 |
| 数字保留两位 `1473950.00` | **PASS** | 小数位容错 |
| 数值带百分号 `-1.0%` | **PASS** | allow_percent_sign 时容错 |
| 列顺序颠倒 | **PASS** | 列顺序不计 |
| 表头改名 | **PASS** | 表头文字不计 |
| 日期 `YYYY-MM-DD 00:00:00` | **PASS** | 带时间戳也可以 |
| 日期 `YYYY/MM/DD` | **FAIL** | 只认 ISO |
| 日期 `2004年1月31日` | **FAIL** | 中文日期不行 |
| 数字加单位 `1473950元` | **FAIL** | 单位后缀不行 |
| 百分数写成小数 `0.023388` | **FAIL** | 量级差 100 倍 |

> 实测脚本：`_deploy/micro_test.py`（把 gold 改写成各种写法再跑官方 evaluator）。