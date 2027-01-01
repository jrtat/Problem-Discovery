## 错因汇总

### 错因1：单位问题

细分：

1. csv中有单独一列存单位，同一类数据（比如营业额）的不同行单位可能不同（万/百万/千万）：这个错误出现次数较多。

2. 答案未换算（输出概率时，输出的是0-1之间的数）：这个仅出现一次。

智能体如何改正：

1. 增加规则，让智能体在每次查询数值类的列时，显式地判断是否有单位列，如果有，一并取出。

2. 这个不好改，我把题目拿去单独问智能体，如果是你，你是会回答0-1之间的数还是会回答0-100之间的数，他说是前者。

### 错因2：同义字段/口径未合并

细分：

1. 指标在库中存在多个 targetName 别名，基线只取其中1个或少数组合，导致有效样本远小于应有规模。

举例：

1. 某题中指标字段合并同义名如下：
  - 研发投入：研发投入占比 / 研发投入比例 / 研发费用占比 / 研发支出占比（合并后 424 家有值）
  - 营收同比：营业收入同比增减幅 / 营收同比增减幅 / 营业收入同比变化率 / 营收同比变动幅度（合并后 429 家有值）

智能体如何改正：

1. 我让智能体对着错题问，你能不能找到一组同义词，使之合并后符合标准答案的口径，一般都能找到，说明只是智能体没有意识到需要进行合并（如果能显式地提醒智能体，就能解决这类问题）

### 错因3：关键实体/范围识别错误

细分：

1. 范围识别错误：这类题目需要智能体筛选出一组数据，然后用许多公式来算出一个指标，若干个文件中存在含义相似的列，但一般只有找到某个特定的文件中的对应列，算出来的值才和正确答案对的上，找错或者漏找一些文件，就会导致拿错数据进而算错。

2. 实体识别错误：这题和错因2很像但不一样，错因2是没把该合并的合并，而这类错误指的是单纯找错了列名。

举例：

1. 某道题错因如下
  - 某题需要先用 `policy_release_status.csv` 界定医药相关地方政策范围，再在 `policy_resource.csv` 中按标题条件识别地方生物医药“发展/促进”政策，得到政策省份集合。
  - 而实际基线直接在 `policy_resource.csv` 按标题找“生物医药+发展/促进”，得到10条政策/8省（TC#9-10,17），未先用 `policy_release_status.csv` 做医药行业范围约束。

2. 某道题错因如下
  - 在 regional_industry_status.csv 中，有现成的“研发投入占比均值”、“研发投入占比中位数”，模型选用了他们（但这是错的）。
  - 但实际是应该在 regional_industry_status.csv 中找每个省的“研发投入总额合计 ÷ 营业收入合计”。
  - 公式本身在“internal_metrics.csv”（基线执行时读过，并都出来了）。

智能体如何改正：

1. 这个确实不太清楚，题目没有明确智能体应该从哪个文件中获知信息，智能体只能读由自然语言写成的题目，接着读文件的表头，来判断该不该读一个文件。

2. 这类错不算是典型错误，只是表中恰好有名称与需要找的指标相似的列名（也不算是列名，是Targetname，类似列名），似乎也就1~2题，不太确定应该怎么改正。

### 错因4：题目约束理解偏差

细分：

1. 没有读懂自然语义暗示：题目的限制没有直白地给出，而是暗含在句子中（这种很少，但很恶心）。

2. 题目要求过于复杂：没有看懂较为复杂的自然语言要求，或因为要求复杂，越算越乱导致超时。

举例：

1. 某道题错因如下（task 013）
  - 只看下面这句，所有省都满足（因为单是国家政策就不知 3 个）“To identify such "policy-heavy, low-return" provinces, the institution planned to analyze separately those provinces with a relatively large number of policies (including national-level policies, totaling 3 or more)”
  - 而答案则是先筛选掉了所有没有单独省内政策的省，这只能从“it found that although some provinces had issued many support policies, the profitability of enterprises within their jurisdictions was not ideal. ”这句来解释。

2. 举例来说，某错题题目中的“已发布专门涉及建材行业绿色转型内容的省级碳达峰或节能减排专项实施方案的省份”，可拆成
  - 去哪找：要判断“内容专门涉及…”，只有 policy_resource.csv 有 title/content 全文；policy_release_status.csv 只是统计数。
  - “非金属矿物制品业/建材行业”相关：先在 policy_resource.csv 里筛 industry 含“非金属矿物制品业”的政策（把政策先圈到这个行业语境里）。
  - “省级…”：province 有值、地方政策（不是中央层面泛发）。
  - “碳达峰或节能减排专项实施方案”：标题/内容命中“碳达峰/节能减排”，且是“实施方案/工作方案”这类专项文件（不是普通通知/意见泛提一下）。
  - “专门涉及建材行业绿色转型内容”：正文要有建材行业实质内容（建材/水泥/玻璃/陶瓷/非金属矿物等），而且是绿色转型语境下的针对性内容；不能只因为综合方案里顺带出现一个“建材”词就算。
  - gold 的 7 条/6 省就是这样从 30 条非金属矿物制品业地方政策里再收窄出来的。

智能体如何改正：

1. 完全没思路，好在这类题少。

2. 也没有思路，推导过程可以让智能体看着答案分析得来，但纯靠看题目不保证能分析出来。

### 错因5：其他

代码可执行，但实现的不是题目定义的筛选范围、聚合层级或公式       
- 超时未收敛（无答案）：长时间试探/重算，1200s 内未产出最终答案

## 错例

### task_007_comprehensive_decision_hard_hard001

#### 题目

In 2022, a strategic consulting firm was commissioned by a provincial government to quantitatively rank the comprehensive attractiveness of pharmaceutical manufacturing across provinces, in order to identify priority target regions for attracting leading enterprises. The company designed a four-dimensional weighted scoring system: four original indicators—enterprise agglomeration level (weight 30%), R&D expenditure as a share of revenue (weight 30%), regional policy coverage intensity (weight 20%), and R&D human resource penetration rate (weight 20%)—were normalized (min-max) and then weighted to produce a composite score. Among these, agglomeration level is measured by the proportion of enterprises in each province to the national total in pharmaceutical manufacturing; policy intensity is measured by the ratio of relevant policy items in each province to the total number of relevant policies nationwide; and human resource penetration rate is the total number of R&D personnel in each province divided by total employees. What is the specific composite score value of the province with the highest weighted composite score after normalization across provinces?

输出要求：The answer should be a numerical value with 2 decimal places. Output only the number, without units or text. If relevant data cannot be found, please answer "No relevant data found"

#### 正确执行流程（from LLM）

1. 在 `regional_industry_status.csv` 筛医药制造业省级记录，按省提取企业总数、研发支出总额、营业收入总额、研发人员总数、从业人员总数。
2. 在 `national_industry_status.csv` 取全国医药制造业企业总数（449）。
3. 在 `policy_release_status.csv` 筛医药制造业相关政策，按省计数得到全国政策总数（80）及各省政策数。
4. 计算四项原始指标：集聚度=省企业数/449；R&D比重=省研发支出总额/省营业收入总额；政策强度=省政策数/80；人力渗透率=省研发人员总数/省从业人员总数；保留四项齐全省份（16个）。
5. 对4项指标在16省内 min-max 归一化后按 0.3/0.3/0.2/0.2 加权。
6. 取综合得分最高省（上海，0.9160）按要求输出 `0.92`。

#### 基线实际执行流程（from LLM）

- 探查：列目录并读取 enterprise/industry/policy 表头样例（TC#1-10）。
- 选指标：枚举医药制造业 targetName，确认“企业总数”34省；尝试“研发投入占比合计/研发人员占比合计”为空；看到“研发投入占比均值”有16省（上海555.86%、江苏19959.95%等）（TC#11-16）。
- 政策/全国口径：按 `industry==医药制造业 & targetName==政策数量` 计省级政策（上海11等，合计80）；national 确认企业总数449（TC#17-22）。
- 尝试微观口径：曾从 company_operation_* 按公司聚合算R&D强度，但出现 California/England 等异常并放弃（TC#23-26,28-30）。
- 试算多方案：TC#27 同时算出 mean 方案 Top 江苏 0.8003（→0.80）和 median 方案 Top 上海 0.9160（→0.92）；TC#31-33 仍采用 mean 方案，最终排名江苏0.8003第一。
- 最终答案：`0.80`。

#### 错因（from LLM）

- **主因（口径/指标选择错误）**：题目定义 R&D 维度为“研发支出占营业收入比重”（总量比），基线选用预聚合字段 `研发投入占比均值`（异常量级：江苏19959.95%）而非总研发支出/总营业收入。该字段使江苏 R&D 归一化=1.0，直接推高综合分。

#### 分析

在 regional_industry_status.csv 中，有现成的“研发投入占比均值”、“研发投入占比中位数”，模型选用了他们（但这是错的）。

但实际是应该在 regional_industry_status.csv 中找每个省的“研发投入总额合计 ÷ 营业收入合计”。

公式本身在“internal_metrics.csv”（基线执行时读过，并都出来了）。

> 错因3

### task_009_comprehensive_decision_hard_hard003

#### 题目

In 2022, an automotive manufacturing enterprise commissioned a third-party institution to score and rate the industrial supporting capacity of each province before selecting a site for a new plant. The scoring rules are as follows: first, rank provinces in descending order by the number of government policies related to automotive manufacturing, and take the top five provinces by policy count as the candidate pool; then, within the candidate provinces, calculate the industrial supporting composite index, which is a weighted combination of three components—upstream and downstream supply chain density (weight 0.4), local labor reserve (weight 0.3), and government subsidy intensity per enterprise (weight 0.3). Supply chain density is defined as the ratio of total automotive manufacturing enterprises in the province to the national total in the industry; labor reserve is defined as the ratio of total industry employees in the province to the national total in the industry; subsidy intensity is defined as total government rewards and subsidies for automotive manufacturing in the province divided by the number of enterprises in the province (subsidy intensity must be normalized across all provinces before being used in the formula). Among the top five provinces by policy ranking, what is the composite index value of the province with the highest industrial supporting composite index?

输出要求：Answer format: numerical value (4 decimal places). Output only the number, without units or text. If relevant data cannot be found, please answer "No relevant data found"

#### 正确执行流程（from LLM）

1. 在 `policy_release_status.csv` 筛汽车制造业政策，按省计数取前5：广东(10)、上海(7)、湖南(5)、四川(4)、重庆(4)。
2. 在 `regional_industry_status.csv` 取各省企业总数、雇员总数合计、政府奖励资金补贴合计（读取 value 时必须结合 targetUnit 统一换算为同一货币单位）。
3. 在 `national_industry_status.csv` 取全国企业总数230、从业人员3,254,510。
4. 计算密度=省企业数/230、人才储备=省雇员/3,254,510、补贴强度=补贴总额(统一单位)/省企业数。
5. 在全部省份范围内对补贴强度做 min-max 归一化。
6. 计算综合指数=0.4*密度+0.3*人才储备+0.3*归一化补贴强度，在前5中取最高（广东0.3187）。

#### 基线实际执行流程（from LLM）

- 正确完成了政策前5省识别（TC#7）和全国企业/雇员总数读取（230/3,254,510）。
- 从 regional 表取企业总数/雇员/补贴，但 TC#23/25/57/58 只取 value 列，未取/换算 `targetUnit`；仅 TC#55 单独看过广东单位为“万元”但未推广全表。
- 重庆在 regional 表缺雇员/补贴，基线尝试用 company 表补算（TC#28-35,52-56）但不稳妥；核心最高省判断未受此影响。
- 最终按混合单位计算补贴强度 min=10.630531、max=23143.061213，得到广东补贴强度归一化0.950998（应0.4558）、综合指数0.4672。

#### 错因（from LLM）

**主因（单位未归一）**：`政府奖励资金、补贴合计` 的 targetUnit 各省不一致（广东/上海/重庆/辽宁/河南为万元，江苏/北京/山东/安徽/河北/湖北/湖南为千万元，四川/吉林/香港为百万元/十万元等）。基线未统一换算，min/max 和广东归一化值全部失真。

#### 分析

四个省里面，重庆没有“政府奖励资金、补贴合计”这一项，而其他的省的各个条目采用了不同的单位，位于 regional_industry_status.csv 这个文件中的 “targetUnit” 列。

模型没有看到，当成相同的单位算了。

> 错因1

### task_011_comprehensive_decision_hard_hard005

#### 题目

In 2022, for the information transmission, software and information technology services industry, an industry research institute sought to obtain a policy-adjusted comprehensive innovation efficiency indicator by superimposing the incentive effect of local policy support on top of raw innovation efficiency. The calculation logic is as follows: first, exclude from enterprise microdata any samples with missing R&D expenditure or annual domestic invention patent grants; for the remaining valid enterprises, aggregate by province and calculate the ratio of total invention patent grants to total R&D expenditure (converted to 100 million yuan) for each province as the province's raw innovation efficiency benchmark; then use the proportion of policy items in that province out of all information technology policies as the policy support coefficient, and multiply the raw efficiency benchmark by (1 plus the policy support coefficient) to obtain the final policy-adjusted innovation efficiency. Among all provinces with data, what is the specific value of the province with the highest adjusted efficiency?

输出要求：The answer should be a numerical value with 2 decimal places. Output only the number, without units or text. If relevant data cannot be found, please answer "No relevant data found"

#### 正确执行流程（from LLM）

1. 在 `policy_release_status.csv` 筛信息传输、软件和信息技术服务业政策记录，按省统计政策条目数并得到全国总数206。
2. 在 `company_profile.csv` 筛 IT 行业企业，取 bmCode/省份。
3. 在 `company_operation_status.csv` 按 bmCode 提取研发支出与年国内发明专利授权数。
4. 剔除任一缺失样本，按省汇总研发支出总额（亿元）与发明专利授权总数。
5. 计算原始创新效率=专利授权总数/研发支出总额(亿元)；政策支持系数=省政策数/206；调节后效率=原始效率*(1+系数)。
6. 取最高省（香港特别行政区63.74）。

#### 基线实际执行流程（from LLM）

- 探查字段名：发现R&D/专利字段多种（TC#7-9）；发现“年度国内发明专利授权数”对IT公司无非空记录（TC#19/43）。
- 选用替代字段：`研发投入金额` + `年度中国发明专利授权数`（TC#18,36,40），得到96家同时有值，最终有效企业64家/14省（TC#66-72）。
- 政策数来自 `policy_resource.csv` 计数206（TC#24-25,30,72），而非按gold步骤从 `policy_release_status.csv` 统计。
- 最终最高为上海 raw=18.8921, coeff=0.0728, adj=20.2678（TC#72），输出 `20.27`。

#### 错因（from LLM）

- **主因（同义/近义字段选错+样本崩塌）**：题目要求“研发支出”“年国内发明专利授权数”；基线用“研发投入金额”“年度中国发明专利授权数”替代，且在发现目标字段为空后未继续核对更接近语义/可复现gold的字段组合。有效样本从432家/28省塌缩到64家/14省。
- **次因（范围遗漏）**：香港特别行政区有19家IT企业，但在基线所选字段下全部NaN，导致gold最高省被完全漏算。
- **次因（数据源不一致）**：政策总数来源用 `policy_resource.csv` 而非题目/gold指定的 `policy_release_status.csv`。

#### 分析

我们的基线选择的列是“研发投入金额 + 年度中国发明专利授权数”这个 Targetname 组合。

实际应该是把所有的类似表述进行聚合，才能得到里程碑的数据（ 432家/28省）
- * 5个研发字段：研发投入总额/研发投入金额/研发费用金额/研发支出金额/研发投入
- * 3个专利字段：年度中国发明专利授权数/当年中国发明专利授权数/年度中国发明专利授权量
把同义研发字段和同义“（中国）发明专利授权数”字段都合并了（这样才得到 432家/28省）。
基线真正漏的是“按题意做同义字段合并”，不是只差一个字段名。

政策总数来源用 `policy_resource.csv` 而非gold指定的 `policy_release_status.csv`。

> 错因2

### task_013_comprehensive_decision_hard_hard007

#### 题目 

In 2022, when a research institution was reviewing the implementation effectiveness of provincial industrial policies in the food and beverage industry, it found that although some provinces had issued many support policies, the profitability of enterprises within their jurisdictions was not ideal. To identify such "policy-heavy, low-return" provinces, the institution planned to analyze separately those provinces with a relatively large number of policies (including national-level policies, totaling 3 or more): sum the operating profit amounts of all food and beverage industry enterprises in these provinces and divide by the sum of operating revenue amounts to obtain the comprehensive operating profit margin for each province, then identify the province with the lowest profit margin. What is the profit margin value (as a percentage, rounded to two decimal places) for the province with the lowest comprehensive operating profit margin?

输出要求：The answer should be a percentage value with 2 decimal places. Output only the number, without the % symbol or text. If relevant data cannot be found, please answer "No relevant data found"

#### 正确执行流程（from LLM）

1. 在 `policy_release_status.csv` 筛食品饮料业政策，按省统计本地政策数量；识别国家层面政策数量（4条）并加到各省，得各省合计政策数。
2. 筛选政策总数>=3的省份（9个）。
3. 在 `company_profile.csv` 筛食品饮料业企业取 bmCode/省份（247家）。
4. 在 `company_operation_status.csv` 取营业利润金额与营业收入金额，按 targetUnit 统一换算为元。
5. 按省汇总利润与收入，计算综合营业利润率=Σ利润/Σ收入*100%。
6. 在第2步的9省中取最低者（海南0.59%），输出 `0.59`。

#### 基线实际执行流程（from LLM）

- 政策计数：看到本地省级政策1-2条的10个省；将“部委政策政策数量=3”当作国家层面并声称“所有有FB企业的省份至少有3条国家层面政策，因此都满足>=3门槛”（TC#7,21,28-29）。
- 企业与财务计算：正确汇总了各省营业利润/营收（海南 margin 0.5939% 与gold一致，TC#19/26）；也算出青海 -16.0976%（2家企业）。
- 最终答案把青海纳入比较并输出 `-16.10`。

#### 错因（from LLM）

- **主因（筛选口径错误）**：题目要求“含国家层面政策，合计3项及以上”的省份单独分析；gold口径是本地政策数+4条国家层面政策后筛>=3（9省）。基线把部委3条加给“所有有食品饮料企业的省份”，从而把青海/天津/黑龙江/广西等无本地食品饮料政策记录的省份也纳入。
- **次因（计数偏差）**：国家层面按“部委=3”计，少于gold使用的4条；未用“总数-省级合计”校准。
- **结果传导**：海南计算本身正确（0.5939%），但因青海被错误纳入，最低值变成青海-16.10%。

#### 分析

这道题只看字面题目，基线其实做的没啥问题。

“To identify such "policy-heavy, low-return" provinces, the institution planned to analyze separately those provinces with a relatively large number of policies (including national-level policies, totaling 3 or more)”

只看上面这句，所有省都满足（因为单是国家政策就不知 3 个）。

而答案则是先筛选掉了所有没有单独省内政策的省，这只能从

“it found that although some provinces had issued many support policies, the profitability of enterprises within their jurisdictions was not ideal. ”这句来解释。

> 错因4

### task_016_comprehensive_decision_hard_hard010

#### 题目

In 2022, to quantify the comprehensive competitive strength of the construction industry across regions, an industry association constructed a provincial competitiveness index system. The index is composed of four weighted sub-dimensions: market size share of national total (weight 30%), asset operation efficiency i.e. operating profit to total assets ratio (weight 30%), technology accumulation level i.e. cumulative invention patent grants to number of enterprises in jurisdiction ratio (weight 20%), and talent structure i.e. R&D personnel as share of total employees (weight 20%). The four raw indicators are each min-max normalized across all valid provinces, then weighted and summed to obtain the final index. Only provinces with data records for all four indicators are included in the calculation. Finally, please calculate the index difference between the first-ranked province and the last-ranked province in the competitiveness index ranking (rounded to two decimal places).

输出要求：The answer should be a numeric value with 2 decimal places. Output only the number, without units or text. If relevant data cannot be found, please answer "No relevant data found"

#### 正确执行流程（from LLM）

1. 在 `regional_industry_status.csv` 筛建筑业2022省级记录，按省提取企业总数、营业收入金额合计、营业利润合计、总资产合计、累计中国发明专利授权数合计、研发人员数量合计、雇员总数合计（按 targetUnit 统一单位）。
2. 在 `national_industry_status.csv` 取全国建筑业营业收入金额合计（12,683,425,500,139元）作市场规模分母。
3. 计算四项原始指标（仅四项齐全省份）：市场规模占比=省营收/全国营收；资产运营效率=营业利润/总资产；技术积累=累计发明专利授权数/企业数；人才结构=研发人员/雇员。得16个有效省份。
4. 四项分别 min-max 归一化后按 0.3/0.3/0.2/0.2 加权。
5. 排名首尾相减：北京0.7287 - 辽宁0.0142 = 0.7145，输出 `0.71`。

#### 基线实际执行流程（from LLM）

- 探查并确认16省在利润/资产/专利/研发人员/雇员上有值（TC#1-16,19-23）；营业利润字段名/单位混杂，基线做了多名称回退与单位换算。
- TC#24 用企业总数之和=148与 national 建筑业企业数148核对，并取了全国资产/专利/研发人员/雇员合计，但**未取全国营业收入总额**。
- TC#25-27 将市场规模实现为 `企业总数/148`（企业数占比），其余三项按题意计算；得到北京0.7287、辽宁0.0244、差值0.7042，输出 `0.70`。

#### 错因（from LLM）

- **主因（指标定义映射错误）**：题目“市场规模占全国总量的比重”应为营收占比；基线用企业数占比代理。因4项分别 min-max 归一化，市场规模口径改变了分布，末位省指数从0.0142变为0.0244，差值0.7145变0.7042（四舍五入0.70）。
- 次因：利润字段多别名/多单位回退逻辑脆弱，但本题16省最终取值完整，不是主因。

#### 分析

错在“市场规模”这维的分子/分母都取成了企业数量，没取营业收入。
分子在 regional_industry_status.csv（省级，建筑业）里：
应该取：targetName == "营业收入金额合计"（各省营业收入，按 targetUnit 统一单位后当“市场规模”分子）。这个字段在库里是有的（只是各省单位不统一，有元/万元/千万元/百万元等）。
基线实际取：targetName == "企业总数"（TC#25/26/27 代码里 provinces_data[province]['enterprise_count'] = value，最后算 market_size = enterprise_count / national_ec）。

分母（全国，national_industry_status.csv）也一样：
应该取：targetName == "营业收入金额合计"（全国建筑业营业收入总额，库里是 1,268,343 千万元）。
基线实际取：targetName == "建筑业企业数量"（148）。
所以它把“市场规模占全国总量比重”算成了“企业数占全国企业数比重”。

> 错因3

### task_017_comprehensive_decision_hard_hard011

#### 题目

In 2022, a think tank was commissioned to study the impact of policy intervention on R&D behavior in the communication transmission equipment industry. The research design divides all enterprises with R&D investment ratio data records into two groups: one group from provinces that have appeared in policy release information with "Communication Transmission Equipment" related policy entries ("National" level entries do not count as provinces and are not included in either group); the other group from provinces that have never appeared in the above policy entries. After grouping, calculate the arithmetic mean of R&D investment ratio for each group respectively, then compute the difference between them (policy-covered provinces mean minus non-policy-covered provinces mean). This difference reflects the association between policy coverage and R&D intensity of communication transmission equipment enterprises within the jurisdiction. What is this difference in percentage points?

输出要求：The answer should be a numeric value with 2 decimal places. A positive number indicates policy-covered provinces are higher; a negative number indicates non-policy-covered provinces are higher. Output only the number, without units or text. If relevant data cannot be found, please answer "No relevant data found"

#### 正确执行流程（from LLM）

1. 读 `policy_release_status.csv`，筛通信传输设备相关政策，直接用 `province` 列取唯一省份并排除“全国”。
2. 读 `company_profile.csv` 筛通信传输设备业2022企业（bmCode+province）。
3. 读 `company_operation_status.csv` 关联 bmCode，合并同义“研发投入占比”字段得到有效样本。
4. 按省份是否在政策覆盖集合分组，分别算算术平均值。
5. 计算有政策组均值-无政策组均值，输出 `4.9`。

#### 基线实际执行流程（from LLM）

- 未直接用 `province` 列，而是从 `targetName` 文本中手工解析“地方政策-机构名”映射省份（TC#16/18-20）；TC#23 事后补映射浙江，并把宁夏相关机构归入宁夏，最终覆盖集合含20省（含宁夏/江苏/浙江等不应计入项）。
- 只取 `targetName=="研发投入占比"` 一个字段（TC#12/17/21/23），得到40家（最终用于计算40家）；TC#21 算出30/10家差值0.03，TC#23补省后36/4家差值2.27。
- 未合并“研发投入比例/研发费用占比/研发支出占比”等同义字段。

#### 错因（from LLM）

- **主因（范围识别错误）**：应直接用 `policy_release_status.csv` 的 `province` 列，基线却解析 targetName 文本，导致省份集合错误（漏/错纳）。
- **主因并列（同义字段未合并）**：只取“研发投入占比”使有效样本从117家缩到40家，分组均值严重失真。
- 两者叠加得到2.27，偏离4.9。

#### 分析

policy_release_status.csv 省份识别错：应该直接用 province 列，筛 industry 含“通信传输设备业”后按省去重（排除空/全国）得到 17 个省：上海、云南、北京、四川、安徽、山东、广东、新疆、江西、河南、海南、湖北、湖南、福建、贵州、重庆、陕西。基线没用 province 列，去解析 targetName 文本（“地方政策-机构名...”），结果漏/错纳了省份（它后面还手工补了浙江、把宁夏也算进去了，最后变成 20 个）。

company_operation_status.csv 研发投入占比字段没合并：只取了 targetName=="研发投入占比"，2022 年通信传输设备业只有 40 家。实际上同义字段还有 研发投入比例(31)、研发费用占比(27)、研发支出占比(19)，合并后去重是 117 家有效企业（和 gold 的 117 家一致）。样本缩得太狠，分组均值就歪了。

> 错因3

### task_020_comprehensive_decision_hard_hard014

#### 题目

In 2022, a technology innovation fund evaluated the "R&D-patent conversion" full-chain efficiency of the consumer electronics and electrical industry across provinces, seeking to identify the province with optimal conversion efficiency (only provinces with valid enterprise count >= 3 are included). What is the R&D-patent conversion efficiency value of that province? (R&D-patent conversion efficiency = sum of annual Chinese invention patent grants / sum of annual Chinese invention patent applications × R&D output density; R&D output density = sum of annual Chinese invention patent applications / sum of R&D investment amount (100 million yuan))

输出要求：The answer should be a numeric value with 2 decimal places. Output only the number, without units or text. If relevant data cannot be found, please answer "No relevant data found"

#### 正确执行流程（from LLM）

1. 在 `company_profile.csv` 筛消费电子及电气业2022企业。
2. 在 `company_operation_status.csv` 关联提取三项指标，保留三项均非空企业。
3. 按省分组，仅保留有效企业数>=3的省份。
4. 省内汇总申请/授权/研发投入（亿元）后计算研发产出密度与转化效率。
5. 取最高省（山东47.29）。

#### 基线实际执行流程（from LLM）

- 直接走 `regional_industry_status.csv` 省级合计指标（TC#4-24），查找 `年度中国发明专利授权数合计/申请数合计/研发投入*合计/企业总数`。
- 研发投入字段不统一，基线按优先级回退（金额合计/总额合计/合计/支出金额合计）并手工硬编码10个省（广东、北京、江苏、上海、安徽、四川、浙江、湖南、香港、山东）计算（TC#20-25）。
- 未做企业级profile+operation_status join，未做“三字段均非空”过滤，未做“有效企业数>=3”筛选；也遗漏了河北/河南/辽宁等有数据省份，却纳入香港。
- 结果山东47.156147，输出 `47.16`。

#### 错因（from LLM）

- **主因（聚合层级/约束跳过）**：题目要求企业级有效样本过滤+有效企业数>=3；基线直接用省级合计且硬编码省份集合。
- **次因（字段口径拼装）**：研发投入合计字段名/单位混用，且与企业级有效样本汇总口径不一致，导致山东数值47.16偏离47.29。

#### 分析

也就是答案本来在 company_profile.csv / company_operation_status.csv 但我们的项目找的是regional_industry_status.csv

> 错因3

### task_021_comprehensive_decision_hard_hard015

#### 题目

In 2022, a provincial government evaluated the comprehensive financial health of real estate enterprises to decide which provinces (where the province has an effective enterprise count >= 3) should face strengthened risk supervision for real estate firms. What is the health score of the province with the lowest financial health? (Financial health = Profitability score × 0.4 + Solvency score × 0.3 + Growth capability score × 0.3; Profitability is measured by the average net profit margin of enterprises in that province, where net profit margin = net profit amount / operating revenue amount; Solvency is measured as 1 − the arithmetic mean of enterprises' asset-liability ratio in that province / 100; Growth capability is measured as the median of enterprises' year-over-year change in operating revenue in that province / 100; each indicator is min-max normalized across all valid provinces before being substituted into the formula.)

输出要求：The answer should be a numerical value with 2 decimal places. Output only the number without units or text explanation. If relevant data cannot be found, please answer "No relevant data found"

#### 正确执行流程（from LLM）

1. 从 `company_profile.csv` 筛房地产业2022企业295家。
2. 从 `company_operation_status.csv` 取四类指标并合并同义字段名，统一单位。
3. 保留营收>0且净利润/资产负债率非空记录（295行）；不额外按资产负债率剔除异常值。
4. 按省统计有效企业数，保留>=3的17个有效省份。
5. 计算原始指标：盈利能力=省内净利润率算术平均；偿债能力=1-省内资产负债率算术平均/100；成长能力=省内营收同比变动中位数/100。
6. 在17个有效省份内 min-max 归一化后加权（0.4/0.3/0.3），取最低（北京0.0713）输出 `0.07`。

#### 基线实际执行流程（from LLM）

- 只固定使用 `净利润额/营收金额/资产负债率/营业收入同比增减幅`（TC#6/8/15），双字段（净利润额+营收金额）同时非空仅6家（TC#12/15/40/59），盈利能力可算省份仅5个。
- 将“有效企业数>=3”理解为“有任一指标记录的企业数>=3”（TC#51，14省），再与可算盈利能力省份取交集后仅5省可比。
- 发现北京企业资产负债率80518.87%、上海-57.17%后，将资产负债率过滤为0-100（TC#38/42/46/52/61），改变了样本语义。
- 多次试算（TC#35-62）后选定“单企净利率均值+偿债率0-100过滤+按指标各自可用省份归一化”方案，得到香港最低0.256429，输出 `0.26`。

#### 错因（from LLM）

- **主因（同义字段未合并+样本崩塌）**：净利润/营收同义字段未合并，导致6家可算盈利能力样本，覆盖远低于应有17省。
- **次因（约束理解偏差）**：“有效企业数>=3”与资产负债率异常值处理均偏离题目/gold口径。
- **过程表现**：在错误小样本上反复调参式试算，未回头修正取数字段。

#### 分析

题目要的四类指标（来自 company_operation_status.csv）
- 盈利能力：净利润金额 / 营业收入金额（净利润率）
- 偿债能力：资产负债率
- 成长能力：营业收入同比变动（中位数）
- 范围：company_profile.csv 里 2022 年房地产业企业，省内有效企业数 >= 3 的省参与归一化

基线实际取的（TC#6/8/15）
- 利润只取 净利润额（48家有值）
- 营收只取 营收金额（43家有值）
- 两者同时有的只有 6 家（所以盈利能力几乎没法算）
- 成长只取 营业收入同比增减幅（103家），没合并 营收同比增减幅（64家，合并后167家）
- 负债率取 资产负债率（这一个名字本身是对的）

库里实际同义字段（2022房地产业）
- 净利润类：净利润额 48、净利润金额 110、净利润 50（合并 208 家）
- 营收类：营收金额 43、营业收入金额 117、营业收入 49（合并 209 家；和净利润类同时有 145 家）
- 成长类：营业收入同比增减幅 103、营收同比增减幅 64（合并 167 家）

总的来说，字段名没按题目语义去对（该取“净利润金额/营业收入金额”，却取了“净利润额/营收金额”），也没做同义合并。

> 错因2、错因3

### task_023_comprehensive_decision_hard_hard017

#### 题目

In 2022, in the chemical raw materials and chemical products manufacturing industry covered by the Implementation Plan for "Three Products" in Raw Materials Industry, Hualu Runyuan Technology Co., Ltd. plans to restore profitability through product upgrade and price increases. After implementing the "Three Products" reforms, the company can obtain two types of certain profit improvements: one from process and quality improvement, equal to 1.5% of that year's operating revenue; the other from special support and subsidies. Assuming sales volume is unchanged, price increases have no effect on costs, and the goal is to bring net profit exactly to zero, find the minimum price increase rate required based on the company's 2022 operating data and policy information.

输出要求：Answer format: minimum price increase rate. Four decimal places. Output the number only, no percent sign or text. If relevant data cannot be found, answer "No relevant data found".

#### 正确执行流程（from LLM）

1. 在 `policy_resource.csv` 找到“三品”实施方案，确认专项补贴5,000,000元。
2. 在 `company_profile.csv` 定位华鲁润源（bmCode=100639，行业匹配）。
3. 在 `company_operation_status.csv` 取2022营收/净利润并换算为元：营收664,310,105.79元，净利润-109,823,137.00元。
4. 计算确定性增益=营收*1.5% + 5,000,000 = 9,964,651.59 + 5,000,000 = 14,964,651.59元。
5. 仍需弥补亏损=109,823,137.00 - 14,964,651.59 = 94,858,485.41元。
6. 最低提价率=94,858,485.41/664,310,105.79*100%=14.2792，输出 `14.2792`。

#### 基线实际执行流程（from LLM）

- 成功定位政策（TC#2/4命中三品方案及500万元）与公司（TC#5 bmCode=100639，TC#15取到2022营收/净利润）。
- TC#10 计算：`Price increase rate: 0.14279247686404833`、`Price increase rate (4 decimals): 0.1428`、`Price increase rate percent: 14.2792%`。
- TC#17 再次确认 0.1427924769/0.1428，但最终答案输出 `0.1428`。

#### 错因（from LLM）

- **主因（答案尺度/格式错误）**：数值推导正确（14.2792%），但题目要求“保留4位小数，仅输出数字，不带%或文字”，gold为 `14.2792`；基线却输出小数比例 `0.1428`（差100倍）。属于提交尺度错误，非数据/公式错误。

#### 分析

最后一步输出尺度写错。

> 错因1

### task_373_hypothesis_verification_hard_hard001

#### 题目

作为研发驱动型产业，医药制造业的企业创新投入与收入表现之间的关联一直备受研究者关注，而地方政策环境可能影响这种关联的强弱。请以2022年数据为基础，将医药制造业上市企业按所在省份是否出台了地方生物医药产业发展促进政策(政策名称含生物医药，且含发展或促进)分为两组，分别计算两组企业的研发投入占比与营业收入同比增减幅之间的斯皮尔曼等级相关系数，并报告两个相关系数的差值（有政策省份系数减去无政策省份系数）。

- 输出要求：依次回答出台政策省份的相关系数和未出台政策省份的相关系数及两者差值。相关系数保留4位小数，差值保留2位小数。如["0.2356", "-0.1048", "0.34"]。如果无法找到相关数据，请回答"未查询到相关数据"

#### 正确执行流程（from LLM）

1. 用 `policy_release_status.csv` 界定医药相关地方政策范围。
2. 在 `policy_resource.csv` 中按标题条件识别地方生物医药“发展/促进”政策，得到政策省份集合。
3. 在 `company_profile.csv` 筛2022医药制造业企业。
4. 在 `company_operation_status.csv` 提取两项指标并按 bmCode 合并，保留两指标齐全企业。
5. 按政策省份分组，分别计算 Spearman 相关系数并求差值（有政策-无政策）。

#### 基线实际执行流程（from LLM）

- 直接在 `policy_resource.csv` 按标题找“生物医药+发展/促进”，得到10条政策/8省（TC#9-10,17），未先用 `policy_release_status.csv` 做医药行业范围约束。
- 取2022医药制造业企业473家（TC#7-8），从 operation_status 提取两指标后仅271家匹配到至少一项、70家两项齐全（有政策34/无政策36，TC#11-13,25）。
- TC#14 scipy缺失后手写 Spearman；TC#18 发现极端值（康盛安健：研发投入占比6339.07、营收增减幅23523.81），TC#22 试算剔除后变化明显但最终保留。
- 最终输出 `["0.0396","-0.2591","0.30"]`。

#### 错因（from LLM）

- **主因（样本覆盖不足）**：最终仅70家齐全样本（34/36），远低于gold口径417家（200/217），相关系数偏离。
- **次因（筛选链路偏差）**：跳过 `policy_release_status.csv` 的医药政策范围约束，直接全库标题匹配，政策省份集合与gold口径不一致。
- 数值处理风险：极端值保留影响结果，但在样本/分组已偏离的前提下非首要主因。

#### 分析

题目要求
- 在 policy_release_status.csv 里先界定医药相关政策范围，再到 policy_resource.csv 找“地方生物医药产业发展促进政策”（标题含“生物医药”，且含“发展/促进”），确定政策省份。
- 在 company_profile.csv 取 2022 医药制造业企业；在 company_operation_status.csv 取“研发投入占比”“营业收入同比增减幅”两项齐全的企业，分两组算 Spearman 并求差值。

基线实际做的（outcome.json）
- 政策省份筛选跳步（TC#9/10/17/18）
  - 直接在 policy_resource.csv 按标题“含生物医药且含发展/促进”匹配，没先用 policy_release_status.csv 做医药政策范围约束。
  - 结果拿到 8 省（广东/云南/浙江/江苏/安徽/天津/上海/山东），还混入了发布时间 2023 的政策（如深圳 2023-01-31 那条）；与 gold 的政策省份集合不一致，分组从源头偏了。

指标字段要合并同义名（关键）
- 研发投入：研发投入占比 / 研发投入比例 / 研发费用占比 / 研发支出占比（合并后 424 家有值）
- 营收同比：营业收入同比增减幅 / 营收同比增减幅 / 营业收入同比变化率 / 营收同比变动幅度（合并后 429 家有值）
基线只用了 研发投入占比 + 营业收入同比增减幅 两个名字，所以只剩 70 家。

> 错因2、错因3

### task_380_hypothesis_verification_hard_hard008

#### 题目

2022年，集成电路产业的地方政策竞争进入白热化阶段，各省在专项激励力度上差异显著。本题统计口径说明如下：①统计对象为营业利润与营业收入数据均完整且营业收入非零的内地企业，港澳台地区企业不纳入；②营业利润率 = 营业利润 ÷ 营业收入 × 100%；③认定为专项集成电路产业促进政策，须是专门针对集成电路或半导体产业的地方政策，且明确包含流片补贴、企业落户奖励、研发设计人才支持、产业规模发展目标等专项措施中的至少一项，仅泛提数字经济或科技创新的通用政策不符合要求。在此基础上，请计算2022年半导体业中出台了上述专项政策的省份与未出台省份的企业平均营业利润率，并给出差值（有政策省份均值减去无政策省份均值，以百分点计）。

输出要求：依次回答有政策省份平均营业利润率、无政策省份平均营业利润率、两者差值（有政策-无政策）。数值均保留2位小数，以百分点表示。如[10.55, 13.87, -3.32]。如果无法找到相关数据，请回答"未查询到相关数据"

#### 正确执行流程（from LLM）

1. 在 `policy_release_status.csv` 筛半导体行业地方政策范围。
2. 在 `policy_resource.csv` 识别真正专门针对IC/半导体且含专项措施的政策，确定省份集合。
3. 在 `company_profile.csv` 筛2022中国内地半导体企业（排除港澳台）。
4. 在 `company_operation_status.csv` 取利润/收入并统一单位，保留完整且营收非零企业。
5. 按企业计算利润率，分组求均值并输出差值。

#### 基线实际执行流程（from LLM）

- 企业范围识别正确：内地半导体160家（TC#12）。
- 财务取数：先查 yearly_status 因bmCode口径不一致仅匹配1行（TC#13-15）；转 operation_status 用“营业利润金额/营业收入金额”匹配104家有记录、仅27家两项齐全（TC#16-21,38-39）。
- 政策识别：通过标题/内容关键词得到广东/浙江/上海/安徽4省（TC#22-36,40,45），省份集合与gold一致（虽具体政策ID与gold文本存在版本差异）。
- 基于27家（有政策17/无政策10）计算个体利润率简单平均，得-4.445% / 18.117% / -22.562%（TC#28/34）。

#### 错因（from LLM）

- **主因（样本崩塌）**：160家应完整样本仅取到27家两项齐全，导致均值严重偏离（[-4.45,18.12,-22.56] vs [7.02,16.33,-9.31]）。
- **次因（口径/补数策略不足）**：发现 yearly_status 不可对齐后放弃，未系统合并 operation_status 中同义利润/收入字段或其他可用表；也未对“27家<<160家”异常做纠偏。
- 政策省份集合本次碰巧与gold一致，不是主因。

#### 分析

题目要的口径
- company_profile.csv：2022 年 industry=半导体业、country=中国 的内地企业，共 160 家；政策省份 = 广东/浙江/上海/安徽（97家），非政策 63 家。
- company_operation_status.csv：取每家企业的营业利润和营业收入（两项都完整、营收非零），算 营业利润率 = 营业利润 / 营业收入 × 100%，再按组算平均。

基线实际取的（TC#16-19）
- 只精确匹配 targetName == "营业利润金额" 和 targetName == "营业收入金额"。-
- 结果：利润侧 65 家有值、收入侧 66 家有值，两项齐全只有 27 家（有政策 17 / 无政策 10）。
基线就拿这 27 家算出 [-4.45, 18.12, -22.56]；gold 是 [7.02, 16.33, -9.31]（160 家全量）。

库里实际同义字段
- 利润侧（营业利润口径）：营业利润金额 / 营业利润 / 营业利润总额 / 经营利润金额
- 收入侧：营业收入金额 / 营业收入 / 营收金额 / 营业收入总额 / 营收额

### task_407_industry_planning_hard_hard006

#### 题目

聚焦2022年中国大陆非金属矿物制品业，考察以下政策差异化情景对各省（非金属矿物制品业企业数不少于5家的中国大陆省级行政区，不纳入港澳台数据）研发格局的重塑效果：凡已发布专门涉及建材行业绿色转型内容的省级碳达峰或节能减排专项实施方案的省份，其辖内非金属矿物制品业企业可保持现有研发投入增速不变（增速以该省各企业研发投入同比增减幅的中位数为准）；而尚未落地此类省级专项方案的省份，其研发扩张动能将打折，增速降至当前水平的50%。以上述差异化增速进行3年复合增长测算，预测各省2025年研发投入规模并进行重新排序，请问：从2022年到2025年，哪个省份实现了最大幅度的研发投入排名跃升？该省2025年研发投入总额约为多少亿元？

输出要求：依次回答省份名称和预计研发投入总额。总额以亿元为单位，保留2位小数。如["湖北省", 20.04]。如果无法找到相关数据，请回答"未查询到相关数据"

#### 正确执行流程（from LLM）

1. 在 `policy_resource.csv` 识别对建材（水泥/玻璃/陶瓷等）有实质绿色转型内容的碳达峰/节能减排专项实施方案省份。
2. 在 `company_profile.csv` 统计中国大陆非金属矿物制品业企业数，保留>=5家的省份。
3. 获取各省2022研发投入总额与研发投入同比增减幅中位数（优先企业级聚合）。
4. 有政策省份增速不变；无政策省份增速*50%。
5. 按3年复合增长计算2025研发投入，比较2022/2025排名跃升。
6. 输出最大跃升省份及2025研发投入总额（亿元,2位小数）：湖南、31.15。

#### 基线实际执行流程（from LLM）

- 正确识别11个>=5企业省份（TC#14）。
- 企业级operation_status覆盖分散后转向 `regional_industry_status.csv`（TC#15-18,34-45），从多种 targetName（研发投入总额合计/合计/支出金额合计/费用金额合计）拼装9省数据，湖北/福建因缺失被跳过。
- 政策识别用关键词（碳达峰/节能减排+建材/水泥/玻璃/陶瓷）判定，纳入广东/北京/四川/湖南/安徽5省（TC#46），比gold宽。
- TC#49 单位换算错误：千万元按 10^6 元（应为10^7），百万元按10^6；导致安徽4.1416亿元（应41.416）、湖南0.8335亿元（应8.335）、北京2.4940亿元（应24.94）。
- 最终按错误基数复合增长得到安徽从第6升至第5、2025为14.73亿元（TC#53/56）。

#### 错因（from LLM）

- **主因（单位换算错误）**：千万元换算写成10^6而非10^7，直接扭曲2022基数、2025预测与排名跃升。
- **次因（口径与范围偏差）**：政策省份判定偏宽（纳入广东/北京）；使用区域汇总拼装而非企业级聚合；>=5省份中湖北/福建因区域表缺字段被静默排除。

#### 分析

gold 的筛法（7条/6省：湖南、四川、安徽、贵州、江西、辽宁）
- 先在 policy_resource.csv 里筛 industry 含“非金属矿物制品业”的地方政策（30条）。
- 再从这 30 条里挑：名称含“实施方案/工作方案”，且属于碳达峰或节能减排专项，并且专门涉及建材行业（水泥/玻璃/陶瓷等）绿色转型的实质性内容。

基线实际筛法（TC#47）
- 只在候选省里扫：title 含“碳达峰/节能减排” + 正文里出现过 建材/建筑材料/水泥/玻璃/陶瓷/墙体材料/非金属矿物 任一关键词 → 就判 True。
- 没做第1步（不看 industry 是否为非金属矿物制品业），也没要求“实施方案/工作方案/专项”，更没判断是不是“专门针对建材行业绿色转型”。

除此之外，出现了单位没换算的问题（这个还是主要错因）。

> 错因1、错因4

### task_471_risk_assessment_hard_hard003

#### 题目

2022年，国家层面发布了数字经济发展相关规划，同时部分省份也配套出台了支持通信传输设备业的政策，形成中央-地方协同支持格局。在同时受益于上述两级政策支持、且通信传输设备业上市企业数量不低于8家的省份中（计算政府补贴依赖度时，仅纳入政府补贴金额、营业利润金额、营业收入金额三项同时有完整记录的企业，依赖度=省内企业政府补贴总额÷省内企业营业利润总额），哪个省份对政府补贴的财务依赖最为突出？进一步模拟：一旦该省所有通信传输设备企业同时遭遇50%补贴缩减，且利润等额受损，全省通信传输设备业的营业利润将萎缩多大比例？

输出要求：依次回答省份名称、政府补贴依赖度和营业利润下降比例。依赖度和下降比例均以百分数表示，保留2位小数。如["广东省", 25.33, 12.67]。如果无法找到相关数据，请回答"未查询到相关数据"。

#### 正确执行流程（from LLM）

1. 在 policy 表中识别中央数字经济规划与地方通信传输设备业支持政策省份。
2. 在 `company_profile.csv` 筛通信传输设备业企业并保留企业数>=8省份，与政策省份求交集。
3. 在 `company_operation_status.csv` 按企业取三项（政府补贴金额、营业利润金额、营业收入金额）同时完整记录。
4. 按省汇总：依赖度=补贴总额/利润总额*100%；对最高省模拟补贴减半：下降比例=(补贴总额*50%)/利润总额*100%。
5. 输出北京市 19.52、9.76。

#### 基线实际执行流程（from LLM）

- 候选省筛选基本正确：广东/湖北/北京/四川（TC#7-14,34,40）。
- 企业级三字段尝试：TC#20-28,38 尝试多种 targetName 组合，完整记录少（3或4家），遂放弃。
- 退而使用 `regional_industry_status.csv` 省级汇总（TC#30-37,39,41），手工换算单位并混用“经营利润金额合计/营业利润金额合计”，算出广东12.48%/6.24%。
- 最终输出 `["广东省", 12.48, 6.24]`。

#### 错因（from LLM）

- **主因（题目约束/口径退化）**：题目明确要求“仅纳入…三项同时有完整记录的企业”，基线在企业级匹配困难后改用省级汇总表总额，违背口径。
- **次因（字段别名与单位不稳）**：未完成企业级同义字段合并；汇总表口径中又混用经营利润/营业利润字段与手工单位换算，结果不可靠。

#### 分析

企业级匹配时没做同义字段合并；退到省级表后还混用了 经营利润金额合计 / 营业利润金额合计 两种字段名（TC#36）。

> 错因3（其他错是连带产生的）

### task_473_risk_assessment_hard_hard005

#### 题目

At the end of 2022, semiconductor industry analysts modeled 2023 scenarios: revenue across enterprises is projected to decline by 20%, while fixed operating costs (defined as operating revenue minus operating profit) rise by 15% from their baseline. Under these assumptions, compute the change in operating profit margin for each enterprise in Jiangsu Province, Guangdong Province, and Shanghai (original operating profit margin = operating profit / operating revenue × 100%; new operating profit margin = (new operating revenue − new operating cost) / new operating revenue × 100%; decline magnitude = original operating profit margin − new operating profit margin), then take the average decline per region—limited to enterprises with complete operating revenue and operating profit data and positive operating revenue. Among the three regions, which province/municipality has the largest average decline in enterprise operating profit margin?

输出要求：Answer format: province or city name. E.g. "Zhejiang Province" or "Beijing". If relevant data cannot be found, please answer "No relevant data found"

#### 正确执行流程（from LLM）

1. `company_profile.csv` 筛半导体+三省企业名单。
2. 在 operation_status 表中系统匹配营收/利润同义字段，统一单位。
3. 过滤营收>0且两项完整企业。
4. 按题目公式计算每家原/新利润率与下降幅度。
5. 按省求平均下降幅度，取最大者（广东）。

#### 基线实际执行流程（from LLM）

- 正确识别三省104家半导体企业（广东54/上海27/江苏23，TC#7-9）。
- 但仅按精确等于 `营收金额` 与 `营业利润` 两个 targetName 合并，得到4家（TC#9,11,18-20）；又尝试 yearly_status 用年报口径名仅匹配1家（TC#12-14）。
- 未系统合并同义字段（营业收入/营业收入金额/营收额等，营业利润金额/营业利润总额等），样本缺失严重。
- 在4家样本上计算：江苏1家39.86%、广东3家均值38.74%、上海0家（TC#20,23），输出 `Jiangsu Province`。

#### 错因（from LLM）

- **主因（同义字段未合并导致样本崩塌）**：仅用2个精确 targetName，104家应覆盖样本缩成4家，直接改变结论。
- 公式本身与题目一致；错误不是公式而是样本覆盖。

#### 分析

题目要的口径
- company_profile.csv：半导体业 + 省份在江苏/广东/上海的企业（104 家）。
- company_operation_status.csv：取每家企业的营业收入和营业利润（两项都完整、营收>0），按题目公式算原/新利润率和下降幅度，按省求平均，取平均下降最大的省。

基线实际取的（TC#10/19/20）
- 只精确匹配 targetName == "营收金额" 和 targetName == "营业利润"。
结果：104 家里只有 4 家同时命中这两个名字（江苏1、广东3、上海0）；全库这俩名字也就 1004/1349 条，同时有的 189 家，落到三省半导体仅 4 家。
它就在这 4 家上算：江苏 43.71%（1家）、广东 -51.63%（3家均值，甚至有负值异常样本）、上海无数据 → 输出 Jiangsu Province。

库里实际同义字段（它没合并）
- 营收侧：营业收入金额/营业收入/营收额/营业收入总额/营收金额…
- 利润侧：营业利润金额/营业利润/营业利润总额/经营利润金额/营业利润…
同一家公司常用不同别名，bmCode 是能对上的：104家目标企业在 ops 里都存在，TC#11。

> 错因3

### task_476_risk_assessment_hard_hard008

#### 题目

In 2022, suppose the chemical raw materials and chemical products manufacturing industry faces dual pressure in 2023: environmental protection investment must increase by an amount equivalent to 8% of operating revenue, and raw material price increases lead to a 10% increase in existing costs. If existing costs account for 75% of operating revenue, among enterprises in this industry in Jiangsu Province, how many enterprises will have negative new operating profit?

输出要求：Answer format: integer. E.g. 15. If relevant data cannot be found, please answer "No relevant data found"

#### 正确执行流程（from LLM）

1. 在 `company_profile.csv` 筛江苏省化学原料和化学制品制造业企业55家。
2. 在 `company_operation_status.csv` 取营收/利润（核对完整性）。
3. 按题设公式逐家计算新营业利润。
4. 统计新营业利润<0的企业数，输出 `0`。

#### 基线实际执行流程（from LLM）

- 正确筛出55家江苏化学原料和化学制品制造业企业（TC#5-7）。
- 从 operation_status 取到营收/利润并做单位换算（TC#8-15）。
- TC#15/18/19 采用公式 `additional_cost = revenue*(0.10*0.75 + 0.08)=revenue*0.155`，`new_profit = old_profit - additional_cost`，判定 `old_profit_margin < 15.5%` 即为负。
- 得到41家负利润，输出 `41`。

#### 错因（from LLM）

- **主因（公式/题意建模错误）**：题目给的是“现有成本占营收75%，原材料涨价使现有成本上升10%，环保投入新增=营收8%”。正确新利润=营收-营收*75%*1.1-营收*8%=营收*9.5%。基线却把15.5%营收直接从“原营业利润”中扣除（`原利润-0.155*营收`），混用了“原利润对应的真实成本结构”与“题设75%成本结构”，改变了题意。企业范围正确（55家），错误纯在公式。

#### 分析

简单来说，模型按照自己对现实世界的概念理解带入到这题上了，没有按照题目给的约束来。

具体来说，题目给的 75%/10%/8% 是一个假设场景的完整口径（按这个口径重算新利润）；基线却把它当成“在真实报表原利润上追加两个增量”，于是同时用了两套口径：真实企业自己的 old_profit，加上题目假设的 75%成本占比。这两套只有在“原成本刚好=75%营收”时才等价，但题目没给这个条件。

> 错因4

### task_481_risk_assessment_hard_hard013

#### 题目

In 2022 regional data for the general purpose equipment manufacturing industry, for the province with the highest total government reward and subsidy funds: comprehensively rate its industrial competitiveness along two strategic dimensions. "Industrial Upgrading Capacity" combines the province's average rank across three sub-indicators (R&D investment growth rate, year-on-year change in Chinese patent applications, R&D personnel share); "Industrial Base" combines the province's average rank across three sub-indicators (total enterprises, total operating revenue, subsidy efficiency = total operating revenue / total government subsidies). The overall comprehensive performance rank is the average of the two dimension ranks. Answer only: Can this province's comprehensive industrial performance rank among the top 5 nationally?

输出要求：Answer format: "Yes" or "No". If relevant data cannot be found, please answer "No relevant data found"

#### 正确执行流程（from LLM）

1. 在 `regional_industry_status.csv` 筛通用设备制造业2022记录。
2. 取“政府奖励资金、补贴合计”，按 targetUnit 统一换算后找最高省。
3. 提取6个子指标并统一口径/单位：研发投入增长率、专利申请同比变化（按数据可用口径）、研发人员占比、企业总数、营业收入总额、补贴效率。
4. 各指标降序排名，计算两维平均名次与综合名次。
5. 判断综合名次是否<=5，输出 Yes/No。

#### 基线实际执行流程（from LLM）

- TC#9 直接按“政府奖励资金、补贴合计”的原始 value 排序（未读/换算 targetUnit），得到广东529,317,600、河南209,470,000…上海246.6524，误判广东最高。
- 后续围绕广东查研发增速/专利同比变化等字段（TC#10-70），大量搜索无果（缺专利同比变化字段）；未回头校验“最高补贴省”是否受单位影响。
- 最终放弃并输出 `No relevant data found`。

#### 错因（from LLM）

- **主因（A单位未归一 -> D对象识别错误）**：补贴字段单位混杂（广东=元，上海=千万元=2,466,524,000元）。基线按原始value排序误选广东为最高补贴省，后续全部分析对象错误。
- **次因（C收敛失败）**：在错误对象上反复搜索缺失字段，未回溯首步单位问题，也未基于可用字段完成可证成的替代排名；最终“未找到相关数据”与gold `No` 不符。

#### 分析

题目要的
- 先在 regional_industry_status.csv 找通用设备制造业（2022）里“政府奖励资金、补贴合计”最高的省；
- 再对该省算两维平均名次（产业升级能力=研发投入增速/专利申请同比变化/研发人员占比；产业基础=企业数/营收总额/补贴效率），看综合名次是否进前5，回答 Yes/No。

基线实际走歪点（outcome.json）
- TC#10 排序时只看 value，没看 targetUnit：
- 它看到 广东 5.293176e+08、河南 2.095437e+08 … 上海 2.466524e+02，就判定广东最高。
- 但单位不统一：广东这条是元（529,317,600 元），上海那条是千万元（246.6524 千万元 = 2,466,524,000 元）。真实最高是上海（gold 也是上海）。
起点对象错了后，后面一直围着广东查字段（TC#12/13/70/71…），还卡在“专利申请同比变化”字段找不到上；没回头检查第一步单位。最终放弃，输出 No relevant data found。

> 错因1

### task_010_comprehensive_decision_hard_hard004

#### 题目

In 2022, a provincial development and reform commission, when reviewing the effectiveness of fiscal subsidies for the chemical raw materials and chemical products manufacturing industry, needed to identify enterprises with misallocated subsidy resources. Specifically, analysts must first define the scope: only examine enterprises located in provinces that have policy entries for "Chemical Raw Materials and Chemical Products Manufacturing" in the policy release status data; then use the industry-wide median of government subsidies and the median operating profit margin (profit margin = operating profit ÷ operating revenue × 100%) as dual thresholds to identify "capital misallocation" enterprises—those that simultaneously have "subsidy amount above the industry median" but "profit margin below the industry median". Among the valid enterprises in the policy-covered provinces, what is the proportion of capital misallocation enterprises as a percentage of total valid enterprises in those provinces (express the result as a percentage with 2 decimal places, without the % symbol)?

- 输出要求：The answer should be a percentage value with 2 decimal places. Output only the number, without the % symbol or text. If relevant data cannot be found, please answer "No relevant data found"

#### 正确执行流程（from LLM）

1. 在 policy 表筛化工原料和化学制品制造业有政策条目的省份；
2. 在 company_profile 定位这些省份该行业企业；
3. 在 company_operation_status 取2022政府奖励和补贴、研发支出占比/研发投入占比、净利润，并统一单位；
4. 筛补贴>=500万元且R&D/净利润均有数据的企业；
5. 按省算R&D 25分位数，统计“高补贴、低R&D、亏损”企业占比。

#### 基线实际执行流程（from LLM）

- 81次tool_calls，1203.44s超时，无答案。
- outcome尾部可见仍在反复用 python/pandas 读取 `company_profile.csv` / `company_operation_status.csv` 做筛选与计算（最后5次均为bash python）。

#### 错因（from LLM）

**主因（超时未收敛）**：任务链路长（政策筛省+企业级多指标+省内分位数），基线在大表反复试算未收束，耗尽1200s未产出最终答案。

#### 分析

因为没有做同义合并，所有一直拼不起答案，最终死于超时。

> 错因2

### task_408_industry_planning_hard_hard007

#### 题目

就2022年中国大陆软件和信息技术服务业的人才规模格局而言，若设定如下政策导向假设（仅含软件和信息技术服务业存续企业数量达到5家及以上门槛的中国大陆省份，港澳台数据不纳入计算）：凡已正式出台软件产业高质量发展专项政策的省份，其企业员工总量可沿现有轨道持续扩张，年增速以该省各企业雇员同比增减幅的中位数+13%为准；而对于尚未出台此类专项政策的省份，因政策引领欠缺导致人才吸附力不足，员工扩张速度将缩减至现有增速的一半。在这一情景设定下以3年复合增长推算至2025年，哪个省份在员工总量省际排名中实现了最大幅度的正向位次变动？请一并报告该省届时预计的从业人员总规模。

- 输出要求：依次回答省份名称和预计员工总人数。员工总人数保留2位小数，单位为万人。如["四川省", 2.58]。如果无法找到相关数据，请回答"未查询到相关数据"

#### 正确执行流程（from LLM）

1. 筛大陆软件和信息技术服务业企业>=5的省份；
2. 识别出台软件产业高质量发展专项政策省份；
3. 取各省员工总量基数与企业雇员同比增减幅中位数；
4. 按有/无政策规则调整增速，3年复合增长到2025；
5. 比较2022与2025排名跃升并输出省份与预计员工总人数（万人）。

#### 基线实际执行流程（from LLM）

- 97次tool_calls，1203.53s超时，无答案。
- 尾部仍在查 policy_resource、拼接省份数据并做 pandas 计算（含 policy 文本检索与数据框构造）。

#### 错因（from LLM）

**主因（超时未收敛）**：政策识别+企业样本+增速计算链路长，基线反复检索与构造数据框，未在时限内收敛到最终答案。

#### 分析

死在了第一步“筛大陆软件和信息技术服务业企业>=5的省份”

题目这个限定比较复杂，智能体一直没有敲定。

> 错因4

### task_413_industry_planning_hard_hard012

#### 题目

2022年，在中国大陆医疗仪器设备及器械制造业中（仅统计仪器仪表制造业企业不少于3家的中国大陆省份，不含港澳台），假设出台了医疗器械产业高端化（适用于医药制造和仪表仪器）发展专项政策的省份，其企业净利润增速在未来3年额外提升5个百分点，而未出台此类政策的省份净利润增速衰减20%，到2025年净利润总额排名上升幅度最大的省份是哪个（增速使用各省份企业净利润同比增减幅的中位数；增长方式为3年复合增长）？其预计净利润总额是多少亿元？

- 输出要求：依次回答省份名称和预计净利润总额。净利润总额保留2位小数。如["安徽省", 6.92]。如果无法找到相关数据，请回答"未查询到相关数据"

#### 正确执行流程（from LLM）

1. 筛大陆仪器仪表制造业企业>=3省份；
2. 识别出台“医疗器械产业高端化…”专项政策省份；
3. 取各省净利润总额与净利润同比增减幅中位数；
4. 按有/无政策规则调整增速并3年复合增长；
5. 比较排名跃升，输出省份与2025净利润总额（亿元）。

#### 基线实际执行流程（from LLM）

- 70次tool_calls，1203.91s超时，无答案。
- 尾部在 policy_resource/policy_release_status 中搜索“高端化发展专项/医疗器械产业高端化”并查看 profile/industry 表（grep+read+awk），仍未形成最终计算。

#### 错因（from LLM）

- **主因（超时未收敛）**：政策关键词定位与省份/行业口径筛选耗时，基线在检索与字段确认阶段反复试探，未进入稳定计算并产出答案。

#### 分析

这题要做的事其实分两半：
A) 找到哪些省出台了“医疗器械产业高端化（适用于医药制造和仪表仪器）发展专项政策”；
B) 在大陆医疗仪器设备及器械制造业、且仪器仪表制造业企业数>=3的省份里，用净利润同比增减幅中位数做3年复合增长，按有/无政策调增速，看2025排名跃升。

基线大量时间在 policy_resource.csv / policy_release_status.csv 里反复搜关键词：医疗器械产业高端化、高端化发展专项、高端+医疗器械+专项 等（TC#49/57/60/62/65/66/67/69），结果要么空、要么命中不相关政策。
它把“题目给的政策名称”当成了必须在库里精确匹配到的字符串；没命中就一直换关键词，没转去先把 B 部分的确定信息算出来（候选省份、净利润总额、增速中位数）。
到后面才去看 company_profile / regional_industry_status（TC#68/70），时间已经不够了。
根子还是没有“先锁定可确定口径、再处理不确定口径”：政策识别这一步没收敛，就阻塞了整题。

> 错因4

### task_415_industry_planning_hard_hard014

#### 题目

2022年，在中国大陆消费电子及电气业中，假设出台了电子信息产业集群培育专项政策的省份（仅统计消费电子及电气业企业不少于5家的中国大陆省份，不含港澳台），其企业净利润增速在未来3年额外提升8个百分点，而未出台此类专项政策的省份净利润增速衰减至当前水平的50%（净利润增速取各省份企业净利润同比增速的中位数；增长方式为3年复合增长），到2025年，在2022年净利润总额排名处于后半段（排名靠后一半）的有政策省份中，排名提升幅度最大的是哪个省份？其预计净利润总额是多少亿元？

- 输出要求：依次回答省份名称和预计净利润总额。净利润总额保留2位小数。如["江西省", 45.82]。如果无法找到相关数据，请回答"未查询到相关数据"

#### 正确执行流程（from LLM）

1. 筛大陆消费电子及电气业企业>=5省份；
2. 识别出台电子信息产业集群培育专项政策省份；
3. 取净利润总额与净利润同比增速中位数；
4. 按规则调增速、3年复合增长；限定2022净利润总额排名后半段且有政策的省份，比较排名提升幅度并输出。

#### 基线实际执行流程（from LLM）

- 59次tool_calls，1206.90s超时，无答案。
- 尾部仍在读取 company_profile/operation_status 与 regional_industry_status/detail/yearly 做数据拼接（pandas），未给出最终答案。

#### 错因（from LLM）

**主因（超时未收敛）**：多条件筛选（企业数门槛+政策识别+后半段+有政策+排名跃升）叠加，基线在数据拼接阶段耗尽时限。

#### 分析

这题约束叠得多：大陆消费电子及电气业、省份企业数>=5、出台“电子信息产业集群培育专项政策”、净利润同比增速中位数、3年复合增长、还要限定“2022净利润总额排名后半段且有政策”的省份比排名跃升。

基线轨迹（59次 tool call，1200s 超时，无答案）：

政策口径不稳：在 policy_resource/policy_release_status 里按“电子信息/集群培育/专项政策”搜（TC#25/33），没锁定最终省份集合。
数据源来回切：先用 company_profile+company_operation_status 走企业级（TC#41/55），又去 regional_industry_status 拿省级净利润/增速中位数（TC#49-54），再查 regional_industry_yearly_status / detail（TC#56-59）。
遇到缺口就换路：发现福建/湖北/江西在 regional 表里没有净利润指标（TC#53/54），又折回企业级；但企业级字段同样有同义名/覆盖问题。每切一次就重算一轮，最后没产出答案。
根子还是没先把“数据源+政策判定规则”锁死再算。

> 错因4
