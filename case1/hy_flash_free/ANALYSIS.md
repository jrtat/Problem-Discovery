# 60 题逐题分析 · hy4-flash-free（免费）

- 官方 **task_accuracy = 32/60 = 0.5333**
- 冠军部分分口径（run_compare_to_gt）：0.6628 / 0.6689
- 产出预测 60/60（missing_prediction 0 个）
- 总轮数 560；输入 token 20,209,558；输出 token 314,922
- 单题墙钟中位数 701s

## 失败类型分布

| error_code | 数量 | 含义 |
|---|---|---|
| (pass) | 32 |  |
| relation_mismatch | 14 | 行列都对，值/口径不对 |
| row_count_mismatch | 6 | 行数不符（过滤/去重/LIMIT） |
| column_count_mismatch | 6 | 列数不符（多带或少带列） |
| type_normalization_failed | 2 | 按类型解析失败（单位/日期格式） |

其中 **16/28 个失败题形状（行列数）完全正确**，只是值/口径对不上。

## relation_mismatch（14 题）

### 1. task_103 — 内容错：行数一致但选出的公司/增发目的与视频口径不同
- **问题**：For the 2021 batch shown in the video, which companies announced A-share additional issuance proposals, and what were their stated purposes? Return each company's abbreviated name and corres
- **期望列**：中文名称缩写(text), 增发目的(text)｜order_sensitive=True
- **形状**：gold 23×2 → pred 23×2
- **gold 前 2 行**：`兔宝宝 / 用于公司偿还银行贷款和补充流动资金 ; 亚星化学 / 用于补充流动资金`
- **pred 前 2 行**：`金信诺 / 用于信丰金信诺安泰诺高新技术有限公司年产168万平方米多层线路板(… ; 康跃科技 / 用于总部运营中心及信息化建设等`

### 2. task_123 — 算错：超 100 亿配售记录数 4 → 2（金额阈值口径或去重错）
- **问题**：请问发生过募集金额超过100亿的股票配售记录吗？总共有几次
- **期望列**：配售记录数量(number)｜order_sensitive=False
- **形状**：gold 1×1 → pred 1×1
- **gold 前 2 行**：`4`
- **pred 前 2 行**：`2`

### 3. task_182 — 口径错：要基金简称(SecuAbbr)，模型给了全称+完整投资目标
- **问题**：For the funds that have archive notes, which ones are in the top 10 positions by monthly benchmark growth rate? Include every fund tied at the tenth-position cutoff, and give the investment 
- **期望列**：SecuAbbr(text), InvestTarget(text)｜order_sensitive=False
- **形状**：gold 12×2 → pred 12×2
- **gold 前 2 行**：`招商富时中国A / 追求对标的指数的有效跟踪，力争年跟踪误差不超过4%。 ; 浦银沪港深 / 力争将日均跟踪偏离度绝对值控制在0.4%以内，年跟踪误差控制在5%…`
- **pred 前 2 行**：`招商富时中国A-H50指数型证券投资基金(LOF)A类 / 追求对标的指数的有效跟踪 ; 浦银安盛中证锐联沪港深基本面100指数证券投资基金(LOF) / 力争将日均跟踪偏离度绝对值控制在0.4%以内，年跟踪误差控制在5%…`

### 4. task_196 — 口径错：要证券简称，模型给了基金中文全称（最长名字）
- **问题**：Among funds with a recorded initial subscription minimum, which funds have the lowest required amount? Return all ties.
- **期望列**：证券简称(text)｜order_sensitive=False
- **形状**：gold 47×1 → pred 47×1
- **gold 前 2 行**：`泰达效率 ; 大成恒生中小A`
- **pred 前 2 行**：`南方瑞合三年定期开放混合型发起式证券投资基金(LOF) ; 中欧汇选一年封闭运作混合型基金中基金(FOF-LOF)A类`

### 5. task_257 — 选错数据：17 行全部是不同的基金/颁奖机构（奖项口径没对上）
- **问题**：嗨，能展示一下哪些基金获得过奖项吗，并列一下是谁颁发的
- **期望列**：Fund(text), AppraisalOrg(text)｜order_sensitive=False
- **形状**：gold 17×2 → pred 17×2
- **gold 前 2 行**：`天治中国制造2025 / 证券时报 ; 工银瑞信文体产业股票 / 证券时报`
- **pred 前 2 行**：`大成景安短融债券基金 / 证券时报 ; 信达澳银新能源产业股票基金 / 证券时报`

### 6. task_259 — 口径错：12962 行行数完全一致，但「基金简称」列取成了全称列
- **问题**：这批基金净值表现记录里，各基金简称对应的设立以来回报率分别是多少？
- **期望列**：SecuAbbr(text), RRSinceStart(number/percentage_points)｜order_sensitive=False
- **形状**：gold 12962×2 → pred 12962×2
- **gold 前 2 行**：`国都多策略 / 89.2512 ; 国都量化 / -21.070000000000004`
- **pred 前 2 行**：`国都多策略混合 / 89.2512 ; 国都量化精选混合 / -21.070000000000004`

### 7. task_279 — 算错：持仓债券种类最多的基金/经理选错
- **问题**：我想了解一下数据情况。持仓债券种类最多的基金和经理
- **期望列**：SecuAbbr(text), Manager(text)｜order_sensitive=False
- **形状**：gold 1×2 → pred 1×2
- **gold 前 2 行**：`博时可转债ETF / 邓欣雨`
- **pred 前 2 行**：`工银四季 / 何秀红`

### 8. task_285 — 算错：成交额超 1 亿元的交易日数 42 → 0（金额单位或阈值错）
- **问题**：统计一下科思股份有多少个交易日成交总金额超1亿元
- **期望列**：交易日数量(number)｜order_sensitive=False
- **形状**：gold 1×1 → pred 1×1
- **gold 前 2 行**：`42`
- **pred 前 2 行**：`0`

### 9. task_362 — 口径错：要 SecuAbbr 简称，模型给了 ChiName 全称
- **问题**：找下三年基金基准增长幅度为正的基金
- **期望列**：SecuAbbr(text)｜order_sensitive=False
- **形状**：gold 306×1 → pred 306×1
- **gold 前 2 行**：`博时主题 ; 南方积配`
- **pred 前 2 行**：`融通巨潮100指数证券投资基金(LOF)A/B类 ; 银华内需精选混合型证券投资基金(LOF)`

### 10. task_371 — 口径错：同 task_259 的英文版，简称列仍取成全称
- **问题**：Engineer Li is comparing funds. For each fund in the available net-value performance records, list the fund abbreviation and its return since inception.
- **期望列**：SecuAbbr(text), RRSinceStart(number/percentage_points)｜order_sensitive=False
- **形状**：gold 12962×2 → pred 12962×2
- **gold 前 2 行**：`国都多策略 / 89.2512 ; 国都量化 / -21.070000000000004`
- **pred 前 2 行**：`国都多策略混合 / 89.2512 ; 国都量化精选混合 / -21.070000000000004`

### 11. task_378 — 算错：视频定义的行业范围内 IPO 申报公司数 1 → 90（视频口径没采用）
- **问题**：According to the industry sector scope defined in the video, how many companies in that sector have submitted A-share IPO declaration filings?
- **期望列**：Company Count(number)｜order_sensitive=False
- **形状**：gold 1×1 → pred 1×1
- **gold 前 2 行**：`1`
- **pred 前 2 行**：`90`

### 12. task_402 — 单位量级错：百分数 2.3388 被写成小数 0.023388（差 100 倍）
- **问题**：Among the 2021 stockholding records, which companies have a disclosed trust-company holding proportion? List the company abbreviation, reporting date, and proportion value from highest to lo
- **期望列**：ChiNameAbbr(text), EndDate(date), TrustCompaniesHoldPropA_percent(number/percentage_points)｜order_sensitive=False
- **形状**：gold 1×3 → pred 1×3
- **gold 前 2 行**：`海亮股份 / 2021-09-30 / 2.3388`
- **pred 前 2 行**：`海亮股份 / 2021-09-30 / 0.023388`

### 13. task_409 — 算错：ICU 入出科日历天数差 3 → 7（含/不含端点算错）
- **问题**：For patient 008-186's first ICU stay, how many calendar days apart are the ICU admission date and ICU discharge date?
- **期望列**：icu_stay_calendar_day_difference(number)｜order_sensitive=False
- **形状**：gold 1×1 → pred 1×1
- **gold 前 2 行**：`3`
- **pred 前 2 行**：`7`

### 14. task_58 — 行序/行映射错：前 2 行与 gold 一致，第 17 行起地区对不上
- **问题**：请按资料中的记录顺序，列出各地区、各报告期披露的地区生产总值（GDP）及第一、第二、第三产业增加值，单位为亿元；直接采用各项披露值，缺失项留空。地区使用完整行政区名称，报告期统一为 YYYY-MM-DD。
- **期望列**：Province(text), EndDate(date), GDP（亿元）(number), PrimaryIndustryGDP（亿元）(number), SecondIndustryGDP（亿元）(number), ThirdIndustryGDP（亿元）(number)｜order_sensitive=True
- **形状**：gold 50×6 → pred 50×6
- **gold 前 2 行**：`北京市 / 2000-12-31 / 2478.76 ; 海南省 / 2000-12-31 / 518.48`
- **pred 前 2 行**：`北京市 / 2000-12-31 / 2478.76 ; 海南省 / 2000-12-31 / 518.48`

## row_count_mismatch（6 题）

### 1. task_129 — 分组边界错：按省分组统计，gold 4 省 / 模型 5 省
- **问题**：在已给出注册地信息的样本公司中，统计未流通A股股数超过2亿的股本结构变动记录数，并按注册省份分组
- **期望列**：注册省份(text), 股本结构变动记录数(number)｜order_sensitive=False
- **形状**：gold 4×2 → pred 5×2
- **gold 前 2 行**：`北京市 / 5 ; 山东省 / 4`
- **pred 前 2 行**：`上海市 / 3 ; 天津市 / 3`

### 2. task_300 — 需读视频阈值：gold 50 只 / 模型 49 只
- **问题**：根据视频中系统配置的本日基准增长率准入线，筛选满足条件的基金，并按本日基准增长率由高到低列出基金简称。
- **期望列**：SecuAbbr(text)｜order_sensitive=True
- **形状**：gold 50×1 → pred 49×1
- **gold 前 2 行**：`招商国证食品ETF ; 广发医疗A`
- **pred 前 2 行**：`招商国证食品ETF ; 广发医疗A`

### 3. task_328 — 过滤过严：要求两列都非空，gold 4 行 / 模型 0 行
- **问题**：按视频里那个纵向分析批次的口径，找出其中国外净资产和国内信贷都给出明确数值的记录，按记录截止日期列出来。
- **期望列**：EndDate(datetime), NetAbroadAssets(number), DomesticLoans(number)｜order_sensitive=False
- **形状**：gold 4×3 → pred 0×3
- **gold 前 2 行**：`1994-12-31 00:00:00 / 506400.0 / 4124380.0 ; 1995-06-30 00:00:00 / 503290.0 / 4604080.0`
- **pred 前 2 行**：``

### 4. task_337 — 去重判定错：出现次数>1 的简称 gold 1 个 / 模型 4 个
- **问题**：Siri, in the A-share seasoned new-issue records here, which stock abbreviations appear more than once?
- **期望列**：ChiNameAbbr(text)｜order_sensitive=False
- **形状**：gold 1×1 → pred 4×1
- **gold 前 2 行**：`华联综超`
- **pred 前 2 行**：`国网英大 ; 长源东谷`

### 5. task_380 — 判定错：非中国籍基金经理 gold 1 人 / 模型 4 人
- **问题**：Find all non-Chinese fund managers.
- **期望列**：ChineseName(text)｜order_sensitive=False
- **形状**：gold 1×1 → pred 4×1
- **gold 前 2 行**：`吴向军`
- **pred 前 2 行**：`郑有为 ; 吴向军`

### 6. task_389 — 需读视频阈值：gold 50 行 / 模型 107 行
- **问题**：In the balance sheet data of other depository corporations, according to the screening threshold defined in the video, list the end dates along with the corresponding claims on government an
- **期望列**：EndDate(datetime), ClaimsOnGovernment(number), ClaimsOnCentralBank(number)｜order_sensitive=True
- **形状**：gold 50×3 → pred 107×3
- **gold 前 2 行**：`2005-06-30 00:00:00 / 1723780 / 1914570 ; 2005-09-30 00:00:00 / 1848500 / 2138030`
- **pred 前 2 行**：`2013-04-30 / 1531273.3988 /  ; 2013-05-31 / 1531273.3988 / `

## column_count_mismatch（6 题）

### 1. task_200 — 多带列：只要 ChiNameAbbr，多输出 ChiName 全称
- **问题**：List the companies with a free float ratio of 100%.
- **期望列**：ChiNameAbbr(text)｜order_sensitive=False
- **形状**：gold 9×1 → pred 9×2
- **gold 前 2 行**：`浙江富润 ; 江南高纤`
- **pred 前 2 行**：`浙江富润 / 浙江富润数字科技股份有限公司 ; 浙大网新 / 浙大网新科技股份有限公司`

### 2. task_208 — 理解错：要两个行业数值，只回了 record_id
- **问题**：Please list the available records that provide values for China’s wholesale and retail trade industry and the catering industry. Thank you!
- **期望列**：批发零售贸易业(number), 餐饮业(number)｜order_sensitive=False
- **形状**：gold 1×2 → pred 1×1
- **gold 前 2 行**：`2110420.0 / 337370.0`
- **pred 前 2 行**：`47`

### 3. task_322 — 少带列：要 SecuAbbr + 增长率，只回增长率一列
- **问题**：哥，看下LOF基金本周以来基金基准增长率情况
- **期望列**：SecuAbbr(text), BenchGRForThisWeek(number/percentage_points)｜order_sensitive=False
- **形状**：gold 331×2 → pred 331×1
- **gold 前 2 行**：`博时主题 / -1.0 ; 南方积配 / -1.0`
- **pred 前 2 行**：`-1.0 ; -1.0`

### 4. task_329 — 多带列：只要每日最大摄入量，多回 intake_date
- **问题**：I would like to know the daily maximum amount of enteral formula volume/bolus amt (ml) that patient 033-22108 has received during their current hospital encounter?
- **期望列**：Daily Maximum Enteral Formula Volume (mL)(number)｜order_sensitive=False
- **形状**：gold 1×1 → pred 1×2
- **gold 前 2 行**：`60`
- **pred 前 2 行**：`2105-12-30 / 60.0`

### 5. task_382 — 多带列：只问运作方式，多回日均回报率
- **问题**：嘿，计算出哪种基金运作方式对应的日回报率均值最大
- **期望列**：Type(text)｜order_sensitive=False
- **形状**：gold 1×1 → pred 1×2
- **gold 前 2 行**：`ETF`
- **pred 前 2 行**：`ETF / 1.5653`

### 6. task_391 — 列集合错：漏截止日期，多塞国外负债
- **问题**：Show the latest record in the balance sheet of other deposit-taking companies where the total assets exceed 50 million, and list the specific amounts of total assets, total liabilities, net 
- **期望列**：截止日期(datetime), 总资产(number), 总负债(number), 国外净资产(number), 国外负债(number)｜order_sensitive=False
- **形状**：gold 1×5 → pred 1×4
- **gold 前 2 行**：`2022-02-28 00:00:00 / 350308189.0 / 350308189.0`
- **pred 前 2 行**：`350308189.0 / 350308189.0 / 7696198.0`

## type_normalization_failed（2 题）

### 1. task_168 — 单位后缀：数字后加「元」→ 归一化失败
- **问题**：Please list the reserve assets amounts displayed for the available records in the balance sheet of other deposit-taking corporations, following the record order shown in the document.
- **期望列**：储备资产(number)｜order_sensitive=True
- **形状**：gold 30×1 → pred 30×1
- **gold 前 2 行**：`1473950 ; 1678320`
- **pred 前 2 行**：`1,473,950元 ; 1,678,320元`

### 2. task_35 — 日期格式：「2004年1月31日」非 ISO → 失败
- **问题**：根据文档，中国金融机构人民币信贷收支表中 2004 年已披露的单位存款/企业存款和财政性存款记录分别是多少？请按期末日期升序列出，金额单位为人民币元。
- **期望列**：EndDate(date), 单位存款/企业存款(number), 财政性存款(number)｜order_sensitive=True
- **形状**：gold 3×3 → pred 3×3
- **gold 前 2 行**：`2004-01-31 / 7015331.0 / 598893.0 ; 2004-04-30 / 7587331.0 / 722349.0`
- **pred 前 2 行**：`2004年1月31日 / 7,015,331.0 / 598,893.0 ; 2004年4月30日 / 7,587,331.0 / 722,349.0`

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