## 写在前面

错因：
- 单位/量纲未归一：读取了数值但未按 `targetUnit`/字段单位统一换算就比较或计算
- 同义字段/口径未合并导致样本崩塌：指标在库中存在多个 targetName 别名，基线只取其中1个或少数组合，导致有效样本远小于应有规模
- 题目约束/计算口径理解偏差：代码可执行，但实现的不是题目定义的筛选范围、聚合层级或公式       
- 关键实体/范围识别错误：先锁定的省份/政策/对象集合错，后续计算在错误集合上展开  
- 答案尺度/输出格式错误：关键数值已算对，但最终输出的尺度/格式与题目要求不一致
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

**主因（A单位未归一）**：`政府奖励资金、补贴合计` 的 targetUnit 各省不一致（广东/上海/重庆/辽宁/河南为万元，江苏/北京/山东/安徽/河北/湖北/湖南为千万元，四川/吉林/香港为百万元/十万元等）。基线未统一换算，min/max 和广东归一化值全部失真。

#### 分析

四个省里面，重庆没有“政府奖励资金、补贴合计”这一项，而其他的省的各个条目采用了不同的单位，位于 regional_industry_status.csv 这个文件中的 “targetUnit” 列。

模型没有看到，当成相同的单位算了。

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

- **主因（B同义/近义字段选错+样本崩塌）**：题目要求“研发支出”“年国内发明专利授权数”；基线用“研发投入金额”“年度中国发明专利授权数”替代，且在发现目标字段为空后未继续核对更接近语义/可复现gold的字段组合。有效样本从432家/28省塌缩到64家/14省。
- **次因（D范围遗漏）**：香港特别行政区有19家IT企业，但在基线所选字段下全部NaN，导致gold最高省被完全漏算。
- **次因（C数据源不一致）**：政策总数来源用 `policy_resource.csv` 而非题目/gold指定的 `policy_release_status.csv`。

#### 分析

我们的基线选择的列是“研发投入金额 + 年度中国发明专利授权数”这个 Targetname 组合。

实际应该是把所有的类似表述进行聚合，才能得到里程碑的数据（ 432家/28省）
- * 5个研发字段：研发投入总额/研发投入金额/研发费用金额/研发支出金额/研发投入
- * 3个专利字段：年度中国发明专利授权数/当年中国发明专利授权数/年度中国发明专利授权量
把同义研发字段和同义“（中国）发明专利授权数”字段都合并了（这样才得到 432家/28省）。
基线真正漏的是“按题意做同义字段合并”，不是只差一个字段名。

政策总数来源用 `policy_resource.csv` 而非gold指定的 `policy_release_status.csv`。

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

- **主因（C筛选口径错误）**：题目要求“含国家层面政策，合计3项及以上”的省份单独分析；gold口径是本地政策数+4条国家层面政策后筛>=3（9省）。基线把部委3条加给“所有有食品饮料企业的省份”，从而把青海/天津/黑龙江/广西等无本地食品饮料政策记录的省份也纳入。
- **次因（A/C计数偏差）**：国家层面按“部委=3”计，少于gold使用的4条；未用“总数-省级合计”校准。
- **结果传导**：海南计算本身正确（0.5939%），但因青海被错误纳入，最低值变成青海-16.10%。

#### 分析

这道题只看字面题目，基线其实做的没啥问题。

“To identify such "policy-heavy, low-return" provinces, the institution planned to analyze separately those provinces with a relatively large number of policies (including national-level policies, totaling 3 or more)”

只看上面这句，所有省都满足（因为单是国家政策就不知 3 个）。

而答案则是先筛选掉了所有没有单独省内政策的省，这只能从

“it found that although some provinces had issued many support policies, the profitability of enterprises within their jurisdictions was not ideal. ”这句来解释。



### 

#### 题目

#### 正确执行流程（from LLM）

#### 基线实际执行流程（from LLM）

#### 错因（from LLM）

#### 分析



