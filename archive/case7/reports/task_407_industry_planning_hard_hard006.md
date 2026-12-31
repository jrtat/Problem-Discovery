# 轨迹：task_407_industry_planning_hard_hard006

- 来源：`logs/task_407_industry_planning_hard_hard006.json`
- 题目 id：`task_407_industry_planning_hard_hard006`（industry_planning，hard）
- 模型：`deepseek-v4.1-flash-1017`（provider：`qwen-tokenplan`，patch：`qwen.patch.yml`）
- 结果：**答对**，判定路径 `json`
- 轮数 30，总耗时 292.9s（工具 140.8s，模型 152.1s）
- 模型答案：`["湖南省", 31.15]`
- 金标：`["湖南省", 31.15]`

## 题面

聚焦2022年中国大陆非金属矿物制品业，考察以下政策差异化情景对各省（非金属矿物制品业企业数不少于5家的中国大陆省级行政区，不纳入港澳台数据）研发格局的重塑效果：凡已发布专门涉及建材行业绿色转型内容的省级碳达峰或节能减排专项实施方案的省份，其辖内非金属矿物制品业企业可保持现有研发投入增速不变（增速以该省各企业研发投入同比增减幅的中位数为准）；而尚未落地此类省级专项方案的省份，其研发扩张动能将打折，增速降至当前水平的50%。以上述差异化增速进行3年复合增长测算，预测各省2025年研发投入规模并进行重新排序，请问：从2022年到2025年，哪个省份实现了最大幅度的研发投入排名跃升？该省2025年研发投入总额约为多少亿元？

Output guidelines:
依次回答省份名称和预计研发投入总额。总额以亿元为单位，保留2位小数。如["湖北省", 20.04]。如果无法找到相关数据，请回答"未查询到相关数据"

Only use files under `./database/`.

## 完整过程

### 1. system · `+0.0s`

<details><summary>展开系统提示（约 2336 字符）</summary>

```markdown
You are an AI agent powered by DeepSeek Harness.

You are a data executor inside a benchmark harness. Every user message is one data-analysis task to finish. Do not chat, do not explain your plan.
Rules: use only files under ./database/ or ./ ; never read parent directories or any other path; never use network or search tools; compute with python/pandas.
Work alone: do not spawn subagents, do not start background jobs, do not write todo lists, do not create goals. Run your own shell commands and finish the answer yourself.
Efficiency: the CSVs can be large. Inspect a file's columns and a few rows first (pandas nrows=5), then load only the columns you need with usecols; never print a whole file. Prefer one well-formed pandas script per question over many small commands.
If the data is genuinely absent, answer exactly "No relevant data found".
Output: the final message is the answer body only - no explanation, no prefix, no units, no thousands separators, no code fences; when the task asks for an array output a JSON array; keep the exact decimal places the task asks for.

Non-zero exits are reported as `[exit code: N]` markers; investigate failures before moving on. On Windows a killed process settles as `[exit code: 1]` without a signal marker; treat a bare exit 1 after an interruption as a termination, not a command failure.

Use the read tool — not shell commands like cat, sed, head, or tail — to inspect text files. Use offset and limit to read a line range or continue a large file.

Read an existing file before overwriting it with write and prefer edit for targeted changes.

Read a file before editing it unless you just created or edited it in this session.

Prefer apply_patch over separate edit calls for changes across files or separated regions. Give every hunk enough surrounding context lines to match one place in the current file. The whole patch is checked first (syntax, hunk matching, missing files) and a rejected patch changes nothing; once applying starts, operations run in order, stop at the first failure, and are not rolled back, so re-read affected files before retrying when needed.

Use the glob tool — not shell find — to discover files by path pattern.

Use the grep tool — not shell grep or rg — to search file contents. Use read on a matched file when you need surrounding context.
```

</details>

### 2. user · `+0.0s`（距上一条 +0.0s）

聚焦2022年中国大陆非金属矿物制品业，考察以下政策差异化情景对各省（非金属矿物制品业企业数不少于5家的中国大陆省级行政区，不纳入港澳台数据）研发格局的重塑效果：凡已发布专门涉及建材行业绿色转型内容的省级碳达峰或节能减排专项实施方案的省份，其辖内非金属矿物制品业企业可保持现有研发投入增速不变（增速以该省各企业研发投入同比增减幅的中位数为准）；而尚未落地此类省级专项方案的省份，其研发扩张动能将打折，增速降至当前水平的50%。以上述差异化增速进行3年复合增长测算，预测各省2025年研发投入规模并进行重新排序，请问：从2022年到2025年，哪个省份实现了最大幅度的研发投入排名跃升？该省2025年研发投入总额约为多少亿元？

Output guidelines:
依次回答省份名称和预计研发投入总额。总额以亿元为单位，保留2位小数。如["湖北省", 20.04]。如果无法找到相关数据，请回答"未查询到相关数据"

Only use files under `./database/`.

### 3. user · `+0.0s`（距上一条 +0.0s）

<system-reminder>
The following information describes your current session:

Current working directory: "D:\\DSH\\final_task_find_problem\\case7\\tmp\\task_407_industry_planning_hard_hard006".

Current DSH file policy: workspace-write. Any available operation enforced by the DSH file sandbox may modify files under the session workspace: "D:\\DSH\\final_task_find_problem\\case7\\tmp\\task_407_industry_planning_hard_hard006". Some platform temporary areas may also be writable.

Approval prompts are enabled in this session: operations that require approval may ask through the configured answerers; without an available answerer, the request fails closed.
</system-reminder>

### 4. assistant · `+2.0s`（距上一条 +2.0s）

I'll start by exploring the database directory.

**`pwsh`**

```powershell
Get-ChildItem -Recurse -File .\database | Select-Object FullName, Length | Format-Table -AutoSize | Out-String -Width 200
```

### 5. tool · `+4.0s`（距上一条 +2.0s）

**↳ `pwsh` 返回**

```text

FullName                                                                                                                                   Length
--------                                                                                                                                   ------
D:\DSH\final_task_find_problem\case7\tmp\task_407_industry_planning_hard_hard006\database\bilingual_translation_english_chinese.json        19720
D:\DSH\final_task_find_problem\case7\tmp\task_407_industry_planning_hard_hard006\database\internal_metrics.csv                               2238
D:\DSH\final_task_find_problem\case7\tmp\task_407_industry_planning_hard_hard006\database\enterprise\company_core.csv                    27416418
D:\DSH\final_task_find_problem\case7\tmp\task_407_industry_planning_hard_hard006\database\enterprise\company_operation_status.csv        34717208
D:\DSH\final_task_find_problem\case7\tmp\task_407_industry_planning_hard_hard006\database\enterprise\company_operation_status_detail.csv 70022647
D:\DSH\final_task_find_problem\case7\tmp\task_407_industry_planning_hard_hard006\database\enterprise\company_operation_yearly_status.csv 65472033
D:\DSH\final_task_find_problem\case7\tmp\task_407_industry_planning_hard_hard006\database\enterprise\company_profile.csv                  1783742
D:\DSH\final_task_find_problem\case7\tmp\task_407_industry_planning_hard_hard006\database\enterprise\company_profile_as.csv                242816
D:\DSH\final_task_find_problem\case7\tmp\task_407_industry_planning_hard_hard006\database\enterprise\company_profile_eu.csv                228500
D:\DSH\final_task_find_problem\case7\tmp\task_407_industry_planning_hard_hard006\database\enterprise\company_profile_na.csv                152112
D:\DSH\final_task_find_problem\case7\tmp\task_407_industry_planning_hard_hard006\database\enterprise\company_profile_oc.csv                 79246
D:\DSH\final_task_find_problem\case7\tmp\task_407_industry_planning_hard_hard006\database\industry\national_industry_status.csv           1472926
D:\DSH\final_task_find_problem\case7\tmp\task_407_industry_planning_hard_hard006\database\industry\national_industry_status_detail.csv    3631383
D:\DSH\final_task_find_problem\case7\tmp\task_407_industry_planning_hard_hard006\database\industry\national_industry_yearly_status.csv      55980
D:\DSH\final_task_find_problem\case7\tmp\task_407_industry_planning_hard_hard006\database\industry\regional_industry_status.csv          22504920
D:\DSH\final_task_find_problem\case7\tmp\task_407_industry_planning_hard_hard006\database\industry\regional_industry_status_detail.csv     287796
D:\DSH\final_task_find_problem\case7\tmp\task_407_industry_planning_hard_hard006\database\industry\regional_industry_yearly_status.csv     289546
D:\DSH\final_task_find_problem\case7\tmp\task_407_industry_planning_hard_hard006\database\policy\policy_release_status.csv                1109101
D:\DSH\final_task_find_problem\case7\tmp\task_407_industry_planning_hard_hard006\database\policy\policy_resource.csv                     20833614




```

### 6. assistant · `+6.0s`（距上一条 +2.0s）

<details><summary>思考</summary>

```markdown
Let's inspect headers of key files.
```

</details>

**`pwsh`**

```powershell
@'
import pandas as pd, os
files = [
 'database/internal_metrics.csv',
 'database/enterprise/company_core.csv',
 'database/enterprise/company_profile.csv',
 'database/enterprise/company_operation_yearly_status.csv',
 'database/enterprise/company_operation_status.csv',
 'database/industry/regional_industry_status.csv',
 'database/industry/regional_industry_status_detail.csv',
 'database/industry/regional_industry_yearly_status.csv',
 'database/industry/national_industry_yearly_status.csv',
 'database/policy/policy_release_status.csv',
 'database/policy/policy_resource.csv',
]
for f in files:
    df = pd.read_csv(f, nrows=3, encoding='utf-8-sig')
    print('====', f)
    print(list(df.columns))
    print(df.head(3).to_string()[:1500])
'@ | Out-File -Encoding utf8 inspect.py; python inspect.py
```

### 7. tool · `+9.0s`（距上一条 +3.0s）

**↳ `pwsh` 返回**

```text
[stderr]
Traceback (most recent call last):
  File "D:\DSH\final_task_find_problem\case7\tmp\task_407_industry_planning_hard_hard006\inspect.py", line 1, in <module>
    ﻿import pandas as pd, os
  File "C:\JRTAT\Environment\Anaconda\Lib\site-packages\pandas\__init__.py", line 11, in <module>
    __import__(_dependency)
  File "C:\JRTAT\Environment\Anaconda\Lib\site-packages\numpy\__init__.py", line 112, in <module>
    from numpy.__config__ import show_config
  File "C:\JRTAT\Environment\Anaconda\Lib\site-packages\numpy\__config__.py", line 4, in <module>
    from numpy._core._multiarray_umath import (
  File "C:\JRTAT\Environment\Anaconda\Lib\site-packages\numpy\_core\__init__.py", line 24, in <module>
    from . import multiarray
  File "C:\JRTAT\Environment\Anaconda\Lib\site-packages\numpy\_core\multiarray.py", line 11, in <module>
    from . import _multiarray_umath, overrides
  File "C:\JRTAT\Environment\Anaconda\Lib\site-packages\numpy\_core\overrides.py", line 4, in <module>
    import inspect
  File "D:\DSH\final_task_find_problem\case7\tmp\task_407_industry_planning_hard_hard006\inspect.py", line 16, in <module>
    df = pd.read_csv(f, nrows=3, encoding='utf-8-sig')
AttributeError: partially initialized module 'pandas' from 'C:\JRTAT\Environment\Anaconda\Lib\site-packages\pandas\__init__.py' has no attribute 'read_csv' (most likely due to a circular import)
[exit code: 1]
```

### 8. assistant · `+11.0s`（距上一条 +2.0s）

<details><summary>思考</summary>

```markdown
Name conflict with inspect.py. Rename.
```

</details>

**`pwsh`**

```powershell
Remove-Item inspect.py; @'
import pandas as pd, os
files = [
 'database/internal_metrics.csv',
 'database/enterprise/company_core.csv',
 'database/enterprise/company_profile.csv',
 'database/enterprise/company_operation_yearly_status.csv',
 'database/enterprise/company_operation_status.csv',
 'database/industry/regional_industry_status.csv',
 'database/industry/regional_industry_status_detail.csv',
 'database/industry/regional_industry_yearly_status.csv',
 'database/industry/national_industry_yearly_status.csv',
 'database/policy/policy_release_status.csv',
 'database/policy/policy_resource.csv',
]
for f in files:
    df = pd.read_csv(f, nrows=3, encoding='utf-8-sig')
    print('====', f)
    print(list(df.columns))
    print(df.head(3).to_string()[:1200])
'@ | Out-File -Encoding utf8 p1.py; python p1.py
```

### 9. tool · `+16.0s`（距上一条 +5.0s）

**↳ `pwsh` 返回**

```text
==== database/internal_metrics.csv
['id', 'interal_knowladge']
   id                                                                                                                                                                interal_knowladge
0   1  Concentration CRn: the proportion of the top n indicators, i.e., the ratio of the sum of the top n enterprises' indicator values to the total indicator value of that category.
1   2                                                 Enterprise concentration is measured as the province's enterprise count as a percentage of the national total for that industry.
2   3                                                                                                                                     HHI计算方式：将各指标报告占总报告值的比例记为份额，HHI=各份额的平方和×10000
==== database/enterprise/company_core.csv
['id', 'bmCode', 'year', 'hasRun', 'bmCoreVieContent', 'isDelete', 'createTime', 'updateTime']
      id  bmCode  year  hasRun                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  
==== database/enterprise/company_profile.csv
['id', 'year', 'bmCode', 'companyType', 'bmCompanyName', 'completedDate', 'listingDate', 'delistingDate', 'industryId', 'secondIndustryId', 'firstClassificationId', 'secondClassificationId', 'secondClassification', 'firstClassification', 'secondIndustry', 'industry', 'province', 'city', 'area', 'exchange', 'plate', 'ownership', 'multipleList', 'isResult', 'country', 'isDelete', 'companyStatusType', 'createTime', 'updateTime']
   id  year  bmCode companyType bmCompanyName completedDate listingDate  delistingDate  industryId  secondIndustryId  firstClassificationId  secondClassificationId  secondClassification  firstClassification secondIndustry         industry province city area exchange plate ownership  multipleList  isResult country  isDelete  companyStatusType         createTime          updateTime
0   1  2022  707889          沪深    花盈泰盛财富管理公司      2/7/1987  26/10/1991            NaN           7                34                      0                       0                   NaN                  NaN             银行              金融业      广东省  深圳市  罗湖区      深交所    主板      民营企业             0         1      中国         0                  0  7/9/2025 11:59:09  10/9/2025 14:24:34
1   2  2022  593565          沪深   万会锦盛房地产开发公司     11/4/1984   14/5/1991            NaN           4                 7                      0                       0                   NaN                  NaN             住宅             房地产业      广东省  深圳市  盐田区      深交所    主板    地方国有企业             1         1      中国         0                  0  7/9/2025 11:59:10  10/9/2025 14:24:34
2   3  2022  122887          沪深      众课科数软件公司    21
==== database/enterprise/company_operation_yearly_status.csv
['id', 'bmCode', 'targetName', 'targetUnit', 'value']
   id  bmCode              targetName targetUnit         value
0   1       1  一般风险准备(资产负债表)(半年度)(银行)          元  2.752800e+10
1   2       1   一般风险准备(资产负债表)(年报)(银行)          元  3.446800e+10
2   3       1    业务及管理费(利润表)(半年度)(银行)          元  1.577400e+10
==== database/enterprise/company_operation_status.csv
['id', 'year', 'bmCode', 'secondTargetNum', 'targetName', 'targetUnit', 'value', 'createTime', 'updateTime']
   id  year  bmCode secondTargetNum targetName targetUnit         value         createTime         updateTime
0   1  2022  707889          Y_EC_1      总资产金额          元  5.321515e+12  7/9/2025 20:09:53  7/9/2025 20:09:53
1   2  2022  707889          Y_EC_2       净利润额        十万元  4.551607e+05  7/9/2025 20:09:54  7/9/2025 20:09:54
2   3  2022  707889          Y_EC_4       雇员总数          人  4.422200e+04  7/9/2025 20:09:54  7/9/2025 20:09:54
==== database/industry/regional_industry_status.csv
['id', 'province', 'industryId', 'year', 'industry', 'targetName', 'value', 'createTime', 'updateTime', 'targetUnit']
   id province  industryId  year industry targetName  value          createTime          updateTime  targetUnit
0   1      广东省           1  2022    医药制造业       企业总数     51  17/9/2025 10:47:08  17/9/2025 10:47:08         NaN
1   2      广东省           0  2022      全行业    深交所企业数量    652  17/9/2025 10:47:08  5/11/2025 08:59:33         NaN
2   3      广东省           0  2022      全行业    港交所企业数量    352  17/9/2025 10:47:08  5/11/2025 08:59:33         NaN
==== database/industry/regional_industry_status_detail.csv
['id', 'province', 'industryId', 'industry', 'year', 'targetName', 'targetUnit', 'value']
   id province  industryId  industry  year               targetName targetUnit  value
0   1      上海市         NaN       NaN  2022  商品房:成交面积:上海（2022年1月10日）       万平方米   5.23
1   2      上海市         NaN       NaN  2022  商品房:成交面积:上海（2022年1月11日）       万平方米   4.52
2   3      上海市         NaN       NaN  2022  商品房:成交面积:上海（2022年1月12日）       万平方米   4.30
==== database/industry/regional_industry_yearly_status.csv
['id', 'province', 'industryId', 'industry', 'year', 'targetName', 'targetUnit', 'value']
    id province  industryId  industry  year               targetName targetUnit  value
0  280      广东省         NaN       NaN  2022  商品房:成交面积:广州（2022年2月19日）       万平方米   0.02
1  283      广东省         NaN       NaN  2022  商品房:成交面积:广州（2022年2月21日）       万平方米   0.02
2  402      广东省         NaN       NaN  2022  商品房:成交面积:深圳（2022年2月11日）       万平方米   0.02
==== database/industry/national_industry_yearly_status.csv
['id', 'industryId', 'industry', 'year', 'targetName', 'targetUnit', 'value']
   id  industryId  industry  year                    targetName targetUnit  value
0   1         NaN       NaN  2022                  CPI:当月同比（年度）          %   2.02
1   2         NaN       NaN  2022              CPI:消费品:当月同比（年度）          %   1.54
2   3         NaN       NaN  2022  TFT液晶面板:大尺寸:出货量:平板电脑:当月值（年度）        百万片  30.80
==== database/policy/policy_release_status.csv
['id', 'industryId', 'industry', 'targetName', 'value', 'createTime', 'updateTime', 'year', 'province']
   id  industryId  industry targetName  value          createTime          updateTime  year  province
0   1         NaN       NaN     发布政策数量    602  17/9/2025 11:04:50  17/9/2025 11:04:50  2022       NaN
1   2         NaN       NaN  国务院政策政策数量     23  17/9/2025 11:04:50  17/9/2025 11:04:50  2022       NaN
2   3         NaN       NaN   地方政策政策数量    392  17/9/2025 11:04:50  17/9/2025 11:04:50  2022       NaN
==== database/policy/policy_resource.csv
['id', 'title', 'content', 'clearContent', 'summary', 'attachmentList', 'originalUrl', 'writtenDate', 'publishDate', 'policyClassification', 'province', 'city', 'area', 'issueAuthor', 'createTime', 'updateTime', 'isDelete', 'machineSummary', 'industry']
   id                       title                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               

```

### 10. assistant · `+19.0s`（距上一条 +3.0s）

<details><summary>思考</summary>

```markdown
We need: 2022 R&D investment (研发投入) by company for 非金属矿物制品业 industry, in China mainland provinces, enterprises count >=5 per province. Growth rate median of each province's enterprises' R&D YoY change. Then 3-year CAGR projection to 2025.

Find R&D metric in company_operation_status (targetName). Let's list distinct targetName.

Also policy: identify provinces with provincial carbon peak / energy saving emission reduction special implementation plans specifically involving building materials industry green transformation. policy_resource with province and title/content. Need to search for terms like "碳达峰" "建材" "绿色转型" etc.

Let's explore.
```

</details>

**`pwsh`**

```powershell
@'
import pandas as pd
df = pd.read_csv('database/enterprise/company_operation_status.csv', usecols=['year','bmCode','secondTargetNum','targetName','targetUnit'], encoding='utf-8-sig')
print(df.shape)
print(df['year'].value_counts().head(20))
tn = df['targetName'].value_counts()
print(len(tn))
for k,v in tn.items():
    print(v, k)
'@ | Out-File -Encoding utf8 p2.py; python p2.py
```

### 11. tool · `+24.0s`（距上一条 +5.0s）

**↳ `pwsh` 返回**

```text
(353438, 5)
year
2022    353438
Name: count, dtype: int64
1012
2876 国家科技进步奖
2837 营业利润金额
2821 研发人员占比
2817 资本化研发投入
2816 雇员总数
2795 总资产
2793 省或部级科技进步奖
2788 年度中国发明专利授权数
2785 累计中国专利申请数
2783 参与起草行业标准
2781 年度PCT专利申请数
2780 研发人员同比增减幅
2778 营业收入金额
2778 研发投入同比增减幅
2776 营业收入同比增减幅
2772 营业利润同比增减幅
2771 研发投入占比增减幅
2767 累计中国发明专利失效数
2763 年度中国专利申请数
2762 省级企业科技创新奖
2759 累计PCT发明专利失效数
2759 研发投入金额
2756 净利润同比增减幅
2756 资本化研发投入同比增减幅
2755 净利润金额
2753 研发投入占比
2752 省或部级技术发明奖
2750 雇员同比增减幅
2742 累计中国发明专利授权数
2741 年度中国专利授权数
2739 年度中国发明专利申请数
2737 国际行业奖项
2736 政府奖励资金或补贴
2730 累计核心专利被引次数
2729 年度PCT发明专利申请数
2729 累计PCT发明专利申请数
2727 资产负债率
2726 累计PCT专利申请数
2719 省或部级自然科学奖
2717 研发人员数量
2712 国家技术发明奖
2711 累计中国发明专利申请数
2710 总负债
2701 累计所有专利被引用数
2700 公司市值
2697 国家自然科学奖
2663 省或部级科学技术奖
2658 参与起草国家标准
2134 国内发明专利申请累计
2132 国家技术发明奖项
2128 研发费用同比增减幅
2125 中国发明专利授权累计数
2112 PCT发明专利申请累计数
2112 国家自然科学奖项
2105 年度PCT发明专利申请量
2103 年度中国发明专利授权量
2101 净利润同比变化率
2094 当年中国发明专利申请数
2088 经营利润同比增减幅
2086 国家级自然科学奖
2083 PCT发明专利失效累计数
2082 核心专利被引累计次数
2081 资本化研发同比变化率
2079 研发人员同比变化率
2070 中国发明专利失效累计数
2065 研发费用占比增减幅
2062 年度中国发明专利申请量
2061 当年PCT发明专利申请数
2059 研发投入占比同比变化
2058 国内发明专利失效累计
2058 研发资本化同比增减幅
2056 核心专利引用累计
2054 国际发明专利申请累计
2053 国际发明专利失效累计
2051 国家级技术发明奖
2050 中国发明专利申请累计数
2038 净利同比增减幅
2036 研发人员数量同比增减幅
2035 营业利润同比变化率
2028 国内发明专利授权累计
2004 当年中国发明专利授权数
1989 研发投入同比变化率
1458 省级科学技术奖
1458 市场价值
1456 国内专利申请累计
1439 参与国家标准起草
1437 部级技术发明奖
1430 年度国内专利授权数
1426 专利被引用累计数
1424 专利引用累计数
1422 行业国际奖
1415 省级自然科学奖
1413 政府补助资金
1409 营收同比变动幅度
1409 年度国际专利申请数
1408 当年中国专利申请数
1408 员工同比增减幅
1408 参与行业标准起草
1405 研发人员总数
1405 负债率
1404 国标起草参与
1404 行业标准起草参与数
1402 研发费用占比
1399 省部级自然科学奖
1399 省部级科学技术奖
1399 总负债率
1398 研发人员数
1395 国际专利申请累计
1394 国家标准起草参与数
1393 资本化研发费用
1390 PCT专利累计申请数
1390 经营利润金额
1384 PCT专利申请累计数
1383 省级企业创新奖
1383 研发投入比例
1381 政府补贴
1379 年度中国专利授权量
1379 省级科技创新奖
1378 公司总市值
1378 部级科技进步奖
1377 省部级技术发明奖
1375 部级科学技术奖
1375 研发人员规模
1373 职工同比变化率
1373 研发人员比重
1371 省企业科技创新奖
1368 国际行业奖
1368 国际奖项
1367 年度国内专利申请数
1366 营业收入同比变化率
1365 政府奖励或补贴
1364 省部级科技进步奖
1364 资产负债比率
1364 雇员数量同比变动
1362 部级自然科学奖
1361 国家科技进步奖项
1361 国家级科技进步奖
1360 省级科技进步奖
1360 当年PCT专利申请数
1359 研发人员比例
1359 市值
1357 年度中国专利申请量
1357 研发支出占比
1349 营业利润
1348 中国专利申请累计数
1345 年度PCT专利申请量
1345 当年中国专利授权数
1344 营收同比增减幅
1344 所有专利被引次数累计
1344 资本化研发支出
1342 研发人员占员工比
1341 研发资本化金额
1329 省级技术发明奖
1319 营业利润总额
1306 中国专利累计申请数
1300 行标起草参与
1297 国家科技奖
1101 负债总额度
1084 研发支出金额
1079 营收额
1073 负债总额
1071 职工总数
1061 净利润额
1044 净利润总额
1042 资产总额
1039 资产总额度
1032 总负债金额
1031 营业收入总额
1030 研发费用金额
1029 在职员工数
1027 资产合计
1027 净利润
1020 研发投入
1008 净利金额
1004 营收金额
1003 营业收入
1002 研发投入总额
998 员工总数
992 总资产金额
981 雇员人数
979 负债合计
110 市值(年度:取年末最后交易日所在月)
110 成交量(年度合计:由月度加总)
110 成交金额(年度合计:由月度加总)
110 收盘价(年度:取年末最后交易日所在月)
107 其他应付款(资产负债表)(半年度)(一般工商业)
107 其他应付款(资产负债表)(年报)(一般工商业)
107 其他应收款(资产负债表)(年报)(一般工商业)
107 净利润(净亏损以“－”号填列)(利润表)(半年度)(一般工商业)
107 净利润(净亏损以“－”号填列)(利润表)(年报)(一般工商业)
107 利润总额(亏损总额以“－”号填列)(利润表)(半年度)(一般工商业)
107 利润总额(亏损总额以“－”号填列)(利润表)(年报)(一般工商业)
107 加:期初现金及现金等价物余额(现金流量表)(半年度)(一般工商业)
107 加:期初现金及现金等价物余额(现金流量表)(年报)(一般工商业)
107 固定资产(资产负债表)(年报)(一般工商业)
107 基本每股收益(利润表)(半年度)(一般工商业)
107 基本每股收益(利润表)(年报)(一般工商业)
107 实收资本(或股本)(资产负债表)(半年度)(一般工商业)
107 实收资本(或股本)(资产负债表)(年报)(一般工商业)
107 应交税费(资产负债表)(年报)(一般工商业)
107 应付职工薪酬(资产负债表)(年报)(一般工商业)
107 应收账款(资产负债表)(年报)(一般工商业)
107 归属于母公司所有者(或股东)的净利润(利润表)(半年度)(一般工商业)
107 归属于母公司所有者(或股东)的净利润(利润表)(年报)(一般工商业)
107 归属于母公司所有者(或股东)的综合收益总额(利润表)(半年度)(一般工商业)
107 归属于母公司所有者(或股东)的综合收益总额(利润表)(年报)(一般工商业)
107 归属于母公司所有者权益合计(资产负债表)(半年度)(一般工商业)
107 归属于母公司所有者权益合计(资产负债表)(年报)(一般工商业)
107 所得税费用(利润表)(年报)(一般工商业)
107 所有者权益(或股东权益)合计(资产负债表)(半年度)(一般工商业)
107 所有者权益(或股东权益)合计(资产负债表)(年报)(一般工商业)
107 投资活动产生的现金流量净额(现金流量表)(半年度)(一般工商业)
107 投资活动产生的现金流量净额(现金流量表)(年报)(一般工商业)
107 投资活动现金流出小计(现金流量表)(半年度)(一般工商业)
107 投资活动现金流出小计(现金流量表)(年报)(一般工商业)
107 支付其他与经营活动有关的现金(现金流量表)(半年度)(一般工商业)
107 支付其他与经营活动有关的现金(现金流量表)(年报)(一般工商业)
107 支付的各项税费(现金流量表)(半年度)(一般工商业)
107 支付的各项税费(现金流量表)(年报)(一般工商业)
107 支付给职工以及为职工支付的现金(现金流量表)(半年度)(一般工商业)
107 支付给职工以及为职工支付的现金(现金流量表)(年报)(一般工商业)
107 收到其他与经营活动有关的现金(现金流量表)(半年度)(一般工商业)
107 收到其他与经营活动有关的现金(现金流量表)(年报)(一般工商业)
107 期末现金及现金等价物余额(现金流量表)(半年度)(一般工商业)
107 期末现金及现金等价物余额(现金流量表)(年报)(一般工商业)
106 其他应收款(资产负债表)(半年度)(一般工商业)
106 应交税费(资产负债表)(半年度)(一般工商业)
106 应付职工薪酬(资产负债表)(半年度)(一般工商业)
106 应付账款(资产负债表)(半年度)(一般工商业)
106 应付账款(资产负债表)(年报)(一般工商业)
106 应收账款(资产负债表)(半年度)(一般工商业)
106 所得税费用(利润表)(半年度)(一般工商业)
106 无形资产(资产负债表)(年报)(一般工商业)
106 未分配利润(资产负债表)(半年度)(一般工商业)
106 未分配利润(资产负债表)(年报)(一般工商业)
106 流动负债合计(资产负债表)(半年度)(一般工商业)
106 流动负债合计(资产负债表)(年报)(一般工商业)
106 流动资产合计(资产负债表)(半年度)(一般工商业)
106 流动资产合计(资产负债表)(年报)(一般工商业)
106 现金及现金等价物净增加额(现金流量表)(半年度)(一般工商业)
106 现金及现金等价物净增加额(现金流量表)(年报)(一般工商业)
106 管理费用(利润表)(半年度)(一般工商业)
106 管理费用(利润表)(年报)(一般工商业)
106 经营活动产生的现金流量净额(现金流量表)(半年度)(一般工商业)
106 经营活动产生的现金流量净额(现金流量表)(年报)(一般工商业)
106 经营活动现金流入小计(现金流量表)(半年度)(一般工商业)
106 经营活动现金流入小计(现金流量表)(年报)(一般工商业)
106 经营活动现金流出小计(现金流量表)(半年度)(一般工商业)
106 经营活动现金流出小计(现金流量表)(年报)(一般工商业)
106 综合收益总额(利润表)(半年度)(一般工商业)
106 综合收益总额(利润表)(年报)(一般工商业)
106 营业利润(亏损以“－”号填列)(利润表)(半年度)(一般工商业)
106 营业利润(亏损以“－”号填列)(利润表)(年报)(一般工商业)
106 营业外支出(利润表)(半年度)(一般工商业)
106 营业外支出(利润表)(年报)(一般工商业)
106 营业外收入(利润表)(半年度)(一般工商业)
106 营业外收入(利润表)(年报)(一般工商业)
106 营业总成本(利润表)(半年度)(一般工商业)
106 营业总成本(利润表)(年报)(一般工商业)
106 营业总收入(利润表)(半年度)(一般工商业)
106 营业总收入(利润表)(年报)(一般工商业)
106 营业支出(利润表)(半年度)(一般工商业)
106 营业支出(利润表)(年报)(一般工商业)
106 营业收入(利润表)(半年度)(一般工商业)
106 营业收入(利润表)(年报)(一般工商业)
106 营业税金及附加(利润表)(半年度)(一般工商业)
106 营业税金及附加(利润表)(年报)(一般工商业)
106 负债合计(资产负债表)(半年度)(一般工商业)
106 负债合计(资产负债表)(年报)(一般工商业)
106 负债和所有者权益(或股东权益)总计(资产负债表)(半年度)(一般工商业)
106 负债和所有者权益(或股东权益)总计(资产负债表)(年报)(一般工商业)
106 财务费用(利润表)(半年度)(一般工商业)
106 财务费用(利润表)(年报)(一般工商业)
106 货币资金(资产负债表)(半年度)(一般工商业)
106 货币资金(资产负债表)(年报)(一般工商业)
106 购建固定资产、无形资产和其他长期资产支付的现金(现金流量表)(半年度)(一般工商业)
106 购建固定资产、无形资产和其他长期资产支付的现金(现金流量表)(年报)(一般工商业)
106 资产减值损失(利润表)(年报)(一般工商业)
106 资产总计(资产负债表)(半年度)(一般工商业)
106 资产总计(资产负债表)(年报)(一般工商业)
106 资本公积(资产负债表)(半年度)(一般工商业)
106 资本公积(资产负债表)(年报)(一般工商业)
106 销售商品、提供劳务收到的现金(现金流量表)(半年度)(一般工商业)
106 销售商品、提供劳务收到的现金(现金流量表)(年报)(一般工商业)
106 非流动资产合计(资产负债表)(年报)(一般工商业)
105 固定资产(资产负债表)(半年度)(一般工商业)
105 存货(资产负债表)(半年度)(一般工商业)
105 存货(资产负债表)(年报)(一般工商业)
105 盈余公积(资产负债表)(半年度)(一般工商业)
105 筹资活动产生的现金流量净额(现金流量表)(年报)(一般工商业)
105 购买商品、接受劳务支付的现金(现金流量表)(半年度)(一般工商业)
105 购买商品、接受劳务支付的现金(现金流量表)(年报)(一般工商业)
105 非流动资产合计(资产负债表)(半年度)(一般工商业)
105 预付款项(资产负债表)(半年度)(一般工商业)
105 预付款项(资产负债表)(年报)(一般工商业)
105 预收款项(资产负债表)(年报)(一般工商业)
104 分配股利、利润或偿付利息支付的现金(现金流量表)(年报)(一般工商业)
104 投资活动现金流入小计(现金流量表)(年报)(一般工商业)
104 无形资产(资产负债表)(半年度)(一般工商业)
104 盈余公积(资产负债表)(年报)(一般工商业)
104 稀释每股收益(利润表)(半年度)(一般工商业)
104 稀释每股收益(利润表)(年报)(一般工商业)
104 筹资活动产生的现金流量净额(现金流量表)(半年度)(一般工商业)
104 筹资活动现金流出小计(现金流量表)(年报)(一般工商业)
104 预收款项(资产负债表)(半年度)(一般工商业)
103 递延所得税资产(资产负债表)(年报)(一般工商业)
103 非流动负债合计(资产负债表)(半年度)(一般工商业)
103 非流动负债合计(资产负债表)(年报)(一般工商业)
102 其他流动资产(资产负债表)(年报)(一般工商业)
102 少数股东损益(利润表)(年报)(一般工商业)
102 少数股东权益(资产负债表)(年报)(一般工商业)
102 归属于少数股东的综合收益总额(利润表)(年报)(一般工商业)
102 销售费用(利润表)(年报)(一般工商业)
101 分配股利、利润或偿付利息支付的现金(现金流量表)(半年度)(一般工商业)
101 投资收益(损失以“－”号填列)(利润表)(年报)(一般工商业)
101 筹资活动现金流出小计(现金流量表)(半年度)(一般工商业)
101 销售费用(利润表)(半年度)(一般工商业)
100 筹资活动现金流入小计(现金流量表)(年报)(一般工商业)
100 递延所得税资产(资产负债表)(半年度)(一般工商业)
100 长期待摊费用(资产负债表)(年报)(一般工商业)
99 处置固定资产、无形资产和其他长期资产收回的现金净额(现金流量表)(年报)(一般工商业)
99 少数股东损益(利润表)(半年度)(一般工商业)
99 少数股东权益(资产负债表)(半年度)(一般工商业)
99 归属于少数股东的综合收益总额(利润表)(半年度)(一般工商业)
99 投资活动现金流入小计(现金流量表)(半年度)(一般工商业)
98 资产减值损失(利润表)(半年度)(一般工商业)
98 长期待摊费用(资产负债表)(半年度)(一般工商业)
97 持续经营净利润(利润表)(年报)(一般工商业)
96 偿还债务支付的现金(现金流量表)(年报)(一般工商业)
94 取得借款收到的现金(现金流量表)(年报)(一般工商业)
94 投资收益(损失以“－”号填列)(利润表)(半年度)(一般工商业)
94 筹资活动现金流入小计(现金流量表)(半年度)(一般工商业)
92 在建工程(资产负债表)(半年度)(一般工商业)
91 偿还债务支付的现金(现金流量表)(半年度)(一般工商业)
91 在建工程(资产负债表)(年报)(一般工商业)
90 其他流动资产(资产负债表)(半年度)(一般工商业)
89 非流动资产处置损失(利润表)(半年度)(一般工商业)
88 取得借款收到的现金(现金流量表)(半年度)(一般工商业)
88 取得投资收益收到的现金(现金流量表)(年报)(一般工商业)
88 处置固定资产、无形资产和其他长期资产收回的现金净额(现金流量表)(半年度)(一般工商业)
86 其他非流动资产(资产负债表)(年报)(一般工商业)
86 投资支付的现金(现金流量表)(年报)(一般工商业)
86 短期借款(资产负债表)(年报)(一般工商业)
84 汇率变动对现金及现金等价物的影响(现金流量表)(年报)(一般工商业)
84 资产处置收益(利润表)(年报)(一般工商业)
83 可供出售金融资产(资产负债表)(年报)(一般工商业)
82 可供出售金融资产(资产负债表)(半年度)(一般工商业)
82 短期借款(资产负债表)(半年度)(一般工商业)
81 其中:对联营企业和合营企业的投资收益(利润表)(年报)(一般工商业)
81 长期股权投资(资产负债表)(年报)(一般工商业)
80 应付利息(资产负债表)(年报)(一般工商业)
80 投资性房地产(资产负债表)(年报)(一般工商业)
79 递延所得税负债(资产负债表)(年报)(一般工商业)
79 支付其他与筹资活动有关的现金(现金流量表)(年报)(一般工商业)
78 投资性房地产(资产负债表)(半年度)(一般工商业)
78 长期股权投资(资产负债表)(半年度)(一般工商业)
77 汇率变动对现金及现金等价物的影响(现金流量表)(半年度)(一般工商业)
77 长期借款(资产负债表)(年报)(一般工商业)
77 递延收益(资产负债表)(年报)(一般工商业)
76 应付利息(资产负债表)(半年度)(一般工商业)
76 递延所得税负债(资产负债表)(半年度)(一般工商业)
74 一年内到期的非流动负债(资产负债表)(年报)(一般工商业)
74 其他综合收益(利润表)(年报)(一般工商业)
74 其他综合收益(资产负债表)(年报)(一般工商业)
74 长期借款(资产负债表)(半年度)(一般工商业)
72 一年内到期的非流动负债(资产负债表)(半年度)(一般工商业)
72 取得投资收益收到的现金(现金流量表)(半年度)(一般工商业)
72 应收票据(资产负债表)(半年度)(一般工商业)
72 应收票据(资产负债表)(年报)(一般工商业)
71 其他综合收益(资产负债表)(半年度)(一般工商业)
71 其他非流动资产(资产负债表)(半年度)(一般工商业)
71 收到的税费返还(现金流量表)(年报)(一般工商业)
70 递延收益(资产负债表)(半年度)(一般工商业)
69 投资支付的现金(现金流量表)(半年度)(一般工商业)
69 收回投资收到的现金(现金流量表)(年报)(一般工商业)
69 收到其他与筹资活动有关的现金(现金流量表)(年报)(一般工商业)
68 支付其他与筹资活动有关的现金(现金流量表)(半年度)(一般工商业)
67 其中:对联营企业和合营企业的投资收益(利润表)(半年度)(一般工商业)
67 其他综合收益(利润表)(半年度)(一般工商业)
66 收到其他与投资活动有关的现金(现金流量表)(年报)(一般工商业)
65 收到的税费返还(现金流量表)(半年度)(一般工商业)
63 吸收投资收到的现金(现金流量表)(年报)(一般工商业)
63 应付股利(资产负债表)(半年度)(一般工商业)
62 应付票据(资产负债表)(年报)(一般工商业)
59 商誉(资产负债表)(年报)(一般工商业)
59 应付票据(资产负债表)(半年度)(一般工商业)
57 商誉(资产负债表)(半年度)(一般工商业)
56 应付股利(资产负债表)(年报)(一般工商业)
54 支付其他与投资活动有关的现金(现金流量表)(年报)(一般工商业)
51 收到其他与筹资活动有关的现金(现金流量表)(半年度)(一般工商业)
48 长期应付款(资产负债表)(半年度)(一般工商业)
47 其中:子公司吸收少数股东投资收到的现金(现金流量表)(年报)(一般工商业)
46 其中:子公司支付给少数股东的股利、利润(现金流量表)(年报)(一般工商业)
46 收回投资收到的现金(现金流量表)(半年度)(一般工商业)
46 长期应付款(资产负债表)(年报)(一般工商业)
45 应收利息(资产负债表)(年报)(一般工商业)
44 收到其他与投资活动有关的现金(现金流量表)(半年度)(一般工商业)
41 预计负债(资产负债表)(年报)(一般工商业)
41 公允价值变动收益(损失以“－”号填列)(利润表)(年报)(一般工商业)
40 吸收投资收到的现金(现金流量表)(半年度)(一般工商业)
39 取得子公司及其他营业单位支付的现金净额(现金流量表)(年报)(一般工商业)
39 其他流动负债(资产负债表)(年报)(一般工商业)
37 其他流动负债(资产负债表)(半年度)(一般工商业)
35 处置子公司及其他营业单位收到的现金净额(现金流量表)(年报)(一般工商业)
33 应收利息(资产负债表)(半年度)(一般工商业)
31 应付债券(资产负债表)(半年度)(一般工商业)
31 专项储备(资产负债表)(年报)(一般工商业)
30 其中:子公司吸收少数股东投资收到的现金(现金流量表)(半年度)(一般工商业)
30 其中:子公司支付给少数股东的股利、利润(现金流量表)(半年度)(一般工商业)
30 预计负债(资产负债表)(半年度)(一般工商业)
29 支付其他与投资活动有关的现金(现金流量表)(半年度)(一般工商业)
29 长期应收款(资产负债表)(年报)(一般工商业)
29 公允价值变动收益(损失以“－”号填列)(利润表)(半年度)(一般工商业)
29 专项储备(资产负债表)(半年度)(一般工商业)
28 取得子公司及其他营业单位支付的现金净额(现金流量表)(半年度)(一般工商业)
27 应付债券(资产负债表)(年报)(一般工商业)
26 一年内到期的非流动资产(资产负债表)(年报)(一般工商业)
26 长期应付职工薪酬(资产负债表)(半年度)(一般工商业)
26 长期应付职工薪酬(资产负债表)(年报)(一般工商业)
25 发行债券收到的现金(现金流量表)(年报)(一般工商业)
25 长期应收款(资产负债表)(半年度)(一般工商业)
25 研发支出(资产负债表)(半年度)(一般工商业)
24 其他非流动负债(资产负债表)(半年度)(一般工商业)
23 其他非流动负债(资产负债表)(年报)(一般工商业)
23 交易性金融资产(资产负债表)(半年度)(一般工商业)
23 交易性金融资产(资产负债表)(年报)(一般工商业)
23 应收股利(资产负债表)(半年度)(一般工商业)
22 专项应付款(资产负债表)(半年度)(一般工商业)
22 研发支出(资产负债表)(年报)(一般工商业)
21 专项应付款(资产负债表)(年报)(一般工商业)
20 处置子公司及其他营业单位收到的现金净额(现金流量表)(半年度)(一般工商业)
20 一年内到期的非流动资产(资产负债表)(半年度)(一般工商业)
19 应收股利(资产负债表)(年报)(一般工商业)
18 工程物资(资产负债表)(年报)(一般工商业)
17 工程物资(资产负债表)(半年度)(一般工商业)
15 固定资产清理(资产负债表)(年报)(一般工商业)
15 交易性金融负债(资产负债表)(半年度)(一般工商业)
12 发行债券收到的现金(现金流量表)(半年度)(一般工商业)
12 收取利息、手续费及佣金的现金(现金流量表)(年报)(一般工商业)
12 终止经营净利润(利润表)(年报)(一般工商业)
11 利息收入(利润表)(年报)(一般工商业)
11 固定资产清理(资产负债表)(半年度)(一般工商业)
10 客户贷款及垫款净增加额(现金流量表)(年报)(一般工商业)
10 收取利息、手续费及佣金的现金(现金流量表)(半年度)(一般工商业)
10 非流动资产处置损失(利润表)(年报)(一般工商业)
9 衍生金融资产(资产负债表)(年报)(一般工商业)
9 利息收入(利润表)(半年度)(一般工商业)
9 客户贷款及垫款净增加额(现金流量表)(半年度)(一般工商业)
9 流动资产的特殊项目(资产负债表)(半年度)(一般工商业)
8 划分为持有待售的资产(资产负债表)(年报)(一般工商业)
8 交易性金融负债(资产负债表)(年报)(一般工商业)
7 衍生金融资产(资产负债表)(半年度)(一般工商业)
7 减:库存股(资产负债表)(年报)(一般工商业)
7 手续费及佣金支出(利润表)(年报)(一般工商业)
7 支付利息、手续费及佣金的现金(现金流量表)(年报)(一般工商业)
6 发放委托贷款及垫款(资产负债表)(半年度)(一般工商业)
6 发放委托贷款及垫款(资产负债表)(年报)(一般工商业)
6 衍生金融负债(资产负债表)(半年度)(一般工商业)
6 流动资产的特殊项目(资产负债表)(年报)(一般工商业)
6 流动负债的特殊项目(资产负债表)(年报)(一般工商业)
6 支付利息、手续费及佣金的现金(现金流量表)(半年度)(一般工商业)
6 利息支出(利润表)(年报)(一般工商业)
5 生产性生物资产(资产负债表)(年报)(一般工商业)
5 划分为持有待售的资产(资产负债表)(半年度)(一般工商业)
5 手续费及佣金支出(利润表)(半年度)(一般工商业)
5 生产性生物资产(资产负债表)(半年度)(一般工商业)
5 衍生金融负债(资产负债表)(年报)(一般工商业)
5 吸收存款(资产负债表)(年报)(一般工商业)
5 其他权益工具(资产负债表)(年报)(一般工商业)
5 减:库存股(资产负债表)(半年度)(一般工商业)
5 手续费及佣金收入(利润表)(年报)(一般工商业)
5 流动负债的特殊项目(资产负债表)(半年度)(一般工商业)
5 归属于母公司所有者权益特殊项目(资产负债表)(半年度)(一般工商业)
5 利息支出(利润表)(半年度)(一般工商业)
4 筹资活动流出特殊项目(现金流量表)(年报)(一般工商业)
4 吸收存款(资产负债表)(半年度)(一般工商业)
4 永续债(资产负债表)(年报)(一般工商业)
4 一般风险准备(资产负债表)(年报)(一般工商业)
4 手续费及佣金收入(利润表)(半年度)(一般工商业)
4 其他收益(利润表)(年报)(一般工商业)
3 持有至到期投资(资产负债表)(年报)(一般工商业)
3 其他权益工具(资产负债表)(半年度)(一般工商业)
3 非流动资产的特殊项目(资产负债表)(半年度)(一般工商业)
3 非流动资产的特殊项目(资产负债表)(年报)(一般工商业)
3 一般风险准备(资产负债表)(半年度)(一般工商业)
3 卖出回购金融资产款(资产负债表)(半年度)(一般工商业)
3 卖出回购金融资产款(资产负债表)(年报)(一般工商业)
3 回购业务资金净增加额(现金流量表)(年报)(一般工商业)
3 应付手续费及佣金(资产负债表)(年报)(一般工商业)
3 经营活动流出特殊项目(现金流量表)(年报)(一般工商业)
3 结算备付金(资产负债表)(年报)(一般工商业)
3 存放中央银行和同业款项净增加额(现金流量表)(半年度)(一般工商业)
3 存放中央银行和同业款项净增加额(现金流量表)(年报)(一般工商业)
3 客户存款和同业存放款项净增加额(现金流量表)(半年度)(一般工商业)
3 客户存款和同业存放款项净增加额(现金流量表)(年报)(一般工商业)
3 汇兑收益(损失以“-”号填列)(利润表)(半年度)(一般工商业)
3 汇兑收益(损失以“-”号填列)(利润表)(年报)(一般工商业)
3 划分为持有待售的负债(资产负债表)(年报)(一般工商业)
3 质押贷款净增加额(现金流量表)(年报)(一般工商业)
2 筹资活动流出特殊项目(现金流量表)(半年度)(一般工商业)
2 油气资产(资产负债表)(年报)(一般工商业)
2 营业总成本的调整金额(利润表)(半年度)(一般工商业)
2 投资活动流入特殊项目(现金流量表)(半年度)(一般工商业)
2 非流动负债的特殊项目(资产负债表)(半年度)(一般工商业)
2 非流动负债的特殊项目(资产负债表)(年报)(一般工商业)
2 买入返售金融资产(资产负债表)(年报)(一般工商业)
2 代理买卖证券款(资产负债表)(年报)(一般工商业)
2 保险合同准备金(资产负债表)(年报)(一般工商业)
2 分保费用(利润表)(年报)(一般工商业)
2 回购业务资金净增加额(现金流量表)(半年度)(一般工商业)
2 处置交易性金融资产净增加额(现金流量表)(年报)(一般工商业)
2 已赚保费(利润表)(年报)(一般工商业)
2 应付分保账款(资产负债表)(年报)(一般工商业)
2 应付手续费及佣金(资产负债表)(半年度)(一般工商业)
2 应收保费(资产负债表)(年报)(一般工商业)
2 应收分保合同准备金(资产负债表)(年报)(一般工商业)
2 应收分保账款(资产负债表)(年报)(一般工商业)
2 拆入资金(资产负债表)(年报)(一般工商业)
2 拆入资金净增加额(现金流量表)(年报)(一般工商业)
2 持有至到期投资(资产负债表)(半年度)(一般工商业)
2 提取保险合同准备金净额(利润表)(年报)(一般工商业)
2 支付原保险合同赔付款项的现金(现金流量表)(年报)(一般工商业)
2 收到原保险合同保费取得的现金(现金流量表)(年报)(一般工商业)
2 经营活动流入特殊项目(现金流量表)(年报)(一般工商业)
2 结算备付金(资产负债表)(半年度)(一般工商业)
2 赔付支出净额(利润表)(年报)(一般工商业)
2 拆出资金(资产负债表)(年报)(一般工商业)
2 永续债(资产负债表)(半年度)(一般工商业)
2 向中央银行借款(资产负债表)(半年度)(一般工商业)
2 向中央银行借款(资产负债表)(年报)(一般工商业)
2 向中央银行借款净增加额(现金流量表)(半年度)(一般工商业)
2 向中央银行借款净增加额(现金流量表)(年报)(一般工商业)
1 一般风险准备(资产负债表)(半年度)(银行)
1 一般风险准备(资产负债表)(年报)(银行)
1 业务及管理费(利润表)(半年度)(银行)
1 业务及管理费(利润表)(年报)(银行)
1 买入返售金融资产(资产负债表)(半年度)(银行)
1 买入返售金融资产(资产负债表)(年报)(银行)
1 交易性金融负债(资产负债表)(半年度)(银行)
1 交易性金融负债(资产负债表)(年报)(银行)
1 交易性金融资产(资产负债表)(半年度)(银行)
1 交易性金融资产(资产负债表)(年报)(银行)
1 偿还债务支付的现金(现金流量表)(半年度)(银行)
1 偿还债务支付的现金(现金流量表)(年报)(银行)
1 公允价值变动收益(损失以“－”号填列)(利润表)(半年度)(银行)
1 公允价值变动收益(损失以“－”号填列)(利润表)(年报)(银行)
1 其中:对联营企业和合营企业的投资收益(利润表)(半年度)(银行)
1 其中:对联营企业和合营企业的投资收益(利润表)(年报)(银行)
1 其中：优先股(资产负债表)(半年度)(银行)
1 其中：优先股(资产负债表)(年报)(银行)
1 其他业务收入(利润表)(半年度)(银行)
1 其他业务收入(利润表)(年报)(银行)
1 其他权益工具(资产负债表)(半年度)(银行)
1 其他权益工具(资产负债表)(年报)(银行)
1 其他综合收益(利润表)(半年度)(银行)
1 其他综合收益(利润表)(年报)(银行)
1 其他综合收益(资产负债表)(半年度)(银行)
1 其他综合收益(资产负债表)(年报)(银行)
1 其他负债(资产负债表)(半年度)(银行)
1 其他负债(资产负债表)(年报)(银行)
1 其他资产(资产负债表)(半年度)(银行)
1 其他资产(资产负债表)(年报)(银行)
1 净利润(净亏损以“－”号填列)(利润表)(半年度)(银行)
1 净利润(净亏损以“－”号填列)(利润表)(年报)(银行)
1 分配股利、利润或偿付利息支付的现金(现金流量表)(半年度)(银行)
1 分配股利、利润或偿付利息支付的现金(现金流量表)(年报)(银行)
1 利息净收入(利润表)(半年度)(银行)
1 利息净收入(利润表)(年报)(银行)
1 利息支出(利润表)(半年度)(银行)
1 利息支出(利润表)(年报)(银行)
1 利息收入(利润表)(半年度)(银行)
1 利息收入(利润表)(年报)(银行)
1 利润总额(亏损总额以“－”号填列)(利润表)(半年度)(银行)
1 利润总额(亏损总额以“－”号填列)(利润表)(年报)(银行)
1 加:期初现金及现金等价物余额(现金流量表)(半年度)(银行)
1 加:期初现金及现金等价物余额(现金流量表)(年报)(银行)
1 卖出回购金融资产款(资产负债表)(半年度)(银行)
1 卖出回购金融资产款(资产负债表)(年报)(银行)
1 发放委托贷款及垫款(资产负债表)(半年度)(银行)
1 发放委托贷款及垫款(资产负债表)(年报)(银行)
1 发行债券收到的现金(现金流量表)(半年度)(银行)
1 发行债券收到的现金(现金流量表)(年报)(银行)
1 取得投资收益收到的现金(现金流量表)(半年度)(银行)
1 取得投资收益收到的现金(现金流量表)(年报)(银行)
1 可供出售金融资产(资产负债表)(半年度)(银行)
1 可供出售金融资产(资产负债表)(年报)(银行)
1 同业及其他金融机构存放款项(资产负债表)(半年度)(银行)
1 同业及其他金融机构存放款项(资产负债表)(年报)(银行)
1 向中央银行借款(资产负债表)(半年度)(银行)
1 向中央银行借款(资产负债表)(年报)(银行)
1 向中央银行借款净增加额(现金流量表)(半年度)(银行)
1 向中央银行借款净增加额(现金流量表)(年报)(银行)
1 向其他金融机构拆入资金净减少额(现金流量表)(半年度)(银行)
1 向其他金融机构拆入资金净增加额(现金流量表)(年报)(银行)
1 向其他金融机构拆出资金净减少额(现金流量表)(半年度)(银行)
1 向其他金融机构拆出资金净减少额(现金流量表)(年报)(银行)
1 向其他金融机构拆出资金净增加额(现金流量表)(半年度)(银行)
1 向其他金融机构拆出资金净增加额(现金流量表)(年报)(银行)
1 吸收存款(资产负债表)(半年度)(银行)
1 吸收存款(资产负债表)(年报)(银行)
1 商誉(资产负债表)(半年度)(银行)
1 商誉(资产负债表)(年报)(银行)
1 固定资产(资产负债表)(半年度)(银行)
1 固定资产(资产负债表)(年报)(银行)
1 基本每股收益(利润表)(半年度)(银行)
1 基本每股收益(利润表)(年报)(银行)
1 处置固定资产、无形资产和其他长期资产收回的现金净额(现金流量表)(年报)(银行)
1 存放中央银行和同业款项净增加额(现金流量表)(半年度)(银行)
1 存放中央银行和同业款项净增加额(现金流量表)(年报)(银行)
1 存放同业款项(资产负债表)(半年度)(银行)
1 存放同业款项(资产负债表)(年报)(银行)
1 实收资本(或股本)(资产负债表)(半年度)(银行)
1 实收资本(或股本)(资产负债表)(年报)(银行)
1 客户存款和同业存放款项净增加额(现金流量表)(半年度)(银行)
1 客户存款和同业存放款项净增加额(现金流量表)(年报)(银行)
1 客户贷款及垫款净增加额(现金流量表)(半年度)(银行)
1 客户贷款及垫款净增加额(现金流量表)(年报)(银行)
1 应交税费(资产负债表)(半年度)(银行)
1 应交税费(资产负债表)(年报)(银行)
1 应付债券(资产负债表)(半年度)(银行)
1 应付债券(资产负债表)(年报)(银行)
1 应付利息(资产负债表)(半年度)(银行)
1 应付利息(资产负债表)(年报)(银行)
1 应付职工薪酬(资产负债表)(半年度)(银行)
1 应付职工薪酬(资产负债表)(年报)(银行)
1 应收利息(资产负债表)(半年度)(银行)
1 应收利息(资产负债表)(年报)(银行)
1 应收款项类投资(资产负债表)(半年度)(银行)
1 应收款项类投资(资产负债表)(年报)(银行)
1 归属于母公司所有者(或股东)的净利润(利润表)(半年度)(银行)
1 归属于母公司所有者(或股东)的净利润(利润表)(年报)(银行)
1 归属于母公司所有者(或股东)的综合收益总额(利润表)(半年度)(银行)
1 归属于母公司所有者(或股东)的综合收益总额(利润表)(年报)(银行)
1 归属于母公司所有者权益合计(资产负债表)(半年度)(银行)
1 归属于母公司所有者权益合计(资产负债表)(年报)(银行)
1 所得税费用(利润表)(半年度)(银行)
1 所得税费用(利润表)(年报)(银行)
1 所有者权益(或股东权益)合计(资产负债表)(半年度)(银行)
1 所有者权益(或股东权益)合计(资产负债表)(年报)(银行)
1 手续费及佣金净收入(利润表)(半年度)(银行)
1 手续费及佣金净收入(利润表)(年报)(银行)
1 手续费及佣金支出(利润表)(半年度)(银行)
1 手续费及佣金支出(利润表)(年报)(银行)
1 手续费及佣金收入(利润表)(半年度)(银行)
1 手续费及佣金收入(利润表)(年报)(银行)
1 投资性房地产(资产负债表)(半年度)(银行)
1 投资性房地产(资产负债表)(年报)(银行)
1 投资支付的现金(现金流量表)(半年度)(银行)
1 投资支付的现金(现金流量表)(年报)(银行)
1 投资收益(损失以“－”号填列)(利润表)(半年度)(银行)
1 投资收益(损失以“－”号填列)(利润表)(年报)(银行)
1 投资活动产生的现金流量净额(现金流量表)(半年度)(银行)
1 投资活动产生的现金流量净额(现金流量表)(年报)(银行)
1 投资活动现金流入小计(现金流量表)(半年度)(银行)
1 投资活动现金流入小计(现金流量表)(年报)(银行)
1 投资活动现金流出小计(现金流量表)(半年度)(银行)
1 投资活动现金流出小计(现金流量表)(年报)(银行)
1 拆入资金(资产负债表)(半年度)(银行)
1 拆入资金(资产负债表)(年报)(银行)
1 拆出资金(资产负债表)(半年度)(银行)
1 拆出资金(资产负债表)(年报)(银行)
1 持有至到期投资(资产负债表)(半年度)(银行)
1 持有至到期投资(资产负债表)(年报)(银行)
1 持续经营净利润(利润表)(年报)(银行)
1 支付其他与经营活动有关的现金(现金流量表)(半年度)(银行)
1 支付其他与经营活动有关的现金(现金流量表)(年报)(银行)
1 支付利息、手续费及佣金的现金(现金流量表)(半年度)(银行)
1 支付利息、手续费及佣金的现金(现金流量表)(年报)(银行)
1 支付的各项税费(现金流量表)(半年度)(银行)
1 支付的各项税费(现金流量表)(年报)(银行)
1 支付给职工以及为职工支付的现金(现金流量表)(半年度)(银行)
1 支付给职工以及为职工支付的现金(现金流量表)(年报)(银行)
1 收到其他与经营活动有关的现金(现金流量表)(半年度)(银行)
1 收到其他与经营活动有关的现金(现金流量表)(年报)(银行)
1 收取利息、手续费及佣金的现金(现金流量表)(半年度)(银行)
1 收取利息、手续费及佣金的现金(现金流量表)(年报)(银行)
1 收回投资收到的现金(现金流量表)(半年度)(银行)
1 收回投资收到的现金(现金流量表)(年报)(银行)
1 无形资产(资产负债表)(半年度)(银行)
1 无形资产(资产负债表)(年报)(银行)
1 期末现金及现金等价物余额(现金流量表)(半年度)(银行)
1 期末现金及现金等价物余额(现金流量表)(年报)(银行)
1 未分配利润(资产负债表)(半年度)(银行)
1 未分配利润(资产负债表)(年报)(银行)
1 汇兑收益(损失以“-”号填列)(利润表)(半年度)(银行)
1 汇兑收益(损失以“-”号填列)(利润表)(年报)(银行)
1 汇率变动对现金及现金等价物的影响(现金流量表)(半年度)(银行)
1 汇率变动对现金及现金等价物的影响(现金流量表)(年报)(银行)
1 现金及存放中央银行款项(资产负债表)(半年度)(银行)
1 现金及存放中央银行款项(资产负债表)(年报)(银行)
1 现金及现金等价物净增加额(现金流量表)(半年度)(银行)
1 现金及现金等价物净增加额(现金流量表)(年报)(银行)
1 盈余公积(资产负债表)(半年度)(银行)
1 盈余公积(资产负债表)(年报)(银行)
1 稀释每股收益(利润表)(半年度)(银行)
1 稀释每股收益(利润表)(年报)(银行)
1 筹资活动产生的现金流量净额(现金流量表)(半年度)(银行)
1 筹资活动产生的现金流量净额(现金流量表)(年报)(银行)
1 筹资活动流入特殊项目(现金流量表)(半年度)(银行)
1 筹资活动流入特殊项目(现金流量表)(年报)(银行)
1 筹资活动流出特殊项目(现金流量表)(半年度)(银行)
1 筹资活动流出特殊项目(现金流量表)(年报)(银行)
1 筹资活动现金流入小计(现金流量表)(半年度)(银行)
1 筹资活动现金流入小计(现金流量表)(年报)(银行)
1 筹资活动现金流出小计(现金流量表)(半年度)(银行)
1 筹资活动现金流出小计(现金流量表)(年报)(银行)
1 经营活动产生的现金流量净额(现金流量表)(半年度)(银行)
1 经营活动产生的现金流量净额(现金流量表)(年报)(银行)
1 经营活动流入特殊项目(现金流量表)(半年度)(银行)
1 经营活动流入特殊项目(现金流量表)(年报)(银行)
1 经营活动流出特殊项目(现金流量表)(半年度)(银行)
1 经营活动流出特殊项目(现金流量表)(年报)(银行)
1 经营活动现金流入小计(现金流量表)(半年度)(银行)
1 经营活动现金流入小计(现金流量表)(年报)(银行)
1 经营活动现金流出小计(现金流量表)(半年度)(银行)
1 经营活动现金流出小计(现金流量表)(年报)(银行)
1 综合收益总额(利润表)(半年度)(银行)
1 综合收益总额(利润表)(年报)(银行)
1 营业利润(亏损以“－”号填列)(利润表)(半年度)(银行)
1 营业利润(亏损以“－”号填列)(利润表)(年报)(银行)
1 营业外支出(利润表)(半年度)(银行)
1 营业外支出(利润表)(年报)(银行)
1 营业外收入(利润表)(半年度)(银行)
1 营业外收入(利润表)(年报)(银行)
1 营业支出(利润表)(半年度)(银行)
1 营业支出(利润表)(年报)(银行)
1 营业收入(利润表)(半年度)(银行)
1 营业收入(利润表)(年报)(银行)
1 营业税金及附加(利润表)(半年度)(银行)
1 营业税金及附加(利润表)(年报)(银行)
1 衍生金融负债(资产负债表)(半年度)(银行)
1 衍生金融负债(资产负债表)(年报)(银行)
1 衍生金融资产(资产负债表)(半年度)(银行)
1 衍生金融资产(资产负债表)(年报)(银行)
1 负债合计(资产负债表)(半年度)(银行)
1 负债合计(资产负债表)(年报)(银行)
1 负债和所有者权益(或股东权益)总计(资产负债表)(半年度)(银行)
1 负债和所有者权益(或股东权益)总计(资产负债表)(年报)(银行)
1 负债的特殊项目(资产负债表)(半年度)(银行)
1 购建固定资产、无形资产和其他长期资产支付的现金(现金流量表)(半年度)(银行)
1 购建固定资产、无形资产和其他长期资产支付的现金(现金流量表)(年报)(银行)
1 贵金属(资产负债表)(半年度)(银行)
1 贵金属(资产负债表)(年报)(银行)
1 资产减值损失(利润表)(半年度)(银行)
1 资产减值损失(利润表)(年报)(银行)
1 资产总计(资产负债表)(半年度)(银行)
1 资产总计(资产负债表)(年报)(银行)
1 资产的特殊项目(资产负债表)(半年度)(银行)
1 资产的特殊项目(资产负债表)(年报)(银行)
1 资本公积(资产负债表)(半年度)(银行)
1 资本公积(资产负债表)(年报)(银行)
1 递延所得税资产(资产负债表)(半年度)(银行)
1 递延所得税资产(资产负债表)(年报)(银行)
1 长期股权投资(资产负债表)(半年度)(银行)
1 预计负债(资产负债表)(半年度)(银行)
1 预计负债(资产负债表)(年报)(银行)
1 营业总成本的调整金额(利润表)(年报)(一般工商业)
1 资产的调整金额(资产负债表)(半年度)(一般工商业)
1 影响营业利润的特殊项目(利润表)(年报)(一般工商业)
1 筹资活动流入特殊项目(现金流量表)(年报)(一般工商业)
1 其中:被合并方在合并前实现的净利润(利润表)(年报)(一般工商业)
1 买入返售金融资产(资产负债表)(半年度)(一般工商业)
1 代理买卖证券款(资产负债表)(半年度)(一般工商业)
1 保险合同准备金(资产负债表)(半年度)(一般工商业)
1 分保费用(利润表)(半年度)(一般工商业)
1 处置交易性金融资产净增加额(现金流量表)(半年度)(一般工商业)
1 已赚保费(利润表)(半年度)(一般工商业)
1 应付分保账款(资产负债表)(半年度)(一般工商业)
1 应收保费(资产负债表)(半年度)(一般工商业)
1 应收分保合同准备金(资产负债表)(半年度)(一般工商业)
1 应收分保账款(资产负债表)(半年度)(一般工商业)
1 拆入资金净增加额(现金流量表)(半年度)(一般工商业)
1 提取保险合同准备金净额(利润表)(半年度)(一般工商业)
1 支付原保险合同赔付款项的现金(现金流量表)(半年度)(一般工商业)
1 收到再保险业务现金净额(现金流量表)(半年度)(一般工商业)
1 收到原保险合同保费取得的现金(现金流量表)(半年度)(一般工商业)
1 经营活动流入特殊项目(现金流量表)(半年度)(一般工商业)
1 经营活动流出特殊项目(现金流量表)(半年度)(一般工商业)
1 营业总收入的特殊项目(利润表)(半年度)(一般工商业)
1 营业总收入的特殊项目(利润表)(年报)(一般工商业)
1 赔付支出净额(利润表)(半年度)(一般工商业)
1 拆出资金(资产负债表)(半年度)(一般工商业)
1 影响净利润分配的特殊项目(利润表)(半年度)(一般工商业)
1 影响净利润分配的特殊项目(利润表)(年报)(一般工商业)
1 影响综合收益总额分配的特殊项目(利润表)(半年度)(一般工商业)
1 影响综合收益总额分配的特殊项目(利润表)(年报)(一般工商业)
1 所有者权益特殊项目(资产负债表)(年报)(一般工商业)
1 深圳机场:旅客吞吐量:年度合计(由月度加总)
1 代理承销证券款(资产负债表)(年报)(一般工商业)
1 保单红利支出(利润表)(年报)(一般工商业)
1 保户储金及投资款净增加额(现金流量表)(年报)(一般工商业)
1 支付保单红利的现金(现金流量表)(年报)(一般工商业)
1 收到再保险业务现金净额(现金流量表)(年报)(一般工商业)
1 退保金(利润表)(年报)(一般工商业)
1 一般风险准备(资产负债表)(半年度)(证券)
1 一般风险准备(资产负债表)(年报)(证券)
1 业务及管理费(利润表)(半年度)(证券)
1 业务及管理费(利润表)(年报)(证券)
1 买入返售金融资产(资产负债表)(半年度)(证券)
1 买入返售金融资产(资产负债表)(年报)(证券)
1 交易性金融负债(资产负债表)(半年度)(证券)
1 交易性金融负债(资产负债表)(年报)(证券)
1 交易性金融资产(资产负债表)(半年度)(证券)
1 交易性金融资产(资产负债表)(年报)(证券)
1 代理买卖证券款(资产负债表)(半年度)(证券)
1 代理买卖证券款(资产负债表)(年报)(证券)
1 偿还债务支付的现金(现金流量表)(半年度)(证券)
1 偿还债务支付的现金(现金流量表)(年报)(证券)
1 公允价值变动收益(损失以“－”号填列)(利润表)(半年度)(证券)
1 公允价值变动收益(损失以“－”号填列)(利润表)(年报)(证券)
1 其中:代理买卖证券业务净收入(利润表)(半年度)(证券)
1 其中:代理买卖证券业务净收入(利润表)(年报)(证券)
1 其中:子公司支付给少数股东的股利、利润(现金流量表)(半年度)(证券)
1 其中:子公司支付给少数股东的股利、利润(现金流量表)(年报)(证券)
1 其中:客户备付金(资产负债表)(半年度)(证券)
1 其中:客户备付金(资产负债表)(年报)(证券)
1 其中:客户资金存款(资产负债表)(半年度)(证券)
1 其中:客户资金存款(资产负债表)(年报)(证券)
1 其中:对联营企业和合营企业的投资收益(利润表)(半年度)(证券)
1 其中:对联营企业和合营企业的投资收益(利润表)(年报)(证券)
1 其他业务成本(利润表)(半年度)(证券)
1 其他业务成本(利润表)(年报)(证券)
1 其他业务收入(利润表)(半年度)(证券)
1 其他业务收入(利润表)(年报)(证券)
1 其他综合收益(利润表)(半年度)(证券)
1 其他综合收益(利润表)(年报)(证券)
1 其他综合收益(资产负债表)(半年度)(证券)
1 其他综合收益(资产负债表)(年报)(证券)
1 其他负债(资产负债表)(半年度)(证券)
1 其他负债(资产负债表)(年报)(证券)
1 其他资产(资产负债表)(半年度)(证券)
1 其他资产(资产负债表)(年报)(证券)
1 净利润(净亏损以“－”号填列)(利润表)(半年度)(证券)
1 净利润(净亏损以“－”号填列)(利润表)(年报)(证券)
1 分配股利、利润或偿付利息支付的现金(现金流量表)(半年度)(证券)
1 分配股利、利润或偿付利息支付的现金(现金流量表)(年报)(证券)
1 利息净收入(利润表)(半年度)(证券)
1 利息净收入(利润表)(年报)(证券)
1 利润总额(亏损总额以“－”号填列)(利润表)(半年度)(证券)
1 利润总额(亏损总额以“－”号填列)(利润表)(年报)(证券)
1 加:期初现金及现金等价物余额(现金流量表)(半年度)(证券)
1 加:期初现金及现金等价物余额(现金流量表)(年报)(证券)
1 卖出回购金融资产款(资产负债表)(半年度)(证券)
1 卖出回购金融资产款(资产负债表)(年报)(证券)
1 发行债券收到的现金(现金流量表)(半年度)(证券)
1 发行债券收到的现金(现金流量表)(年报)(证券)
1 取得借款收到的现金(现金流量表)(半年度)(证券)
1 取得借款收到的现金(现金流量表)(年报)(证券)
1 取得子公司及其他营业单位支付的现金净额(现金流量表)(半年度)(证券)
1 取得投资收益收到的现金(现金流量表)(半年度)(证券)
1 取得投资收益收到的现金(现金流量表)(年报)(证券)
1 可供出售金融资产(资产负债表)(半年度)(证券)
1 可供出售金融资产(资产负债表)(年报)(证券)
1 吸收投资收到的现金(现金流量表)(年报)(证券)
1 回购业务资金净增加额(现金流量表)(半年度)(证券)
1 固定资产(资产负债表)(半年度)(证券)
1 固定资产(资产负债表)(年报)(证券)
1 基本每股收益(利润表)(半年度)(证券)
1 基本每股收益(利润表)(年报)(证券)
1 处置交易性金融资产净增加额(现金流量表)(年报)(证券)
1 委托客户资产管理业务净收入(利润表)(半年度)(证券)
1 委托客户资产管理业务净收入(利润表)(年报)(证券)
1 存出保证金(资产负债表)(半年度)(证券)
1 存出保证金(资产负债表)(年报)(证券)
1 实收资本(或股本)(资产负债表)(半年度)(证券)
1 实收资本(或股本)(资产负债表)(年报)(证券)
1 少数股东损益(利润表)(半年度)(证券)
1 少数股东损益(利润表)(年报)(证券)
1 少数股东权益(资产负债表)(半年度)(证券)
1 少数股东权益(资产负债表)(年报)(证券)
1 应交税费(资产负债表)(半年度)(证券)
1 应交税费(资产负债表)(年报)(证券)
1 应付债券(资产负债表)(半年度)(证券)
1 应付债券(资产负债表)(年报)(证券)
1 应付利息(资产负债表)(半年度)(证券)
1 应付利息(资产负债表)(年报)(证券)
1 应付职工薪酬(资产负债表)(半年度)(证券)
1 应付职工薪酬(资产负债表)(年报)(证券)
1 应收利息(资产负债表)(半年度)(证券)
1 应收利息(资产负债表)(年报)(证券)
1 归属于少数股东的综合收益总额(利润表)(半年度)(证券)
1 归属于少数股东的综合收益总额(利润表)(年报)(证券)
1 归属于母公司所有者(或股东)的净利润(利润表)(半年度)(证券)
1 归属于母公司所有者(或股东)的净利润(利润表)(年报)(证券)
1 归属于母公司所有者(或股东)的综合收益总额(利润表)(半年度)(证券)
1 归属于母公司所有者(或股东)的综合收益总额(利润表)(年报)(证券)
1 归属于母公司所有者权益合计(资产负债表)(半年度)(证券)
1 归属于母公司所有者权益合计(资产负债表)(年报)(证券)
1 所得税费用(利润表)(半年度)(证券)
1 所得税费用(利润表)(年报)(证券)
1 所有者权益(或股东权益)合计(资产负债表)(半年度)(证券)
1 所有者权益(或股东权益)合计(资产负债表)(年报)(证券)
1 手续费及佣金净收入(利润表)(半年度)(证券)
1 手续费及佣金净收入(利润表)(年报)(证券)
1 投资性房地产(资产负债表)(半年度)(证券)
1 投资性房地产(资产负债表)(年报)(证券)
1 投资支付的现金(现金流量表)(年报)(证券)
1 投资收益(损失以“－”号填列)(利润表)(半年度)(证券)
1 投资收益(损失以“－”号填列)(利润表)(年报)(证券)
1 投资活动产生的现金流量净额(现金流量表)(半年度)(证券)
1 投资活动产生的现金流量净额(现金流量表)(年报)(证券)
1 投资活动现金流入小计(现金流量表)(半年度)(证券)
1 投资活动现金流入小计(现金流量表)(年报)(证券)
1 投资活动现金流出小计(现金流量表)(半年度)(证券)
1 投资活动现金流出小计(现金流量表)(年报)(证券)
1 拆入资金(资产负债表)(半年度)(证券)
1 拆入资金(资产负债表)(年报)(证券)
1 拆入资金净增加额(现金流量表)(半年度)(证券)
1 拆入资金净增加额(现金流量表)(年报)(证券)
1 持续经营净利润(利润表)(年报)(证券)
1 支付其他与经营活动有关的现金(现金流量表)(半年度)(证券)
1 支付其他与经营活动有关的现金(现金流量表)(年报)(证券)
1 支付利息、手续费及佣金的现金(现金流量表)(年报)(证券)
1 支付的各项税费(现金流量表)(半年度)(证券)
1 支付的各项税费(现金流量表)(年报)(证券)
1 支付给职工以及为职工支付的现金(现金流量表)(半年度)(证券)
1 支付给职工以及为职工支付的现金(现金流量表)(年报)(证券)
1 收到其他与投资活动有关的现金(现金流量表)(半年度)(证券)
1 收到其他与投资活动有关的现金(现金流量表)(年报)(证券)
1 收到其他与经营活动有关的现金(现金流量表)(半年度)(证券)
1 收到其他与经营活动有关的现金(现金流量表)(年报)(证券)
1 收取利息、手续费及佣金的现金(现金流量表)(年报)(证券)
1 收回投资收到的现金(现金流量表)(半年度)(证券)
1 无形资产(资产负债表)(半年度)(证券)
1 无形资产(资产负债表)(年报)(证券)
1 期末现金及现金等价物余额(现金流量表)(半年度)(证券)
1 期末现金及现金等价物余额(现金流量表)(年报)(证券)
1 未分配利润(资产负债表)(半年度)(证券)
1 未分配利润(资产负债表)(年报)(证券)
1 汇兑收益(损失以“-”号填列)(利润表)(半年度)(证券)
1 汇兑收益(损失以“-”号填列)(利润表)(年报)(证券)
1 汇率变动对现金及现金等价物的影响(现金流量表)(半年度)(证券)
1 汇率变动对现金及现金等价物的影响(现金流量表)(年报)(证券)
1 现金及现金等价物净增加额(现金流量表)(半年度)(证券)
1 现金及现金等价物净增加额(现金流量表)(年报)(证券)
1 盈余公积(资产负债表)(半年度)(证券)
1 盈余公积(资产负债表)(年报)(证券)
1 短期借款(资产负债表)(半年度)(证券)
1 短期借款(资产负债表)(年报)(证券)
1 稀释每股收益(利润表)(半年度)(证券)
1 稀释每股收益(利润表)(年报)(证券)
1 筹资活动产生的现金流量净额(现金流量表)(半年度)(证券)
1 筹资活动产生的现金流量净额(现金流量表)(年报)(证券)
1 筹资活动现金流入小计(现金流量表)(半年度)(证券)
1 筹资活动现金流入小计(现金流量表)(年报)(证券)
1 筹资活动现金流出小计(现金流量表)(半年度)(证券)
1 筹资活动现金流出小计(现金流量表)(年报)(证券)
1 经营活动产生的现金流量净额(现金流量表)(半年度)(证券)
1 经营活动产生的现金流量净额(现金流量表)(年报)(证券)
1 经营活动流入特殊项目(现金流量表)(半年度)(证券)
1 经营活动流入特殊项目(现金流量表)(年报)(证券)
1 经营活动流出特殊项目(现金流量表)(半年度)(证券)
1 经营活动流出特殊项目(现金流量表)(年报)(证券)
1 经营活动现金流入小计(现金流量表)(半年度)(证券)
1 经营活动现金流入小计(现金流量表)(年报)(证券)
1 经营活动现金流出小计(现金流量表)(半年度)(证券)
1 经营活动现金流出小计(现金流量表)(年报)(证券)
1 结算备付金(资产负债表)(半年度)(证券)
1 结算备付金(资产负债表)(年报)(证券)
1 综合收益总额(利润表)(半年度)(证券)
1 综合收益总额(利润表)(年报)(证券)
1 营业利润(亏损以“－”号填列)(利润表)(半年度)(证券)
1 营业利润(亏损以“－”号填列)(利润表)(年报)(证券)
1 营业外支出(利润表)(半年度)(证券)
1 营业外支出(利润表)(年报)(证券)
1 营业外收入(利润表)(半年度)(证券)
1 营业外收入(利润表)(年报)(证券)
1 营业支出(利润表)(半年度)(证券)
1 营业支出(利润表)(年报)(证券)
1 营业收入(利润表)(半年度)(证券)
1 营业收入(利润表)(年报)(证券)
1 营业税金及附加(利润表)(半年度)(证券)
1 营业税金及附加(利润表)(年报)(证券)
1 衍生金融负债(资产负债表)(半年度)(证券)
1 衍生金融负债(资产负债表)(年报)(证券)
1 衍生金融资产(资产负债表)(半年度)(证券)
1 衍生金融资产(资产负债表)(年报)(证券)
1 证券承销业务净收入(利润表)(半年度)(证券)
1 证券承销业务净收入(利润表)(年报)(证券)
1 负债合计(资产负债表)(半年度)(证券)
1 负债合计(资产负债表)(年报)(证券)
1 负债和所有者权益(或股东权益)总计(资产负债表)(半年度)(证券)
1 负债和所有者权益(或股东权益)总计(资产负债表)(年报)(证券)
1 负债的特殊项目(资产负债表)(半年度)(证券)
1 负债的特殊项目(资产负债表)(年报)(证券)
1 货币资金(资产负债表)(半年度)(证券)
1 货币资金(资产负债表)(年报)(证券)
1 购建固定资产、无形资产和其他长期资产支付的现金(现金流量表)(半年度)(证券)
1 购建固定资产、无形资产和其他长期资产支付的现金(现金流量表)(年报)(证券)
1 资产减值损失(利润表)(半年度)(证券)
1 资产减值损失(利润表)(年报)(证券)
1 资产处置收益(利润表)(年报)(证券)
1 资产总计(资产负债表)(半年度)(证券)
1 资产总计(资产负债表)(年报)(证券)
1 资产的特殊项目(资产负债表)(半年度)(证券)
1 资产的特殊项目(资产负债表)(年报)(证券)
1 资本公积(资产负债表)(半年度)(证券)
1 资本公积(资产负债表)(年报)(证券)
1 递延所得税负债(资产负债表)(半年度)(证券)
1 递延所得税负债(资产负债表)(年报)(证券)
1 递延所得税资产(资产负债表)(半年度)(证券)
1 递延所得税资产(资产负债表)(年报)(证券)
1 长期借款(资产负债表)(半年度)(证券)
1 长期借款(资产负债表)(年报)(证券)
1 长期股权投资(资产负债表)(半年度)(证券)
1 长期股权投资(资产负债表)(年报)(证券)
1 划分为持有待售的负债(资产负债表)(半年度)(一般工商业)
1 投资活动流入特殊项目(现金流量表)(年报)(一般工商业)
1 投资活动流出特殊项目(现金流量表)(半年度)(一般工商业)
1 投资活动流出特殊项目(现金流量表)(年报)(一般工商业)
1 其中：优先股(资产负债表)(半年度)(一般工商业)
1 其中：优先股(资产负债表)(年报)(一般工商业)

```

### 12. assistant · `+27.0s`（距上一条 +3.0s）

<details><summary>思考</summary>

```markdown
We have 研发投入金额 (~2759) and 研发投入同比增减幅 (~2778). The task: median of each enterprise's R&D investment YoY change (研发投入同比增减幅) per province. Then 2025 = 2022 * (1+g)^3, where g = median/100, and if no policy, g*0.5.

Need industry 非金属矿物制品业 and province from company_profile. Company count per province >=5 (企业数 - likely count of companies in that industry in that province, from company_profile 2022).

Check province field and industry field values.

Then policy identification: provinces with 省级碳达峰或节能减排专项实施方案 specifically involving 建材行业绿色转型. Need to search policy_resource for titles containing 碳达峰/节能减排 and 建材. Let's inspect.
```

</details>

**`pwsh`**

```powershell
@'
import pandas as pd
cp = pd.read_csv('database/enterprise/company_profile.csv', usecols=['bmCode','year','industry','secondIndustry','firstClassification','secondClassification','province','country'], encoding='utf-8-sig')
print(cp['year'].value_counts())
ind = cp[cp['industry'].astype(str).str.contains('非金属', na=False)]
print('非金属 rows', len(ind))
print(ind['industry'].value_counts())
print(ind['province'].value_counts())
print('countries', cp['country'].value_counts().head(10))
'@ | Out-File -Encoding utf8 p3.py; python p3.py
```

### 13. tool · `+32.0s`（距上一条 +5.0s）

**↳ `pwsh` 返回**

```text
year
2022    7295
Name: count, dtype: int64
非金属 rows 139
industry
非金属矿物制品业    139
Name: count, dtype: int64
province
广东省                15
江苏省                13
北京市                11
山东省                10
河南省                10
浙江省                10
四川省                 5
湖南省                 5
安徽省                 5
湖北省                 5
福建省                 5
江西省                 4
新疆维吾尔自治区            4
重庆市                 4
上海市                 4
Ontario             4
甘肃省                 3
England             3
河北省                 2
宁夏回族自治区             2
云南省                 2
陕西省                 2
New South Wales     2
山西省                 1
海南省                 1
西藏自治区               1
吉林省                 1
Bavaria             1
Zurich              1
Name: count, dtype: int64
countries country
中国      6509
中国香港     345
英国        59
新加坡       57
日本        55
美国        50
加拿大       48
澳大利亚      47
德国        35
法国        33
Name: count, dtype: int64

```

### 14. assistant · `+34.0s`（距上一条 +2.0s）

<details><summary>思考</summary>

```markdown
Provinces with >=5: 广东15, 江苏13, 北京11, 山东10, 河南10, 浙江10, 四川5, 湖南5, 安徽5, 湖北5, 福建5. 11 provinces.

But 企业数 might be defined by enterprise count (regional_industry_status 企业总数) rather than listed company_profile. We have regional_industry_status with 企业总数 per province per industry, likely includes all companies (not just listed). The task says "非金属矿物制品业企业数不少于5家的中国大陆省级行政区" — could refer to 企业总数 in regional_industry_status. But to compute R&D investment we need company-level data from company_operation_status. The company count plausibly from company_profile (the sample of enterprises with data). Hmm. Let's check regional_industry_status values for 非金属矿物制品业.

Also need to check if operation status data exists for these companies. Let's proceed.
```

</details>

**`pwsh`**

```powershell
@'
import pandas as pd
rs = pd.read_csv('database/industry/regional_industry_status.csv', usecols=['province','industryId','year','industry','targetName','value'], encoding='utf-8-sig')
sub = rs[rs['industry'].astype(str).str.contains('非金属', na=False)]
print(sub['targetName'].value_counts())
print(sub[sub['targetName']=='企业总数'].sort_values('value', ascending=False).to_string())
'@ | Out-File -Encoding utf8 p4.py; python p4.py
```

### 15. tool · `+40.0s`（距上一条 +6.0s）

**↳ `pwsh` 返回**

```text
targetName
企业总数                     34
非金属矿物制品业-民营企业企业数量        20
非金属矿物制品业-深交所企业数量         20
非金属矿物制品业-上交所企业数量         20
非金属矿物制品业-民营企业-深交所企业数量    16
                         ..
营业收入总额最小值                 1
研发支出金额中位数                 1
净利润额最小值                   1
营收金额均值                    1
营业利润合计                    1
Name: count, Length: 370, dtype: int64
      province  industryId  year  industry targetName  value
366        广东省        22.0  2022  非金属矿物制品业       企业总数   15.0
1638       江苏省        22.0  2022  非金属矿物制品业       企业总数   13.0
935        北京市        22.0  2022  非金属矿物制品业       企业总数   11.0
3507       浙江省        22.0  2022  非金属矿物制品业       企业总数   10.0
5262       河南省        22.0  2022  非金属矿物制品业       企业总数   10.0
4953       山东省        22.0  2022  非金属矿物制品业       企业总数   10.0
3860       湖南省        22.0  2022  非金属矿物制品业       企业总数    5.0
3112       四川省        22.0  2022  非金属矿物制品业       企业总数    5.0
2760       安徽省        22.0  2022  非金属矿物制品业       企业总数    5.0
6156       湖北省        22.0  2022  非金属矿物制品业       企业总数    5.0
7054       福建省        22.0  2022  非金属矿物制品业       企业总数    5.0
4306  新疆维吾尔自治区        22.0  2022  非金属矿物制品业       企业总数    4.0
5643       江西省        22.0  2022  非金属矿物制品业       企业总数    4.0
2397       上海市        22.0  2022  非金属矿物制品业       企业总数    4.0
6512       重庆市        22.0  2022  非金属矿物制品业       企业总数    4.0
7795       甘肃省        22.0  2022  非金属矿物制品业       企业总数    3.0
4117       河北省        22.0  2022  非金属矿物制品业       企业总数    2.0
7649       云南省        22.0  2022  非金属矿物制品业       企业总数    2.0
6738       陕西省        22.0  2022  非金属矿物制品业       企业总数    2.0
7898   宁夏回族自治区        22.0  2022  非金属矿物制品业       企业总数    2.0
8304     西藏自治区        22.0  2022  非金属矿物制品业       企业总数    1.0
5462       山西省        22.0  2022  非金属矿物制品业       企业总数    1.0
1276       吉林省        22.0  2022  非金属矿物制品业       企业总数    1.0
5914       海南省        22.0  2022  非金属矿物制品业       企业总数    1.0
1997       辽宁省        22.0  2022  非金属矿物制品业       企业总数    0.0
4551   香港特别行政区        22.0  2022  非金属矿物制品业       企业总数    0.0
5786       青海省        22.0  2022  非金属矿物制品业       企业总数    0.0
7491       天津市        22.0  2022  非金属矿物制品业       企业总数    0.0
6314    内蒙古自治区        22.0  2022  非金属矿物制品业       企业总数    0.0
7279   广西壮族自治区        22.0  2022  非金属矿物制品业       企业总数    0.0
8042       贵州省        22.0  2022  非金属矿物制品业       企业总数    0.0
8189      黑龙江省        22.0  2022  非金属矿物制品业       企业总数    0.0
8370   澳门特别行政区        22.0  2022  非金属矿物制品业       企业总数    0.0
8439       台湾省        22.0  2022  非金属矿物制品业       企业总数    0.0

```

### 16. assistant · `+42.0s`（距上一条 +2.0s）

<details><summary>思考</summary>

```markdown
企业总数 matches company_profile province counts exactly. Good — 11 provinces.

Now policy. Inspect policy_resource structure and search for carbon peak / energy conservation plans mentioning 建材.
```

</details>

**`pwsh`**

```powershell
@'
import pandas as pd
pr = pd.read_csv('database/policy/policy_resource.csv', usecols=['id','title','clearContent','summary','publishDate','policyClassification','province','city','issueAuthor','industry','isDelete'], encoding='utf-8-sig')
print(pr.shape)
print(pr['province'].nunique(), pr['province'].value_counts().head(40))
print('--- titles with 碳达峰 ---')
t = pr[pr['title'].astype(str).str.contains('碳达峰')]
print(len(t))
print(t[['title','province','policyClassification']].to_string(max_colwidth=90))
'@ | Out-File -Encoding utf8 p5.py; python p5.py
```

### 17. tool · `+47.0s`（距上一条 +5.0s）

**↳ `pwsh` 返回**

```text
(1129, 11)
31 province
广东省         90
上海市         61
云南省         43
四川省         41
山东省         39
北京市         39
浙江省         30
安徽省         25
湖南省         24
贵州省         24
重庆市         23
陕西省         23
宁夏回族自治区     20
河南省         20
江苏省         18
湖北省         17
江西省         16
甘肃省         15
海南省         14
山西省         13
天津市         13
福建省         12
黑龙江省        12
内蒙古自治区      11
河北省          8
吉林省          7
新疆维吾尔自治区     6
广西壮族自治区      6
辽宁省          6
青海省          3
西藏自治区        2
Name: count, dtype: int64
--- titles with 碳达峰 ---
27
                                                       title province policyClassification
45    《宁夏回族自治区贯彻落实碳达峰碳中和目标要求 推动数据中心和5G等新型基础设施绿色高质量发展实施方案》的通知      NaN                 地方政策
53                科技部等九部门关于印发《科技支撑碳达峰碳中和实施方案（2022—2030年）》的通知      NaN                 部委政策
85                                上海市人民政府关于印发《上海市碳达峰实施方案》的通知      NaN                 地方政策
105                                 江西省人民政府关于印发江西省碳达峰实施方案的通知      江西省                 地方政策
129                    广东省人民政府办公厅关于印发广东省发展绿色金融支持碳达峰行动实施方案的通知      广东省                 地方政策
259                     住房和城乡建设部 国家发展改革委关于印发城乡建设领域碳达峰实施方案的通知      NaN                 部委政策
360                          国家能源局关于印发《能源碳达峰碳中和标准化提升行动计划》的通知      NaN                 部委政策
383                               北京市人民政府关于印发《北京市碳达峰实施方案》的通知      北京市                 地方政策
425                               关于印发《上海市科技支撑碳达峰碳中和实施方案》的通知      上海市                 地方政策
450                                    四部门关于印发建材行业碳达峰实施方案的通知      NaN                 部委政策
468                                  三部门关于印发有色金属行业碳达峰实施方案的通知      NaN                 部委政策
476                               湖南省人民政府关于印发《湖南省碳达峰实施方案》的通知      湖南省                 地方政策
488                                 安徽省人民政府关于印发安徽省碳达峰实施方案的通知      安徽省                 地方政策
523                   关于印发《湖南省科技支撑碳达峰碳中和实施方案（2022－2030年）》的通知      湖南省                 地方政策
551                关于印发《上海市推进重点区域、园区等开展碳达峰碳中和试点示范建设的实施方案》的通知      上海市                 地方政策
555                      市财政局关于印发《天津市财政支持做好碳达峰碳中和工作的实施意见》的通知      天津市                 地方政策
574                                  关于印发《上海市工业领域碳达峰实施方案》的通知      上海市                 地方政策
667      关于印发《贯彻落实碳达峰碳中和目标要求 推动数据中心和5G等新型基础设施绿色高质量发展实施方案》的通知      NaN                 部委政策
684                                  国务院关于印发2030年前碳达峰行动方案的通知      NaN                国务院政策
744                     中共中央 国务院关于完整准确全面贯彻新发展理念做好碳达峰碳中和工作的意见      NaN                国务院政策
799                               四川省人民政府  关于印发四川省碳达峰实施方案的通知      四川省                 地方政策
865                                    陕西省人民政府关于印发碳达峰实施方案的通知      陕西省                 地方政策
866   陕西省工业和信息化厅 陕西省发展和改革委员会 陕西省生态环境厅关于印发《陕西省工业领域碳达峰实施方案》的通知      陕西省                 地方政策
878                      自治区发展改革委关于印发《宁夏回族自治区能源领域碳达峰实施方案》的通知  宁夏回族自治区                 地方政策
885           中共山西省委 山西省人民政府关于完整准确全面贯彻新发展理念切实做好碳达峰碳中和工作的实施意见      山西省                 地方政策
928              省工业和信息化厅 省发展改革委 省生态环境厅关于印发贵州省工业领域碳达峰实施方案的通知      贵州省                 地方政策
1070                                甘肃省人民政府关于印发甘肃省碳达峰实施方案的通知      甘肃省                 地方政策

```

### 18. assistant · `+51.0s`（距上一条 +4.0s）

<details><summary>思考</summary>

```markdown
Need: 省级碳达峰或节能减排专项实施方案 that specifically mentions 建材行业绿色转型 content. The policy_resource may have content. We need to determine which provinces' carbon peak implementation plans include building materials green transformation. But note only 11 provinces relevant: 广东, 江苏, 北京, 山东, 河南, 浙江, 四川, 湖南, 安徽, 湖北, 福建.

Of those with 碳达峰实施方案 in list: 北京, 湖南, 安徽, 四川. Maybe 广东, 江苏, 山东 etc not in policy list? Let's search titles for 节能减排 and 建材.

Also policy_release_status may indicate counts of policies by province/industry but not specific.

Let's search titles containing 节能减排, 建材, 绿色转型, and also check the content for building materials in province carbon peak plans. The task says "已发布专门涉及建材行业绿色转型内容的省级碳达峰或节能减排专项实施方案" - provinces that have published provincial-level carbon peak or energy saving/emission reduction special implementation plan specifically involving building materials industry green transformation content. So it may require checking content of provincial carbon peak plans for 建材 mentions. But perhaps a more specific query: 省级 policy titles containing both (碳达峰 or 节能减排) and content mentioning 建材/绿色转型.

Let's list provincial policies with titles containing 碳达峰/节能减排/绿色转型/建材.
```

</details>

**`pwsh`**

```powershell
@'
import pandas as pd
pr = pd.read_csv('database/policy/policy_resource.csv', usecols=['id','title','province','city','policyClassification','publishDate','industry'], encoding='utf-8-sig')
pr['title']=pr['title'].astype(str)
mask = pr['title'].str.contains('碳达峰|节能减排|绿色转型|建材|绿色低碳', na=False)
t = pr[mask]
print(len(t))
print(t[['id','title','province','policyClassification']].sort_values('province').to_string(max_colwidth=110))
'@ | Out-File -Encoding utf8 p6.py; python p6.py
```

### 19. tool · `+56.0s`（距上一条 +5.0s）

**↳ `pwsh` 返回**

```text
49
        id                                                   title province policyClassification
425    439                              关于印发《上海市科技支撑碳达峰碳中和实施方案》的通知      上海市                 地方政策
551    567               关于印发《上海市推进重点区域、园区等开展碳达峰碳中和试点示范建设的实施方案》的通知      上海市                 地方政策
574    590                                 关于印发《上海市工业领域碳达峰实施方案》的通知      上海市                 地方政策
383    396                              北京市人民政府关于印发《北京市碳达峰实施方案》的通知      北京市                 地方政策
41      42                         关于落实省政府《支持绿色低碳优势产业高质量发展若干政策》的通知      四川省                 地方政策
58      59  重庆市人民政府办公厅  四川省人民政府办公厅  关于印发推动川渝能源绿色低碳高质量发展  协同行动方案的通知      四川省                 地方政策
115    116                      四川省人民政府关于印发《四川省“十四五”节能减排综合工作方案》的通知      四川省                 地方政策
799    815                              四川省人民政府  关于印发四川省碳达峰实施方案的通知      四川省                 地方政策
1072  1088                             关于征集工业领域绿色低碳先进适用技术、装备、产品的通知      四川省                 地方政策
555    571                     市财政局关于印发《天津市财政支持做好碳达峰碳中和工作的实施意见》的通知      天津市                 地方政策
162    163                 自治区人民政府关于印发宁夏回族自治区“十四五”节能减排综合工作 实施方案的通知  宁夏回族自治区                 地方政策
878    894                     自治区发展改革委关于印发《宁夏回族自治区能源领域碳达峰实施方案》的通知  宁夏回族自治区                 地方政策
488    504                                安徽省人民政府关于印发安徽省碳达峰实施方案的通知      安徽省                 地方政策
802    818           省委、省政府印发《山东省建设绿色低碳高质量发展先行区三年行动计划（2023-2025年）》      山东省                 地方政策
1073  1089             青岛市人民政府办公厅关于印发青岛市绿色低碳新材料产业园（董家口园区）发展若干政策的通知      山东省                 地方政策
885    901          中共山西省委 山西省人民政府关于完整准确全面贯彻新发展理念切实做好碳达峰碳中和工作的实施意见      山西省                 地方政策
889    905                山西省工业和信息化厅关于印发《山西省制造业绿色低碳发展2023年行动计划》的通知      山西省                 地方政策
129    130                   广东省人民政府办公厅关于印发广东省发展绿色金融支持碳达峰行动实施方案的通知      广东省                 地方政策
105    106                                江西省人民政府关于印发江西省碳达峰实施方案的通知      江西省                 地方政策
35      36         河南省工业和信息化厅办公室 关于公布河南省工业绿色低碳转型优秀解决方案和典型应用案例名单的通知      河南省                 地方政策
67      68                      河南省人民政府 关于印发河南省“十四五”节能减排 综合工作方案的通知      河南省                 地方政策
6        7                    湖南省人民政府关于印发《湖南省“十四五”节能减排综合工作实施方案》的通知      湖南省                 地方政策
476    492                              湖南省人民政府关于印发《湖南省碳达峰实施方案》的通知      湖南省                 地方政策
523    539                  关于印发《湖南省科技支撑碳达峰碳中和实施方案（2022－2030年）》的通知      湖南省                 地方政策
978    994       长沙市人民政府办公厅印发 《关于推动智能建造与新型建筑工业化协同绿色低碳高质量发展行动方案》的通知      湖南省                 地方政策
1070  1086                                甘肃省人民政府关于印发甘肃省碳达峰实施方案的通知      甘肃省                 地方政策
375    388                          省人民政府关于印发贵州省“十四五”节能减排综合工作方案的通知      贵州省                 地方政策
511    527                          省人民政府关于加快建立健全绿色低碳循环发展经济体系的实施意见      贵州省                 地方政策
928    944             省工业和信息化厅 省发展改革委 省生态环境厅关于印发贵州省工业领域碳达峰实施方案的通知      贵州省                 地方政策
160    161                       辽宁省人民政府关于印发辽宁省 “十四五”节能减排综合工作方案的通知      辽宁省                 地方政策
840    856                         陕西省人民政府关于印发“十四五”节能减排综合工作实施方案的通知      陕西省                 地方政策
865    881                                   陕西省人民政府关于印发碳达峰实施方案的通知      陕西省                 地方政策
866    882  陕西省工业和信息化厅 陕西省发展和改革委员会 陕西省生态环境厅关于印发《陕西省工业领域碳达峰实施方案》的通知      陕西省                 地方政策
18      19                    工业和信息化部等五部门联合印发加快电力装备绿色低碳创新发展行动计划的通知      NaN                 部委政策
31      32         工业和信息化部等七部门关于印发信息通信行业绿色低碳发展 行动计划（2022-2025年）的通知      NaN                 部委政策
45      46  《宁夏回族自治区贯彻落实碳达峰碳中和目标要求 推动数据中心和5G等新型基础设施绿色高质量发展实施方案》的通知      NaN                 地方政策
53      54              科技部等九部门关于印发《科技支撑碳达峰碳中和实施方案（2022—2030年）》的通知      NaN                 部委政策
85      86                              上海市人民政府关于印发《上海市碳达峰实施方案》的通知      NaN                 地方政策
187    192              工业和信息化部办公厅关于印发《建材行业智能制造标准体系建设指南（2021版）》的通知      NaN                 部委政策
213    221                  国家发展改革委 国家能源局关于完善能源 绿色低碳转型体制机制和政策措施的意见      NaN                 部委政策
259    270                    住房和城乡建设部 国家发展改革委关于印发城乡建设领域碳达峰实施方案的通知      NaN                 部委政策
360    373                         国家能源局关于印发《能源碳达峰碳中和标准化提升行动计划》的通知      NaN                 部委政策
441    455            关于贯彻落实《国务院关于支持山东深化新旧动能转换推动绿色低碳高质量发展的意见》的实施意见      NaN                 部委政策
450    464                                   四部门关于印发建材行业碳达峰实施方案的通知      NaN                 部委政策
468    482                                 三部门关于印发有色金属行业碳达峰实施方案的通知      NaN                 部委政策
539    555                         国家知识产权局办公室关于印发《绿色低碳技术专利分类体系》的通知      NaN                 部委政策
667    683     关于印发《贯彻落实碳达峰碳中和目标要求 推动数据中心和5G等新型基础设施绿色高质量发展实施方案》的通知      NaN                 部委政策
684    700                                 国务院关于印发2030年前碳达峰行动方案的通知      NaN                国务院政策
744    760                    中共中央 国务院关于完整准确全面贯彻新发展理念做好碳达峰碳中和工作的意见      NaN                国务院政策

```

### 20. assistant · `+61.0s`（距上一条 +5.0s）

<details><summary>思考</summary>

```markdown
Interesting: some policies with province NaN are actually 地方政策 (e.g., 上海市碳达峰实施方案 title has province NaN due to parsing). Policy metadata may be unreliable. Need to inspect content to identify provincial plans that mention 建材行业绿色转型.

The task language is likely designed around specific policy documents. The database has only 1129 policies. Maybe policy_release_status contains industry-level policy counts indicating which provinces published policies for 非金属矿物制品业? Let's inspect policy_release_status.

Also there may be a policy "建材行业碳达峰实施方案" (national). Provincial plans with 建材 content: 湖南碳达峰实施方案 likely mentions 建材. Need to determine exact set. Perhaps the intended set is provinces with a provincial carbon peak or energy-saving plan mentioning 建材 (building materials) green transition. Let's search contents.

We'll load policy_resource full with clearContent and search for "建材" and keywords.
```

</details>

**`pwsh`**

```powershell
@'
import pandas as pd
pr = pd.read_csv('database/policy/policy_resource.csv', usecols=['id','title','clearContent','content','province','city','policyClassification','publishDate','industry'], encoding='utf-8-sig')
pr['text'] = pr['clearContent'].fillna('').astype(str) + ' ' + pr['content'].fillna('').astype(str)
pr['title']=pr['title'].astype(str)
print(pr['policyClassification'].value_counts())
print(pr[pr['industry'].notna()]['industry'].value_counts().head(40))
print('--- rows mentioning 建材 ---')
m = pr['text'].str.contains('建材', na=False)
print(m.sum())
print(pr[m][['id','title','province','policyClassification']].to_string(max_colwidth=100))
'@ | Out-File -Encoding utf8 p7.py; python p7.py
```

### 21. tool · `+66.0s`（距上一条 +5.0s）

**↳ `pwsh` 返回**

```text
policyClassification
地方政策     688
部委政策     390
国务院政策     51
Name: count, dtype: int64
industry
科学研究和技术服务业                                         70
无                                                  70
电力、热力、燃气及水生产和供应业                                   30
综合                                                 29
教育                                                 25
医药制造业                                              25
信息传输、软件和信息技术服务业                                    24
信息传输、软件和信息技术服务业；互联网和相关服务；电信、广播电视和卫星传输服务            21
汽车                                                 19
金融业                                                15
信息传输、软件和信息技术服务业；科学研究和技术服务业                         14
农业                                                 14
交通运输、仓储和邮政业                                        13
农、林、牧、渔业                                           12
信息传输、软件和信息技术服务业；互联网和相关服务；科学研究和技术服务业                12
信息传输、软件和信息技术服务业；互联网和相关服务；通信传输设备业                   12
通信                                                 12
水利、环境和公共设施管理业                                       9
其他                                                  9
信息传输、软件和信息技术服务业；互联网和相关服务                            8
汽车制造业                                               7
信息传输、软件和信息技术服务业；互联网和相关服务；通信传输设备业；电信、广播电视和卫星传输服务     6
信息传输、软件和信息技术服务业；互联网和相关服务；通信传输设备业；科学研究和技术服务业         5
化工                                                  5
汽车制造业；电力、热力、燃气及水生产和供应业；交通运输、仓储和邮政业                  4
建筑业                                                 4
信息传输、软件和信息技术服务业；互联网和相关服务；文化、体育和娱乐业                  4
仪器仪表制造业                                             4
互联网和相关服务                                            3
半导体业                                                3
信息传输、软件和信息技术服务业；科学研究和技术服务业；教育                       3
金属冶炼和压延加工业                                          3
卫生和社会工作                                             3
交通运输                                                3
信息传输、软件和信息技术服务业；通信传输设备业；电信、广播电视和卫星传输服务              2
废弃资源综合利用业                                           2
医药制造业；科学研究和技术服务业；卫生和社会工作                            2
制造业                                                 2
信息传输、软件和信息技术服务业；通信传输设备业；科学研究和技术服务业                  2
交通运输、仓储和邮政业；电力、热力、燃气及水生产和供应业                        2
Name: count, dtype: int64
--- rows mentioning 建材 ---
75
        id                                                                                                title province policyClassification
3        4                                                            安徽省人民政府办公厅关于印发加快发展数字经济行动方案（2022—2024年）的通知      安徽省                 地方政策
6        7                                                                 湖南省人民政府关于印发《湖南省“十四五”节能减排综合工作实施方案》的通知      湖南省                 地方政策
16      17                                         中国人民银行 发展改革委 财政部 生态环境部 银保监会 证监会关于印发《重庆市建设绿色金融改革创新试验区总体方案》的通知      重庆市                 部委政策
66      67                                                                 关于印发推进制造业数字化模式创新行动方案 （2022—2025年）的通知      安徽省                 地方政策
85      86                                                                           上海市人民政府关于印发《上海市碳达峰实施方案》的通知      NaN                 地方政策
86      87                                                 河南省人民政府办公厅 关于印发河南省加快材料产业优势再造 换道领跑行动计划（2022—2025年）的通知      河南省                 地方政策
103    104                                                      福建省教育厅等九部门关于实施高等教育服务“四大经济”高质量发展行动 建设政产学研用金联盟的通知      福建省                 地方政策
105    106                                                                             江西省人民政府关于印发江西省碳达峰实施方案的通知      江西省                 地方政策
115    116                                                                   四川省人民政府关于印发《四川省“十四五”节能减排综合工作方案》的通知      四川省                 地方政策
117    118                                                                                关于印发《减污降碳协同增效实施方案》的通知      NaN                 部委政策
122    123                                                                          江西省人民政府关于贯彻落实国家标准化发展纲要的实施意见      江西省                 地方政策
125    126                                                    四川省人民政府办公厅?重庆市人民政府办公厅  关于推进成渝地区双城经济圈“无废城市”共建的指导意见      四川省                 地方政策
160    161                                                                    辽宁省人民政府关于印发辽宁省 “十四五”节能减排综合工作方案的通知      辽宁省                 地方政策
187    192                                                           工业和信息化部办公厅关于印发《建材行业智能制造标准体系建设指南（2021版）》的通知      NaN                 部委政策
203    210                                                                     黑龙江省人民政府关于印发黑龙江省“十四五”生物经济发展规划的通知     黑龙江省                 地方政策
211    219                                                      国家发展改革委 商务部关于深圳建设 中国特色社会主义先行示范区放宽 市场准入若干特别措施的意见      NaN                 部委政策
213    221                                                               国家发展改革委 国家能源局关于完善能源 绿色低碳转型体制机制和政策措施的意见      NaN                 部委政策
214    223                                                                                三部委关于促进钢铁工业高质量发展的指导意见      NaN                 部委政策
232    243                                                                     六部门联合印发关于“十四五”推动石化化工行业高质量发展的指导意见      NaN                 部委政策
240    251                                                            省人民政府关于印发贵州省培育壮大市场主体  行动方案(2022—2025年)的通知      贵州省                 地方政策
267    278                                                            甘肃省发展和改革委员会等10部门关于印发《甘肃省“十四五”清洁生产推行方案》的通知      甘肃省                 地方政策
303    316                                                                       省发展改革委等部门关于加快推进基础设施投资建设若干措施的通知      江苏省                 地方政策
318    331                                                          河南省人民政府办公厅关于印发河南省大数据产业发展行动计划（2022—2025年）的通知      河南省                 地方政策
375    388                                                                       省人民政府关于印发贵州省“十四五”节能减排综合工作方案的通知      贵州省                 地方政策
376    389                                                      云南省人民政府办公厅关于印发 云南省林草产业高质量发展行动方案 （2022—2025年）的通知      云南省                 地方政策
383    396                                                                           北京市人民政府关于印发《北京市碳达峰实施方案》的通知      北京市                 地方政策
388    401                                                                            关于印发云南省加快推进服务型制造发展实施意见的通知      云南省                 地方政策
389    402                                                                       云南省人民政府办公厅关于推动落后和低端低效产能退出的实施意见      云南省                 地方政策
421    435                                                            山东省人民政府关于印发山东省制造业数字化转型行动方案（2022-2025年）的通知      山东省                 地方政策
441    455                                                         关于贯彻落实《国务院关于支持山东深化新旧动能转换推动绿色低碳高质量发展的意见》的实施意见      NaN                 部委政策
450    464                                                                                四部门关于印发建材行业碳达峰实施方案的通知      NaN                 部委政策
461    475                                                                    辽宁省人民政府办公厅关于印发 辽宁省企业上市倍增计划行动方案的通知      辽宁省                 地方政策
476    492                                                                           湖南省人民政府关于印发《湖南省碳达峰实施方案》的通知      湖南省                 地方政策
488    504                                                                             安徽省人民政府关于印发安徽省碳达峰实施方案的通知      安徽省                 地方政策
491    507                                                     工业和信息化部 国家发展改革委 住房城乡建设部 水利部关于深入推进黄河流域工业绿色发展的指导意见      NaN                 部委政策
494    510                                                                                      “十四五”扩大内需战略实施方案      NaN                 部委政策
513    529                                                                省工业和信息化厅等17部门关于印发云南省激励工业企业技术改造若干措施的通知      云南省                 地方政策
515    531                                                        西藏自治区人民政府办公厅关于印发西藏自治区“十四五”时期“无废城市”  建设工作方案的通知    西藏自治区                 地方政策
522    538                                                                         省发改委 省能源局关于印发支持氢能产业发展若干措施的通知      湖北省                 地方政策
551    567                                                            关于印发《上海市推进重点区域、园区等开展碳达峰碳中和试点示范建设的实施方案》的通知      上海市                 地方政策
597    613                                                                     重庆市科学技术局印发《关于支持区县科技创新发展的指导意见》的通知      重庆市                 地方政策
634    650                                                                             中共中央 国务院关于深入打好污染防治攻坚战的意见      NaN                国务院政策
635    651                                                                             四部门关于加强产融合作推动工业绿色发展的指导意见      NaN                 部委政策
684    700                                                                              国务院关于印发2030年前碳达峰行动方案的通知      NaN                国务院政策
688    704                                                                             中共中央 国务院关于深入打好污染防治攻坚战的意见      NaN                国务院政策
744    760                                                                 中共中央 国务院关于完整准确全面贯彻新发展理念做好碳达峰碳中和工作的意见      NaN                国务院政策
746    762                                                                  中共中央办公厅 国务院办公厅印发《关于深化生态保护补偿制度改革的意见》      NaN                国务院政策
749    765  上海市经济和信息化委员会 上海市发展和改革委员会 上海市科学技术委员会 上海市国有资产监督管理委员会 上海市地方金融监督管理局关于印发《上海市促进工业软件高质量发展行动计划（2021-2023...      上海市                 地方政策
799    815                                                                           四川省人民政府  关于印发四川省碳达峰实施方案的通知      四川省                 地方政策
818    834                                                                         工业和信息化部等六部门关于推动能源电子产业发展的指导意见      NaN                 部委政策
835    851                                                                                 中共中央 国务院印发《质量强国建设纲要》      NaN                国务院政策
840    856                                                                      陕西省人民政府关于印发“十四五”节能减排综合工作实施方案的通知      陕西省                 地方政策
865    881                                                                                陕西省人民政府关于印发碳达峰实施方案的通知      陕西省                 地方政策
866    882                                               陕西省工业和信息化厅 陕西省发展和改革委员会 陕西省生态环境厅关于印发《陕西省工业领域碳达峰实施方案》的通知      陕西省                 地方政策
885    901                                                       中共山西省委 山西省人民政府关于完整准确全面贯彻新发展理念切实做好碳达峰碳中和工作的实施意见      山西省                 地方政策
889    905                                                             山西省工业和信息化厅关于印发《山西省制造业绿色低碳发展2023年行动计划》的通知      山西省                 地方政策
895    911                                                        云南省人民政府办公厅关于印发云南省 深化质量提升三年行动方案（2023—2025年）的通知      云南省                 地方政策
914    930                                                                自治区人民政府办公厅关于印发数字宁夏“1244+N”行动计划实施方案的通知  宁夏回族自治区                 地方政策
926    942                                                              国家发展改革委 市场监管总局关于进一步加强  节能标准更新升级和应用实施的通知      NaN                 部委政策
928    944                                                          省工业和信息化厅 省发展改革委 省生态环境厅关于印发贵州省工业领域碳达峰实施方案的通知      贵州省                 地方政策
930    946                                                     安徽省人民政府办公厅关于印发以数字化转型推动制造业高端化智能化绿色化发展实施方案及支持政策的通知      安徽省                 地方政策
969    985                                                            河北省人民政府办公厅关于印发加快建设数字河北行动方案（2023-2027年）的通知      河北省                 地方政策
978    994                                                    长沙市人民政府办公厅印发 《关于推动智能建造与新型建筑工业化协同绿色低碳高质量发展行动方案》的通知      湖南省                 地方政策
980    996                                                                       青岛市人民政府办公厅关于印发数字青岛2023年行动方案的通知      山东省                 地方政策
1014  1030                                                                      自治区人民政府办公厅关于深入推进新型工业强区五年计划的实施意见  宁夏回族自治区                 地方政策
1035  1051                                          省工业和信息化厅关于印发推动全省工业领域数字化改造加快工业互联网创新发展导向目录（2023-2025年）（试行）的通知      贵州省                 地方政策
1054  1070                                                                云南省发展和改革委员会等六部门关于印发《云南省促进绿色消费实施方案》的通知      云南省                 地方政策
1061  1077                                           山东省人民政府印发关于促进实体经济高质量发展的实施意见暨2023年“稳中向好、进中提质”  政策清单（第三批）的通知      山东省                 地方政策
1062  1078                                                                   湖北省人民政府办公厅关于印发支持建筑业企业稳发展促转型若干措施的通知      湖北省                 地方政策
1064  1080                                                                   深圳市人民政府办公厅关于印发深圳市智能建造试点城市建设工作方案的通知      广东省                 地方政策
1065  1081                                                                      成都市人民政府关于印发成都市智能建造试点城市建设实施方案的通知      四川省                 地方政策
1068  1084                                                               成都市人民政府办公厅关于印发成都市制造业创新驱动行动计划等6个行动计划的通知      四川省                 地方政策
1070  1086                                                                             甘肃省人民政府关于印发甘肃省碳达峰实施方案的通知      甘肃省                 地方政策
1072  1088                                                                          关于征集工业领域绿色低碳先进适用技术、装备、产品的通知      四川省                 地方政策
1079  1095                                                                   关于印发《天津市清洁生产推行工作方案（2023-2025年）》的通知      天津市                 地方政策

```

### 22. assistant · `+68.0s`（距上一条 +2.0s）

<details><summary>思考</summary>

```markdown
Many mention 建材 incidentally. The task wording "专门涉及建材行业绿色转型内容" likely requires the provincial carbon peak or energy-saving plan text explicitly containing a section on 建材行业 green transformation. We need to inspect the relevant provincial plans' content around 建材.

But wait: perhaps there is a simpler policy table designed for this task. policy_release_status might have a targetName like "非金属矿物制品业政策数量" by province. Let's inspect distinct targetName and province coverage.
```

</details>

**`pwsh`**

```powershell
@'
import pandas as pd
ps = pd.read_csv('database/policy/policy_release_status.csv', usecols=['industryId','industry','targetName','value','year','province'], encoding='utf-8-sig')
print(ps.shape)
print(ps['targetName'].value_counts())
print(ps['industry'].value_counts().head(30))
print(ps['province'].value_counts().head(40))
'@ | Out-File -Encoding utf8 p8.py; python p8.py
```

### 23. tool · `+73.0s`（距上一条 +5.0s）

**↳ `pwsh` 返回**

```text
(7792, 6)
targetName
地方政策政策数量                        771
政策数量                            740
地方政策-湖南省人民政府办公厅政策数量              78
地方政策-山东省发展和改革委员会政策数量             76
地方政策-四川省人民政府政策数量                 66
                               ... 
部委政策-中华全国工商业联合会政策数量               1
部委政策-最高人民法院政策数量                   1
部委政策-中国证监会办公厅、工业和信息化部办公厅政策数量      1
部委政策-发改委政策数量                      1
部委政策-深圳证券交易所政策数量                  1
Name: count, Length: 970, dtype: int64
industry
科学研究和技术服务业              440
信息传输、软件和信息技术服务业         395
互联网和相关服务                289
电力、热力、燃气及水生产和供应业        280
交通运输、仓储和邮政业             232
汽车制造业                   215
化学原料和化学制品制造业            205
医药制造业                   188
专用设备制造业                 188
农、林、牧、渔业                184
通信传输设备业                 182
水利、环境和公共设施管理业           155
仪器仪表制造业                 153
通用设备制造业                 149
铁路、船舶、航空航天和其他运输设备制造业    149
文化、体育和娱乐业               148
电信、广播电视和卫星传输服务          147
金属冶炼和压延加工业              142
半导体业                    131
金融业                     126
非金属矿物制品业                122
采矿业                     116
教育                      112
批发和零售业                  111
废弃资源综合利用业               111
石油加工、炼焦和核燃料加工业          105
建筑业                      95
卫生和社会工作                  94
其他制造业                    91
橡胶和塑料制品业                 80
Name: count, dtype: int64
province
广东省         366
四川省         353
上海市         316
云南省         274
湖南省         270
山东省         192
贵州省         157
福建省         143
安徽省         126
江西省         126
海南省         124
重庆市         115
河南省         109
陕西省         103
北京市          97
辽宁省          93
河北省          85
浙江省          82
广西壮族自治区      80
宁夏回族自治区      74
新疆维吾尔自治区     70
湖北省          70
甘肃省          61
江苏省          59
西藏自治区        54
吉林省          52
黑龙江省         51
天津市          51
内蒙古自治区       46
山西省          35
青海省           7
Name: count, dtype: int64

```

### 24. assistant · `+78.0s`（距上一条 +5.0s）

<details><summary>思考</summary>

```markdown
policy_release_status has per province per industry policy counts, but not enough to know content. Could help identify provinces with policies targeting 非金属矿物制品业, but the task specifically about carbon peak/energy saving plans.

Let's inspect the content of the provincial carbon peak plans and energy-saving plans for relevant provinces (the 11 provinces). Specifically which have "建材" in a green transformation context. Key candidates in dataset:
- 湖南省"十四五"节能减排综合工作实施方案 (id 7) - mentions 建材
- 湖南省碳达峰实施方案 (id 492)
- 安徽省碳达峰实施方案 (id 504)
- 北京市碳达峰实施方案 (id 396)
- 四川省"十四五"节能减排综合工作方案 (id 116)
- 四川省碳达峰实施方案 (id 815)
- 江西省碳达峰实施方案 (id 106)
- 上海市碳达峰实施方案 (id 86)
- 甘肃省碳达峰实施方案 (id 1086)
- 陕西省碳达峰实施方案 (id 881)
- 贵州省节能减排方案 (id 388), 贵州省工业领域碳达峰 (id 944)
- 辽宁省节能减排 (id 161)
- 宁夏节能减排 (id 163)
- 河南省"十四五"节能减排综合工作方案 (id 68)
- 山东省? no carbon peak plan in dataset, only 绿色低碳行动计划 (id 818)
- 广东? green finance carbon peak (not relevant)
- 江苏? none
- 浙江? none
- 福建? none
- 湖北? none

But content "建材" may appear in many plans. Need to inspect context. Let's extract snippets around 建材 for provincial plans.

However note: "专门涉及建材行业绿色转型内容" might mean a dedicated section (专节) on building materials industry green transformation. Let's read the relevant documents' sections.

Let's print context around each 建材 occurrence for provincial carbon peak/energy saving docs among the 11 provinces.
```

</details>

**`pwsh`**

```powershell
@'
import pandas as pd, re
pr = pd.read_csv('database/policy/policy_resource.csv', usecols=['id','title','clearContent','province','city','policyClassification','publishDate'], encoding='utf-8-sig')
pr['text'] = pr['clearContent'].fillna('').astype(str)
pr['title']=pr['title'].astype(str)
targets = pr[(pr['policyClassification']=='地方政策') & pr['title'].str.contains('碳达峰|节能减排')]
for _,r in targets.iterrows():
    txt = r['text']
    print('\n\n===== id',r['id'],'|',r['title'],'| prov',r['province'],'| len',len(txt))
    for m in re.finditer('建材', txt):
        s=max(0,m.start()-180); e=min(len(txt),m.end()+180)
        print('   ...',txt[s:e].replace('\n',' '),'...')
'@ | Out-File -Encoding utf8 p9.py; python p9.py
```

### 25. tool · `+83.0s`（距上一条 +5.0s）

**↳ `pwsh` 返回**

```text


===== id 7 | 湖南省人民政府关于印发《湖南省“十四五”节能减排综合工作实施方案》的通知 | prov 湖南省 | len 7632
   ... 重点工程  （一）重点行业绿色升级工程  1．主要目标：到2023年，基本完成燃气锅炉低氮改造。到2025年，钢铁企业全面完成超低排放改造，65蒸吨/小时及以上燃煤锅炉全面实现超低排放，钢铁、水泥等重点行业和数据中心达到能效标杆水平的比例超过30%。全省规模以上工业单位增加值能耗降低14%，万元工业增加值用水量下降12%。  2．重点任务：以钢铁、有色金属、建材和石化化工等行业为重点，推进节能降碳和污染物深度治理。按照《高耗能行业重点领域节能降碳改造升级实施指南（2022年版）》（发改产业〔2022〕200号），积极推广绿色工艺技术、重大节能装备，加强能量系统优化，提升资源能源利用效率。推进钢铁、水泥、焦化行业及燃煤锅炉超低排放改造，对重点企业开展无组织排放治理改造。加强行业工艺革新，实施涂装类、化工类等产业集群分 ...
   ... 非化石能源占能源消费总量比重达到22%左右。  2．重点任务：在确保能源安全保供的基础上，科学合理控制煤炭消费总量。推进存量煤电机组实施“三改联动”和超低排放改造，对供电煤耗300克标准煤/千瓦时以上的机组加快实施节能技改，无法改造的逐步关停淘汰，并视情况转为应急备用电源。原则上不新建超超临界以下煤电项目，新建煤电机组煤耗标准达到国际先进水平。积极引导钢铁、建材和化工等重点行业减煤降碳、节能增效。持续推动“煤改气”“煤改电”，进一步扩大散煤禁燃区域，多措并举、逐步减少，直至禁止煤炭散烧。（省发展改革委牵头，省生态环境厅、省工业和信息化厅、省住房城乡建设厅、省能源局等按职责分工负责）  （九）挥发性有机物综合整治工程  1．主要目标：到2025年，溶剂型工业涂料、油墨使用比例分别降低20个百分点、10个百分点，溶剂型 ...


===== id 46 | 《宁夏回族自治区贯彻落实碳达峰碳中和目标要求 推动数据中心和5G等新型基础设施绿色高质量发展实施方案》的通知 | prov nan | len 71


===== id 68 | 河南省人民政府 关于印发河南省“十四五”节能减排 综合工作方案的通知 | prov 河南省 | len 107


===== id 86 | 上海市人民政府关于印发《上海市碳达峰实施方案》的通知 | prov nan | len 19454
   ... 积总量，严格管控高能耗建筑建设。推进产城融合发展，促进就业岗位和居住空间均衡融合布局。倡导绿色低碳规划设计理念，全面贯彻至国土空间规划、土地出让、方案设计、建设施工等建设全过程，增强城乡气候韧性，建设海绵城市。推行绿色施工，推动建筑信息模型（BIM）等智能化技术应用，大力推进装配式建筑和智能建造融合发展，推行全装修住宅，减少建设过程能源资源消耗。推广绿色低碳建材，大力推进建筑废弃物循环再生利用。在城市更新和旧区改造中，严格实施建筑拆除管理制度，杜绝大拆大建。（责任单位：市住房城乡建设管理委、市规划资源局、市房屋管理局、市发展改革委）  ??2.加快提升建筑能效水平。形成覆盖建筑全生命周期的超低能耗建筑技术和监管体系，“十四五”期间累计落实超低能耗建筑示范项目不少于800万平方米。到2025年，五个新城、临港新片区、 ...
   ... 弃物排放限额管理。鼓励采用模块化部件、组合式设计、易回收和重复利用材料进行建筑内装，鼓励大型展会、赛事采用可循环利用装饰材料。稳定优化建筑垃圾资源化利用设施布局，进一步拓宽工程渣土利用消纳途径。推进拆房和装修垃圾资源化利用设施建设，到2025年，资源化利用能力达到810万吨/年。畅通建筑垃圾资源化产品利用渠道，加大建筑垃圾资源化利用技术研发推广力度，制定再生建材强制使用政策，促进再生建材高水平利用。推进污泥资源化利用，以独立焚烧和电厂协同焚烧等方式提升污水厂污泥处置能力，全面实现污水厂污泥零填埋，加快建成一批通沟污泥处理及资源化利用设施，开展疏浚底泥的全过程全覆盖跟踪监管，加强检测分析和分类处置。（责任单位：市住房城乡建设管理委、市绿化市容局、市水务局）  ??4.发展绿色低碳循环型农业。研发应用增汇型农业技术，推 ...
   ... 模块化部件、组合式设计、易回收和重复利用材料进行建筑内装，鼓励大型展会、赛事采用可循环利用装饰材料。稳定优化建筑垃圾资源化利用设施布局，进一步拓宽工程渣土利用消纳途径。推进拆房和装修垃圾资源化利用设施建设，到2025年，资源化利用能力达到810万吨/年。畅通建筑垃圾资源化产品利用渠道，加大建筑垃圾资源化利用技术研发推广力度，制定再生建材强制使用政策，促进再生建材高水平利用。推进污泥资源化利用，以独立焚烧和电厂协同焚烧等方式提升污水厂污泥处置能力，全面实现污水厂污泥零填埋，加快建成一批通沟污泥处理及资源化利用设施，开展疏浚底泥的全过程全覆盖跟踪监管，加强检测分析和分类处置。（责任单位：市住房城乡建设管理委、市绿化市容局、市水务局）  ??4.发展绿色低碳循环型农业。研发应用增汇型农业技术，推广二氧化碳气肥等技术，提升 ...


===== id 106 | 江西省人民政府关于印发江西省碳达峰实施方案的通知 | prov 江西省 | len 17766
   ... 高效利用，积极推进现役煤电机组节能降碳改造、灵活性改造和供热改造“三改联动”，推动煤电向基础性和系统调节性电源并重转型。推进瑞金二期、丰城三期、信丰电厂、新余二期等已核准清洁煤电项目建设，支持应急和调峰电源发展。统筹推进煤改电、煤改气，推进终端用能领域电能替代，推广新能源车船、热泵、电窑炉等新兴用能方式，全面提升生产生活终端用能设备的电气化率。严格控制钢铁、建材、化工等行业燃煤消耗量，保持非电用煤消费负增长。加快全省天然气的发展利用，有序引导天然气消费，优化天然气利用结构，优先保障民生用气，支持车船使用液化天然气作为燃料。（省发展改革委、省能源局、省生态环境厅、省工业和信息化厅、省住房城乡建设厅、省交通运输厅、省国资委、国网江西省电力公司等按职责分工负责）  2．大力发展新能源。以规划为引领，加大新能源开发利用力度 ...
   ... 工负责）  （二）工业领域碳达峰行动。工业是二氧化碳排放的主要领域之一，对全省实现碳达峰具有重要影响。要加快工业低碳转型和高质量发展，推进重点行业节能降碳。  1．推动工业低碳发展。优化产业结构，依法依规淘汰落后产能，打造低碳产业链。聚焦航空、电子信息、装备制造、中医药、新能源和新材料等优势产业，延伸产业链、提升价值链、融通供应链。强化能源、钢铁、石化化工、建材、有色金属、纺织、造纸、食品等行业间耦合发展，推动产业循环链接，支持钢化联产、炼化一体化、林纸一体化等模式推广应用。鼓励龙头企业联合上下游企业、行业间企业开展协同降碳行动，构建企业首尾相连、互为供需、互联互通的产业链。建设若干制造业高质量发展中心，培育一批绿色工厂、绿色设计产品、绿色园区和绿色供应链企业。大力实施数字经济做优做强“一号发展工程”，推进制造业数 ...
   ... 展和生产智能化、自动化、低碳化，建设以鹰潭为核心的世界级铜产业集群和以赣州为核心的世界级特色钨、稀土产业集群，打造以新余、宜春为核心的全球锂电产业高地。加快再生有色金属产业发展，提高再生铜、再生铝、再生稀贵金属产量。引导有色金属生产企业建立绿色低碳供应链管理体系。（省工业和信息化厅、省发展改革委、省生态环境厅、省国资委、省能源局等按职责分工负责）  4．推动建材行业碳达峰。坚持绿色、高端、多元发展方向，做优水泥等传统基础产业，做强玻璃纤维、建筑陶瓷等特色优势产业，大力发展非金属矿物及制品、新型绿色建材等新兴成长产业。加快推进低效产能退出，严禁违规新增水泥熟料、平板玻璃产能，引导建材企业向轻型化、集约化、制品化转型。因地制宜提升风能、太阳能、水能等可再生能源利用水平，提高电力、天然气消费比重。做好水泥常态化错峰生产， ...
   ... 产业高地。加快再生有色金属产业发展，提高再生铜、再生铝、再生稀贵金属产量。引导有色金属生产企业建立绿色低碳供应链管理体系。（省工业和信息化厅、省发展改革委、省生态环境厅、省国资委、省能源局等按职责分工负责）  4．推动建材行业碳达峰。坚持绿色、高端、多元发展方向，做优水泥等传统基础产业，做强玻璃纤维、建筑陶瓷等特色优势产业，大力发展非金属矿物及制品、新型绿色建材等新兴成长产业。加快推进低效产能退出，严禁违规新增水泥熟料、平板玻璃产能，引导建材企业向轻型化、集约化、制品化转型。因地制宜提升风能、太阳能、水能等可再生能源利用水平，提高电力、天然气消费比重。做好水泥常态化错峰生产，加强原料、燃料替代，推广新型胶凝材料、低碳混凝土等新型建材产品，开展木竹、非碳酸盐原料替代。提高水泥生料中含钙固废资源替代石灰石比重，鼓励企业 ...
   ... 金属生产企业建立绿色低碳供应链管理体系。（省工业和信息化厅、省发展改革委、省生态环境厅、省国资委、省能源局等按职责分工负责）  4．推动建材行业碳达峰。坚持绿色、高端、多元发展方向，做优水泥等传统基础产业，做强玻璃纤维、建筑陶瓷等特色优势产业，大力发展非金属矿物及制品、新型绿色建材等新兴成长产业。加快推进低效产能退出，严禁违规新增水泥熟料、平板玻璃产能，引导建材企业向轻型化、集约化、制品化转型。因地制宜提升风能、太阳能、水能等可再生能源利用水平，提高电力、天然气消费比重。做好水泥常态化错峰生产，加强原料、燃料替代，推广新型胶凝材料、低碳混凝土等新型建材产品，开展木竹、非碳酸盐原料替代。提高水泥生料中含钙固废资源替代石灰石比重，鼓励企业使用粉煤灰、工业废渣、尾矿渣等作为原料或水泥混合材。开展全省砂石资源潜力调查评价， ...
   ... 统基础产业，做强玻璃纤维、建筑陶瓷等特色优势产业，大力发展非金属矿物及制品、新型绿色建材等新兴成长产业。加快推进低效产能退出，严禁违规新增水泥熟料、平板玻璃产能，引导建材企业向轻型化、集约化、制品化转型。因地制宜提升风能、太阳能、水能等可再生能源利用水平，提高电力、天然气消费比重。做好水泥常态化错峰生产，加强原料、燃料替代，推广新型胶凝材料、低碳混凝土等新型建材产品，开展木竹、非碳酸盐原料替代。提高水泥生料中含钙固废资源替代石灰石比重，鼓励企业使用粉煤灰、工业废渣、尾矿渣等作为原料或水泥混合材。开展全省砂石资源潜力调查评价，优化开采布局和产业结构，形成绿色砂石供应链。对建筑陶瓷等高碳低效行业开展提升整治行动，引导陶瓷行业有序发展，重点发展高技术含量、高附加值的高端陶瓷、精品陶瓷。加大节能技术装备推广使用力度，开展能 ...
   ... 要求。  1．推动城乡建设绿色低碳转型。倡导低碳规划设计理念，推进城乡绿色规划建设，科学合理规划城市建筑面积发展目标。实施绿色建设、绿色运行管理，推动城市组团式发展，建设绿色城市、生态园林城市（镇）、“无废城市”。推进城市安全体系建设，大力实施海绵城市建设，完善城市防洪排涝系统，提高城市防灾减灾能力，打造适应气候变化的韧性城市。实施绿色建筑创建行动，加大绿色建材推广应用，推行施工管理和绿色物业管理。加快推进新型建筑工业化，大力发展装配式建筑，重点推动钢结构装配式住宅建设，推动建材循环利用。建立健全绿色低碳为导向的城乡规划建设管理机制，落实建筑拆除管理制度，杜绝大拆大建。持续推动城镇污水处理提质增效，加快城镇污水管网建设，全面提升城镇污水处理能力。（省住房城乡建设厅、省发展改革委、省自然资源厅、省生态环境厅等按职责分 ...
   ... 施绿色建设、绿色运行管理，推动城市组团式发展，建设绿色城市、生态园林城市（镇）、“无废城市”。推进城市安全体系建设，大力实施海绵城市建设，完善城市防洪排涝系统，提高城市防灾减灾能力，打造适应气候变化的韧性城市。实施绿色建筑创建行动，加大绿色建材推广应用，推行施工管理和绿色物业管理。加快推进新型建筑工业化，大力发展装配式建筑，重点推动钢结构装配式住宅建设，推动建材循环利用。建立健全绿色低碳为导向的城乡规划建设管理机制，落实建筑拆除管理制度，杜绝大拆大建。持续推动城镇污水处理提质增效，加快城镇污水管网建设，全面提升城镇污水处理能力。（省住房城乡建设厅、省发展改革委、省自然资源厅、省生态环境厅等按职责分工负责）  2．加快提升建筑能效水平。严格落实建筑节能、绿色建筑、市政基础设施等领域节能降碳标准。加强建筑节能低碳技术研 ...
   ... 水平。实施矿产资源高效利用重大工程，着力提升矿产资源合理开采水平，提高低品位矿、共伴生矿、难选冶矿、尾矿等的综合利用水平。稳步推进金属尾矿有价组分高效提取及整体利用，探索尾矿在生态环境治理领域的利用。支持粉煤灰、煤矸石、冶金渣、工业副产石膏、建筑垃圾、农作物秸秆等大宗固废大掺量、规模化、高值化利用，替代原生非金属矿、砂石等资源，加大在生态修复、绿色开采、绿色建材、交通工程等领域的利用。加强钢渣等复杂难用工业固废规模化利用技术研发应用，在确保安全环保前提下，探索磷石膏在土壤改良、井下充填、路基材料等领域的应用。推动建筑垃圾资源化利用，推行废弃路面材料再生利用，推广沥青刨铣料再生利用技术。全面实施秸秆综合利用行动，完善收储运系统，加快推进离田产业化、高值化利用。鼓励开展大宗固废和工业资源综合利用示范建设。到2025年， ...
   ... 流程再造、安全高效储能、固碳增汇等关键核心技术研发，推动低碳零碳负碳技术实现重大突破。聚焦可再生能源大规模利用、节能、氢能、永磁电机、储能、动力电池等重点领域深化研究。瞄准储能电池中关键基础材料，集中力量开展关键核心技术攻关。积极发展氢能技术，推进氢能在工业、交通、建筑等领域规模化应用。鼓励重点行业、重点领域合理制定碳达峰碳中和技术路线图，在钢铁、有色金属、建材等重点行业实施全流程、集成化、规模化示范应用项目。完善绿色技术目录，加大绿色低碳技术推广，开展新技术示范应用。（省科技厅、省发展改革委、省工业和信息化厅、省自然资源厅、省交通运输厅、省住房城乡建设厅、省教育厅、省科学院等按职责分工负责）  2．推进碳捕集利用与封存技术攻关和应用。加大二氧化碳捕集利用与封存技术研发力度，针对碳捕集、分离、运输、利用、封存及监测 ...
   ... 高端研发机构专项行动，扶持节能降碳和能源技术产品研发重大创新平台和新型研发机构。发挥省碳中和研究中心、南昌大学流域碳中和研究院等创新平台作用，积极争创国家科技创新平台。推动创新要素向科创城集聚，支持赣州、九江、景德镇、萍乡、新余、宜春、鹰潭立足本地优势创建科创城。依托中科院赣江创新研究院、国家稀土功能材料创新中心，全面提升有色金属领域创新能力。引导有色金属、建材等行业龙头企业联合高校、科研院所和上下游企业共建绿色低碳产业创新中心、协同创新产业技术联盟。（省科技厅、省发展改革委、省工业和信息化厅、省生态环境厅、省自然资源厅、省教育厅、省市场监管局、省科学院等按职责分工负责）  5．加强碳达峰碳中和人才引育。深入实施省“双千计划”等人才工程、开展组团赴外引才活动，着力引进低碳技术相关领域的高层次人才，培育一批优秀的青年 ...
   ... 达峰试点城市（县城）。（省碳达峰碳中和工作领导小组办公室，有关市、县〔区〕人民政府等按职责分工负责）  2．创建碳达峰试点园区（企业）。组织实施一批碳达峰试点园区，在产业绿色升级、清洁能源利用、公共设施与服务平台共建共享、能源梯级利用、资源循环利用和污染物集中处置等方面打造示范园区。支持有条件的开发区依托本地优势产业开展绿色低碳循环发展示范，推进能源、钢铁、建材、石化、有色金属、矿产等行业企业建设标杆企业，探索开展二氧化碳捕集利用与封存工程建设。（省发展改革委、省科技厅、省工业和信息化厅、省商务厅、省国资委、省自然资源厅、省生态环境厅，有关市、县〔区〕人民政府等按职责分工负责）  3．深化生态产品价值实现机制试点。充分挖掘绿色生态资源优势和品牌价值，以体制机制改革创新为核心，以产业化利用、价值化补偿、市场化交易为重 ...


===== id 116 | 四川省人民政府关于印发《四川省“十四五”节能减排综合工作方案》的通知 | prov 四川省 | len 9014
   ... 能源消耗比2020年下降14%，化学需氧量、氨氮、氮氧化物、挥发性有机物等主要污染物重点工程减排量分别完成14.92万吨、0.79万吨、5.95万吨、2.53万吨。节能减排政策机制更加健全，重点行业能源利用效率和主要污染物排放控制水平基本达到国际先进水平，经济社会发展绿色转型取得明显成效。  三、实施重点工程  （一）重点行业绿色升级工程。以钢铁、有色金属、建材、石化化工等行业为重点，推进节能改造和污染物深度治理，引导企业实施原料、燃料清洁替代，提高可再生能源资源应用比例。推广高效精馏系统、高温高压干熄焦、富氧强化熔炼等节能技术，鼓励将高炉—转炉长流程炼钢转型为电炉短流程炼钢。优化钒钛资源综合开发用能结构，支持开展氢冶金先行先试。深入推进钢铁行业超低排放改造，稳步推进水泥、焦化行业超低排放改造。加强行业工艺革新，实 ...
   ... 、供热改造、灵活性改造“三改联动”，持续推动煤电机组超低排放改造。削减中小型燃煤锅炉、工业炉窑、民用散煤与农业用煤。原则上不再新建35蒸吨/小时及以下的燃煤锅炉，推动县级及以上城市建成区淘汰35蒸吨/小时及以下的燃煤锅炉，以工业余热、电厂热力、清洁能源等替代煤炭。稳妥有序推进大气污染防治重点区域燃料类煤气发生炉、燃煤热风炉、加热炉、热处理炉、干燥炉（窑）以及建材行业煤炭减量，实施清洁电力和天然气替代。大力推广园区集中供热，推动淘汰供热管网覆盖范围内的燃煤锅炉和散煤。到2025年，全省非化石能源消费占比达到41.5%左右。（省发展改革委、经济和信息化厅、生态环境厅、住房城乡建设厅、省市场监管局、省能源局等按职责分工负责）  （九）挥发性有机物综合整治工程。推进原辅材料和产品源头替代工程，实施全过程污染物治理。推动涉挥 ...


===== id 130 | 广东省人民政府办公厅关于印发广东省发展绿色金融支持碳达峰行动实施方案的通知 | prov 广东省 | len 8390


===== id 161 | 辽宁省人民政府关于印发辽宁省 “十四五”节能减排综合工作方案的通知 | prov 辽宁省 | len 9169
   ... .5%。能源消费总量得到合理控制，化学需氧量、氨氮、氮氧化物、挥发性有机物重点工程减排量分别达到8.92万吨、0.11万吨、7.96万吨和3.27万吨。节能减排政策机制更加健全，重点行业能源利用效率和主要污染物排放控制水平基本达到国际先进水平，经济社会发展绿色转型取得显著成效。 　　三、推进节能减排重点工作 　　（一）重点行业绿色升级改造。以钢铁、有色金属、建材、石化化工等行业为重点，推进节能改造和污染物深度治理。推广高效精馏系统、高温高压干熄焦、富氧强化熔炼、电熔镁生产过程节能减排关键技术、轻烧氧化镁余热回收利用等节能技术，提高能源利用效率。鼓励将高炉—转炉长流程炼钢转型发展为电炉短流程炼钢，推进鞍钢鲅鱼圈基地绿色低碳升级、凌钢高炉改造等项目建设。鼓励开展电熔镁砂窑炉智能化改造，实施菱镁产业技术升级。推进钢铁、水 ...


===== id 163 | 自治区人民政府关于印发宁夏回族自治区“十四五”节能减排综合工作 实施方案的通知 | prov 宁夏回族自治区 | len 143


===== id 388 | 省人民政府关于印发贵州省“十四五”节能减排综合工作方案的通知 | prov 贵州省 | len 9393
   ... 能源消费总量得到合理控制，氮氧化物、挥发性有机物、化学需氧量、氨氮重点工程减排量达到国家要求。重点行业能源资源利用效率和主要污染物排放控制水平达到国内平均水平以上，有利于节能减排的体制机制、配套政策、科技创新更加健全，绿色生产生活方式基本形成，经济社会发展绿色转型取得显著成效。  　　三、实施节能减排重点工程  　　(一)重点行业绿色升级工程。以钢铁、有色、建材、煤化工、磷化工等行业为重点，全面推进节能改造升级和污染物深度治理。推广应用高效精馏系统、高温高压干熄焦、富氧强化熔炼等节能技术，鼓励将高炉—转炉长流程炼钢转型升级为电弧炉短流程炼钢。推进钢铁、水泥、焦化行业超低排放改造，推动65蒸吨/小时以上燃煤锅炉(含电力)超低排放改造。到2025年，钢铁行业全部完成超低排放改造。加强行业工艺革新和装备升级，实施涂装类、 ...
   ...   　　(八)煤炭清洁高效利用工程。立足能源结构以煤为主的基本省情，坚持先立后破，重点抓好煤炭清洁高效利用。优化煤电项目建设布局，优先建设大容量、高参数、超低排放的煤电机组，推进现役煤电机组节煤降耗改造、供热改造、灵活性改造“三改联动”，持续推动煤电机组超低排放改造，燃煤发电机组平均供电煤耗力争不高于318克标准煤/千瓦时。稳妥有序推动化工、钢铁、有色金属、建材等重点用煤行业减煤限煤，鼓励用清洁电力、天然气等替代煤炭，推进煤化工绿色化发展。推广大型燃煤电厂热电联产改造，充分挖掘供热潜力，推动淘汰供热管网覆盖范围内的燃煤锅炉和散煤。加大落后燃煤锅炉和燃煤小热电退出力度，积极削减工业炉窑、民用散煤与农业用煤，推动以工业余热、电厂余热、清洁能源等替代煤炭供热(蒸汽)。到2025年，非化石能源占能源消费总量比重20%左右， ...


===== id 396 | 北京市人民政府关于印发《北京市碳达峰实施方案》的通知 | prov 北京市 | len 10409
   ... 委、市机关事务局、各区政府、北京经济技术开发区管委会按职责分工负责）  　　六、推动重点领域低碳发展，提升生态系统碳汇能力  　　（十四）大力推动建筑领域绿色低碳转型。大力发展绿色建筑，新建政府投资和大型公共建筑执行绿色建筑二星级及以上标准，到2025年，新建居住建筑执行绿色建筑二星级及以上标准，新建公共建筑力争全面执行绿色建筑二星级及以上标准。推广绿色低碳建材和绿色建造方式，进一步发展装配式建筑，到2025年，实现装配式建筑占新建建筑面积的比例达到55%。积极推广超低能耗建筑，到2025年，力争累计推广超低能耗建筑规模达到500万平方米。按照碳达峰目标和阶段性要求，完善低碳建筑标准体系，加快制修订公共建筑节能设计标准和农宅抗震节能标准等节能减碳标准。建筑领域因地制宜推广太阳能光伏、光热和热泵技术应用，具备条件的新 ...
   ... 资工程至少使用一种可再生能源，其中，新建公共机构建筑、新建园区、新建厂房屋顶光伏覆盖率不低于50%。提高炊事等电气化普及率，开展产能建筑试点。建立既有建筑绿色改造长效机制，结合生命周期管理，在城市更新中持续推进建筑节能改造，到2025年，力争完成3000万平方米公共建筑节能绿色化改造。健全建筑拆除管理。加快推进农房节能改造，提升农房设计建造水平，推广使用绿色建材。到2025年，新增热泵供暖应用建筑面积4500万平方米。“十五五”期间，建筑领域碳排放持续下降。（市住房城乡建设委、市发展改革委、市规划自然资源委、市农业农村局、市城市管理委、市机关事务局、市经济和信息化局、各区政府、北京经济技术开发区管委会等按职责分工负责）  　　（十五）深度推进供热系统重构。禁止新建和扩建燃气独立供暖系统，坚持可再生能源供热优先原则， ...


===== id 439 | 关于印发《上海市科技支撑碳达峰碳中和实施方案》的通知 | prov 上海市 | len 364


===== id 492 | 湖南省人民政府关于印发《湖南省碳达峰实施方案》的通知 | prov 湖南省 | len 15134
   ... 大项目外，原则上不再新增煤炭消费，新建项目煤炭消费量通过存量挖潜置换。加快存量煤电机组节煤降耗改造、供热改造、灵活性改造“三改联动”，对供电煤耗在300克标准煤/千瓦时以上的煤电机组加快实施节能改造，无法改造的机组逐步淘汰关停，并视情况将具备条件的转为应急备用电源。原则上不新建超超临界以下参数等级煤电项目，新建煤电机组煤耗标准达到国际先进水平。积极引导钢铁、建材和化工等重点行业减煤降碳、节能增效。持续推动工业、三产、公共机构和居民消费端“煤改电”“煤改气”，进一步扩大散煤禁燃区域，多措并举逐步减少直至禁止煤炭散烧。加强煤炭消费监测监管，建设全省重点行业煤炭消费监测系统。（省发展改革委、省能源局、省工业和信息化厅、省生态环境厅按职责分工负责）  　　2.大力发展可再生能源。加快提升省内可再生能源利用比例。大力促进具备 ...
   ... 能管理、监察、执法“三位一体”的节能管理体系，完善省、市、县三级节能监察体系。依法依规综合运用行政处罚、信用监管、绿色电价等手段，建立跨部门联合执法机制，增强节能监察约束力。（省发展改革委、省工业和信息化厅、省能源局、省市场监管局按职责分工负责）  　　2.开展节能减煤降碳攻坚行动。统筹推进节能增效、减煤降碳和能源安全、产业链供应链安全。组织钢铁、有色金属、建材、石化化工、煤电等重点行业和数据中心对标行业能效基准水平和标杆水平，建立企业能效清单目录。开展煤炭消费普查，建立全省煤炭消费数据库，推进涉煤企业加快技术改造、能源替代、产能整合和技术创新。（省发展改革委、省工业和信息化厅、省能源局按职责分工负责）  　　3.推进重点用能设备能效提升。全面提升能效标准，加快淘汰落后用能设备，推进变压器、电机、水泵、工业锅炉等通 ...
   ... 钢资源循环利用体系，推广使用转炉煤气和蒸汽回收、高炉渣余热回收、富氧燃烧等节能降碳工艺。积极探索发展氢冶金。加快推进再生有色金属产业发展，完善废弃有色金属资源回收、分选和加工网络体系建设。提高再生有色金属深加工利用能力，加快推广先进适用绿色低碳新技术，推动有色金属单位产品能耗持续下降。（省发展改革委、省工业和信息化厅、省国资委按职责分工负责）  　　3.推动建材行业有序达峰。严格执行产能置换政策，推动水泥、建筑陶瓷和平板玻璃等企业对标行业先进能效进行节能改造，依法依规淘汰落后产能。鼓励燃煤替代，推动烧结砖瓦行业规模化经营，逐步提高电力、天然气消费比重。鼓励建材企业使用粉煤灰、工业废渣、尾矿渣等作为原料或水泥混合材。加快推进绿色建材产品生产、认证和应用推广，加强新型胶凝材料、低碳混凝土、木竹建材等低碳建材产品研发应用 ...
   ... 属深加工利用能力，加快推广先进适用绿色低碳新技术，推动有色金属单位产品能耗持续下降。（省发展改革委、省工业和信息化厅、省国资委按职责分工负责）  　　3.推动建材行业有序达峰。严格执行产能置换政策，推动水泥、建筑陶瓷和平板玻璃等企业对标行业先进能效进行节能改造，依法依规淘汰落后产能。鼓励燃煤替代，推动烧结砖瓦行业规模化经营，逐步提高电力、天然气消费比重。鼓励建材企业使用粉煤灰、工业废渣、尾矿渣等作为原料或水泥混合材。加快推进绿色建材产品生产、认证和应用推广，加强新型胶凝材料、低碳混凝土、木竹建材等低碳建材产品研发应用。（省工业和信息化厅、省发展改革委、省住房城乡建设厅、省国资委按职责分工负责）  　　4.推动石化化工行业有序达峰。严格石化化工项目绿色低碳准入，严控新增炼油和煤化工生产能力。引导化工企业向化工园区聚集 ...
   ... 耗持续下降。（省发展改革委、省工业和信息化厅、省国资委按职责分工负责）  　　3.推动建材行业有序达峰。严格执行产能置换政策，推动水泥、建筑陶瓷和平板玻璃等企业对标行业先进能效进行节能改造，依法依规淘汰落后产能。鼓励燃煤替代，推动烧结砖瓦行业规模化经营，逐步提高电力、天然气消费比重。鼓励建材企业使用粉煤灰、工业废渣、尾矿渣等作为原料或水泥混合材。加快推进绿色建材产品生产、认证和应用推广，加强新型胶凝材料、低碳混凝土、木竹建材等低碳建材产品研发应用。（省工业和信息化厅、省发展改革委、省住房城乡建设厅、省国资委按职责分工负责）  　　4.推动石化化工行业有序达峰。严格石化化工项目绿色低碳准入，严控新增炼油和煤化工生产能力。引导化工企业向化工园区聚集，推动企业转变用能方式，推动蒸汽系统能量梯级利用、汽轮机改造，鼓励以电力 ...
   ... 负责）  　　3.推动建材行业有序达峰。严格执行产能置换政策，推动水泥、建筑陶瓷和平板玻璃等企业对标行业先进能效进行节能改造，依法依规淘汰落后产能。鼓励燃煤替代，推动烧结砖瓦行业规模化经营，逐步提高电力、天然气消费比重。鼓励建材企业使用粉煤灰、工业废渣、尾矿渣等作为原料或水泥混合材。加快推进绿色建材产品生产、认证和应用推广，加强新型胶凝材料、低碳混凝土、木竹建材等低碳建材产品研发应用。（省工业和信息化厅、省发展改革委、省住房城乡建设厅、省国资委按职责分工负责）  　　4.推动石化化工行业有序达峰。严格石化化工项目绿色低碳准入，严控新增炼油和煤化工生产能力。引导化工企业向化工园区聚集，推动企业转变用能方式，推动蒸汽系统能量梯级利用、汽轮机改造，鼓励以电力、天然气等替代煤炭。推广集中式供气供热，推动石化化工原料轻质化。 ...
   ... 　　3.推动建材行业有序达峰。严格执行产能置换政策，推动水泥、建筑陶瓷和平板玻璃等企业对标行业先进能效进行节能改造，依法依规淘汰落后产能。鼓励燃煤替代，推动烧结砖瓦行业规模化经营，逐步提高电力、天然气消费比重。鼓励建材企业使用粉煤灰、工业废渣、尾矿渣等作为原料或水泥混合材。加快推进绿色建材产品生产、认证和应用推广，加强新型胶凝材料、低碳混凝土、木竹建材等低碳建材产品研发应用。（省工业和信息化厅、省发展改革委、省住房城乡建设厅、省国资委按职责分工负责）  　　4.推动石化化工行业有序达峰。严格石化化工项目绿色低碳准入，严控新增炼油和煤化工生产能力。引导化工企业向化工园区聚集，推动企业转变用能方式，推动蒸汽系统能量梯级利用、汽轮机改造，鼓励以电力、天然气等替代煤炭。推广集中式供气供热，推动石化化工原料轻质化。优化产品结 ...
   ... 省发展改革委、省住房城乡建设厅、省国资委按职责分工负责）  　　4.推动石化化工行业有序达峰。严格石化化工项目绿色低碳准入，严控新增炼油和煤化工生产能力。引导化工企业向化工园区聚集，推动企业转变用能方式，推动蒸汽系统能量梯级利用、汽轮机改造，鼓励以电力、天然气等替代煤炭。推广集中式供气供热，推动石化化工原料轻质化。优化产品结构，促进石化化工与煤炭开采、冶金、建材、化纤等产业协同发展，加强炼厂干气、液化气、氢气等副产气体高效利用。到2025年，省内原油一次性加工能力控制在1500万吨以内，主要产品产能利用率提升至80%以上。（省发展改革委、省工业和信息化厅按职责分工负责）  　　5.积极培育绿色低碳新动能。积极培育发展绿色低碳产业，巩固和扩大工业绿色制造体系建设成果。打造新能源与节能产业国家级产业集群，重点发展输变电 ...
   ... 责分工负责）  　　（四）城乡建设碳达峰行动  　　1.推动城乡建设绿色低碳转型。建立健全区域、城市群、城镇开发绿色发展协调机制，科学确定建设规模，控制新增建设用地过快增长。优化城市空间格局，科学布局城市通风廊道，增强城市气候韧性。实施城市生态修复工程，因地制宜建设一批海绵城市、生态园林城市，提升城市绿化水平。完善绿色设计和绿色施工管理模式，加快推广绿色低碳建材和绿色建造方式，促进建材循环利用。推进以县城为重要载体的新型城镇化建设，贯彻绿色低碳理念，完善公共设施，提升服务水平。推动建立绿色低碳为导向的城乡规划建设管理机制，鼓励TOD模式（以公共交通为导向）的城市规划开发。制定建筑拆除管理制度，杜绝大拆大建。（省自然资源厅、省住房城乡建设厅、省发展改革委按职责分工负责）  　　2.提升建筑能效水平。完善建筑节能、减碳 ...
   ... ）城乡建设碳达峰行动  　　1.推动城乡建设绿色低碳转型。建立健全区域、城市群、城镇开发绿色发展协调机制，科学确定建设规模，控制新增建设用地过快增长。优化城市空间格局，科学布局城市通风廊道，增强城市气候韧性。实施城市生态修复工程，因地制宜建设一批海绵城市、生态园林城市，提升城市绿化水平。完善绿色设计和绿色施工管理模式，加快推广绿色低碳建材和绿色建造方式，促进建材循环利用。推进以县城为重要载体的新型城镇化建设，贯彻绿色低碳理念，完善公共设施，提升服务水平。推动建立绿色低碳为导向的城乡规划建设管理机制，鼓励TOD模式（以公共交通为导向）的城市规划开发。制定建筑拆除管理制度，杜绝大拆大建。（省自然资源厅、省住房城乡建设厅、省发展改革委按职责分工负责）  　　2.提升建筑能效水平。完善建筑节能、减碳、绿色改造等标准体系，研 ...
   ... 加快建设光伏发电、储能、直流配电、柔性用电为一体的“光储直柔”建筑。到2025年，城镇建筑可再生能源替代率达到8%，新建公共机构建筑、新建厂房屋顶光伏覆盖率力争达到50%。（省住房城乡建设厅、省机关事务局、省能源局按职责分工负责）  　　4.推进农村建设和用能低碳转型。推进绿色农房建设和现有农房绿色改造，研究推广适合绿色农房建设的关键技术及产品。推广使用绿色建材，鼓励选用装配式钢结构、木结构等建造方式。加快生物质能、太阳能等可再生能源在农业生产和农村生活中的应用。推广节能环保灶具、电动农用车辆、节能环保农机和渔船。加强农村电网建设，提升农村电气化水平。（省住房城乡建设厅、省农业农村厅、省能源局、省乡村振兴局、国网湖南省电力公司按职责分工负责）  　　（五）交通运输绿色低碳行动  　　1.推动运输工具装备低碳转型。加 ...


===== id 504 | 安徽省人民政府关于印发安徽省碳达峰实施方案的通知 | prov 安徽省 | len 12723
   ... 升工业电气化水平。  2．大力发展现代服务业。加快发展商贸物流、软件和信息服务、科技服务、金融服务、文化旅游等服务业，积极培育平台经济、节能环保服务等新业态新模式。促进先进制造业和现代服务业深度融合，推进国家“两业融合”试点建设，认定一批省级“两业融合”试点。推动服务业集聚发展，到2025年新增省级服务业集聚区200家左右、集聚示范区50家左右。  3．推动建材行业碳达峰。严格执行水泥熟料、平板玻璃产能置换要求，实施水泥常态化错峰生产，有序退出低效产能。优化水泥原料构成，逐步提高含钙固废资源替代石灰石比重。促进水泥减量化使用，推广新型凝胶材料、低碳混凝土、木竹建材等低碳建材产品。推进水泥熟料生产线综合能效提升改造，加快富氧燃烧等新技术推广应用。加快推进非化石燃料替代，鼓励使用生物质燃料、天然气等清洁能源替代燃煤。“ ...
   ... 家“两业融合”试点建设，认定一批省级“两业融合”试点。推动服务业集聚发展，到2025年新增省级服务业集聚区200家左右、集聚示范区50家左右。  3．推动建材行业碳达峰。严格执行水泥熟料、平板玻璃产能置换要求，实施水泥常态化错峰生产，有序退出低效产能。优化水泥原料构成，逐步提高含钙固废资源替代石灰石比重。促进水泥减量化使用，推广新型凝胶材料、低碳混凝土、木竹建材等低碳建材产品。推进水泥熟料生产线综合能效提升改造，加快富氧燃烧等新技术推广应用。加快推进非化石燃料替代，鼓励使用生物质燃料、天然气等清洁能源替代燃煤。“一企一策”推动海螺集团等重点企业节能降碳。  4．推动钢铁行业碳达峰。严格执行产能置换，严禁新增产能，依法依规淘汰落后产能。推进钢铁行业兼并重组，优化产业布局，发展优特钢产品和钢铁新材料，提高钢铁产业链附加 ...
   ... 合”试点建设，认定一批省级“两业融合”试点。推动服务业集聚发展，到2025年新增省级服务业集聚区200家左右、集聚示范区50家左右。  3．推动建材行业碳达峰。严格执行水泥熟料、平板玻璃产能置换要求，实施水泥常态化错峰生产，有序退出低效产能。优化水泥原料构成，逐步提高含钙固废资源替代石灰石比重。促进水泥减量化使用，推广新型凝胶材料、低碳混凝土、木竹建材等低碳建材产品。推进水泥熟料生产线综合能效提升改造，加快富氧燃烧等新技术推广应用。加快推进非化石燃料替代，鼓励使用生物质燃料、天然气等清洁能源替代燃煤。“一企一策”推动海螺集团等重点企业节能降碳。  4．推动钢铁行业碳达峰。严格执行产能置换，严禁新增产能，依法依规淘汰落后产能。推进钢铁行业兼并重组，优化产业布局，发展优特钢产品和钢铁新材料，提高钢铁产业链附加值。推进燃 ...
   ... 标准纳入工程建设管理程序，新建城镇民用建筑全部执行节能标准设计和施工。严格管控高能耗公共建筑建设，新建大型公共建筑和政府投资公益性建筑达到一星级及以上。到2025年，星级绿色建筑占比达到30%以上。推动新建农房执行节能设计标准，鼓励建设星级绿色农房和零碳农房。大力发展装配式建筑，推进省级装配式建筑示范城市、产业园区建设，打造长三角装配式建筑产业基地。加快绿色建材评价认证和推广应用，推动建材循环利用。  2．推动既有建筑节能改造。制定既有建筑专项改造计划，开展基本信息调查，完善节能改造标准，分类制定居住、公共建筑用能限额指标。加强节能改造鉴定评估，推动具备改造价值和条件的居住建筑应改尽改。开展公共建筑节能改造，推广合同能源管理运营模式。加快农房节能改造，扩大可再生能源应用。推动老旧供热、供水管网等市政基础设施节能降碳 ...
   ... 建城镇民用建筑全部执行节能标准设计和施工。严格管控高能耗公共建筑建设，新建大型公共建筑和政府投资公益性建筑达到一星级及以上。到2025年，星级绿色建筑占比达到30%以上。推动新建农房执行节能设计标准，鼓励建设星级绿色农房和零碳农房。大力发展装配式建筑，推进省级装配式建筑示范城市、产业园区建设，打造长三角装配式建筑产业基地。加快绿色建材评价认证和推广应用，推动建材循环利用。  2．推动既有建筑节能改造。制定既有建筑专项改造计划，开展基本信息调查，完善节能改造标准，分类制定居住、公共建筑用能限额指标。加强节能改造鉴定评估，推动具备改造价值和条件的居住建筑应改尽改。开展公共建筑节能改造，推广合同能源管理运营模式。加快农房节能改造，扩大可再生能源应用。推动老旧供热、供水管网等市政基础设施节能降碳改造，提高基础设施运行效率。 ...
   ... 水处理和资源化利用。到2025年，具备条件的省级及以上园区全部实施循环化改造，主要资源产出率比2020年提高20%左右。  2．加强产业废弃物综合利用。深入推进淮南、淮北、马鞍山、阜阳、亳州、宣城大宗固体废弃物综合利用基地和合肥、铜陵工业资源综合利用基地建设，推动合肥及沿江、沿淮城市创建“无废城市”。支持粉煤灰、冶金渣、工业副产石膏等工业固废在有价组分提取、建材生产、井下填充、生态修复等领域的规模化应用。  3．构建废旧物资循环利用体系。推广“互联网+回收”模式，引导回收企业线上线下融合发展。支持符合条件的城市开展废旧物资循环利用体系重点城市建设。实施废钢铁、废塑料、新能源汽车废旧动力蓄电池等再生资源综合利用行业规范管理。加强资源再生产品和再制造产品推广应用。  4．推进生活垃圾减量化资源化。因地制宜推行生活垃圾分 ...


===== id 539 | 关于印发《湖南省科技支撑碳达峰碳中和实施方案（2022－2030年）》的通知 | prov 湖南省 | len 444


===== id 567 | 关于印发《上海市推进重点区域、园区等开展碳达峰碳中和试点示范建设的实施方案》的通知 | prov 上海市 | len 6860
   ... 低碳技术研发和示范应用。加快碳纤维、气凝胶、特种钢材等基础材料研发，在新能源装备、新能源汽车及核心部件、节能环保、资源循环利用等领域开展示范应用，争取实现关键技术突破。  4.打造绿色数据中心和数字化基础设施。通过模式创新和先进技术的试点示范应用，探索多样化能源供应，提高能源利用效率。  （三）城乡建设领域  实施建筑全过程绿色低碳发展，从设计、建造、运营到建材循环利用开展低碳零碳路线实践，实现建筑全生命周期碳排放强度明显下降。  1.完善绿色低碳规划。优化城乡空间布局，以绿色低碳规划设计理念为指引，全面贯彻至国土空间规划、土地出让、方案设计、建设施工等建设全过程，指导以绿色低碳循环为导向的城乡建设。  2.组织高效能建筑示范应用。提升超低能耗建筑、近零碳建筑标准执行力度，提高既有公共建筑能效水平，开展太阳能光热、 ...
   ... 善绿色低碳规划。优化城乡空间布局，以绿色低碳规划设计理念为指引，全面贯彻至国土空间规划、土地出让、方案设计、建设施工等建设全过程，指导以绿色低碳循环为导向的城乡建设。  2.组织高效能建筑示范应用。提升超低能耗建筑、近零碳建筑标准执行力度，提高既有公共建筑能效水平，开展太阳能光热、光伏与建筑装配一体化应用。  3.应用绿色建造方式。落实绿色施工，提高绿色低碳建材使用比例，推行全装修住宅，扩大建筑废弃物循环再生利用。强化绿色设计和绿色施工管理。  4.完善节能管控和智能管理。开展公共建筑能效对标达标和能源审计，建立公共建筑运行能耗和碳排放限额管理制度。探索建筑设备智能群控和电力需求侧响应。  5.探索先进绿色技术集成应用。推进“光储直柔”（光伏发电、储能、直流配电、柔性用电）、建筑信息模型（BIM）、智能管控、装配式 ...


===== id 571 | 市财政局关于印发《天津市财政支持做好碳达峰碳中和工作的实施意见》的通知 | prov 天津市 | len 4484


===== id 590 | 关于印发《上海市工业领域碳达峰实施方案》的通知 | prov 上海市 | len 7306


===== id 815 | 四川省人民政府  关于印发四川省碳达峰实施方案的通知 | prov 四川省 | len 150


===== id 856 | 陕西省人民政府关于印发“十四五”节能减排综合工作实施方案的通知 | prov 陕西省 | len 150


===== id 881 | 陕西省人民政府关于印发碳达峰实施方案的通知 | prov 陕西省 | len 150


===== id 882 | 陕西省工业和信息化厅 陕西省发展和改革委员会 陕西省生态环境厅关于印发《陕西省工业领域碳达峰实施方案》的通知 | prov 陕西省 | len 150


===== id 894 | 自治区发展改革委关于印发《宁夏回族自治区能源领域碳达峰实施方案》的通知 | prov 宁夏回族自治区 | len 150


===== id 901 | 中共山西省委 山西省人民政府关于完整准确全面贯彻新发展理念切实做好碳达峰碳中和工作的实施意见 | prov 山西省 | len 150


===== id 944 | 省工业和信息化厅 省发展改革委 省生态环境厅关于印发贵州省工业领域碳达峰实施方案的通知 | prov 贵州省 | len 150


===== id 1086 | 甘肃省人民政府关于印发甘肃省碳达峰实施方案的通知 | prov 甘肃省 | len 150

```

### 26. assistant · `+90.0s`（距上一条 +7.0s）

<details><summary>思考</summary>

```markdown
Content truncated for many docs (clearContent length 150). For some docs, full content available; for others not. The ones with real content mention 建材. We need a consistent criterion. Perhaps the task intends provinces whose provincial special plan contains explicit "建材行业" green transformation (e.g., "推动建材行业碳达峰" section). In available full text:
- 湖南省碳达峰实施方案: yes, "推动建材行业有序达峰" section.
- 安徽省碳达峰实施方案: yes, "推动建材行业碳达峰" section.
- 江西省碳达峰实施方案: yes, "推动建材行业碳达峰".
- 湖南省节能减排方案: mentions 建材 in key industry green upgrade but not dedicated section.
- 四川省节能减排: mentions 建材 in key industry green upgrade.
- 北京碳达峰: mentions green building materials products, not industry transformation.
- 上海碳达峰: mentions green building materials, not industry.

But our 11 provinces include 北京, 湖南, 安徽, 四川, 广东, 江苏, 山东, 河南, 浙江, 福建, 湖北. Only 湖南 and 安徽 have explicit dedicated "推动建材行业碳达峰" sections among the 11. 江西 not in top 11 (4 companies).

But wait, content missing for some provincial plans e.g. 四川碳达峰 (id 815, 150 chars). Could include 建材 section but unavailable. Need to rely on available content. Hmm, maybe "clearContent" is short summary and "content" has full text? I concatenated both, but maybe content empty. Let me check lengths of content vs clearContent. Perhaps another field has full text.

Also, maybe policy_release_status has per-province industry counts for 非金属矿物制品业, which could serve as an indicator. But the task explicitly asks about "已发布专门涉及建材行业绿色转型内容的省级碳达峰或节能减排专项实施方案". Data likely has a subset of provincial policies where content contains relevant terms. Since content truncated to 150 chars for many, maybe the intended criterion is title matching: provincial carbon peak plan or energy-saving plan + content mentions 建材. If truncated content does not include 建材, cannot classify.

Let's inspect the data structure more: clearContent vs content lengths, maybe content has HTML but truncated. Check for id 815.
```

</details>

**`pwsh`**

```powershell
@'
import pandas as pd
pr = pd.read_csv('database/policy/policy_resource.csv', encoding='utf-8-sig')
pr['cl']=pr['clearContent'].fillna('').astype(str).str.len()
pr['co']=pr['content'].fillna('').astype(str).str.len()
print(pr[['cl','co']].describe())
for i in [815,856,881,882,492,504,106,396,86,68,116,163]:
    r=pr[pr['id']==i].iloc[0]
    print('\n=== id',i,r['title'])
    print('clearContent:',repr(r['clearContent'])[:500])
    print('content:',repr(r['content'])[:500])
    print('summary:',repr(r['summary'])[:300])
    print('machineSummary:',repr(r['machineSummary'])[:300])
'@ | Out-File -Encoding utf8 p10.py; python p10.py
```

### 27. tool · `+95.0s`（距上一条 +5.0s）

**↳ `pwsh` 返回**

```text
                 cl            co
count   1129.000000   1129.000000
mean    2013.279894   4512.560673
std     3232.430125   4576.017682
min        4.000000      0.000000
25%      150.000000    585.000000
50%      150.000000   3571.000000
75%     3468.000000   6618.000000
max    25698.000000  27566.000000

=== id 815 四川省人民政府  关于印发四川省碳达峰实施方案的通知
clearContent: '川府发〔2022〕37号\n各市（州）、县（市、区）人民政府，省政府各部门、各直属机构，有关单位：\n现将《四川省碳达峰实施方案》印发给你们，请结合实际认真贯彻落实。\n四川省人民政府\n2022年12月31日\n（本文有删减）\n四川省碳达峰实施方案\n为深入贯彻落实党中央、国务院关于碳达峰、碳中和重大战略决策'
content: '<p style="text-align: center;">川府发〔2022〕37号</p>\n<p align="">各市（州）、县（市、区）人民政府，省政府各部门、各直属机构，有关单位：</p>\n<p align="">现将《四川省碳达峰实施方案》印发给你们，请结合实际认真贯彻落实。</p>\n<p style="text-align: right;" align="">&nbsp;</p>\n<p style="text-align: right;">四川省人民政府</p>\n<p style="text-align: right;">2022年12月31日</p>\n<p align="">&nbsp;</p>\n<p align="">（本文有删减）</p>\n<p align="">&nbsp;</p>\n<p style="text-align: center;"><strong><span style="font-size: 20px;">四川省碳达峰实施方案</span></strong></p>\n<p align="">为深入贯彻落实党中央、国务院关于碳达峰
summary: nan
machineSummary: '以习近平新时代中国特色社会主义思想为指导，全面贯彻党的二十大精神，深入贯彻习近平生态文明思想和习近平总书记对四川工作系列重要指示精神，认真落实省第十二次党代会和省委十二届二次全会精神，立足新发展阶段，完整、准确、全面贯彻新发展理念，服务和融入新发展格局，坚持系统观念，统筹发展和减排、整体和局部、长远目标和短期目标、政府和市场的关系，把碳达峰、碳中和纳入经济社会发展全局和生态文明建设整体布局，坚持降碳、减污、扩绿、增长协同推进，明确各地区、各领域、各行业目标任务，以能源绿色低碳发展为关键，加快实现生产生活方式绿色变革，推动经济社会发展建立在资源高效利用和绿色低碳发展的基础之上，确保2030年前

=== id 856 陕西省人民政府关于印发“十四五”节能减排综合工作实施方案的通知
clearContent: '各设区市人民政府，省人民政府各工作部门、各直属机构：\n现将《陕西省“十四五”节能减排综合工作实施方案》印发给你们，请认真贯彻执行。\n陕西省人民政府2022年12月31日\n陕西省“十四五”节能减排综合工作实施方案\n为认真贯彻落实党中央、国务院重大决策部署，大力推动节能减排，深入打好污染防治攻坚战，加快'
content: '<p>各设区市人民政府，省人民政府各工作部门、各直属机构：</p>\n<p>现将《陕西省&ldquo;十四五&rdquo;节能减排综合工作实施方案》印发给你们，请认真贯彻执行。</p>\n<p style="text-align: right;">陕西省人民政府<br />2022年12月31日</p>\n<p>&nbsp;</p>\n<p style="text-align: center;"><span style="font-size: 20px;"><strong>陕西省&ldquo;十四五&rdquo;节能减排综合工作实施方案</strong></span></p>\n<p>为认真贯彻落实党中央、国务院重大决策部署，大力推动节能减排，深入打好污染防治攻坚战，加快建立健全绿色低碳循环发展经济体系，推进经济社会发展全面绿色转型，助力实现碳达峰、碳中和目标，按照《国务院关于印发&ldquo;十四五&rdquo;节能减排综合工作方案的通知》（国发〔2021〕33号）要求，结合我省实际,制定本实施方案。</p>\n<p><strong>一、总体要求</strong></p>\n<p>
summary: nan
machineSummary: ' 一、总体要求 以习近平新时代中国特色社会主义思想为指导，认真学习宣传贯彻党的二十大精神，深入贯彻落实习近平生态文明思想和习近平总书记来陕考察重要讲话重要指示，坚持稳中求进工作总基调，立足新发展阶段，完整、准确、全面贯彻新发展理念，服务和融入新发展格局，推动高质量发展，完善实施能源消费强度和总量双控（以下称能耗双控）、主要污染物排放总量控制制度，组织实施节能减排重点工程，进一步健全节能减排政策机制，推动能源利用效率大幅提高、主要污染物排放总量持续减少，实现节能降碳减污协同增效、生态环境质量持续改善，确保完成十四五;节能减排目标，推动党中央、国务院决策部署在我省落地见效成势，为实现碳达峰、碳中

=== id 881 陕西省人民政府关于印发碳达峰实施方案的通知
clearContent: '\n各设区市人民政府，省人民政府各工作部门、各直属机构：\n现将《陕西省碳达峰实施方案》印发给你们，请认真贯彻执行。\n陕西省人民政府2022年7月22日?\n（本文有删减）\n陕西省碳达峰实施方案\n为深入贯彻落实党中央、国务院关于碳达峰碳中和的重大战略决策，扎实推进我省碳达峰工作，根据《中共中央国务院关于完'
content: '<div>\n<p>各设区市人民政府，省人民政府各工作部门、各直属机构：</p>\n<p>现将《陕西省碳达峰实施方案》印发给你们，请认真贯彻执行。</p>\n<p style="text-align: right;">陕西省人民政府<br />2022年7月22日&ensp;</p>\n<p>（本文有删减）</p>\n</div>\n<p style="text-align: center;"><span style="font-size: 20px;"><strong>陕西省碳达峰实施方案</strong></span></p>\n<p>为深入贯彻落实党中央、国务院关于碳达峰碳中和的重大战略决策，扎实推进我省碳达峰工作，根据《中共中央国务院关于完整准确全面贯彻新发展理念做好碳达峰碳中和工作的意见》（中发〔2021〕36号）和《国务院关于印发2030年前碳达峰行动方案的通知》（国发〔2021〕23号），制定本方案。</p>\n<p><strong>一、总体要求</strong></p>\n<p>（一）指导思想。以习近平新时代中国特色社会主义思想为指导，全面贯彻党的十九大和十九届历次全
summary: nan
machineSummary: ' 十五五;期间，全省产业结构调整取得重大进展，清洁低碳安全高效的能源体系初步建立，重点领域低碳发展模式基本形成，重点耗能行业能源利用效率达到国内先进水平，非化石能源消费比重进一步提高，绿色低碳技术和产业化应用取得实质性突破，源头低碳、过程减碳、末端固碳的碳减排体系全面建立，绿色生活方式成为公众自觉选择，绿色低碳循环发展政策体系基本健全。'

=== id 882 陕西省工业和信息化厅 陕西省发展和改革委员会 陕西省生态环境厅关于印发《陕西省工业领域碳达峰实施方案》的通知
clearContent: '陕工信发〔2023〕31号\n各设区市、韩城市、杨凌示范区工业和信息化局、发展改革委（局）、生态环境局，省级各相关部门、单位：\n为深入贯彻落实党中央、国务院关于碳达峰碳中和决策部署，加快推进全省工业绿色低碳转型，扎实做好工业领域碳达峰碳中和工作，根据工信部等三部委联合印发的《工业领域碳达峰实施方案》以'
content: '<p style="text-align: center;"><span style="font-size: 14px;">陕工信发〔2023〕31号</span></p>\n<p>各设区市、韩城市、杨凌示范区工业和信息化局、发展改革委（局）、生态环境局，省级各相关部门、单位：</p>\n<p>为深入贯彻落实党中央、国务院关于碳达峰碳中和决策部署，加快推进全省工业绿色低碳转型，扎实做好工业领域碳达峰碳中和工作，根据工信部等三部委联合印发的《工业领域碳达峰实施方案》以及省委、省政府《关于完整准确全面贯彻新发展理念做好碳达峰碳中和工作的实施意见》和《陕西省碳达峰实施方案》，结合我省工业领域碳达峰工作实际，省工业和信息化厅、省发展改革委、省生态环境厅会同相关部门研究制定了《陕西省工业领域碳达峰实施方案》。现印发给你们，请认真贯彻落实。</p>\n<p style="text-align: right;">陕西省工业和信息化厅</p>\n<p style="text-align: right;">陕西省发展和改革委员会</p>\n<p style="text-align: right;">陕
summary: nan
machineSummary: ' 一、总体要求 （一）指导思想 以习近平新时代中国特色社会主义思想为指导，全面贯彻党的二十大精神，深入贯彻习近平生态文明思想和习近平总书记来陕考察重要讲话重要指示，立足新发展阶段，完整、准确、全面贯彻新发展理念，坚持稳中求进工作总基调，构建新发展格局，坚持系统发展，统筹处理好工业发展和减排、整体与局部、短期和中长期目标、政府和市场的关系，以工业领域高质量碳达峰为目标，以深化供给侧结构性改革为主线，以产业结构、用能结构低碳转型为关键，以推动重点行业碳达峰为突破，着力降强度控总量，推进资源能源清洁高效利用，加快数字化智能化绿色化融合，强化绿色低碳产品供给，促进制造业绿色低碳转型和高质量发展。'

=== id 492 湖南省人民政府关于印发《湖南省碳达峰实施方案》的通知
clearContent: '湖南省人民政府关于印发《湖南省碳达峰实施方案》的通知\n\n湘政发〔2022〕19号\n\n各市州、县市区人民政府，省政府各厅委、各直属机构：\n\n\u3000\u3000现将《湖南省碳达峰实施方案》印发给你们，请认真贯彻执行。\n\n湖南省人民政府\n\n2022年10月28日\n\n\u3000\u3000（此件主动公开）\n\n湖南省碳达峰实施方案\n\n\u3000\u3000为深入贯彻落实党中央、国务院关于碳达峰碳中和的重大战略决策部署，有力有序推进全省碳达峰行动，特制定本实施方案。\n\n\u3000\u3000一、总体要求\n\n\u3000\u3000以习近平新时代中国特色社会主义思想为指导，全面贯彻党的二十大精神，完整、准确、全面贯彻新发展理念，落实“三高四新”战略定位和使命任务，将碳达峰碳中和纳入经济社会发展和生态文明建设整体布局，坚持“总体部署、分类施策，系统推进、重点突破，双轮驱动、两手发力，稳妥有序、安全降碳”的原则，坚定不移走生态优先、绿色发展之路，全面推进经济社会绿色低碳转型，建设富强民主文明和谐美丽的社会主义现代化新湖南，确保如期实现2030年前碳达
content: '<p>湖南省人民政府关于印发《湖南省碳达峰实施方案》的通知</p>\n<p>湘政发〔2022〕19号</p>\n<p>各市州、县市区人民政府，省政府各厅委、各直属机构：</p>\n<p>\u3000\u3000现将《湖南省碳达峰实施方案》印发给你们，请认真贯彻执行。</p>\n<p>湖南省人民政府</p>\n<p>2022年10月28日</p>\n<p>\u3000\u3000（此件主动公开）</p>\n<p>湖南省碳达峰实施方案</p>\n<p>\u3000\u3000为深入贯彻落实党中央、国务院关于碳达峰碳中和的重大战略决策部署，有力有序推进全省碳达峰行动，特制定本实施方案。</p>\n<p>\u3000\u3000一、总体要求</p>\n<p>\u3000\u3000以习近平新时代中国特色社会主义思想为指导，全面贯彻党的二十大精神，完整、准确、全面贯彻新发展理念，落实&ldquo;三高四新&rdquo;战略定位和使命任务，将碳达峰碳中和纳入经济社会发展和生态文明建设整体布局，坚持&ldquo;总体部署、分类施策，系统推进、重点突破，双轮驱动、两手发力，稳妥有序、安全降碳&rdq
summary: '湖南省人民政府关于印发《湖南省碳达峰实施方案》的通知\n湘政发〔2022〕19号\n各市州、县市区人民政府，省政府各厅委、各直属机构：\n\u3000\u3000现将《湖南省碳达峰实施方案》印发给你们，请认真贯彻执行。\n湖南省人民政府\n2022年10月28日\n\u3000\u3000（此件主动公开）\n湖南省碳达峰实施方案\n\u3000\u3000为深入贯彻落实党中'
machineSummary: ' \u3000\u3000二、主要目标 \u3000\u3000十四五;期间，全省产业结构、能源结构优化调整取得明显进展，重点行业能源利用效率显著提升，煤炭消费增长得到严格合理控制，新型电力系统加快构建，绿色低碳技术研发和推广应用取得新进展，绿色生产生活方式得到普遍推行，绿色低碳循环发展的政策体系进一步完善。'

=== id 504 安徽省人民政府关于印发安徽省碳达峰实施方案的通知
clearContent: '各市、县人民政府，省政府各部门、各直属机构：\n\n现将《安徽省碳达峰实施方案》印发给你们，请认真组织实施。\n\n安徽省人民政府\n\n2022年9月23日\n\n安徽省碳达峰实施方案\n\n为深入贯彻党中央、国务院关于碳达峰碳中和的重大战略决策，认真落实《中共安徽省委?安徽省人民政府关于完整准确全面贯彻新发展理念做好碳达峰碳中和工作的实施意见》，扎实推进全省碳达峰行动，制定本实施方案。\n\n一、总体要求\n\n（一）指导思想。以习近平新时代中国特色社会主义思想为指导，深入落实习近平总书记对安徽作出的系列重要讲话指示批示，按照省第十一次党代会部署要求，立足新发展阶段，完整准确全面贯彻新发展理念，服务和融入新发展格局，增强系统观念，坚持稳中求进、逐步实现，坚持降碳、减污、扩绿、增长协同推进，处理好发展和减排、整体和局部、长远目标和短期目标、政府和市场的关系，统筹稳增长和调结构，把碳达峰碳中和纳入经济社会发展全局，坚持先立后破，以结构调整为关键，全面推进能源、工业、交通运输、城乡建设、农业农村、居民生活等重点领域绿色低碳转型，强化科技创新支撑保障，促进三次产业高质量协同发展，建立健全
content: '<p>各市、县人民政府，省政府各部门、各直属机构：</p>\n<p>现将《安徽省碳达峰实施方案》印发给你们，请认真组织实施。</p>\n<p>&nbsp;</p>\n<p align="right">安徽省人民政府</p>\n<p align="right">2022年9月23日</p>\n<p>&nbsp;</p>\n<p align="center">安徽省碳达峰实施方案</p>\n<p>&nbsp;</p>\n<p>为深入贯彻党中央、国务院关于碳达峰碳中和的重大战略决策，认真落实《中共安徽省委&nbsp;安徽省人民政府关于完整准确全面贯彻新发展理念做好碳达峰碳中和工作的实施意见》，扎实推进全省碳达峰行动，制定本实施方案。</p>\n<p>一、总体要求</p>\n<p>（一）指导思想。以习近平新时代中国特色社会主义思想为指导，深入落实习近平总书记对安徽作出的系列重要讲话指示批示，按照省第十一次党代会部署要求，立足新发展阶段，完整准确全面贯彻新发展理念，服务和融入新发展格局，增强系统观念，坚持稳中求进、逐步实现，坚持降碳、减污、扩绿、增长协同推进，处理好发展和减排、整体和局部、长远
summary: '各市、县人民政府，省政府各部门、各直属机构：\n现将《安徽省碳达峰实施方案》印发给你们，请认真组织实施。\n安徽省人民政府\n2022年9月23日\n安徽省碳达峰实施方案\n为深入贯彻党中央、国务院关于碳达峰碳中和的重大战略决策，认真落实《中共安徽省委安徽省人民政府关于完整准确全面贯彻新发展理念做好碳达峰碳中'
machineSummary: '以习近平新时代中国特色社会主义思想为指导，深入落实习近平总书记对安徽作出的系列重要讲话指示批示，按照省第十一次党代会部署要求，立足新发展阶段，完整准确全面贯彻新发展理念，服务和融入新发展格局，增强系统观念，坚持稳中求进、逐步实现，坚持降碳、减污、扩绿、增长协同推进，处理好发展和减排、整体和局部、长远目标和短期目标、政府和市场的关系，统筹稳增长和调结构，把碳达峰碳中和纳入经济社会发展全局，坚持先立后破，以结构调整为关键，全面推进能源、工业、交通运输、城乡建设、农业农村、居民生活等重点领域绿色低碳转型，强化科技创新支撑保障，促进三次产业高质量协同发展，建立健全绿色低碳循环发展的经济体系，加快打造

=== id 106 江西省人民政府关于印发江西省碳达峰实施方案的通知
clearContent: '各市、县（区）人民政府，省政府各部门：\n\n现将《江西省碳达峰实施方案》印发给你们，请认真贯彻执行。\n\n2022年7月8日\n\n（此件主动公开）\n\n江西省碳达峰实施方案\n\n为深入贯彻党中央、国务院关于碳达峰碳中和重大战略决策，全面落实《中共江西省委 江西省人民政府关于完整准确全面贯彻新发展理念做好碳达峰碳中和工作的实施意见》，扎实推进全省碳达峰行动，制定本方案。\n\n一、总体思路\n\n以习近平新时代中国特色社会主义思想为指导，深入贯彻党的十九大和十九届历次全会精神，深化落实习近平生态文明思想和习近平总书记视察江西重要讲话精神，按照省第十五次党代会部署要求，把碳达峰碳中和纳入生态文明建设整体布局和经济社会发展全局，坚持“全国统筹、节约优先、双轮驱动、内外畅通、防范风险”的总方针，处理好发展和减排、整体和局部、长远目标和短期目标、政府和市场的关系，聚焦“确保2030年前实现碳达峰”目标，实施能源绿色低碳转型行动、工业领域碳达峰行动、城乡建设碳达峰行动、交通运输绿色低碳行动、节能降碳增效行动、循环经济降碳行动、科技创新引领行动、固碳增汇强基行动、绿色低碳全民行动、碳达峰
content: '<p class="text-tag canRead" tabindex="0">各市、县（区）人民政府，省政府各部门：</p>\n<p class="text-tag canRead" tabindex="0">现将《江西省碳达峰实施方案》印发给你们，请认真贯彻执行。</p>\n<p class="text-tag canRead" tabindex="0">2022年7月8日</p>\n<p class="text-tag canRead" tabindex="0">（此件主动公开）</p>\n<p class="canRead" tabindex="0"><strong><span class="text-tag canRead" tabindex="0">江西省碳达峰实施方案</span></strong></p>\n<p class="text-tag canRead" tabindex="0">为深入贯彻党中央、国务院关于碳达峰碳中和重大战略决策，全面落实《中共江西省委 江西省人民政府关于完整准确全面贯彻新发展理念做好碳达峰碳中和工作的实施意见》，扎实推进全省碳达峰行动，
summary: '各市、县（区）人民政府，省政府各部门：\n现将《江西省碳达峰实施方案》印发给你们，请认真贯彻执行。\n2022年7月8日\n（此件主动公开）\n江西省碳达峰实施方案\n为深入贯彻党中央、国务院关于碳达峰碳中和重大战略决策，全面落实《中共江西省委 江西省人民政府关于完整准确全面贯彻新发展理念做好碳达峰碳中和工作'
machineSummary: '（省金融监管局、人行南昌中心支行、省财政厅、江西银保监局、江西证监局、省发展改革委、省生态环境厅按职责分工负责） （四）加强绿色低碳交流合作。（省财政厅、省税务局、省发展改革委、省生态环境厅按职责分工负责） （三）发展绿色金融。（省自然资源厅、省林业局、省科技厅、省发展改革委、省生态环境厅、省财政厅、省金融监管局按职责分工负责） 4．推进农业减排固碳'

=== id 396 北京市人民政府关于印发《北京市碳达峰实施方案》的通知
clearContent: '京政发〔2022〕31号\n\n各区人民政府，市政府各委、办、局，各市属机构：\n\n\u3000\u3000现将《北京市碳达峰实施方案》印发给你们，请认真贯彻落实。\n\n北京市人民政府\u3000\u3000\u3000\u3000\n\n2022年10月11日\u3000\u3000\n\n北京市碳达峰实施方案\n\n\u3000\u3000为深入贯彻党中央、国务院关于碳达峰、碳中和决策部署，体现负责任大国首都担当，扎实推进本市相关工作，为如期实现碳达峰、碳中和目标贡献北京力量，制定本方案。\n\n\u3000\u3000一、总体要求\n\n\u3000\u3000（一）指导思想\n\n\u3000\u3000以习近平新时代中国特色社会主义思想为指导，全面贯彻党的十九大和十九届历次全会精神，深入贯彻习近平生态文明思想和习近平总书记对北京一系列重要讲话精神，立足新发展阶段，完整、准确、全面贯彻新发展理念，服务和融入新发展格局，坚持以新时代首都发展为统领，深入实施人文北京、科技北京、绿色北京战略，深入实施京津冀协同发展战略，牢牢牵住北京非首都功能疏解这个“牛鼻子”，坚定不移走生态优
content: '<p>京政发〔2022〕31号</p>\n<p>各区人民政府，市政府各委、办、局，各市属机构：</p>\n<p>\u3000\u3000现将《北京市碳达峰实施方案》印发给你们，请认真贯彻落实。</p>\n<p>北京市人民政府\u3000\u3000\u3000\u3000</p>\n<p>2022年10月11日\u3000\u3000</p>\n<p>&nbsp;</p>\n<p><strong>北京市碳达峰实施方案</strong></p>\n<p>\u3000\u3000为深入贯彻党中央、国务院关于碳达峰、碳中和决策部署，体现负责任大国首都担当，扎实推进本市相关工作，为如期实现碳达峰、碳中和目标贡献北京力量，制定本方案。</p>\n<p><strong>\u3000\u3000一、总体要求</strong></p>\n<p>\u3000\u3000（一）指导思想</p>\n<p>\u3000\u3000以习近平新时代中国特色社会主义思想为指导，全面贯彻党的十九大和十九届历次全会精神，深入贯彻习近平生态文明思想和习近平总书记对北京一系列重要讲话精神，立足新发展阶段，完整、准确、全面
summary: '京政发〔2022〕31号\n各区人民政府，市政府各委、办、局，各市属机构：\n\u3000\u3000现将《北京市碳达峰实施方案》印发给你们，请认真贯彻落实。\n北京市人民政府\u3000\u3000\u3000\u3000\n2022年10月11日\u3000\u3000\n北京市碳达峰实施方案\n\u3000\u3000为深入贯彻党中央、国务院关于碳达峰、碳中和决策部署，体现负责任大国首都担当，扎实推进本'
machineSummary: ' \u3000\u3000十五五;期间，单位地区生产总值能耗和二氧化碳排放持续下降，部分重点行业能源利用效率达到国际先进水平，具有国际影响力和区域辐射力的绿色技术创新中心基本建成，经济社会发展全面绿色转型率先取得显著成效，碳达峰、碳中和的法规政策标准体系基本健全。'

=== id 86 上海市人民政府关于印发《上海市碳达峰实施方案》的通知
clearContent: '上海市人民政府关于印发《上海市碳达峰实施方案》的通知\n\n各区人民政府，市政府各委、办、局：\n\n??现将《上海市碳达峰实施方案》印发给你们，请认真按照执行。\n\n??上海市人民政府\n\n??2022年7月8日\n\n上海市碳达峰实施方案\n\n??为深入贯彻落实党中央、国务院关于碳达峰、碳中和的重大战略决策，扎实推进本市碳达峰工作，制定本实施方案。\n\n??一、主要目标\n\n??“十四五”期间，产业结构和能源结构明显优化，重点行业能源利用效率明显提升，煤炭消费总量进一步削减，与超大城市相适应的清洁低碳安全高效的现代能源体系和新型电力系统加快构建，绿色低碳技术创新研发和推广应用取得重要进展，绿色生产生活方式得到普遍推行，循环型社会基本形成，绿色低碳循环发展政策体系初步建立。到2025年，单位生产总值能源消耗比2020年下降14%，非化石能源占能源消费总量比重力争达到20%，单位生产总值二氧化碳排放确保完成国家下达指标。\n\n??“十五五”期间，产业结构和能源结构优化升级取得重大进展，清洁低碳安全高效的现代能源体系和新型电力系统基本建立，重点领域低碳发展模式基本形成，重点
content: '<p><strong>上海市人民政府关于印发《上海市碳达峰实施方案》的通知</strong></p>\n<p>各区人民政府，市政府各委、办、局：</p>\n<p>&emsp;&emsp;现将《上海市碳达峰实施方案》印发给你们，请认真按照执行。</p>\n<p>&emsp;&emsp;上海市人民政府</p>\n<p>&emsp;&emsp;2022年7月8日</p>\n<p><strong>上海市碳达峰实施方案</strong></p>\n<p>&emsp;&emsp;为深入贯彻落实党中央、国务院关于碳达峰、碳中和的重大战略决策，扎实推进本市碳达峰工作，制定本实施方案。</p>\n<p>&emsp;&emsp;一、主要目标</p>\n<p>&emsp;&emsp;&ldquo;十四五&rdquo;期间，产业结构和能源结构明显优化，重点行业能源利用效率明显提升，煤炭消费总量进一步削减，与超大城市相适应的清洁低碳安全高效的现代能源体系和新型电力系统加快构建，绿色低碳技术创新研发和推广应用取得重要进展，绿色生产生活方式得到普遍推行，循环型社会基本形成，绿色低碳循环发展政策体系初步建立。到20
summary: '上海市人民政府关于印发《上海市碳达峰实施方案》的通知\n各区人民政府，市政府各委、办、局：\n??现将《上海市碳达峰实施方案》印发给你们，请认真按照执行。\n??上海市人民政府\n??2022年7月8日\n上海市碳达峰实施方案\n??为深入贯彻落实党中央、国务院关于碳达峰、碳中和的重大战略决策，扎实推进本市碳达'
machineSummary: '（责任单位：市经济信息化委、市发展改革委、市科委、市生态环境局） &emsp;&emsp;3.推动石化化工行业碳达峰。（责任单位：市经济信息化委、市发展改革委、市科委、市生态环境局） &emsp;&emsp;2.推动钢铁行业碳达峰'

=== id 68 河南省人民政府 关于印发河南省“十四五”节能减排 综合工作方案的通知
clearContent: '豫政〔2022〕29号\n\n各省辖市人民政府，济源示范区、航空港区管委会，省人民政府有关部门：\n\n\u3000\u3000现将《河南省“十四五”节能减排综合工作方案》印发给你们，请认真贯彻落实。\n\n河南省人民政府\n\n2022年7月28日'
content: '<h4>豫政〔2022〕29号</h4>\n<div id="content" class="content">\n<p>各省辖市人民政府，济源示范区、航空港区管委会，省人民政府有关部门：</p>\n<p>\u3000\u3000现将《河南省&ldquo;十四五&rdquo;节能减排综合工作方案》印发给你们，请认真贯彻落实。</p>\n<p>河南省人民政府</p>\n<p>2022年7月28日</p>\n</div>'
summary: '豫政〔2022〕29号\n各省辖市人民政府，济源示范区、航空港区管委会，省人民政府有关部门：\n\u3000\u3000现将《河南省“十四五”节能减排综合工作方案》印发给你们，请认真贯彻落实。\n河南省人民政府\n2022年7月28日\n'
machineSummary: '豫政〔2022〕29号  各省辖市人民政府，济源示范区、航空港区管委会，省人民政府有关部门： \u3000\u3000现将《河南省十四五;节能减排综合工作方案》印发给你们，请认真贯彻落实。河南省人民政府 2022年7月28日'

=== id 116 四川省人民政府关于印发《四川省“十四五”节能减排综合工作方案》的通知
clearContent: '各市（州）人民政府，省政府各部门、各直属机构，有关单位：\n\n现将《四川省“十四五”节能减排综合工作方案》印发给你们，请结合实际认真组织实施。\n\n四川省人民政府\n\n2022年7月21日\n\n（本文有删减）\n\n四川省“十四五”节能减排综合工作方案\n\n为认真贯彻落实党中央、国务院重大决策部署和省委、省政府工作安排，大力推动节能减排，深入打好污染防治攻坚战，促进资源高效利用，加快建立健全绿色低碳循环发展经济体系，推进经济社会发展全面绿色转型，助力实现碳达峰、碳中和目标，制定本方案。\n\n一、总体要求\n\n以习近平新时代中国特色社会主义思想为指导，全面贯彻党的十九大和十九届历次全会精神，深入贯彻习近平生态文明思想，认真落实省第十二次党代会部署，立足新发展阶段，完整、准确、全面贯彻新发展理念，服务和融入新发展格局，推动高质量发展，坚决落实节能减排目标责任，组织实施节能减排重点工程，进一步健全节能减排政策机制，充分发挥清洁能源资源优势，推动能源利用效率大幅提高、主要污染物排放总量持续减少，实现节能降碳减污协同增效、生态环境质量持续改善，确保完成国家下达我省的“十四五”节能
content: '<p align="">各市（州）人民政府，省政府各部门、各直属机构，有关单位：</p>\n<p align="">现将《四川省&ldquo;十四五&rdquo;节能减排综合工作方案》印发给你们，请结合实际认真组织实施。</p>\n<p align="">&nbsp;</p>\n<p>四川省人民政府</p>\n<p>2022年7月21日</p>\n<p align="">&nbsp;</p>\n<p align="">（本文有删减）</p>\n<p align="">&nbsp;</p>\n<p>四川省&ldquo;十四五&rdquo;节能减排综合工作方案</p>\n<p align="">为认真贯彻落实党中央、国务院重大决策部署和省委、省政府工作安排，大力推动节能减排，深入打好污染防治攻坚战，促进资源高效利用，加快建立健全绿色低碳循环发展经济体系，推进经济社会发展全面绿色转型，助力实现碳达峰、碳中和目标，制定本方案。</p>\n<p align="">一、总体要求</p>\n<p align="">以习近平新时代中国特色社会主义思想为指导，全面贯彻党的十九大和十九届历次全会精神，深
summary: '各市（州）人民政府，省政府各部门、各直属机构，有关单位：\n现将《四川省“十四五”节能减排综合工作方案》印发给你们，请结合实际认真组织实施。\n四川省人民政府\n2022年7月21日\n（本文有删减）\n四川省“十四五”节能减排综合工作方案\n为认真贯彻落实党中央、国务院重大决策部署和省委、省政府工作安排，大力'
machineSummary: '（经济和信息化厅、交通运输厅、生态环境厅等按职责分工负责） （十）环境基础设施水平提升工程。（省统计局、省发展改革委、经济和信息化厅、生态环境厅、住房城乡建设厅、交通运输厅、省市场监管局等按职责分工负责） （八）壮大节能减排人才队伍。（省机关事务管理局、省发展改革委、教育厅、财政厅、生态环境厅、住房城乡建设厅、水利厅、商务厅、省卫生健康委、省市场监管局按职责分工负责） （七）重点区域污染物减排工程'

=== id 163 自治区人民政府关于印发宁夏回族自治区“十四五”节能减排综合工作 实施方案的通知
clearContent: '各市、县(区)人民政府，自治区政府各部门、各直属机构:\n\n现将《宁夏回族自治区“十四五”节能减排综合工作实施方案》印发给你们，请结合实际，认真贯彻落实。\n\n宁夏回族自治区人民政府?????????\n\n2022年8月21日?????????????\n\n(方案正文公开发布，方案附件不公开)'
content: '<p>各市、县(区)人民政府，自治区政府各部门、各直属机构:</p>\n<p>现将《宁夏回族自治区&ldquo;十四五&rdquo;节能减排综合工作实施方案》印发给你们，请结合实际，认真贯彻落实。</p>\n<p>&nbsp;</p>\n<p>&nbsp;</p>\n<p>宁夏回族自治区人民政府&ensp;&ensp;&ensp;&ensp;&ensp;&ensp;&ensp;&ensp;&ensp;</p>\n<p>2022年8月21日&ensp;&ensp;&ensp;&ensp;&ensp;&ensp;&ensp;&ensp;&ensp;&ensp;&ensp;&ensp;&ensp;</p>\n<p>(方案正文公开发布，方案附件不公开)</p>'
summary: '各市、县(区)人民政府，自治区政府各部门、各直属机构:\n现将《宁夏回族自治区“十四五”节能减排综合工作实施方案》印发给你们，请结合实际，认真贯彻落实。\n宁夏回族自治区人民政府?????????\n2022年8月21日?????????????\n(方案正文公开发布，方案附件不公开)'
machineSummary: '各市、县(区)人民政府，自治区政府各部门、各直属机构: 现将《宁夏回族自治区十四五;节能减排综合工作实施方案》印发给你们，请结合实际，认真贯彻落实。宁夏回族自治区人民政府 2022年8月21日 '

```

### 28. assistant · `+98.0s`（距上一条 +3.0s）

<details><summary>思考</summary>

```markdown
Full content is in `content` (HTML). I mistakenly used clearContent only. Need to strip HTML from content and search. Let's redo with content cleaned. Then inspect provincial carbon peak / energy-saving plans for "建材" and dedicated sections.

Also note some docs might not be in dataset for certain provinces. Let's search content of all 地方政策 for "建材行业" and "碳达峰" to identify.
```

</details>

**`pwsh`**

```powershell
@'
import pandas as pd, re, html
pr = pd.read_csv('database/policy/policy_resource.csv', usecols=['id','title','content','province','city','policyClassification','publishDate'], encoding='utf-8-sig')
def clean(s):
    s = str(s)
    s = re.sub(r'<[^>]+>', ' ', s)
    s = html.unescape(s)
    s = s.replace('\u3000',' ').replace('\xa0',' ')
    s = re.sub(r'\s+',' ',s)
    return s
pr['text']=pr['content'].map(clean)
pr['title']=pr['title'].astype(str)
print('--- 地方政策 titles containing 碳达峰/节能减排 ---')
t = pr[(pr['policyClassification']=='地方政策') & pr['title'].str.contains('碳达峰|节能减排')]
for _,r in t.iterrows():
    print(r['id'], '|', r['title'][:80], '| province=',r['province'],'| len',len(r['text']),'| 建材行业:', '建材行业' in r['text'], '| 建材:', r['text'].count('建材'))
'@ | Out-File -Encoding utf8 p11.py; python p11.py
```

### 29. tool · `+104.0s`（距上一条 +6.0s）

**↳ `pwsh` 返回**

```text
--- 地方政策 titles containing 碳达峰/节能减排 ---
7 | 湖南省人民政府关于印发《湖南省“十四五”节能减排综合工作实施方案》的通知 | province= 湖南省 | len 7582 | 建材行业: False | 建材: 2
46 | 《宁夏回族自治区贯彻落实碳达峰碳中和目标要求 推动数据中心和5G等新型基础设施绿色高质量发展实施方案》的通知 | province= nan | len 73 | 建材行业: False | 建材: 0
68 | 河南省人民政府 关于印发河南省“十四五”节能减排 综合工作方案的通知 | province= 河南省 | len 103 | 建材行业: False | 建材: 0
86 | 上海市人民政府关于印发《上海市碳达峰实施方案》的通知 | province= nan | len 19213 | 建材行业: False | 建材: 3
106 | 江西省人民政府关于印发江西省碳达峰实施方案的通知 | province= 江西省 | len 17839 | 建材行业: True | 建材: 12
116 | 四川省人民政府关于印发《四川省“十四五”节能减排综合工作方案》的通知 | province= 四川省 | len 8982 | 建材行业: True | 建材: 2
130 | 广东省人民政府办公厅关于印发广东省发展绿色金融支持碳达峰行动实施方案的通知 | province= 广东省 | len 8259 | 建材行业: False | 建材: 0
161 | 辽宁省人民政府关于印发辽宁省 “十四五”节能减排综合工作方案的通知 | province= 辽宁省 | len 9087 | 建材行业: False | 建材: 1
163 | 自治区人民政府关于印发宁夏回族自治区“十四五”节能减排综合工作 实施方案的通知 | province= 宁夏回族自治区 | len 119 | 建材行业: False | 建材: 0
388 | 省人民政府关于印发贵州省“十四五”节能减排综合工作方案的通知 | province= 贵州省 | len 9298 | 建材行业: False | 建材: 2
396 | 北京市人民政府关于印发《北京市碳达峰实施方案》的通知 | province= 北京市 | len 10257 | 建材行业: False | 建材: 2
439 | 关于印发《上海市科技支撑碳达峰碳中和实施方案》的通知 | province= 上海市 | len 345 | 建材行业: False | 建材: 0
492 | 湖南省人民政府关于印发《湖南省碳达峰实施方案》的通知 | province= 湖南省 | len 15055 | 建材行业: True | 建材: 11
504 | 安徽省人民政府关于印发安徽省碳达峰实施方案的通知 | province= 安徽省 | len 12635 | 建材行业: True | 建材: 6
539 | 关于印发《湖南省科技支撑碳达峰碳中和实施方案（2022－2030年）》的通知 | province= 湖南省 | len 392 | 建材行业: False | 建材: 0
567 | 关于印发《上海市推进重点区域、园区等开展碳达峰碳中和试点示范建设的实施方案》的通知 | province= 上海市 | len 6764 | 建材行业: False | 建材: 2
571 | 市财政局关于印发《天津市财政支持做好碳达峰碳中和工作的实施意见》的通知 | province= 天津市 | len 4442 | 建材行业: False | 建材: 0
590 | 关于印发《上海市工业领域碳达峰实施方案》的通知 | province= 上海市 | len 7139 | 建材行业: False | 建材: 0
815 | 四川省人民政府  关于印发四川省碳达峰实施方案的通知 | province= 四川省 | len 15147 | 建材行业: True | 建材: 9
856 | 陕西省人民政府关于印发“十四五”节能减排综合工作实施方案的通知 | province= 陕西省 | len 8841 | 建材行业: True | 建材: 2
881 | 陕西省人民政府关于印发碳达峰实施方案的通知 | province= 陕西省 | len 14068 | 建材行业: False | 建材: 8
882 | 陕西省工业和信息化厅 陕西省发展和改革委员会 陕西省生态环境厅关于印发《陕西省工业领域碳达峰实施方案》的通知 | province= 陕西省 | len 13240 | 建材行业: True | 建材: 14
894 | 自治区发展改革委关于印发《宁夏回族自治区能源领域碳达峰实施方案》的通知 | province= 宁夏回族自治区 | len 154 | 建材行业: False | 建材: 0
901 | 中共山西省委 山西省人民政府关于完整准确全面贯彻新发展理念切实做好碳达峰碳中和工作的实施意见 | province= 山西省 | len 11631 | 建材行业: False | 建材: 3
944 | 省工业和信息化厅 省发展改革委 省生态环境厅关于印发贵州省工业领域碳达峰实施方案的通知 | province= 贵州省 | len 9972 | 建材行业: True | 建材: 15
1086 | 甘肃省人民政府关于印发甘肃省碳达峰实施方案的通知 | province= 甘肃省 | len 17534 | 建材行业: True | 建材: 15

```

### 30. assistant · `+109.0s`（距上一条 +5.0s）

<details><summary>思考</summary>

```markdown
Now we can identify provinces with "建材行业" in provincial carbon peak/energy saving special plans: 江西 (碳达峰), 四川 (节能减排 + 碳达峰), 湖南 (碳达峰), 安徽 (碳达峰), 陕西 (节能减排 + 工业碳达峰), 贵州 (工业碳达峰), 甘肃 (碳达峰).

Among our 11 relevant provinces: 四川, 湖南, 安徽. Others: 北京 carbon peak mentions 建材 but not "建材行业" (green building materials); 广东 none; 江苏 none; 山东 none; 河南 no content; 浙江 none; 福建 none; 湖北 none.

But note criteria: "已发布专门涉及建材行业绿色转型内容的省级碳达峰或节能减排专项实施方案". Could also include 工业领域碳达峰实施方案? Wording says "省级碳达峰或节能减排专项实施方案" — likely provincial carbon peak implementation plan or energy-saving/emission-reduction comprehensive work plan. 工业领域碳达峰 is a carbon peak special plan (工业领域), perhaps included as "碳达峰专项实施方案". But relevant provinces among 11 don't have industrial carbon peak docs for 陕西/贵州 only.

For 四川: both 节能减排 and 碳达峰 mention 建材行业; definitely qualifies.
湖南: 碳达峰 has dedicated "推动建材行业有序达峰" - qualifies. Its 节能减排 also mentions 建材 but not 建材行业.
安徽: 碳达峰 dedicated "推动建材行业碳达峰" - qualifies.

Hmm but maybe "专门涉及建材行业绿色转型内容" is broader and would include plans mentioning 建材 (not exact phrase 建材行业). Then 北京 (green low-carbon building materials products) maybe not "行业绿色转型". 上海 not in 11. 河南 content missing. Hmm.

Let's read the exact contexts for 四川, 北京, 湖南节能减排. We already have some. Need to decide. The phrase "专门涉及建材行业绿色转型内容" = specifically involves content on green transformation of the building materials industry. In provincial carbon peak plans, the standard structure has a dedicated subsection "推动建材行业碳达峰" (Jiangxi, Hunan, Anhui, Sichuan, Gansu). That's exactly "专门涉及建材行业绿色转型". So provinces with such dedicated section qualify. Need to check 四川 content.
```

</details>

**`pwsh`**

```powershell
@'
import pandas as pd, re, html
pr = pd.read_csv('database/policy/policy_resource.csv', usecols=['id','title','content'], encoding='utf-8-sig')
def clean(s):
    s=str(s); s=re.sub(r'<[^>]+>',' ',s); s=html.unescape(s); s=s.replace('\u3000',' ').replace('\xa0',' '); return re.sub(r'\s+',' ',s)
pr['text']=pr['content'].map(clean)
for i in [815,116,7,396,881,856]:
    r=pr[pr['id']==i].iloc[0]; txt=r['text']
    print('\n\n===== id',i,r['title'])
    for m in re.finditer('建材',txt):
        s=max(0,m.start()-120);e=min(len(txt),m.end()+220)
        print('  ...',txt[s:e],'...')
'@ | Out-File -Encoding utf8 p12.py; python p12.py
```

### 31. tool · `+115.0s`（距上一条 +6.0s）

**↳ `pwsh` 返回**

```text


===== id 815 四川省人民政府  关于印发四川省碳达峰实施方案的通知
  ... 建筑、交通、照明、供热等基础设施节能升级改造，推进先进绿色建筑技术示范应用，推动城市综合能效提升。实施园区节能降碳工程，以高耗能高排放项目集聚度高的园区为重点，推动能源系统优化和梯级利用。实施重点行业节能降碳工程，推动电力、钢铁、有色金属、建材、化工等行业加快节能技术创新和应用，持续开展节能减碳改造，提升能源资源利用效率。 3.推进重点用能设备节能增效。以工业锅炉、变压器、电机、风机、泵、压缩机、换热器、电梯等设备为重点，全面提升能效水平。加强新一代信息技术、人工智能、大数据等新技术在节能领域的推广应用，开展重点用能设备、工艺流程的智能化升级，利用数字技术开展能效监测，推动高效用能设备与生产系统的优化匹配。建立以能效为导向的激励约束机制，大力推广先进高效产品设备，加快淘汰落后 ...
  ... 范化、规模化发展水平，完善废弃有色金属资源回收、分选和加工网络。加强余热回收等综合节能技术创新，提高余热余能利用率，推动单位产品能耗持续下降。提升短流程工艺行业占比，持续优化工艺过程控制，进一步降低能耗、物耗，降低行业碳排放强度。 4.推动建材行业碳达峰。加强产能置换监管，严格执行减量置换政策，严禁新增水泥熟料、平板玻璃产能。加快低效产能退出，加大压减传统产业过剩产能力度。推动水泥错峰生产常态化，合理缩短水泥熟料装置运转时间。引导建材行业向轻型化、集约化、终端化、制品化转型。支持建材企业发展绿色低碳新业态、新技术、新装备、新产品。鼓励建材企业使用粉煤灰、工业废渣、尾矿渣、建筑垃圾等作为原料或水泥混合材。加快推进绿色建材产品认证和应用推广，加强新型胶凝材料技术、低碳混凝土技术、 ...
  ... 降低能耗、物耗，降低行业碳排放强度。 4.推动建材行业碳达峰。加强产能置换监管，严格执行减量置换政策，严禁新增水泥熟料、平板玻璃产能。加快低效产能退出，加大压减传统产业过剩产能力度。推动水泥错峰生产常态化，合理缩短水泥熟料装置运转时间。引导建材行业向轻型化、集约化、终端化、制品化转型。支持建材企业发展绿色低碳新业态、新技术、新装备、新产品。鼓励建材企业使用粉煤灰、工业废渣、尾矿渣、建筑垃圾等作为原料或水泥混合材。加快推进绿色建材产品认证和应用推广，加强新型胶凝材料技术、低碳混凝土技术、吸碳技术研发，开发低碳水泥等低碳建材新产品。 5.推动化工行业碳达峰。严格项目准入，严控新增炼油、乙烯、合成氨、电石生产能力，加大落后产能淘汰力度。优化产品结构，积极开发优质耐用可循环的绿色石化 ...
  ... 行业碳达峰。加强产能置换监管，严格执行减量置换政策，严禁新增水泥熟料、平板玻璃产能。加快低效产能退出，加大压减传统产业过剩产能力度。推动水泥错峰生产常态化，合理缩短水泥熟料装置运转时间。引导建材行业向轻型化、集约化、终端化、制品化转型。支持建材企业发展绿色低碳新业态、新技术、新装备、新产品。鼓励建材企业使用粉煤灰、工业废渣、尾矿渣、建筑垃圾等作为原料或水泥混合材。加快推进绿色建材产品认证和应用推广，加强新型胶凝材料技术、低碳混凝土技术、吸碳技术研发，开发低碳水泥等低碳建材新产品。 5.推动化工行业碳达峰。严格项目准入，严控新增炼油、乙烯、合成氨、电石生产能力，加大落后产能淘汰力度。优化产品结构，积极开发优质耐用可循环的绿色石化产品。引导企业转变用能方式，鼓励以电力、天然气代替 ...
  ... 新增水泥熟料、平板玻璃产能。加快低效产能退出，加大压减传统产业过剩产能力度。推动水泥错峰生产常态化，合理缩短水泥熟料装置运转时间。引导建材行业向轻型化、集约化、终端化、制品化转型。支持建材企业发展绿色低碳新业态、新技术、新装备、新产品。鼓励建材企业使用粉煤灰、工业废渣、尾矿渣、建筑垃圾等作为原料或水泥混合材。加快推进绿色建材产品认证和应用推广，加强新型胶凝材料技术、低碳混凝土技术、吸碳技术研发，开发低碳水泥等低碳建材新产品。 5.推动化工行业碳达峰。严格项目准入，严控新增炼油、乙烯、合成氨、电石生产能力，加大落后产能淘汰力度。优化产品结构，积极开发优质耐用可循环的绿色石化产品。引导企业转变用能方式，鼓励以电力、天然气代替煤炭作为燃料。鼓励企业节能升级改造，推动能量梯级利用。推 ...
  ... 泥错峰生产常态化，合理缩短水泥熟料装置运转时间。引导建材行业向轻型化、集约化、终端化、制品化转型。支持建材企业发展绿色低碳新业态、新技术、新装备、新产品。鼓励建材企业使用粉煤灰、工业废渣、尾矿渣、建筑垃圾等作为原料或水泥混合材。加快推进绿色建材产品认证和应用推广，加强新型胶凝材料技术、低碳混凝土技术、吸碳技术研发，开发低碳水泥等低碳建材新产品。 5.推动化工行业碳达峰。严格项目准入，严控新增炼油、乙烯、合成氨、电石生产能力，加大落后产能淘汰力度。优化产品结构，积极开发优质耐用可循环的绿色石化产品。引导企业转变用能方式，鼓励以电力、天然气代替煤炭作为燃料。鼓励企业节能升级改造，推动能量梯级利用。推进化工产业资源利用循环化，大力实施低碳或可再生原料替代，推广具备能源高效利用、污染 ...
  ... 型。支持建材企业发展绿色低碳新业态、新技术、新装备、新产品。鼓励建材企业使用粉煤灰、工业废渣、尾矿渣、建筑垃圾等作为原料或水泥混合材。加快推进绿色建材产品认证和应用推广，加强新型胶凝材料技术、低碳混凝土技术、吸碳技术研发，开发低碳水泥等低碳建材新产品。 5.推动化工行业碳达峰。严格项目准入，严控新增炼油、乙烯、合成氨、电石生产能力，加大落后产能淘汰力度。优化产品结构，积极开发优质耐用可循环的绿色石化产品。引导企业转变用能方式，鼓励以电力、天然气代替煤炭作为燃料。鼓励企业节能升级改造，推动能量梯级利用。推进化工产业资源利用循环化，大力实施低碳或可再生原料替代，推广具备能源高效利用、污染物减量化、废弃物资源化利用和无害化处理等功能的工艺技术和设备。到2025年，原油一次加工能力控 ...
  ... ”。积极开展生态园林城市建设，持续扩大生态绿量。倡导绿色低碳规划设计理念，增强城乡气候韧性，建设海绵城市。推动建设绿色城镇、绿色社区，实施工程建设全过程绿色建造，加快推进建筑工业化，大力发展装配式建筑，推广钢结构住宅，全面推广节能门窗、绿色建材。加强建筑拆除管理，杜绝大拆大建，加强建筑垃圾管理和资源化利用。 2.加快提升建筑能效水平。加强适用于不同气候区、不同建筑类型的节能低碳技术研发和推广，全面推进绿色建筑创建行动，推动超低能耗建筑、低碳建筑规模化发展，严格管控高能耗公共建筑建设。加快推进既有居住建筑和政府机关、学校、医院等公共建筑节能降碳改造，加强公共建筑能耗监测和统计分析，逐步实施能耗限额管理。推行建筑能效测评标识，提升城镇建筑和基础设施运行管理智能化水平。到2025年 ...
  ... 骨干企业，构建和延伸跨企业、跨行业、跨区域的资源综合利用产业链条。加强资源综合利用产品推广，在政府绿色采购、绿色生活创建、乡村建设等方面加大综合利用产品的应用和推广。在确保安全环保前提下，探索将磷石膏应用于土壤改良、井下充填、路基修筑、制备建材等。加快推进秸秆高值化利用，完善收储运体系，严格禁烧管控。到2025年，全省大宗固体废物年利用量达到1.95亿吨左右，到2030年达到2.2亿吨左右。 3.健全资源循环利用体系。完善废旧物资回收网络，协同推进垃圾分类回收与再生资源回收体系建设，加快落实生产者责任延伸制度。推行“互联网+”回收模式，加强废纸、废塑料、废旧家电、废旧轮胎、废金属、废玻璃等再生资源回收利用，提升回收利用率和资源转化率。发展和规范二手商品流通交易，推动线上线下二 ...


===== id 116 四川省人民政府关于印发《四川省“十四五”节能减排综合工作方案》的通知
  ... 万吨、0.79万吨、5.95万吨、2.53万吨。节能减排政策机制更加健全，重点行业能源利用效率和主要污染物排放控制水平基本达到国际先进水平，经济社会发展绿色转型取得明显成效。 三、实施重点工程 （一）重点行业绿色升级工程。以钢铁、有色金属、建材、石化化工等行业为重点，推进节能改造和污染物深度治理，引导企业实施原料、燃料清洁替代，提高可再生能源资源应用比例。推广高效精馏系统、高温高压干熄焦、富氧强化熔炼等节能技术，鼓励将高炉—转炉长流程炼钢转型为电炉短流程炼钢。优化钒钛资源综合开发用能结构，支持开展氢冶金先行先试。深入推进钢铁行业超低排放改造，稳步推进水泥、焦化行业超低排放改造。加强行业工艺革新，实施涂装类、化工类等产业集群分类治理，全面推进清洁生产。开展工业废水资源化利用改造 ...
  ... 上不再新建35蒸吨/小时及以下的燃煤锅炉，推动县级及以上城市建成区淘汰35蒸吨/小时及以下的燃煤锅炉，以工业余热、电厂热力、清洁能源等替代煤炭。稳妥有序推进大气污染防治重点区域燃料类煤气发生炉、燃煤热风炉、加热炉、热处理炉、干燥炉（窑）以及建材行业煤炭减量，实施清洁电力和天然气替代。大力推广园区集中供热，推动淘汰供热管网覆盖范围内的燃煤锅炉和散煤。到2025年，全省非化石能源消费占比达到41.5%左右。（省发展改革委、经济和信息化厅、生态环境厅、住房城乡建设厅、省市场监管局、省能源局等按职责分工负责） （九）挥发性有机物综合整治工程。推进原辅材料和产品源头替代工程，实施全过程污染物治理。推动涉挥发性有机物行业落后产能淘汰、产业集群整合升级，以工业涂装、包装印刷、家具制造、汽修 ...


===== id 7 湖南省人民政府关于印发《湖南省“十四五”节能减排综合工作实施方案》的通知
  ... 全面完成超低排放改造，65蒸吨/小时及以上燃煤锅炉全面实现超低排放，钢铁、水泥等重点行业和数据中心达到能效标杆水平的比例超过30%。全省规模以上工业单位增加值能耗降低14%，万元工业增加值用水量下降12%。 2．重点任务：以钢铁、有色金属、建材和石化化工等行业为重点，推进节能降碳和污染物深度治理。按照《高耗能行业重点领域节能降碳改造升级实施指南（2022年版）》（发改产业〔2022〕200号），积极推广绿色工艺技术、重大节能装备，加强能量系统优化，提升资源能源利用效率。推进钢铁、水泥、焦化行业及燃煤锅炉超低排放改造，对重点企业开展无组织排放治理改造。加强行业工艺革新，实施涂装类、化工类等产业集群分类治理，深入开展重点行业清洁生产和工业废水资源化利用改造。优化新型基础设施空间布 ...
  ... 存量煤电机组实施“三改联动”和超低排放改造，对供电煤耗300克标准煤/千瓦时以上的机组加快实施节能技改，无法改造的逐步关停淘汰，并视情况转为应急备用电源。原则上不新建超超临界以下煤电项目，新建煤电机组煤耗标准达到国际先进水平。积极引导钢铁、建材和化工等重点行业减煤降碳、节能增效。持续推动“煤改气”“煤改电”，进一步扩大散煤禁燃区域，多措并举、逐步减少，直至禁止煤炭散烧。（省发展改革委牵头，省生态环境厅、省工业和信息化厅、省住房城乡建设厅、省能源局等按职责分工负责） （九）挥发性有机物综合整治工程 1．主要目标：到2025年，溶剂型工业涂料、油墨使用比例分别降低20个百分点、10个百分点，溶剂型胶粘剂使用量降低20%。 2．重点任务：推进原辅材料和产品源头替代工程，实施全过程污 ...


===== id 396 北京市人民政府关于印发《北京市碳达峰实施方案》的通知
  ... 碳汇能力 （十四）大力推动建筑领域绿色低碳转型。大力发展绿色建筑，新建政府投资和大型公共建筑执行绿色建筑二星级及以上标准，到2025年，新建居住建筑执行绿色建筑二星级及以上标准，新建公共建筑力争全面执行绿色建筑二星级及以上标准。推广绿色低碳建材和绿色建造方式，进一步发展装配式建筑，到2025年，实现装配式建筑占新建建筑面积的比例达到55%。积极推广超低能耗建筑，到2025年，力争累计推广超低能耗建筑规模达到500万平方米。按照碳达峰目标和阶段性要求，完善低碳建筑标准体系，加快制修订公共建筑节能设计标准和农宅抗震节能标准等节能减碳标准。建筑领域因地制宜推广太阳能光伏、光热和热泵技术应用，具备条件的新建建筑应安装太阳能系统，新建政府投资工程至少使用一种可再生能源，其中，新建公共机 ...
  ... 率，开展产能建筑试点。建立既有建筑绿色改造长效机制，结合生命周期管理，在城市更新中持续推进建筑节能改造，到2025年，力争完成3000万平方米公共建筑节能绿色化改造。健全建筑拆除管理。加快推进农房节能改造，提升农房设计建造水平，推广使用绿色建材。到2025年，新增热泵供暖应用建筑面积4500万平方米。“十五五”期间，建筑领域碳排放持续下降。（市住房城乡建设委、市发展改革委、市规划自然资源委、市农业农村局、市城市管理委、市机关事务局、市经济和信息化局、各区政府、北京经济技术开发区管委会等按职责分工负责） （十五）深度推进供热系统重构。禁止新建和扩建燃气独立供暖系统，坚持可再生能源供热优先原则，推动供热系统能源低碳转型替代，有序开展地热及再生水源热泵替代燃气供暖行动，全面布局新能 ...


===== id 881 陕西省人民政府关于印发碳达峰实施方案的通知
  ... 备节能监察和日常管理，强化生产、销售、使用、报废全链条管理，严厉打击违法违规使用落后产品和设备的行为，确保能效标准和节能要求全面落实。 （三）推动工业体系碳达峰和绿色转型。 1.加快产业结构优化升级。聚焦煤电、煤化工、石油化工、钢铁、有色、建材等主要碳排放产业，依法依规淘汰焦炭（兰炭）、镁冶炼、水泥等行业落后产能，持续化解过剩产能，推动传统行业绿色低碳发展。加强电力需求侧管理，提升工业电气化水平。壮大绿色环保战略性新兴产业，推动新一代信息技术、新材料、新能源、高端装备、新能源汽车、绿色环保等战略性新兴产业提质增效，着力打造数控机床、航空等重点产业链。以突破“卡脖子”关键核心技术为导向，创新实现集成电路、光子、高精数控机床等高精尖领域产业化，积极布局人工智能、氢能、未来通信技术 ...
  ... 发展电炉短流程工艺。推动钢铁产品结构转型，大力发展高性能钢材、优质板材（管材）、特种钢材等高端精深加工产品。鼓励钢化联产，探索开展氢冶金、二氧化碳捕集利用一体化试点示范，推动低品位余热供暖发展。严格执行产能置换，严禁新增钢铁产能。 5.推动建材领域绿色化发展。加快水泥、陶瓷等低效产能退出，严禁新增水泥熟料、平板玻璃产能，合理缩短水泥熟料装置运转时间。鼓励建材企业利用粉煤灰、工业废渣、尾矿渣等大宗固废替代自然原料。加快推进绿色产品认证，完善省绿色建材采信应用数据库，引导工程项目使用绿色建材。深入开展行业能效对标工作，推进重点建材企业能源管控中心建设。逐步提高可再生能源、天然气应用比例。探索开展窑炉烟气二氧化碳捕集利用。 6.推动有色金属特色化发展。巩固化解电解铝过剩产能成果，严 ...
  ... 联产，探索开展氢冶金、二氧化碳捕集利用一体化试点示范，推动低品位余热供暖发展。严格执行产能置换，严禁新增钢铁产能。 5.推动建材领域绿色化发展。加快水泥、陶瓷等低效产能退出，严禁新增水泥熟料、平板玻璃产能，合理缩短水泥熟料装置运转时间。鼓励建材企业利用粉煤灰、工业废渣、尾矿渣等大宗固废替代自然原料。加快推进绿色产品认证，完善省绿色建材采信应用数据库，引导工程项目使用绿色建材。深入开展行业能效对标工作，推进重点建材企业能源管控中心建设。逐步提高可再生能源、天然气应用比例。探索开展窑炉烟气二氧化碳捕集利用。 6.推动有色金属特色化发展。巩固化解电解铝过剩产能成果，严格执行产能置换，严控新增产能。积极开发和应用绿色减碳技术，鼓励冶炼企业使用非化石能源，提高清洁能源使用比重。发展再生 ...
  ... 换，严禁新增钢铁产能。 5.推动建材领域绿色化发展。加快水泥、陶瓷等低效产能退出，严禁新增水泥熟料、平板玻璃产能，合理缩短水泥熟料装置运转时间。鼓励建材企业利用粉煤灰、工业废渣、尾矿渣等大宗固废替代自然原料。加快推进绿色产品认证，完善省绿色建材采信应用数据库，引导工程项目使用绿色建材。深入开展行业能效对标工作，推进重点建材企业能源管控中心建设。逐步提高可再生能源、天然气应用比例。探索开展窑炉烟气二氧化碳捕集利用。 6.推动有色金属特色化发展。巩固化解电解铝过剩产能成果，严格执行产能置换，严控新增产能。积极开发和应用绿色减碳技术，鼓励冶炼企业使用非化石能源，提高清洁能源使用比重。发展再生有色金属产业。提升金属镁行业全球市场竞争优势，推进生产清洁化、产品高端化，抢占“高强、耐热、 ...
  ... 绿色化发展。加快水泥、陶瓷等低效产能退出，严禁新增水泥熟料、平板玻璃产能，合理缩短水泥熟料装置运转时间。鼓励建材企业利用粉煤灰、工业废渣、尾矿渣等大宗固废替代自然原料。加快推进绿色产品认证，完善省绿色建材采信应用数据库，引导工程项目使用绿色建材。深入开展行业能效对标工作，推进重点建材企业能源管控中心建设。逐步提高可再生能源、天然气应用比例。探索开展窑炉烟气二氧化碳捕集利用。 6.推动有色金属特色化发展。巩固化解电解铝过剩产能成果，严格执行产能置换，严控新增产能。积极开发和应用绿色减碳技术，鼓励冶炼企业使用非化石能源，提高清洁能源使用比重。发展再生有色金属产业。提升金属镁行业全球市场竞争优势，推进生产清洁化、产品高端化，抢占“高强、耐热、超轻”铝合金、镁合金材料发展制高点；强化 ...
  ... ，严禁新增水泥熟料、平板玻璃产能，合理缩短水泥熟料装置运转时间。鼓励建材企业利用粉煤灰、工业废渣、尾矿渣等大宗固废替代自然原料。加快推进绿色产品认证，完善省绿色建材采信应用数据库，引导工程项目使用绿色建材。深入开展行业能效对标工作，推进重点建材企业能源管控中心建设。逐步提高可再生能源、天然气应用比例。探索开展窑炉烟气二氧化碳捕集利用。 6.推动有色金属特色化发展。巩固化解电解铝过剩产能成果，严格执行产能置换，严控新增产能。积极开发和应用绿色减碳技术，鼓励冶炼企业使用非化石能源，提高清洁能源使用比重。发展再生有色金属产业。提升金属镁行业全球市场竞争优势，推进生产清洁化、产品高端化，抢占“高强、耐热、超轻”铝合金、镁合金材料发展制高点；强化钛、钼等稀有金属品种竞争优势，支持拓展高 ...
  ... 的“两高一低”项目。 （四）加快推进城乡建设绿色低碳发展。 1.开展城镇绿色低碳更新。推动城市组团式发展，科学确定建设规模，控制新增建设用地过快增长。以绿色低碳设计理念统筹城市规划建设管理，建设城市生态和通风廊道，提升城市绿化水平，推广绿色建材和绿色建造方式，强化绿色设计和绿色施工管理，促进资源节约集约利用，建设绿色城镇、绿色社区。加强县城绿色低碳建设，推动建立以绿色低碳为导向的城市更新建设管理机制，制定建筑拆除管理办法，杜绝大拆大建。实施西安市国家城市更新试点建设，支持铜川市、西咸新区沣西新城建设国家海绵城市示范试点。 2.全面推进城镇建筑绿色化发展。推广绿色建筑技术，提升城镇新建建筑能效，推动超低能耗建筑规模化发展，开展近零能耗建筑试点示范。提升装配化建造水平，推进装配式 ...
  ... 综合利用和技术创新，推动冶炼废渣、脱硫石膏、结晶杂盐、金属镁渣、电石渣、气化渣、尾矿等大宗工业固废的高水平利用，深入推进榆林、渭南、汉中、韩城等国家大宗（工业）固废综合利用示范基地建设。鼓励从尾矿、冶炼渣、化工渣等废弃物中提取有价元素后生产建材产品。推进燃煤电厂、水泥窑与市政污泥、生活垃圾等的协同处置。补齐医废处置设施短板。探索利用矿井水、中水制氢。推进建筑垃圾资源化利用。加快推进秸秆高值化利用，建立完善收储运体系，严格禁烧管控。建立健全废旧农膜、化肥及农药包装物回收网络体系集中处置利用设施。加快畜禽粪污资源化利用，建设规模化资源化处理中心。 3.大力推动再生资源回收利用。鼓励采用互联网+、智能回收等方式，促进再生资源回收线上线下有机结合，实现应收尽收。推动市、县建设再生资源 ...


===== id 856 陕西省人民政府关于印发“十四五”节能减排综合工作实施方案的通知
  ... 排量完成国家下达的目标任务。节能减排政策机制更加健全，重点行业能源利用效率和主要污染物排放控制水平基本达到国际先进水平，经济社会发展绿色转型取得显著成效。 二、深入推进重点领域节能减排 （一）实施传统产业节能降碳改造升级。以钢铁、有色金属、建材、石化化工等行业为重点,扎实推进节能降碳改造和污染物深度治理。依法依规淘汰落后产能、落后工艺、落后产品，持续化解过剩产能，鼓励重点行业和重点企业通过多种措施提高能效水平。加强绿色低碳工艺技术装备推广应用，加快推进水泥、钢铁、焦化行业及燃煤锅炉超低排放改造，到2025年，全面完成钢铁行业超低排放改造，关中地区燃煤机组、燃煤锅炉全面完成超低排放改造。加强行业工艺革新，实施涂装类、化工类等产业集群分类治理，开展重点行业清洁生产和工业废水资源化 ...
  ... 能源化工基地定位，坚持先立后破，严格合理控制煤炭消费增长，推进煤炭清洁高效利用，推进存量煤电机组节煤降耗改造、供热改造、灵活性改造“三改联动”。稳妥有序推进大气污染防治重点区域燃料类煤气发生炉、燃煤热风炉、加热炉、热处理炉、干燥炉（窑）以及建材行业煤炭减量，实施清洁电力和天然气替代。推广大型燃煤电厂热电联产改造，充分挖掘供热潜力，推动淘汰管网覆盖范围内的燃煤锅炉和散煤。加大落后燃煤锅炉和燃煤小热电退出力度，推动以工业余热、电厂余热、清洁能源等替代煤炭供热（蒸汽）。到2025年，全省非化石能源消费比重达到16%，完成国家“十四五”汾渭平原煤炭消费量控制目标。（省发展改革委、省生态环境厅、省工业和信息化厅、省住房城乡建设厅、省市场监管局、省能源局等按职责分工负责） （九）扎实开展 ...

```

### 32. assistant · `+118.0s`（距上一条 +3.0s）

<details><summary>思考</summary>

```markdown
Okay. Qualification criterion likely: provincial carbon peak plan or energy-saving plan with a dedicated section on building materials industry green transformation. Among the 11 provinces, 湖南, 安徽, 四川 have explicit "推动建材行业(有序/碳)达峰" dedicated subsections. 北京 does not.

But wait, how is "专门涉及建材行业绿色转型内容" judged? It might also include "推动建材领域绿色化发展" (陕西) but 陕西 not in 11. For our 11, likely only 湖南/安徽/四川. However, if using broader "建材" mention, then 北京 would qualify too. The answer (which province jumps most) may differ. Need to compute both scenarios and see plausible expected answer.

But perhaps there is a hidden label in data. Maybe `industry` field of policy_resource: policies may be tagged with industry 非金属矿物制品业. Let's check policies tagged with 非金属矿物制品业 or 建材, and whether policy_release_status counts indicate province-level policy targeting. But task describes qualitative screening, so we need our own classification.

Let's first compute R&D data. Need to understand 研发投入同比增减幅 unit (%). Check values and sign, and 研发投入金额 unit (likely 元). Since output in 亿元, need convert.

Let's load operation status filtered to relevant target names, join with profile. Check targetUnit.
```

</details>

**`pwsh`**

```powershell
@'
import pandas as pd
op = pd.read_csv('database/enterprise/company_operation_status.csv', usecols=['year','bmCode','targetName','targetUnit','value'], encoding='utf-8-sig')
for tn in ['研发投入金额','研发投入同比增减幅','研发投入','研发投入总额','研发支出金额','研发费用金额']:
    s=op[op['targetName']==tn]
    print('\n==',tn, len(s))
    print(s['targetUnit'].value_counts(dropna=False))
    print(s['value'].describe())
    print(s.head(10).to_string())
'@ | Out-File -Encoding utf8 p13.py; python p13.py
```

### 33. tool · `+123.0s`（距上一条 +5.0s）

**↳ `pwsh` 返回**

```text

== 研发投入金额 2759
targetUnit
百万元    567
十万元    561
万元     558
元      554
千万元    519
Name: count, dtype: int64
count    2.210000e+03
mean     1.628382e+08
std      3.525701e+09
min      2.479279e-02
25%      4.641390e+01
50%      8.110651e+02
75%      2.878369e+04
max      1.615000e+11
Name: value, dtype: float64
      year  bmCode targetName targetUnit         value
101   2022  122887     研发投入金额        十万元  4.946771e+02
149   2022  558779     研发投入金额        千万元  1.075158e+00
245   2022  557516     研发投入金额        百万元           NaN
341   2022  155509     研发投入金额          元  1.521116e+09
581   2022  676536     研发投入金额        千万元  5.438886e+01
725   2022  513499     研发投入金额        千万元  8.823603e-01
821   2022  654496     研发投入金额        千万元           NaN
1061  2022  883567     研发投入金额        十万元           NaN
1157  2022  696137     研发投入金额        百万元  1.455723e+01
1541  2022  534355     研发投入金额        千万元  9.440767e-01

== 研发投入同比增减幅 2778
targetUnit
%    2778
Name: count, dtype: int64
count     2201.000000
mean        82.002095
std       2151.446858
min       -101.000000
25%         -4.780000
50%         10.770000
75%         31.740000
max      99540.030000
Name: value, dtype: float64
      year  bmCode targetName targetUnit  value
106   2022  122887  研发投入同比增减幅          %   3.30
250   2022  557516  研发投入同比增减幅          %    NaN
298   2022  495930  研发投入同比增减幅          % -18.70
442   2022  931486  研发投入同比增减幅          %  49.37
538   2022  839742  研发投入同比增减幅          %    NaN
634   2022  486823  研发投入同比增减幅          % -54.68
682   2022  851514  研发投入同比增减幅          % -31.12
730   2022  513499  研发投入同比增减幅          % -18.21
874   2022  778678  研发投入同比增减幅          %    NaN
1018  2022  129277  研发投入同比增减幅          %    NaN

== 研发投入 1020
targetUnit
百万元    212
千万元    210
十万元    207
元      202
万元     189
Name: count, dtype: int64
count    8.400000e+02
mean     8.744846e+07
std      7.020245e+08
min      4.191830e-02
25%      3.862726e+01
50%      7.005901e+02
75%      1.874408e+04
max      1.602815e+10
Name: value, dtype: float64
      year  bmCode targetName targetUnit         value
53    2022  593565       研发投入          元  6.858600e+08
389   2022  741627       研发投入          元           NaN
437   2022  931486       研发投入        百万元  3.244384e+00
677   2022  851514       研发投入        百万元  5.833667e+01
1301  2022  654262       研发投入          元  9.468446e+07
1445  2022  771944       研发投入        百万元  2.520395e+03
1781  2022  177098       研发投入          元  2.983235e+09
2021  2022  785505       研发投入        十万元  3.854770e+03
2789  2022  977878       研发投入        千万元  4.642604e+00
2837  2022  429461       研发投入         万元  8.143615e+03

== 研发投入总额 1002
targetUnit
十万元    224
千万元    208
万元     192
百万元    189
元      189
Name: count, dtype: int64
count    8.260000e+02
mean     7.314265e+07
std      6.659875e+08
min      3.951700e-03
25%      4.482052e+01
50%      9.035995e+02
75%      2.081563e+04
max      1.724604e+10
Name: value, dtype: float64
      year  bmCode targetName targetUnit         value
5     2022  707889     研发投入总额        百万元           NaN
293   2022  495930     研发投入总额         万元  2.064029e+04
917   2022  864272     研发投入总额          元  6.108895e+07
965   2022  472234     研发投入总额        千万元  3.500133e+01
1349  2022  843091     研发投入总额        百万元           NaN
1925  2022  777187     研发投入总额        千万元  9.896019e-01
1973  2022  942309     研发投入总额        十万元  1.444794e+03
2165  2022  717832     研发投入总额        千万元  2.342377e+03
2885  2022  303617     研发投入总额        千万元  2.409824e+00
3077  2022  963320     研发投入总额        十万元  2.708106e+02

== 研发支出金额 1084
targetUnit
百万元    239
元      222
十万元    212
万元     211
千万元    200
Name: count, dtype: int64
count    8.800000e+02
mean     8.104733e+07
std      8.226832e+08
min      1.922000e-04
25%      4.879342e+01
50%      8.997013e+02
75%      3.123321e+04
max      2.339606e+10
Name: value, dtype: float64
      year  bmCode targetName targetUnit          value
485   2022  852636     研发支出金额        十万元    6919.670300
629   2022  486823     研发支出金额          元  924597.700000
869   2022  778678     研发支出金额        千万元       0.080277
1109  2022  422547     研发支出金额         万元   44332.417490
1493  2022  540298     研发支出金额        千万元       2.558224
1829  2022  633424     研发支出金额        十万元    1618.145801
2549  2022  431249     研发支出金额        千万元            NaN
2597  2022  241824     研发支出金额        千万元      52.673648
2693  2022  154006     研发支出金额        十万元     153.248173
3125  2022  344995     研发支出金额        千万元            NaN

== 研发费用金额 1030
targetUnit
十万元    215
元      215
万元     207
百万元    197
千万元    196
Name: count, dtype: int64
count    8.510000e+02
mean     1.309846e+08
std      1.040984e+09
min      2.358301e-02
25%      5.984096e+01
50%      9.191141e+02
75%      3.214157e+04
max      1.503908e+10
Name: value, dtype: float64
      year  bmCode targetName targetUnit         value
197   2022  358112     研发费用金额        十万元           NaN
533   2022  839742     研发费用金额        千万元           NaN
773   2022  909277     研发费用金额          元  3.129496e+08
1013  2022  129277     研发费用金额          元  9.066863e+06
1205  2022  560548     研发费用金额        百万元  1.535568e+03
1253  2022  698131     研发费用金额        百万元  2.911557e+02
1397  2022  861083     研发费用金额          元  2.564794e+07
1637  2022  244487     研发费用金额        千万元           NaN
1733  2022  527222     研发费用金额         万元  5.507515e+04
2453  2022  641622     研发费用金额        千万元  6.371452e+00

```

### 34. assistant · `+127.0s`（距上一条 +4.0s）

<details><summary>思考</summary>

```markdown
Multiple synonymous metrics with different units and naming. For each company, likely only one targetName group. Need to identify which R&D amount metric to use. Task says "研发投入" and "研发投入同比增减幅". Likely use "研发投入金额" and "研发投入同比增减幅" specifically, but could need to aggregate synonyms per company. Let's check for non-metal companies what metrics exist.

Also unit normalization: 元, 十万元 (1e5), 百万元 (1e6), 千万元 (1e7), 万元 (1e4). Convert to 元.

Let's examine non-metal subset: company_profile industry=非金属矿物制品业, 139 companies. For each, list available R&D targetName and units.
```

</details>

**`pwsh`**

```powershell
@'
import pandas as pd
cp = pd.read_csv('database/enterprise/company_profile.csv', usecols=['bmCode','year','industry','province'], encoding='utf-8-sig')
nm = cp[cp['industry']=='非金属矿物制品业']
print(len(nm), nm['bmCode'].nunique(), nm['province'].nunique())
op = pd.read_csv('database/enterprise/company_operation_status.csv', usecols=['year','bmCode','targetName','targetUnit','value'], encoding='utf-8-sig')
sub = op[op['bmCode'].isin(nm['bmCode'])]
print('rows',len(sub),'companies',sub['bmCode'].nunique())
g = sub.groupby('targetName').agg(n=('value','size'), nonnull=('value','count'))
g = g.sort_values('n',ascending=False)
for tn,row in g.iterrows():
    if any(k in tn for k in ['研发','研究']):
        print(row['n'], row['nonnull'], tn)
print('--- units of R&D amount synonyms ---')
for tn in ['研发投入金额','研发投入','研发投入总额','研发支出金额','研发费用金额']:
    s=sub[sub['targetName']==tn]
    print(tn, len(s), s['bmCode'].nunique(), s['targetUnit'].value_counts(dropna=False).to_dict())
print('--- yoy ---')
for tn in ['研发投入同比增减幅','研发投入同比变化率']:
    s=sub[sub['targetName']==tn]
    print(tn, len(s), s['bmCode'].nunique())
'@ | Out-File -Encoding utf8 p14.py; python p14.py
```

### 35. tool · `+132.0s`（距上一条 +5.0s）

**↳ `pwsh` 返回**

```text
139 139 29
rows 6210 companies 126
53 39 研发人员同比增减幅
52 46 研发投入同比增减幅
51 43 研发投入占比增减幅
50 4 资本化研发投入
48 3 资本化研发投入同比增减幅
46 41 研发投入金额
46 38 研发人员占比
45 38 研发人员数量
44 37 研发投入占比同比变化
43 38 研发投入占比
39 5 资本化研发同比变化率
39 29 研发人员数量同比增减幅
38 8 研发资本化同比增减幅
38 30 研发费用同比增减幅
37 32 研发投入比例
35 31 研发投入同比变化率
33 26 研发人员同比变化率
32 25 研发人员数
30 26 研发费用占比增减幅
30 27 研发人员比重
29 22 研发人员总数
28 3 资本化研发支出
26 23 研发支出金额
25 18 研发人员占员工比
25 25 研发费用占比
24 4 研发资本化金额
24 18 研发人员比例
23 5 资本化研发费用
20 16 研发支出占比
19 16 研发人员规模
18 17 研发投入总额
18 17 研发投入
17 13 研发费用金额
1 1 研发支出(资产负债表)(半年度)(一般工商业)
1 1 研发支出(资产负债表)(年报)(一般工商业)
--- units of R&D amount synonyms ---
研发投入金额 46 46 {'元': 11, '百万元': 11, '万元': 10, '千万元': 7, '十万元': 7}
研发投入 18 18 {'万元': 4, '元': 4, '百万元': 4, '十万元': 3, '千万元': 3}
研发投入总额 18 18 {'千万元': 6, '万元': 4, '百万元': 3, '十万元': 3, '元': 2}
研发支出金额 26 26 {'十万元': 7, '千万元': 7, '元': 7, '万元': 3, '百万元': 2}
研发费用金额 17 17 {'千万元': 4, '十万元': 4, '元': 3, '百万元': 3, '万元': 3}
--- yoy ---
研发投入同比增减幅 52 52
研发投入同比变化率 35 35

```

### 36. assistant · `+137.0s`（距上一条 +5.0s）

<details><summary>思考</summary>

```markdown
126 companies have operation data, 46 have 研发投入金额, 52 have 研发投入同比增减幅. Task focuses on "研发投入规模" and "研发投入同比增减幅". Likely use the canonical 研发投入金额 for 2022 baseline and 研发投入同比增减幅 for growth. But perhaps must combine synonyms to maximize coverage. Need to infer expected methodology. The task says "其辖内非金属矿物制品业企业可保持现有研发投入增速不变（增速以该省各企业研发投入同比增减幅的中位数为准）". "研发投入同比增减幅" is the exact metric name. So use that metric. For 2022 baseline "研发投入规模" likely "研发投入金额" exact metric. But some companies may only have synonyms. The intended simple approach: select targetName in ['研发投入金额','研发投入同比增减幅'].

Then per province, aggregate 2022 研发投入金额 to total (convert units). Growth = median of 研发投入同比增减幅 per province. 2025 = total * (1+g)^3.

Need to see whether growth metric values and amount both exist per company; median of all available yoy in province (not paired).

Let's compute with canonical names, and also variant combining synonyms, and see rankings. Also compute policy qualification variants.

Let's first build base table: profile + op metrics for 11 provinces.

Check whether there are multiple rows per company/targetName (duplicates). op only year 2022. Let's check duplicates.
```

</details>

**`pwsh`**

```powershell
@'
import pandas as pd, numpy as np
cp = pd.read_csv('database/enterprise/company_profile.csv', usecols=['bmCode','year','industry','province','country'], encoding='utf-8-sig')
nm = cp[(cp['industry']=='非金属矿物制品业')].copy()
op = pd.read_csv('database/enterprise/company_operation_status.csv', usecols=['year','bmCode','targetName','targetUnit','value'], encoding='utf-8-sig')
sub = op[op['bmCode'].isin(nm['bmCode'])]
# duplicates
for tn in ['研发投入金额','研发投入同比增减幅']:
    s=sub[sub['targetName']==tn]
    print(tn, 'dups bmCode', s.duplicated(['bmCode']).sum(), 'rows',len(s))
    print(s[s.duplicated(['bmCode'],keep=False)].sort_values('bmCode').head(10).to_string())
# counts by province
prov_counts = nm['province'].value_counts()
keep = prov_counts[prov_counts>=5].index.tolist()
print(keep)
nm2 = nm[nm['province'].isin([p for p in keep if p not in ['香港特别行政区','澳门特别行政区','台湾省']])]
print(len(nm2))
# amount
unit = {'元':1,'十万元':1e5,'百万元':1e6,'千万元':1e7,'万元':1e4}
amt = sub[sub['targetName']=='研发投入金额'].copy()
amt['yuan']=amt['value']*amt['targetUnit'].map(unit)
g = sub[sub['targetName']=='研发投入同比增减幅'].copy()
print('amount nonnull', amt['yuan'].notna().sum(), 'yoy nonnull',g['value'].notna().sum())
d = nm2.merge(amt[['bmCode','yuan']], on='bmCode', how='left').merge(g[['bmCode','value']].rename(columns={'value':'yoy'}), on='bmCode', how='left')
print(d.groupby('province').agg(n=('bmCode','size'), amt_n=('yuan','count'), yoy_n=('yoy','count'), amt=('yuan','sum'), med=('yoy','median')).to_string())
'@ | Out-File -Encoding utf8 p15.py; python p15.py
```

### 37. tool · `+142.0s`（距上一条 +5.0s）

**↳ `pwsh` 返回**

```text
研发投入金额 dups bmCode 0 rows 46
Empty DataFrame
Columns: [year, bmCode, targetName, targetUnit, value]
Index: []
研发投入同比增减幅 dups bmCode 0 rows 52
Empty DataFrame
Columns: [year, bmCode, targetName, targetUnit, value]
Index: []
['广东省', '江苏省', '北京市', '山东省', '河南省', '浙江省', '四川省', '湖南省', '安徽省', '湖北省', '福建省']
94
amount nonnull 41 yoy nonnull 46
           n  amt_n  yoy_n           amt     med
province                                        
北京市       11      3      4  4.481370e+08   2.815
四川省        5      1      1  4.920889e+07  32.240
安徽省        5      1      3  1.053218e+08  52.640
山东省       10      3      6  4.843403e+08  16.420
广东省       15      5      4  1.560542e+09   0.630
江苏省       13      1      4  2.875328e+07  11.480
河南省       10      4      4  6.715557e+08  35.595
浙江省       10      2      3  1.272891e+08   4.500
湖北省        5      1      2  1.131959e+08  38.610
湖南省        5      3      2  7.309761e+08  41.895
福建省        5      3      1  1.142496e+08   1.450

```

### 38. assistant · `+147.0s`（距上一条 +5.0s）

<details><summary>思考</summary>

```markdown
Only 41 amount values, 46 yoy. That's sparse. Perhaps combining synonyms will give more complete and more plausible totals. The task expects meaningful province totals (each province's total R&D). Using only 研发投入金额 yields only 1-5 companies per province, e.g., 四川 49.2 million (0.49亿), 江苏 28.8 million (0.29亿), Beijing 4.48亿. That seems low.

Maybe the canonical 2022 R&D investment should combine all synonyms: 研发投入金额, 研发投入, 研发投入总额, 研发支出金额, 研发费用金额. These are all R&D amount metrics. Similarly yoy: 研发投入同比增减幅, 研发投入同比变化率, 研发费用同比增减幅. In this synthetic dataset, the same underlying data may be replicated under different target names with different units (note exactly 5 units with roughly equal counts — suspicious: each metric is a duplicate of same values distributed across units). Likely the dataset intentionally has synonymous metric names and units requiring normalization and deduplication. Need to examine whether values for a company across synonyms are identical after unit conversion.

Let's check for companies with multiple R&D amount synonyms.
```

</details>

**`pwsh`**

```powershell
@'
import pandas as pd, numpy as np
cp = pd.read_csv('database/enterprise/company_profile.csv', usecols=['bmCode','industry','province'], encoding='utf-8-sig')
nm = cp[cp['industry']=='非金属矿物制品业']
op = pd.read_csv('database/enterprise/company_operation_status.csv', usecols=['bmCode','targetName','targetUnit','value'], encoding='utf-8-sig')
sub = op[op['bmCode'].isin(nm['bmCode'])].copy()
unit = {'元':1,'十万元':1e5,'百万元':1e6,'千万元':1e7,'万元':1e4}
sub['yuan']=sub['value']*sub['targetUnit'].map(unit)
amts=['研发投入金额','研发投入','研发投入总额','研发支出金额','研发费用金额']
a=sub[sub['targetName'].isin(amts)]
piv=a.pivot_table(index='bmCode',columns='targetName',values='yuan',aggfunc='first')
print('companies with amount:',len(piv))
print(piv.notna().sum())
print('rows with >1 metric:', (piv.notna().sum(axis=1)>1).sum())
print(piv[piv.notna().sum(axis=1)>1].head(20).to_string())
# compare within company: max/min ratio
multi=piv[piv.notna().sum(axis=1)>1]
rat=(multi.max(axis=1)/multi.min(axis=1))
print(rat.describe())
print(rat.sort_values().head(20))
'@ | Out-File -Encoding utf8 p16.py; python p16.py
```

### 39. tool · `+152.0s`（距上一条 +5.0s）

**↳ `pwsh` 返回**

```text
companies with amount: 111
targetName
研发投入      17
研发投入总额    17
研发投入金额    41
研发支出金额    23
研发费用金额    13
dtype: int64
rows with >1 metric: 0
Empty DataFrame
Columns: [研发投入, 研发投入总额, 研发投入金额, 研发支出金额, 研发费用金额]
Index: []
count    0.0
mean     NaN
std      NaN
min      NaN
25%      NaN
50%      NaN
75%      NaN
max      NaN
dtype: float64
Series([], dtype: float64)

```

### 40. assistant · `+156.0s`（距上一条 +4.0s）

<details><summary>思考</summary>

```markdown
Each company only has one amount synonym. So combine all to get 111 companies with amount. Similarly yoy synonyms likely non-overlapping. The intended approach likely identifies "研发投入" metrics via keyword matching and normalizes units. But the task wording specifically "研发投入同比增减幅" might refer to the concept, not exact field, and require combining synonyms.

Let's check yoy overlaps.
```

</details>

**`pwsh`**

```powershell
@'
import pandas as pd, numpy as np
cp = pd.read_csv('database/enterprise/company_profile.csv', usecols=['bmCode','industry','province'], encoding='utf-8-sig')
nm = cp[cp['industry']=='非金属矿物制品业']
op = pd.read_csv('database/enterprise/company_operation_status.csv', usecols=['bmCode','targetName','targetUnit','value'], encoding='utf-8-sig')
sub = op[op['bmCode'].isin(nm['bmCode'])].copy()
ys=['研发投入同比增减幅','研发投入同比变化率','研发费用同比增减幅']
y=sub[sub['targetName'].isin(ys)]
piv=y.pivot_table(index='bmCode',columns='targetName',values='value',aggfunc='first')
print(piv.notna().sum(), len(piv))
print('multi', (piv.notna().sum(axis=1)>1).sum())
print(piv[piv.notna().sum(axis=1)>1].head(30).to_string())
# units per amount metric
print(sub[sub['targetName'].isin(['研发投入金额','研发投入','研发投入总额','研发支出金额','研发费用金额'])].groupby(['targetName','targetUnit']).size().to_string())
'@ | Out-File -Encoding utf8 p17.py; python p17.py
```

### 41. tool · `+161.0s`（距上一条 +5.0s）

**↳ `pwsh` 返回**

```text
targetName
研发投入同比变化率    31
研发投入同比增减幅    46
研发费用同比增减幅    30
dtype: int64 107
multi 0
Empty DataFrame
Columns: [研发投入同比变化率, 研发投入同比增减幅, 研发费用同比增减幅]
Index: []
targetName  targetUnit
研发投入        万元             4
            元              4
            十万元            3
            千万元            3
            百万元            4
研发投入总额      万元             4
            元              2
            十万元            3
            千万元            6
            百万元            3
研发投入金额      万元            10
            元             11
            十万元            7
            千万元            7
            百万元           11
研发支出金额      万元             3
            元              7
            十万元            7
            千万元            7
            百万元            2
研发费用金额      万元             3
            元              3
            十万元            4
            千万元            4
            百万元            3

```

### 42. assistant · `+167.0s`（距上一条 +6.0s）

<details><summary>思考</summary>

```markdown
Clearly the dataset partitions one concept into 5 amount synonyms and 3 yoy synonyms, non-overlapping. To recover full sample, combine synonyms. Same for all industries perhaps, a generated dataset with synonym fields. The intended analysis likely maps synonyms to a unified concept.

Then provinces totals will be based on 111 companies' amounts. Let's compute combined. Also companies with amount but no yoy, or vice versa. The growth median uses all yoy available.

But is 研发投入金额 total for 2022 the correct baseline? Yes.

Let's compute for each of 11 provinces: sum of all R&D amount (converted), median yoy. Then growth scenario: qualified provinces keep median g; others g*0.5. 2025 = total*(1+g)^3. Then rank 2022 and 2025, rank jump.

Need complete policy classification. Let's compute both narrow (dedicated 建材行业 section) and broad (建材 mention) scenarios, see ranking jumps.

First base table.
```

</details>

**`pwsh`**

```powershell
@'
import pandas as pd, numpy as np
cp = pd.read_csv('database/enterprise/company_profile.csv', usecols=['bmCode','industry','province','country'], encoding='utf-8-sig')
nm = cp[cp['industry']=='非金属矿物制品业'].copy()
op = pd.read_csv('database/enterprise/company_operation_status.csv', usecols=['bmCode','targetName','targetUnit','value'], encoding='utf-8-sig')
sub = op[op['bmCode'].isin(nm['bmCode'])].copy()
unit = {'元':1,'十万元':1e5,'百万元':1e6,'千万元':1e7,'万元':1e4}
sub['yuan']=sub['value']*sub['targetUnit'].map(unit)
amts=['研发投入金额','研发投入','研发投入总额','研发支出金额','研发费用金额']
ys=['研发投入同比增减幅','研发投入同比变化率','研发费用同比增减幅']
a=sub[sub['targetName'].isin(amts)].groupby('bmCode')['yuan'].sum()
y=sub[sub['targetName'].isin(ys)].groupby('bmCode')['value'].median()
nm['amt']=nm['bmCode'].map(a); nm['yoy']=nm['bmCode'].map(y)
pc=nm['province'].value_counts()
keep=[p for p in pc[pc>=5].index if p not in ['香港特别行政区','澳门特别行政区','台湾省']]
d=nm[nm['province'].isin(keep)]
res=d.groupby('province').agg(n=('bmCode','size'),amt_n=('amt','count'),yoy_n=('yoy','count'),amt=('amt','sum'),med=('yoy','median'))
res['amt_yi']=res['amt']/1e8
print(res.sort_values('amt',ascending=False).to_string())
print('total amount companies',d['amt'].notna().sum())
print('missing both', d[['amt','yoy']].isna().all(axis=1).sum())
# list per company for provinces
print(d[['bmCode','province','amt','yoy']].sort_values(['province','amt'],ascending=[True,False]).to_string())
'@ | Out-File -Encoding utf8 p18.py; python p18.py
```

### 43. tool · `+172.0s`（距上一条 +5.0s）

**↳ `pwsh` 返回**

```text
           n  amt_n  yoy_n           amt     med     amt_yi
province                                                   
安徽省        5      5      5  4.141620e+09  52.640  41.416197
广东省       15     15     13  3.192828e+09  -1.730  31.928278
北京市       11     11     10  2.493991e+09  18.875  24.939908
浙江省       10     10      9  2.350827e+09  12.130  23.508267
江苏省       13     13     10  1.900005e+09  12.315  19.000054
河南省       10     10     10  1.344910e+09  11.095  13.449097
山东省       10     10      9  1.241195e+09   3.590  12.411948
湖北省        5      5      3  1.131312e+09  41.980  11.313124
湖南省        5      5      5  8.335441e+08  55.190   8.335441
福建省        5      5      4  1.841263e+08  22.750   1.841263
四川省        5      5      3  1.120538e+08  32.240   1.120538
total amount companies 94
missing both 0
      bmCode province           amt     yoy
309   271955      北京市  8.611196e+08   -1.59
854   917779      北京市  5.563116e+08   -0.57
5334  954925      北京市  4.101366e+08  317.48
978   458057      北京市  2.469135e+08   31.57
646   581308      北京市  1.862453e+08    6.20
444   388470      北京市  1.293711e+08   11.82
2670  359534      北京市  4.881924e+07  224.63
5679  808920      北京市  2.858019e+07  -40.96
6569  505679      北京市  1.497818e+07   37.83
3456  512884      北京市  1.151538e+07   25.93
2683  282346      北京市  0.000000e+00     NaN
3222  853225      四川省  4.920889e+07   33.37
419   553256      四川省  4.625591e+07   32.24
6591  480207      四川省  1.464475e+07   23.73
4872  373090      四川省  1.944288e+06     NaN
2128  377882      四川省  0.000000e+00     NaN
4795  289142      安徽省  2.011317e+09   52.64
1897  525865      安徽省  2.011315e+09   52.64
6068  151674      安徽省  1.053218e+08    9.14
1154  485503      安徽省  8.258890e+06  245.20
2998  197182      安徽省  5.406581e+06   88.57
3314  230693      山东省  3.279622e+08   81.30
5676  774431      山东省  2.313731e+08   67.39
4796  582864      山东省  2.068067e+08    3.59
4750  652512      山东省  1.389331e+08    2.41
667   480807      山东省  1.272840e+08   -6.21
5892  457831      山东省  1.019326e+08    4.73
1255  151686      山东省  5.444546e+07   29.25
5359  451365      山东省  2.649554e+07  -11.35
4219  827880      山东省  2.596214e+07  -20.11
1784  933028      山东省  0.000000e+00     NaN
2465  934167      广东省  1.219205e+09    0.33
10    852636      广东省  6.919670e+08   25.58
3810  482657      广东省  3.431313e+08    0.93
536   987388      广东省  3.405856e+08   18.14
1489  484603      广东省  2.349841e+08  -11.45
1581  753503      广东省  1.862545e+08   -5.17
1604  519041      广东省  5.499000e+07  -11.80
6593  766444      广东省  3.300137e+07  -11.61
3189  706749      广东省  2.678222e+07   43.45
488   968511      广东省  2.266390e+07   -1.73
817   694251      广东省  1.836124e+07    8.23
5795  543470      广东省  1.299110e+07  -24.46
5524  541577      广东省  7.910236e+06  -60.29
17    654496      广东省  0.000000e+00     NaN
2102  668571      广东省  0.000000e+00     NaN
659   108368      江苏省  1.232827e+09   14.76
3790  752967      江苏省  1.306418e+08   -5.89
3288  791044      江苏省  1.301116e+08   25.99
1205  832960      江苏省  1.020201e+08   45.22
785   427725      江苏省  7.570439e+07    0.76
5719  952325      江苏省  7.516616e+07   90.62
3254  154984      江苏省  5.668379e+07   -5.50
6260  621433      江苏省  3.849879e+07    9.87
3633  181937      江苏省  2.959828e+07   22.20
4069  349279      江苏省  2.875328e+07   -0.56
1786  858267      江苏省  0.000000e+00     NaN
1823  641425      江苏省  0.000000e+00     NaN
2828  558909      江苏省  0.000000e+00     NaN
2071  246809      河南省  4.443467e+08   -3.91
1996  746277      河南省  1.998650e+08   26.79
5045  466346      河南省  1.998607e+08   26.75
809   884332      河南省  1.991267e+08    5.24
6107  567589      河南省  1.460168e+08   16.92
4477  670502      河南省  7.602253e+07   -1.66
4125  169902      河南省  4.405537e+07   65.95
6618  673479      河南省  2.104551e+07   70.83
6615  834178      河南省  7.533561e+06    5.27
6552  359747      河南省  7.036846e+06    3.28
4479  601271      浙江省  5.770480e+08    4.50
2879  606229      浙江省  5.232354e+08   28.17
5293  813256      浙江省  5.232347e+08   28.10
4632  814108      浙江省  4.013570e+08   73.85
4866  747471      浙江省  1.408880e+08    9.55
1893  542967      浙江省  9.336675e+07    3.62
5620  696115      浙江省  3.392237e+07   12.13
3324  601159      浙江省  2.913734e+07   29.62
5651  870928      浙江省  2.863719e+07    8.67
4911  196090      浙江省  0.000000e+00     NaN
2847  928575      湖北省  7.816297e+08     NaN
3477  649783      湖北省  1.547059e+08   63.02
4979  315480      湖北省  1.131959e+08   41.98
4574  440639      湖北省  8.178099e+07   35.24
2518  892003      湖北省  0.000000e+00     NaN
5253  281414      湖南省  4.998053e+08  -22.77
6419  967627      湖南省  1.537769e+08  131.61
491   578906      湖南省  7.739390e+07   28.60
882   975804      湖南省  6.455157e+07   55.19
3777  469098      湖南省  3.801635e+07  114.65
4980  920232      福建省  6.582684e+07     NaN
5702  418989      福建省  4.715220e+07   44.05
5790  573717      福建省  3.592319e+07   -0.53
6339  628196      福建省  3.395347e+07    1.45
6653  883244      福建省  1.270563e+06  806.13

```

### 44. assistant · `+182.0s`（距上一条 +10.0s）

<details><summary>思考</summary>

```markdown
Data looks duplicated in places: e.g., 安徽 two companies both 2.011317e9 / 2.011315e9 identical-ish; 浙江 5.232354e8 and 5.232347e8; 河南 1.998650e8 and 1.998607e8. These are likely duplicates from data generation (similar companies). Fine, sum includes both.

Now growth medians are heavily skewed by outliers (e.g., 安徽 median 52.64 because two identical big companies with same yoy). If scenario keeps growth for qualified provinces, 安徽 would explode: 41.4亿 * 1.5264^3 = 147亿, jumping from rank 1 to 1 (no jump). Wait 安徽 already rank 1 in 2022. Hmm.

Let's compute all scenarios.

Policy qualification narrow: 湖南, 安徽, 四川. Others half growth. 2022 ranking:
1 安徽 41.42
2 广东 31.93
3 北京 24.94
4 浙江 23.51
5 江苏 19.00
6 河南 13.45
7 山东 12.41
8 湖北 11.31
9 湖南 8.34
10 福建 1.84
11 四川 1.12

Growth:
安徽 52.64% -> 41.42*1.5264^3 = 41.42*3.557 = 147.3 (rank1)
广东 -1.73% half = -0.865% -> 31.93*0.9743=31.1
北京 18.875% half=9.4375% ->24.94*1.310=32.68
浙江 12.13% half=6.065% ->23.51*1.193=28.05
江苏 12.315% half=6.1575% ->19.0*1.196=22.73
河南 11.095% half=5.5475% ->13.45*1.176=15.82
山东 3.59% half=1.795% ->12.41*1.055=13.09
湖北 41.98% half=20.99% ->11.31*1.770=20.02
湖南 55.19% keep ->8.335*3.735=31.14
福建 22.75% half=11.375% ->1.84*1.381=2.54
四川 32.24% keep ->1.12*2.308=2.59

2025 ranking: 安徽 147.3, 北京 32.68, 广东 31.1, 湖南 31.14 (湖南 slightly above 广东), 浙江 28.05, 江苏 22.73, 湖北 20.02, 河南 15.82, 山东 13.09, 四川 2.59, 福建 2.54.

Rank changes: 湖南 from 9 to 4 (+5); 北京 3->2 (+1); 湖北 8->7 (+1); 安徽 1->1; 四川 10->10 (maybe 10? 四川 2.59 > 福建 2.54 so 10th). So max jump 湖南 +5, 2025 ~31.14亿元.

Broad policy: 北京, 湖南, 安徽, 四川 qualify (those with 建材 mentions). Then 北京 growth 18.875% keep ->24.94*1.680=41.9; 湖南 31.14; 安徽 147.3. 北京 2->2 still. Max jump still 湖南 +5. 广东 no ->31.1. So same answer 湖南 ~31.14.

What if policy includes only provinces with explicit dedicated "建材行业" but excludes 四川 (if only 节能减排?), 四川 growth half -> 1.12*1.161^3=1.75, then rank 11 and 福建 10; 湖南 still +5.

What if 安徽 not qualified? Then 安徽 growth 26.32% ->41.42*2.017=83.6 still rank1. 湖南 +5.

What if using canonical metrics only (sparse):
2022:
安徽 1.05亿, 广东 15.61, 北京 4.48, 浙江 1.27, 江苏 0.29, 河南 6.72, 山东 4.84, 湖北 1.13, 湖南 7.31, 福建 1.14, 四川 0.49.
排名: 广东1, 湖南2, 河南3, 山东4, 北京5, 浙江6, 福建7, 湖北8, 安徽9, 四川10, 江苏11.

Growth medians canonical: 北京2.815, 四川32.24, 安徽52.64, 山东16.42, 广东0.63, 江苏11.48, 河南35.595, 浙江4.5, 湖北38.61, 湖南41.895, 福建1.45.

Narrow qualified 湖南, 安徽, 四川. 2025:
广东 15.61*1.019=15.91
湖南 7.31*2.861=20.91
河南 6.72*1.542=10.36 (half 17.8%)
山东 4.84*1.256=6.08
北京 4.48*1.086=4.87
浙江 1.27*1.141=1.45
福建 1.14*1.022=1.17
湖北 1.13*1.704=1.93
安徽 1.05*3.557=3.74
四川 0.49*2.308=1.13
江苏 0.29*1.385=0.40
Ranking: 湖南 20.91 (1), 广东 15.91 (2), 河南 10.36 (3), 山东 6.08 (4), 北京 4.87 (5), 安徽 3.74 (6), 湖北1.93 (7), 浙江1.45 (8), 福建1.17(9), 四川1.13(10), 江苏0.40(11).
湖南 2->1 (+1); 安徽 9->6 (+3); 湖北 8->7 (+1). Max jump 安徽 +3, 2025 3.74亿元. Hmm different answer!

So methodology matters a lot. Which is intended?

The task says "省份非金属矿物制品业企业数不少于5家" and "各企业研发投入同比增减幅的中位数". The dataset clearly has duplicated synonyms to force unification. The fact each company appears with exactly one synonym and 5 units evenly distributed strongly suggests the Data Builder generated a concept with multiple synonyms and expects robust normalization (this is a common "hard" data task pattern). The internal_metrics.csv might explain metrics. Let's read internal_metrics fully — maybe notes on synonyms/normalization.
```

</details>

**`read`**

```text
{"file_path": "D:\\DSH\\final_task_find_problem\\case7\\tmp\\task_407_industry_planning_hard_hard006\\database\\internal_metrics.csv"}
```

### 45. tool · `+182.0s`（距上一条 +0.0s）

**↳ `read` 返回**

```text
<path>D:\DSH\final_task_find_problem\case7\tmp\task_407_industry_planning_hard_hard006\database\internal_metrics.csv</path>
<type>file</type>
<content>
1: id,interal_knowladge
2: 1,"Concentration CRn: the proportion of the top n indicators, i.e., the ratio of the sum of the top n enterprises' indicator values to the total indicator value of that category."
3: 2,Enterprise concentration is measured as the province's enterprise count as a percentage of the national total for that industry.
4: 3,HHI计算方式：将各指标报告占总报告值的比例记为份额，HHI=各份额的平方和×10000
5: 4,Market cap to revenue ratio = total company market cap / total operating revenue amount
6: 5,Net profit margin = net profit / operating revenue
7: 6,Operating profit margin = total operating profit ÷ total operating revenue × 100
8: 7,P/S ratio = total market cap / total operating revenue
9: 8,per capita market cap = total company market cap / total number of employees
10: 9,profit margin = total operating profit / total operating revenue
11: 10,PS比率=市值合计/营业收入金额合计
12: 11,R&D personnel proportion = number of R&D personnel / total employees × 100%
13: 12,Subsidy utilization efficiency = sum of operating revenue amounts of enterprises in the group / sum of government reward funds and subsidies of enterprises in the group
14: 13,upstream-downstream enterprise diversity is measured by the number of enterprise ownership types
15: 14,补贴利用效率=该组企业营业收入金额之和/该组企业政府奖励资金、补贴之和
16: 15,单人均平均创收=营业收入总量÷雇员总人数
17: 16,集中度CRn：前n强指标值占比，即排名前n家的指标值之和与该分类总指标值之比。
18: 17,利润率=营业利润金额合计/营业收入金额合计
19: 18,企业集聚度以该省份企业数量占全国该行业企业总数的比例衡量
20: 19,人均市值=公司市值合计/雇员总数合计
21: 20,上下游企业多样性用企业所有制类型数量衡量
22: 21,市值营收比=公司市值合计/营业收入金额合计
23: 22,研发人员占比=研发人员数量/雇员总数×100%
24: 23,营业利润率=营业利润合计÷营业收入合计×100
25: 24,对于不存在于数据集中的企业数据需要通过网络工具获取其数据。数据以年报公布内容为准
26: 25,"Missing corporate data shall be sourced online, with all figures subject to published annual reports."

(End of file - total 26 lines)
</content>
```

### 46. assistant · `+184.0s`（距上一条 +2.0s）

<details><summary>思考</summary>

```markdown
No synonym guidance. But data is synthetic with alias fields. Need infer intended "研发投入" definition. Let's inspect how regional_industry_status aggregates metrics; it might have targetName "研发支出金额中位数" etc. Maybe it contains precomputed province-level R&D totals/medians for the industry, which reveals the intended canonical metric and perhaps policy grouping. We saw one row "研发支出金额中位数". Let's list all targetNames in regional_industry_status for 非金属矿物制品业 and values.
```

</details>

**`pwsh`**

```powershell
@'
import pandas as pd
rs = pd.read_csv('database/industry/regional_industry_status.csv', usecols=['province','industryId','year','industry','targetName','value','targetUnit'], encoding='utf-8-sig')
sub=rs[rs['industry']=='非金属矿物制品业']
print(sub['targetName'].value_counts().to_string())
for tn in sub['targetName'].unique():
    x=sub[sub['targetName']==tn]
    print('\n==',tn,'n',len(x),'unit',x['targetUnit'].dropna().unique()[:5])
    print(x[['province','value']].sort_values('value',ascending=False).head(15).to_string(index=False))
'@ | Out-File -Encoding utf8 p19.py; python p19.py
```

### 47. tool · `+192.0s`（距上一条 +8.0s）

**↳ `pwsh` 返回**

```text
�省  10.71
     湖南省  10.60
     四川省   8.56
新疆维吾尔自治区   7.00
     山东省   4.51
     北京市   4.00
     浙江省   3.82
     河北省   2.73
     安徽省   2.10
     广东省   1.72
     吉林省   1.32
     辽宁省   0.00
 香港特别行政区   0.00

== 研发人员占比中位数 n 15 unit <ArrowStringArray>
['%']
Length: 1, dtype: str
province  value
新疆维吾尔自治区 15.845
     上海市 14.890
     安徽省 14.180
     湖南省 13.250
     河南省 13.240
     江苏省 12.390
     四川省 11.620
     山东省 11.430
     浙江省 10.275
     广东省 10.200
     北京市  7.220
     河北省  5.945
     吉林省  1.320
     辽宁省  0.000
 香港特别行政区  0.000

== 国家科技进步奖合计 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     广东省    0.0
     北京市    0.0
     吉林省    0.0
     江苏省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 国家科技进步奖均值 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     广东省    0.0
     北京市    0.0
     吉林省    0.0
     江苏省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 国家科技进步奖最大值 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     广东省    0.0
     北京市    0.0
     吉林省    0.0
     江苏省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 国家科技进步奖最小值 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     广东省    0.0
     北京市    0.0
     吉林省    0.0
     江苏省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 国家科技进步奖中位数 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     广东省    0.0
     北京市    0.0
     吉林省    0.0
     江苏省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 国家技术发明奖合计 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     广东省    0.0
     北京市    0.0
     吉林省    0.0
     江苏省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 国家技术发明奖均值 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     广东省    0.0
     北京市    0.0
     吉林省    0.0
     江苏省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 国家技术发明奖最大值 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     广东省    0.0
     北京市    0.0
     吉林省    0.0
     江苏省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 国家技术发明奖最小值 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     广东省    0.0
     北京市    0.0
     吉林省    0.0
     江苏省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 国家技术发明奖中位数 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     广东省    0.0
     北京市    0.0
     吉林省    0.0
     江苏省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 省/部级科技进步奖合计 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     河南省    4.0
     江苏省    3.0
     广东省    3.0
新疆维吾尔自治区    3.0
     北京市    2.0
     吉林省    2.0
     河北省    1.0
     安徽省    0.0
     上海市    0.0
     辽宁省    0.0
     四川省    0.0
     湖南省    0.0
     浙江省    0.0
 香港特别行政区    0.0
     山东省    0.0

== 省/部级科技进步奖均值 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     江苏省    3.0
新疆维吾尔自治区    3.0
     吉林省    2.0
     北京市    2.0
     广东省    1.5
     河北省    1.0
     河南省    1.0
     安徽省    0.0
     上海市    0.0
     辽宁省    0.0
     四川省    0.0
     湖南省    0.0
     浙江省    0.0
 香港特别行政区    0.0
     山东省    0.0

== 省/部级科技进步奖最大值 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     江苏省    3.0
新疆维吾尔自治区    3.0
     北京市    2.0
     吉林省    2.0
     广东省    2.0
     河北省    1.0
     河南省    1.0
     安徽省    0.0
     上海市    0.0
     辽宁省    0.0
     四川省    0.0
     湖南省    0.0
     浙江省    0.0
 香港特别行政区    0.0
     山东省    0.0

== 省/部级科技进步奖最小值 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     江苏省    3.0
新疆维吾尔自治区    3.0
     吉林省    2.0
     北京市    2.0
     广东省    1.0
     河北省    1.0
     河南省    1.0
     安徽省    0.0
     上海市    0.0
     辽宁省    0.0
     四川省    0.0
     湖南省    0.0
     浙江省    0.0
 香港特别行政区    0.0
     山东省    0.0

== 省/部级科技进步奖中位数 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     江苏省    3.0
新疆维吾尔自治区    3.0
     吉林省    2.0
     北京市    2.0
     广东省    1.5
     河北省    1.0
     河南省    1.0
     安徽省    0.0
     上海市    0.0
     辽宁省    0.0
     四川省    0.0
     湖南省    0.0
     浙江省    0.0
 香港特别行政区    0.0
     山东省    0.0

== 省/部级技术发明奖合计 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     北京市    1.0
     广东省    0.0
     吉林省    0.0
     江苏省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 省/部级技术发明奖均值 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     北京市    1.0
     广东省    0.0
     吉林省    0.0
     江苏省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 省/部级技术发明奖最大值 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     北京市    1.0
     广东省    0.0
     吉林省    0.0
     江苏省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 省/部级技术发明奖最小值 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     北京市    1.0
     广东省    0.0
     吉林省    0.0
     江苏省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 省/部级技术发明奖中位数 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     北京市    1.0
     广东省    0.0
     吉林省    0.0
     江苏省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 国际行业奖项合计 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     广东省    0.0
     北京市    0.0
     吉林省    0.0
     江苏省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 国际行业奖项均值 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     广东省    0.0
     北京市    0.0
     吉林省    0.0
     江苏省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 国际行业奖项最大值 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     广东省    0.0
     北京市    0.0
     吉林省    0.0
     江苏省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 国际行业奖项最小值 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     广东省    0.0
     北京市    0.0
     吉林省    0.0
     江苏省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 国际行业奖项中位数 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     广东省    0.0
     北京市    0.0
     吉林省    0.0
     江苏省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 国家自然科学奖合计 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     广东省    0.0
     北京市    0.0
     吉林省    0.0
     江苏省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 国家自然科学奖均值 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     广东省    0.0
     北京市    0.0
     吉林省    0.0
     江苏省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 国家自然科学奖最大值 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     广东省    0.0
     北京市    0.0
     吉林省    0.0
     江苏省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 国家自然科学奖最小值 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     广东省    0.0
     北京市    0.0
     吉林省    0.0
     江苏省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 国家自然科学奖中位数 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     广东省    0.0
     北京市    0.0
     吉林省    0.0
     江苏省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 省/部级自然科学奖合计 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     广东省    0.0
     北京市    0.0
     吉林省    0.0
     江苏省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 省/部级自然科学奖均值 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     广东省    0.0
     北京市    0.0
     吉林省    0.0
     江苏省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 省/部级自然科学奖最大值 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     广东省    0.0
     北京市    0.0
     吉林省    0.0
     江苏省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 省/部级自然科学奖最小值 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     广东省    0.0
     北京市    0.0
     吉林省    0.0
     江苏省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 省/部级自然科学奖中位数 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     广东省    0.0
     北京市    0.0
     吉林省    0.0
     江苏省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 省/部级科学技术奖合计 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     江苏省    2.0
     北京市    0.0
     广东省    0.0
     吉林省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 省/部级科学技术奖均值 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     江苏省    1.0
     北京市    0.0
     广东省    0.0
     吉林省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 省/部级科学技术奖最大值 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     江苏省    1.0
     北京市    0.0
     广东省    0.0
     吉林省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 省/部级科学技术奖最小值 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     江苏省    1.0
     北京市    0.0
     广东省    0.0
     吉林省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 省/部级科学技术奖中位数 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     江苏省    1.0
     北京市    0.0
     广东省    0.0
     吉林省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 省级企业科技创新奖合计 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     广东省    0.0
     北京市    0.0
     吉林省    0.0
     江苏省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 省级企业科技创新奖均值 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     广东省    0.0
     北京市    0.0
     吉林省    0.0
     江苏省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 省级企业科技创新奖最大值 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     广东省    0.0
     北京市    0.0
     吉林省    0.0
     江苏省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 省级企业科技创新奖最小值 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     广东省    0.0
     北京市    0.0
     吉林省    0.0
     江苏省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 省级企业科技创新奖中位数 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     广东省    0.0
     北京市    0.0
     吉林省    0.0
     江苏省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 总负债合计 n 15 unit <ArrowStringArray>
['百万元', '千万元', '元', '十万元', '万元']
Length: 5, dtype: str
province        value
新疆维吾尔自治区 2.211307e+11
     浙江省 7.318895e+10
     吉林省 4.187008e+10
     山东省 4.148091e+10
     河北省 3.130615e+10
     湖南省 1.411285e+10
     四川省 1.572007e+05
     广东省 1.091460e+05
     上海市 6.511636e+04
     北京市 5.306846e+04
     河南省 4.245235e+04
     安徽省 9.906409e+03
     江苏省 3.562439e+03
     辽宁省 0.000000e+00
 香港特别行政区 0.000000e+00

== 总负债均值 n 10 unit <ArrowStringArray>
['万元', '元', '百万元', '十万元', '千万元']
Length: 5, dtype: str
province        value
     吉林省 4.187008e+10
     北京市 4.824405e+06
     河北省 1.565308e+06
     广东省 7.276401e+05
     山东省 4.148091e+04
新疆维吾尔自治区 5.528267e+03
     四川省 3.144014e+03
     江苏省 2.740338e+03
     浙江省 7.318895e+02
     河南省 4.245235e+02

== 总负债最大值 n 4 unit <ArrowStringArray>
['十万元', '百万元']
Length: 2, dtype: str
province         value
     广东省 363628.701900
     江苏省 243433.326900
     山东省 120223.244700
     四川省    694.044933

== 负债合计最小值 n 3 unit <ArrowStringArray>
['万元', '百万元']
Length: 2, dtype: str
province       value
     广东省 6871.771023
     上海市  531.397599
 香港特别行政区    0.000000

== 总负债金额中位数 n 3 unit <ArrowStringArray>
['万元', '百万元', '千万元']
Length: 3, dtype: str
province         value
     广东省 390534.243900
     吉林省  41870.079763
     安徽省    160.896875

== 累计所有专利被引用数合计 n 15 unit <ArrowStringArray>
['件']
Length: 1, dtype: str
province   value
     北京市 47914.0
     广东省 22219.0
     江苏省 11077.0
新疆维吾尔自治区 10121.0
     浙江省  7637.0
     河南省  7593.0
     山东省  5898.0
     河北省  3026.0
     湖南省  2223.0
     上海市  1991.0
     安徽省  1587.0
     吉林省   480.0
     四川省   204.0
     辽宁省     0.0
 香港特别行政区     0.0

== 累计所有专利被引用数均值 n 15 unit <ArrowStringArray>
['件']
Length: 1, dtype: str
province       value
     北京市 4791.400000
新疆维吾尔自治区 2530.250000
     河北省 1513.000000
     广东省 1481.266667
     江苏省 1007.000000
     浙江省  763.700000
     河南省  759.300000
     上海市  663.666667
     山东省  589.800000
     吉林省  480.000000
     湖南省  444.600000
     安徽省  396.750000
     四川省   68.000000
     辽宁省    0.000000
 香港特别行政区    0.000000

== 累计所有专利被引用数最大值 n 15 unit <ArrowStringArray>
['件']
Length: 1, dtype: str
province   value
     北京市 13052.0
     江苏省  6698.0
     广东省  6250.0
新疆维吾尔自治区  4854.0
     河南省  3140.0
     浙江省  2557.0
     山东省  2348.0
     河北省  2279.0
     上海市  1263.0
     安徽省  1018.0
     湖南省   618.0
     吉林省   480.0
     四川省   114.0
     辽宁省     0.0
 香港特别行政区     0.0

== 累计所有专利被引用数最小值 n 15 unit <ArrowStringArray>
['件']
Length: 1, dtype: str
province  value
     河北省  747.0
     吉林省  480.0
     上海市  226.0
     湖南省  224.0
     安徽省  124.0
     浙江省  107.0
     江苏省   82.0
     山东省   59.0
     北京市   56.0
     河南省   38.0
新疆维吾尔自治区   11.0
     广东省    4.0
     四川省    2.0
     辽宁省    0.0
 香港特别行政区    0.0

== 累计所有专利被引用数中位数 n 15 unit <ArrowStringArray>
['件']
Length: 1, dtype: str
province  value
     北京市 3842.0
新疆维吾尔自治区 2628.0
     河北省 1513.0
     广东省  564.0
     湖南省  506.0
     上海市  502.0
     吉林省  480.0
     河南省  480.0
     江苏省  441.0
     山东省  374.5
     浙江省  336.5
     安徽省  222.5
     四川省   88.0
     辽宁省    0.0
 香港特别行政区    0.0

== 累计核心专利被引次数合计 n 15 unit <ArrowStringArray>
['件']
Length: 1, dtype: str
province  value
     广东省    0.0
     北京市    0.0
     吉林省    0.0
     江苏省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 累计核心专利被引次数均值 n 15 unit <ArrowStringArray>
['件']
Length: 1, dtype: str
province  value
     广东省    0.0
     北京市    0.0
     吉林省    0.0
     江苏省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 累计核心专利被引次数最大值 n 15 unit <ArrowStringArray>
['件']
Length: 1, dtype: str
province  value
     广东省    0.0
     北京市    0.0
     吉林省    0.0
     江苏省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 累计核心专利被引次数最小值 n 15 unit <ArrowStringArray>
['件']
Length: 1, dtype: str
province  value
     广东省    0.0
     北京市    0.0
     吉林省    0.0
     江苏省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 累计核心专利被引次数中位数 n 15 unit <ArrowStringArray>
['件']
Length: 1, dtype: str
province  value
     广东省    0.0
     北京市    0.0
     吉林省    0.0
     江苏省    0.0
     辽宁省    0.0
     上海市    0.0
     安徽省    0.0
     四川省    0.0
     浙江省    0.0
     湖南省    0.0
     河北省    0.0
新疆维吾尔自治区    0.0
 香港特别行政区    0.0
     山东省    0.0
     河南省    0.0

== 累计中国发明专利申请数合计 n 15 unit <ArrowStringArray>
['件']
Length: 1, dtype: str
province  value
     北京市 9185.0
     广东省 5122.0
     江苏省 2294.0
新疆维吾尔自治区 2203.0
     浙江省 1326.0
     山东省 1170.0
     河南省 1140.0
     河北省  664.0
     湖南省  466.0
     安徽省  310.0
     上海市  308.0
     吉林省  104.0
     四川省   44.0
     辽宁省    0.0
 香港特别行政区    0.0

== 累计中国发明专利申请数均值 n 15 unit <ArrowStringArray>
['件']
Length: 1, dtype: str
province      value
     北京市 918.500000
新疆维吾尔自治区 550.750000
     广东省 341.466667
     河北省 332.000000
     江苏省 208.545455
     浙江省 132.600000
     山东省 117.000000
     河南省 114.000000
     吉林省 104.000000
     上海市 102.666667
     湖南省  93.200000
     安徽省  77.500000
     四川省  14.666667
     辽宁省   0.000000
 香港特别行政区   0.000000

== 累计中国发明专利申请数最大值 n 15 unit <ArrowStringArray>
['件']
Length: 1, dtype: str
province  value
     北京市 2807.0
     广东省 1802.0
     江苏省 1353.0
新疆维吾尔自治区 1127.0
     河南省  498.0
     河北省  475.0
     浙江省  395.0
     山东省  244.0
     湖南省  203.0
     上海市  166.0
     安徽省  136.0
     吉林省  104.0
     四川省   33.0
     辽宁省    0.0
 香港特别行政区    0.0

== 累计中国发明专利申请数最小值 n 15 unit <ArrowStringArray>
['件']
Length: 1, dtype: str
province  value
     河北省  189.0
     吉林省  104.0
     湖南省   43.0
     上海市   36.0
     北京市   32.0
     安徽省   30.0
     山东省   15.0
     江苏省   12.0
     河南省   10.0
     四川省    2.0
     浙江省    2.0
新疆维吾尔自治区    1.0
     广东省    1.0
     辽宁省    0.0
 香港特别行政区    0.0

== 累计中国发明专利申请数中位数 n 15 unit <ArrowStringArray>
['件']
Length: 1, dtype: str
province  value
     北京市  632.5
新疆维吾尔自治区  537.5
     河北省  332.0
     广东省  106.0
     上海市  106.0
     吉林省  104.0
     山东省  101.5
     江苏省   93.0
     湖南省   75.0
     安徽省   72.0
     河南省   64.0
     浙江省   54.5
     四川省    9.0
     辽宁省    0.0
 香港特别行政区    0.0

== 累计PCT发明专利申请数合计 n 15 unit <ArrowStringArray>
['件']
Length: 1, dtype: str
province  value
     北京市  199.0
     江苏省   91.0
     广东省   76.0
     浙江省   55.0
     山东省   32.0
     湖南省    9.0
     河南省    6.0
     河北省    5.0
新疆维吾尔自治区    3.0
     四川省    2.0
     上海市    2.0
     安徽省    0.0
     辽宁省    0.0
     吉林省    0.0
 香港特别行政区    0.0

== 累计PCT发明专利申请数均值 n 15 unit <ArrowStringArray>
['件']
Length: 1, dtype: str
province     value
     北京市 28.428571
     广东省 15.200000
     江苏省 11.375000
     山东省 10.666667
     浙江省  7.857143
     河北省  5.000000
     湖南省  3.000000
     河南省  3.000000
新疆维吾尔自治区  3.000000
     四川省  2.000000
     上海市  1.000000
     安徽省  0.000000
     辽宁省  0.000000
     吉林省  0.000000
 香港特别行政区  0.000000

== 累计PCT发明专利申请数最大值 n 15 unit <ArrowStringArray>
['件']
Length: 1, dtype: str
province  value
     北京市  102.0
     江苏省   44.0
     浙江省   34.0
     广东省   29.0
     山东省   25.0
     湖南省    5.0
     河北省    5.0
     河南省    4.0
新疆维吾尔自治区    3.0
     四川省    2.0
     上海市    1.0
     安徽省    0.0
     辽宁省    0.0
     吉林省    0.0
 香港特别行政区    0.0

== 累计PCT发明专利申请数最小值 n 15 unit <ArrowStringArray>
['件']
Length: 1, dtype: str
province  value
     河北省    5.0
新疆维吾尔自治区    3.0
     北京市    2.0
     四川省    2.0
     湖南省    2.0
     山东省    2.0
     河南省    2.0
     江苏省    1.0
     广东省    1.0
     浙江省    1.0
     上海市    1.0
     安徽省    0.0
     辽宁省    0.0
     吉林省    0.0
 香港特别行政区    0.0

== 累计PCT发明专利申请数中位数 n 15 unit <ArrowStringArray>
['件']
Length: 1, dtype: str
province  value
     广东省   17.0
     北京市   15.0
     河北省    5.0
     山东省    5.0
新疆维吾尔自治区    3.0
     河南省    3.0
     江苏省    2.5
     湖南省    2.0
     浙江省    2.0
     四川省    2.0
     上海市    1.0
     安徽省    0.0
     辽宁省    0.0
     吉林省    0.0
 香港特别行政区    0.0

== 参与起草国家标准合计 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     北京市   42.0
     江苏省   35.0
     广东省   32.0
     河南省   10.0
     山东省    9.0
     浙江省    9.0
新疆维吾尔自治区    9.0
     安徽省    6.0
     河北省    5.0
     湖南省    2.0
     吉林省    0.0
     上海市    0.0
     辽宁省    0.0
     四川省    0.0
 香港特别行政区    0.0

== 参与起草国家标准均值 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province    value
     江苏省 7.000000
     北京市 5.250000
新疆维吾尔自治区 4.500000
     河南省 3.333333
     广东省 3.200000
     安徽省 3.000000
     河北省 2.500000
     浙江省 2.250000
     湖南省 2.000000
     山东省 1.800000
     吉林省 0.000000
     上海市 0.000000
     辽宁省 0.000000
     四川省 0.000000
 香港特别行政区 0.000000

== 参与起草国家标准最大值 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     江苏省   26.0
     北京市   15.0
     河南省    8.0
     广东省    7.0
新疆维吾尔自治区    5.0
     安徽省    4.0
     浙江省    4.0
     山东省    4.0
     河北省    3.0
     湖南省    2.0
     吉林省    0.0
     上海市    0.0
     辽宁省    0.0
     四川省    0.0
 香港特别行政区    0.0

== 参与起草国家标准最小值 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
新疆维吾尔自治区    4.0
     河北省    2.0
     安徽省    2.0
     湖南省    2.0
     江苏省    1.0
     北京市    1.0
     广东省    1.0
     河南省    1.0
     山东省    1.0
     浙江省    1.0
     吉林省    0.0
     上海市    0.0
     辽宁省    0.0
     四川省    0.0
 香港特别行政区    0.0

== 参与起草国家标准中位数 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
新疆维吾尔自治区    4.5
     北京市    3.5
     安徽省    3.0
     江苏省    3.0
     广东省    2.5
     河北省    2.5
     湖南省    2.0
     浙江省    2.0
     河南省    1.0
     山东省    1.0
     吉林省    0.0
     上海市    0.0
     辽宁省    0.0
     四川省    0.0
 香港特别行政区    0.0

== 参与起草行业标准合计 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     北京市    7.0
     河南省    6.0
     湖南省    3.0
     江苏省    2.0
     山东省    1.0
     上海市    1.0
     吉林省    0.0
     安徽省    0.0
     辽宁省    0.0
     广东省    0.0
     四川省    0.0
     河北省    0.0
     浙江省    0.0
 香港特别行政区    0.0
新疆维吾尔自治区    0.0

== 参与起草行业标准均值 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     河南省   3.00
     江苏省   2.00
     北京市   1.75
     湖南省   1.50
     山东省   1.00
     上海市   1.00
     吉林省   0.00
     安徽省   0.00
     辽宁省   0.00
     广东省   0.00
     四川省   0.00
     河北省   0.00
     浙江省   0.00
 香港特别行政区   0.00
新疆维吾尔自治区   0.00

== 参与起草行业标准最大值 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     北京市    3.0
     河南省    3.0
     江苏省    2.0
     湖南省    2.0
     山东省    1.0
     上海市    1.0
     吉林省    0.0
     安徽省    0.0
     辽宁省    0.0
     广东省    0.0
     四川省    0.0
     河北省    0.0
     浙江省    0.0
 香港特别行政区    0.0
新疆维吾尔自治区    0.0

== 参与起草行业标准最小值 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     河南省    3.0
     江苏省    2.0
     上海市    1.0
     湖南省    1.0
     山东省    1.0
     北京市    1.0
     吉林省    0.0
     安徽省    0.0
     辽宁省    0.0
     广东省    0.0
     四川省    0.0
     河北省    0.0
     浙江省    0.0
 香港特别行政区    0.0
新疆维吾尔自治区    0.0

== 参与起草行业标准中位数 n 15 unit <ArrowStringArray>
['个']
Length: 1, dtype: str
province  value
     河南省    3.0
     江苏省    2.0
     北京市    1.5
     湖南省    1.5
     山东省    1.0
     上海市    1.0
     吉林省    0.0
     安徽省    0.0
     辽宁省    0.0
     广东省    0.0
     四川省    0.0
     河北省    0.0
     浙江省    0.0
 香港特别行政区    0.0
新疆维吾尔自治区    0.0

== 资产总额均值 n 4 unit <ArrowStringArray>
['万元', '元']
Length: 2, dtype: str
province        value
     吉林省 5.369081e+10
     山东省 9.353881e+09
     北京市 8.054315e+06
     上海市 3.651009e+05

== 总资产最大值 n 4 unit <ArrowStringArray>
['万元', '千万元', '百万元']
Length: 3, dtype: str
province        value
     北京市 4.824674e+07
     吉林省 5.369081e+06
     河南省 3.234358e+04
     上海市 7.847680e+02

== 资产总额度最小值 n 3 unit <ArrowStringArray>
['千万元', '十万元']
Length: 2, dtype: str
province      value
     山东省 163.998062
     北京市  85.173993
 香港特别行政区   0.000000

== 净利润总额合计 n 3 unit <ArrowStringArray>
['百万元', '千万元', '元']
Length: 3, dtype: str
province        value
     湖南省 2.162384e+09
     北京市 2.286685e+04
     江苏省 5.626064e+02

== 营业收入合计 n 1 unit <ArrowStringArray>
['十万元']
Length: 1, dtype: str
province        value
     北京市 4.090931e+06

== 营业收入金额均值 n 6 unit <ArrowStringArray>
['千万元', '万元', '百万元', '十万元']
Length: 4, dtype: str
province        value
     安徽省 5.347572e+06
新疆维吾尔自治区 4.044944e+05
     河北省 1.898155e+05
     北京市 3.719028e+03
     四川省 6.214895e+02
     上海市 1.654957e+02

== 营收额最小值 n 4 unit <ArrowStringArray>
['万元', '十万元', '百万元']
Length: 3, dtype: str
province        value
     北京市 18152.973249
     河南省 10836.333150
     山西省  4732.209621
     安徽省   922.952640

== 营业收入总额中位数 n 5 unit <ArrowStringArray>
['百万元', '十万元']
Length: 2, dtype: str
province        value
     河南省 25488.728310
     河北省 18981.545065
     湖南省 13799.015600
     北京市  4818.996686
     辽宁省     0.000000

== 研发支出金额最大值 n 4 unit <ArrowStringArray>
['元', '千万元']
Length: 2, dtype: str
province        value
     北京市 8.611196e+08
     湖南省 4.998053e+08
     上海市 2.227898e+01
     辽宁省 0.000000e+00

== 研发投入金额最小值 n 5 unit <ArrowStringArray>
['万元', '千万元', '百万元', '元', '十万元']
Length: 5, dtype: str
province        value
新疆维吾尔自治区 2.768219e+07
     北京市 1.151538e+03
     山东省 2.596214e+02
     湖南省 3.801635e+01
     安徽省 5.406581e-01

== 研发投入总额中位数 n 2 unit <ArrowStringArray>
['元', '千万元']
Length: 2, dtype: str
province        value
     北京市 1.578082e+08
     河南省 1.110197e+01

== 营业利润均值 n 2 unit <ArrowStringArray>
['百万元']
Length: 1, dtype: str
province       value
     北京市 2535.770231
     山西省  269.048915

== 营业利润最大值 n 3 unit <ArrowStringArray>
['千万元']
Length: 1, dtype: str
province       value
     北京市 1743.286476
     江苏省  406.001763
     吉林省 -433.073599

== 营业利润金额中位数 n 6 unit <ArrowStringArray>
['千万元', '百万元', '元']
Length: 3, dtype: str
province        value
     山东省 5.339130e+08
新疆维吾尔自治区 6.729031e+02
     山西省 2.690489e+02
     北京市 3.530996e+01
     安徽省 1.572845e+01
 香港特别行政区 0.000000e+00

== 公司市值最小值 n 5 unit <ArrowStringArray>
['十万元', '万元']
Length: 2, dtype: str
province    value
     山东省 160000.0
     北京市  13000.0
     河南省   3430.0
     安徽省    300.0
 香港特别行政区      0.0

== 负债总额最大值 n 4 unit <ArrowStringArray>
['十万元', '千万元', '元']
Length: 3, dtype: str
province        value
     安徽省 4.798288e+10
     北京市 2.901289e+06
     上海市 3.409270e+02
 香港特别行政区 0.000000e+00

== 负债总额度最小值 n 2 unit <ArrowStringArray>
['万元']
Length: 1, dtype: str
province       value
     北京市 16245.27550
     江苏省 11431.70495

== 总负债中位数 n 4 unit <ArrowStringArray>
['万元', '十万元']
Length: 2, dtype: str
province         value
     北京市 409432.722100
     河南省 359352.998874
     山东省 202150.871100
新疆维吾尔自治区 131313.071100

== 总资产最小值 n 2 unit <ArrowStringArray>
['元', '万元']
Length: 2, dtype: str
province        value
     吉林省 5.369081e+10
     河北省 5.981204e+05

== 资产合计中位数 n 1 unit <ArrowStringArray>
['元']
Length: 1, dtype: str
province        value
     吉林省 5.369081e+10

== 净利润合计 n 2 unit <ArrowStringArray>
['百万元']
Length: 1, dtype: str
province        value
     山西省   241.531130
     吉林省 -4419.949041

== 净利润金额均值 n 6 unit <ArrowStringArray>
['万元', '元', '千万元']
Length: 3, dtype: str
province         value
     河北省  7.645201e+08
     四川省  2.016521e+08
     河南省  2.548085e+04
     山东省  3.471045e+01
     辽宁省  0.000000e+00
     吉林省 -4.419949e+05

== 净利金额最大值 n 1 unit <ArrowStringArray>
['万元']
Length: 1, dtype: str
province        value
     吉林省 -441994.9041

== 净利润总额最小值 n 4 unit <ArrowStringArray>
['十万元', '千万元']
Length: 2, dtype: str
province         value
     浙江省    725.130751
 香港特别行政区      0.000000
     江苏省  -3378.710263
     吉林省 -44199.490410

== 净利润总额中位数 n 4 unit <ArrowStringArray>
['十万元', '百万元', '千万元']
Length: 3, dtype: str
province         value
     山西省    241.531130
     安徽省    150.100784
     河北省     76.452010
     吉林省 -44199.490410

== 营收额合计 n 3 unit <ArrowStringArray>
['千万元', '十万元']
Length: 2, dtype: str
province         value
     山东省 675923.648200
     四川省  31074.472520
     吉林省   1296.772276

== 营业收入总额均值 n 3 unit <ArrowStringArray>
['万元', '百万元']
Length: 2, dtype: str
province        value
     吉林省 1.296772e+06
     山西省 4.732210e+05
     湖南省 3.468554e+03

== 营业收入金额最小值 n 4 unit <ArrowStringArray>
['千万元', '百万元']
Length: 2, dtype: str
province       value
     河北省 3419.452039
     吉林省 1296.772276
     山东省  768.109975
     江苏省  319.554827

== 研发投入金额合计 n 3 unit <ArrowStringArray>
['元', '万元', '百万元']
Length: 3, dtype: str
province        value
     吉林省 2.381667e+08
     河南省 1.344910e+05
     山西省 2.230241e+02

== 研发投入总额均值 n 2 unit <ArrowStringArray>
['百万元', '千万元']
Length: 2, dtype: str
province      value
     吉林省 238.166655
     河北省  12.729071

== 研发投入最小值 n 2 unit <ArrowStringArray>
['元']
Length: 1, dtype: str
province       value
     吉林省 238166655.0
     辽宁省         0.0

== 营业利润金额合计 n 7 unit <ArrowStringArray>
['千万元', '元', '十万元', '百万元']
Length: 4, dtype: str
province         value
     安徽省  2.635034e+10
     湖南省  2.353147e+09
     河北省  1.880481e+04
     山东省  4.825277e+03
 香港特别行政区  0.000000e+00
     吉林省 -4.330736e+02
     上海市 -3.587092e+08

== 营业利润金额均值 n 9 unit <ArrowStringArray>
['千万元', '元', '十万元', '万元']
Length: 4, dtype: str
province         value
     江苏省  4.730725e+08
     安徽省  5.270069e+04
     湖南省  4.706294e+04
     四川省  2.355556e+04
     河北省  9.402406e+03
 香港特别行政区  0.000000e+00
     辽宁省  0.000000e+00
     吉林省 -4.330736e+02
     上海市 -8.967731e+07

== 公司总市值合计 n 1 unit <ArrowStringArray>
['亿元']
Length: 1, dtype: str
province  value
     吉林省   69.0

== 公司市值均值 n 5 unit <ArrowStringArray>
['万元', '十万元', '亿元']
Length: 3, dtype: str
province     value
     山西省 860000.00
     吉林省 690000.00
     上海市  38687.50
     河南省     59.06
     辽宁省      0.00

== 负债总额度最大值 n 4 unit <ArrowStringArray>
['十万元', '万元']
Length: 2, dtype: str
province        value
     河南省 1.575347e+06
     湖南省 1.150930e+06
     吉林省 4.187008e+05
     河北省 2.941604e+05

== 总负债最小值 n 8 unit <ArrowStringArray>
['千万元', '百万元', '元', '万元', '十万元']
Length: 5, dtype: str
province        value
     河北省 1.890110e+09
     浙江省 2.384558e+08
新疆维吾尔自治区 3.333323e+05
     吉林省 4.187008e+03
     山东省 2.087403e+03
     四川省 9.104277e+01
     河南省 3.267864e+01
     辽宁省 0.000000e+00

== 总资产均值 n 5 unit <ArrowStringArray>
['百万元', '十万元', '千万元', '万元']
Length: 4, dtype: str
province         value
     山西省 495443.541023
     江苏省   6152.485579
     浙江省   1545.550981
     辽宁省      0.000000
 香港特别行政区      0.000000

== 总资产金额最大值 n 2 unit <ArrowStringArray>
['万元', '元']
Length: 2, dtype: str
province        value
     四川省 7.210719e+09
     江苏省 4.688859e+06

== 总资产中位数 n 9 unit <ArrowStringArray>
['万元', '元', '千万元', '十万元']
Length: 4, dtype: str
province        value
     上海市 2.547604e+09
     河北省 3.400010e+06
新疆维吾尔自治区 2.109032e+06
     山西省 4.954435e+05
     江苏省 2.385523e+05
     河南省 6.865735e+04
     山东省 6.915123e+02
     安徽省 2.826075e+02
     辽宁省 0.000000e+00

== 净利金额均值 n 6 unit <ArrowStringArray>
['元', '万元', '十万元']
Length: 3, dtype: str
province         value
     安徽省  6.506001e+09
     江苏省  4.327742e+08
     湖南省  4.324767e+04
     浙江省  1.292354e+04
 香港特别行政区  0.000000e+00
     上海市 -8.838052e+03

== 净利润金额中位数 n 4 unit <ArrowStringArray>
['万元', '千万元', '十万元', '元']
Length: 4, dtype: str
province       value
新疆维吾尔自治区 5682.912587
     江苏省 3972.287045
     四川省    6.139714
 香港特别行政区    0.000000

== 营收额最大值 n 3 unit <ArrowStringArray>
['千万元', '万元', '元']
Length: 3, dtype: str
province        value
     河南省 1.105547e+10
     湖南省 1.331262e+06
     江苏省 2.210899e+03

== 营业收入金额中位数 n 4 unit <ArrowStringArray>
['元', '万元', '十万元']
Length: 3, dtype: str
province        value
     江苏省 1.442222e+09
新疆维吾尔自治区 1.429862e+06
     山东省 3.778632e+04
 香港特别行政区 0.000000e+00

== 研发支出金额均值 n 1 unit <ArrowStringArray>
['元']
Length: 1, dtype: str
province       value
     江苏省 190000541.1

== 研发费用金额最小值 n 6 unit <ArrowStringArray>
['万元', '千万元', '元', '十万元']
Length: 4, dtype: str
province        value
     河南省 7.036846e+06
     河北省 1.129218e+04
     江苏省 2.875328e+03
     山西省 2.230241e+03
     上海市 3.539228e+00
 香港特别行政区 0.000000e+00

== 经营利润金额合计 n 2 unit <ArrowStringArray>
['百万元', '千万元']
Length: 2, dtype: str
province       value
     江苏省 6149.942409
     辽宁省    0.000000

== 营业利润金额最小值 n 7 unit <ArrowStringArray>
['元', '千万元', '百万元', '万元']
Length: 4, dtype: str
province         value
     山西省  2.690489e+04
     浙江省  8.353526e+01
     辽宁省  0.000000e+00
     上海市 -2.920283e+02
     四川省 -6.075838e+03
     江苏省 -3.361366e+08
     山东省 -6.352448e+08

== 市场价值合计 n 4 unit <ArrowStringArray>
['千万元', '百万元', '万元', '亿元']
Length: 4, dtype: str
province     value
     山东省 7520000.0
     安徽省  227030.0
     江苏省   12043.8
     河南省     590.6

== 公司总市值均值 n 3 unit <ArrowStringArray>
['万元', '亿元']
Length: 2, dtype: str
province        value
新疆维吾尔自治区 2.210000e+06
     江苏省 9.264462e+05
     山东省 7.520000e+01

== 市值中位数 n 7 unit <ArrowStringArray>
['百万元', '十万元', '亿元']
Length: 3, dtype: str
province   value
     安徽省 34000.0
新疆维吾尔自治区  8050.0
     江苏省  5500.0
     山西省    86.0
     河南省    50.0
     辽宁省     0.0
 香港特别行政区     0.0

== 负债合计中位数 n 3 unit <ArrowStringArray>
['百万元', '万元', '千万元']
Length: 3, dtype: str
province        value
     四川省 30282.555258
     江苏省   528.023773
     浙江省   264.753595

== 资产合计最大值 n 3 unit <ArrowStringArray>
['百万元', '十万元', '万元']
Length: 3, dtype: str
province       value
     安徽省 2439764.897
     辽宁省       0.000
 香港特别行政区       0.000

== 净利润金额合计 n 8 unit <ArrowStringArray>
['百万元', '十万元', '元', '万元', '千万元']
Length: 5, dtype: str
province         value
     安徽省  3.253001e+10
新疆维吾尔自治区  6.104544e+05
     浙江省  1.292354e+04
     山东省  3.471045e+03
     河南省  2.548085e+02
     辽宁省  0.000000e+00
 香港特别行政区  0.000000e+00
     上海市 -3.535221e+03

== 净利润额最大值 n 4 unit <ArrowStringArray>
['百万元', '千万元']
Length: 2, dtype: str
province       value
     安徽省 1635.737811
     湖南省  132.417712
     上海市    5.237114
     辽宁省    0.000000

== 营收金额合计 n 3 unit <ArrowStringArray>
['千万元', '百万元', '十万元']
Length: 3, dtype: str
province         value
     河北省 379630.901298
     上海市   6619.827156
     辽宁省      0.000000

== 营业收入均值 n 2 unit <ArrowStringArray>
['十万元', '元']
Length: 2, dtype: str
province  value
     辽宁省    0.0
 香港特别行政区    0.0

== 营业收入金额最大值 n 3 unit <ArrowStringArray>
['元', '千万元']
Length: 2, dtype: str
province        value
     上海市 4.756045e+09
     四川省 1.219586e+02
     辽宁省 0.000000e+00

== 营业收入最小值 n 3 unit <ArrowStringArray>
['万元', '元', '十万元']
Length: 3, dtype: str
province        value
     四川省 7.228978e+07
     浙江省 7.037482e+03
     辽宁省 0.000000e+00

== 经营利润金额中位数 n 3 unit <ArrowStringArray>
['千万元', '元']
Length: 2, dtype: str
province        value
     浙江省 4.025490e+08
     河南省 2.423208e+01
     辽宁省 0.000000e+00

== 负债合计均值 n 2 unit <ArrowStringArray>
['百万元', '万元']
Length: 2, dtype: str
province  value
     辽宁省    0.0
 香港特别行政区    0.0

== 负债合计最大值 n 1 unit <ArrowStringArray>
['百万元']
Length: 1, dtype: str
province  value
     辽宁省    0.0

== 负债总额度中位数 n 3 unit <ArrowStringArray>
['千万元', '万元']
Length: 2, dtype: str
province        value
     河北省 1.565308e+06
     湖南省 7.794651e+01
     辽宁省 0.000000e+00

== 资产合计最小值 n 4 unit <ArrowStringArray>
['元', '百万元', '十万元']
Length: 3, dtype: str
province        value
     上海市 1.661146e+09
新疆维吾尔自治区 4.266303e+04
     河南省 3.586225e+02
     安徽省 1.603044e+02

== 研发投入合计 n 2 unit <ArrowStringArray>
['万元', '元']
Length: 2, dtype: str
province        value
     山东省 1.241195e+09
     上海市 2.943022e+04

== 研发投入均值 n 4 unit <ArrowStringArray>
['万元', '十万元']
Length: 2, dtype: str
province         value
新疆维吾尔自治区 113356.569721
     山东省  13791.053119
     上海市   9810.072421
     安徽省   8283.239469

== 研发费用金额中位数 n 3 unit <ArrowStringArray>
['元']
Length: 1, dtype: str
province        value
     山西省 223024090.50
     河北省 127290708.50
     上海市  36120124.93

== 营业利润中位数 n 3 unit <ArrowStringArray>
['元', '百万元']
Length: 2, dtype: str
province         value
     湖南省  1.927071e+02
     四川省  7.107528e+01
     上海市 -5.529117e+07

== 市值最大值 n 7 unit <ArrowStringArray>
['十万元', '千万元', '万元', '亿元']
Length: 4, dtype: str
province     value
     河北省 1980000.0
     河南省 1690000.0
     上海市   71000.0
     安徽省   11910.0
新疆维吾尔自治区    7030.0
     湖南省    2340.0
     山东省     182.0

== 市场价值最小值 n 2 unit <ArrowStringArray>
['百万元', '亿元']
Length: 2, dtype: str
province  value
     上海市   75.0
新疆维吾尔自治区   20.0

== 市场价值中位数 n 1 unit <ArrowStringArray>
['千万元']
Length: 1, dtype: str
province  value
     上海市  415.0

== 负债总额均值 n 1 unit <ArrowStringArray>
['十万元']
Length: 1, dtype: str
province       value
     上海市 16279.08971

== 负债总额中位数 n 2 unit <ArrowStringArray>
['万元', '百万元']
Length: 2, dtype: str
province         value
     上海市 128548.428958
 香港特别行政区      0.000000

== 资产合计均值 n 3 unit <ArrowStringArray>
['千万元', '百万元', '十万元']
Length: 3, dtype: str
province         value
新疆维吾尔自治区 838208.730000
     河北省  34000.099900
     安徽省   9874.704377

== 净利润金额最小值 n 5 unit <ArrowStringArray>
['万元', '元', '十万元']
Length: 3, dtype: str
province         value
     河北省  1.221660e+08
     湖南省  2.431561e+03
新疆维吾尔自治区 -1.061121e+03
     山东省 -6.487747e+03
     安徽省 -1.146797e+04

== 营业收入总额合计 n 1 unit <ArrowStringArray>
['十万元']
Length: 1, dtype: str
province        value
     安徽省 2.673786e+06

== 营收额中位数 n 2 unit <ArrowStringArray>
['元', '百万元']
Length: 2, dtype: str
province        value
     安徽省 2.119488e+09
     山西省 4.732210e+03

== 研发费用金额合计 n 3 unit <ArrowStringArray>
['千万元', '百万元']
Length: 2, dtype: str
province       value
新疆维吾尔自治区 4534.262789
     安徽省  414.161973
     河北省   25.458142

== 研发投入总额最大值 n 4 unit <ArrowStringArray>
['元', '万元', '十万元']
Length: 3, dtype: str
province        value
     安徽省 2.011317e+09
新疆维吾尔自治区 3.749112e+05
     山东省 3.279622e+03
     山西省 2.230241e+03

== 研发投入中位数 n 4 unit <ArrowStringArray>
['千万元', '百万元']
Length: 2, dtype: str
province      value
     山东省 127.283991
     四川省  30.450327
     浙江省  14.088798
     安徽省  10.532181

== 经营利润金额最大值 n 3 unit <ArrowStringArray>
['百万元', '千万元']
Length: 2, dtype: str
province       value
     安徽省 19473.62076
     浙江省  8124.22374
 香港特别行政区     0.00000

== 营业利润最小值 n 2 unit <ArrowStringArray>
['百万元', '十万元']
Length: 2, dtype: str
province       value
     河北省 1470.573379
     安徽省 -113.498703

== 市场价值均值 n 2 unit <ArrowStringArray>
['百万元', '万元']
Length: 2, dtype: str
province     value
     河北省 1135000.0
     安徽省   45406.0

== 总负债金额均值 n 1 unit <ArrowStringArray>
['元']
Length: 1, dtype: str
province        value
     安徽省 1.981282e+10

== 负债总额最小值 n 2 unit <ArrowStringArray>
['千万元', '元']
Length: 2, dtype: str
province        value
     湖南省 4.016263e+08
     安徽省 3.541796e+00

== 资产总额最小值 n 2 unit <ArrowStringArray>
['元', '千万元']
Length: 2, dtype: str
province        value
     四川省 2.922403e+08
     湖南省 1.531863e+02

== 净利润最大值 n 3 unit <ArrowStringArray>
['十万元', '百万元']
Length: 2, dtype: str
province        value
     浙江省 68202.968724
     四川省  8234.024663
新疆维吾尔自治区  5074.073839

== 净利金额最小值 n 2 unit <ArrowStringArray>
['十万元', '百万元']
Length: 2, dtype: str
province      value
     山西省  241.53113
     四川省 -618.84236

== 营业收入中位数 n 2 unit <ArrowStringArray>
['千万元', '十万元']
Length: 2, dtype: str
province        value
     浙江省 49848.868040
     四川省    46.560754

== 研发支出金额合计 n 2 unit <ArrowStringArray>
['元', '千万元']
Length: 2, dtype: str
province        value
     四川省 1.120538e+08
     湖南省 8.335441e+01

== 研发支出金额最小值 n 2 unit <ArrowStringArray>
['百万元']
Length: 1, dtype: str
province     value
     浙江省 28.637188
     四川省  1.944288

== 公司总市值最小值 n 3 unit <ArrowStringArray>
['亿元', '十万元', '千万元']
Length: 3, dtype: str
province    value
     河北省 29000.00
     山西省   860.00
     四川省     0.52

== 总资产金额中位数 n 2 unit <ArrowStringArray>
['元', '百万元']
Length: 2, dtype: str
province        value
     浙江省 8507434317.0
 香港特别行政区          0.0

== 净利金额中位数 n 1 unit <ArrowStringArray>
['万元']
Length: 1, dtype: str
province       value
     浙江省 34520.05646

== 公司总市值最大值 n 1 unit <ArrowStringArray>
['亿元']
Length: 1, dtype: str
province  value
     浙江省  767.0

== 总负债金额最大值 n 2 unit <ArrowStringArray>
['百万元', '十万元']
Length: 2, dtype: str
province        value
新疆维吾尔自治区 1.915347e+06
     浙江省 1.983619e+04

== 资产总额度最大值 n 1 unit <ArrowStringArray>
['万元']
Length: 1, dtype: str
province       value
     湖南省 2443409.244

== 资产总额度中位数 n 1 unit <ArrowStringArray>
['十万元']
Length: 1, dtype: str
province        value
     湖南省 26859.533426

== 净利润中位数 n 2 unit <ArrowStringArray>
['千万元', '元']
Length: 2, dtype: str
province        value
     河南省 2.318675e+08
     湖南省 1.729050e+01

== 研发费用金额均值 n 1 unit <ArrowStringArray>
['十万元']
Length: 1, dtype: str
province       value
     湖南省 1667.088103

== 营业利润总额最小值 n 3 unit <ArrowStringArray>
['千万元', '十万元', '元']
Length: 3, dtype: str
province         value
     河南省  1.555567e+07
     湖南省  2.966368e+00
新疆维吾尔自治区 -8.738922e+02

== 市值合计 n 2 unit <ArrowStringArray>
['万元']
Length: 1, dtype: str
province     value
     湖南省 5250000.0
     河北省 2270000.0

== 负债总额度均值 n 1 unit <ArrowStringArray>
['万元']
Length: 1, dtype: str
province         value
     湖南省 282256.951867

== 净利润额合计 n 1 unit <ArrowStringArray>
['十万元']
Length: 1, dtype: str
province       value
     河北省 15290.40199

== 净利润金额最大值 n 3 unit <ArrowStringArray>
['千万元', '万元', '十万元']
Length: 3, dtype: str
province         value
     山东省 117470.817437
     河南省   5392.802270
     河北省    140.687422

== 营业利润总额最大值 n 1 unit <ArrowStringArray>
['万元']
Length: 1, dtype: str
province       value
     河北省 173342.3878

== 净利润均值 n 1 unit <ArrowStringArray>
['十万元']
Length: 1, dtype: str
province       value
新疆维吾尔自治区 15261.36057

== 营收金额最大值 n 2 unit <ArrowStringArray>
['千万元', '万元']
Length: 2, dtype: str
province         value
     山西省 473220.962140
新疆维吾尔自治区  13258.053236

== 经营利润金额均值 n 1 unit <ArrowStringArray>
['元']
Length: 1, dtype: str
province        value
新疆维吾尔自治区 1965585044.0

== 营业收入总额最大值 n 2 unit <ArrowStringArray>
['百万元', '十万元']
Length: 2, dtype: str
province       value
     山东省 214889.6411
 香港特别行政区      0.0000

== 营业收入总额最小值 n 1 unit <ArrowStringArray>
['元']
Length: 1, dtype: str
province  value
 香港特别行政区    0.0

== 研发支出金额中位数 n 1 unit <ArrowStringArray>
['千万元']
Length: 1, dtype: str
province  value
 香港特别行政区    0.0

== 净利润额最小值 n 1 unit <ArrowStringArray>
['万元']
Length: 1, dtype: str
province       value
     河南省 1393.488398

== 营收金额均值 n 1 unit <ArrowStringArray>
['万元']
Length: 1, dtype: str
province       value
     河南省 327813.8811

== 营业利润合计 n 1 unit <ArrowStringArray>
['十万元']
Length: 1, dtype: str
province       value
     山西省 2690.489153

[output truncated; full output: C:\Users\jrtat\AppData\Local\Temp\dsh-subprocess-RelmOR\dsh-subprocess-29380-1-358bed687c01-stdout.log]
```

### 48. assistant · `+196.0s`（距上一条 +4.0s）

<details><summary>思考</summary>

```markdown
This output is huge and messy, and importantly regional_industry_status is aggregated with mixed units and aliases too (no normalization). It includes "研发投入合计" for 山东 = 1.241195e9, which matches our combined total exactly! That's a strong confirmation: combining synonyms and converting units gives 山东 total 1.241195e9, matching the precomputed "研发投入合计" (unit 万元 but value actually in 元? The value 1.241195e+09 with unit 万元 would be 12.4 trillion, nonsense). It seems the aggregation sums normalized values but retains a random unit label. The key: 山东 combined amount = 1,241,195,000 exactly matches "研发投入合计" value 1.241195e+09. So our combined total is the intended total! Great.

Also "研发支出金额合计" for 四川 = 1.120538e+08 matches our 四川 combined total 1.120538e+08. 湖南 "研发支出金额合计" = 8.335441e+01 with unit 千万元 = 8.335441e8 matches our 湖南 total 8.335441e8. Excellent. So combining all amount synonyms is correct.

Similarly for yoy, is there a precomputed median of 研发投入同比增减幅 in regional status? The list didn't show, perhaps there are metrics "研发投入同比增减幅中位数". Let's specifically search targetNames containing "同比" or "增减幅" in regional_industry_status for this industry.
```

</details>

**`pwsh`**

```powershell
@'
import pandas as pd
rs = pd.read_csv('database/industry/regional_industry_status.csv', usecols=['province','year','industry','targetName','value','targetUnit'], encoding='utf-8-sig')
sub=rs[rs['industry']=='非金属矿物制品业']
m=sub['targetName'].astype(str).str.contains('同比|增减|增幅|增速|变化率')
print(sub[m]['targetName'].value_counts().to_string())
for tn in sub[m]['targetName'].unique():
    x=sub[sub['targetName']==tn]
    print('\n==',tn)
    print(x[['province','value','targetUnit']].to_string(index=False))
'@ | Out-File -Encoding utf8 p20.py; python p20.py
```

### 49. tool · `+201.0s`（距上一条 +5.0s）

**↳ `pwsh` 返回**

```text
targetName
营业收入同比增减幅均值        16
营业收入同比增减幅最大值       16
营业收入同比增减幅最小值       16
营业收入同比增减幅中位数       16
营业利润同比增减幅均值        16
营业利润同比增减幅最大值       16
营业利润同比增减幅最小值       16
营业利润同比增减幅中位数       16
净利润同比增减幅均值         16
净利润同比增减幅最大值        16
净利润同比增减幅最小值        16
净利润同比增减幅中位数        16
研发投入同比增减幅均值        16
研发投入同比增减幅最大值       16
研发投入同比增减幅最小值       16
研发投入同比增减幅中位数       16
研发投入占比增减幅均值        16
研发投入占比增减幅最大值       16
研发投入占比增减幅最小值       16
研发投入占比增减幅中位数       16
资本化研发投入同比增减幅均值     16
资本化研发投入同比增减幅最大值    16
资本化研发投入同比增减幅最小值    16
资本化研发投入同比增减幅中位数    16
研发人员同比增减幅均值        16
研发人员同比增减幅最大值       16
研发人员同比增减幅最小值       16
研发人员同比增减幅中位数       16
雇员同比增减幅均值          16
雇员同比增减幅最大值         16
雇员同比增减幅最小值         16
雇员同比增减幅中位数         16

== 营业收入同比增减幅均值
province      value targetUnit
     广东省 -12.864000          %
     北京市  16.223636          %
     吉林省 -34.040000          %
     江苏省  10.573077          %
     辽宁省   0.000000          %
     上海市  -7.090000          %
     安徽省   6.576000          %
     四川省  12.450000          %
     浙江省  25.089000          %
     湖南省  32.462000          %
     河北省  -8.560000          %
新疆维吾尔自治区 -20.032500          %
 香港特别行政区   0.000000          %
     山东省  15.288000          %
     河南省  22.797000          %
     山西省  25.800000          %

== 营业收入同比增减幅最大值
province  value targetUnit
     广东省  62.77          %
     北京市 181.98          %
     吉林省 -34.04          %
     江苏省 100.63          %
     辽宁省   0.00          %
     上海市   2.30          %
     安徽省  30.19          %
     四川省  54.08          %
     浙江省  77.42          %
     湖南省 131.46          %
     河北省  -4.95          %
新疆维吾尔自治区  -4.33          %
 香港特别行政区   0.00          %
     山东省 100.19          %
     河南省  96.73          %
     山西省  25.80          %

== 营业收入同比增减幅最小值
province  value targetUnit
     广东省 -75.44          %
     北京市 -63.22          %
     吉林省 -34.04          %
     江苏省 -34.63          %
     辽宁省   0.00          %
     上海市 -24.21          %
     安徽省 -21.40          %
     四川省  -4.09          %
     浙江省  -9.99          %
     湖南省  -8.62          %
     河北省 -12.17          %
新疆维吾尔自治区 -46.16          %
 香港特别行政区   0.00          %
     山东省 -27.56          %
     河南省 -13.05          %
     山西省  25.80          %

== 营业收入同比增减幅中位数
province   value targetUnit
     广东省 -10.880          %
     北京市  -2.250          %
     吉林省 -34.040          %
     江苏省   3.350          %
     辽宁省   0.000          %
     上海市  -3.225          %
     安徽省  17.350          %
     四川省  -0.330          %
     浙江省   4.840          %
     湖南省  14.680          %
     河北省  -8.560          %
新疆维吾尔自治区 -14.820          %
 香港特别行政区   0.000          %
     山东省   3.810          %
     河南省   6.990          %
     山西省  25.800          %

== 营业利润同比增减幅均值
province       value targetUnit
     广东省 -160.339333          %
     北京市 -113.170000          %
     吉林省 -202.410000          %
     江苏省  -99.406154          %
     辽宁省    0.000000          %
     上海市 -196.322500          %
     安徽省 -199.504000          %
     四川省  -23.018000          %
     浙江省  -15.425000          %
     湖南省   38.822000          %
     河北省  -62.080000          %
新疆维吾尔自治区 -145.077500          %
 香港特别行政区    0.000000          %
     山东省 -225.788000          %
     河南省   17.467000          %
     山西省   89.250000          %

== 营业利润同比增减幅最大值
province   value targetUnit
     广东省  172.82          %
     北京市  106.61          %
     吉林省 -202.41          %
     江苏省  286.69          %
     辽宁省    0.00          %
     上海市   64.10          %
     安徽省   -1.90          %
     四川省    2.64          %
     浙江省   11.12          %
     湖南省  225.24          %
     河北省  -58.89          %
新疆维吾尔自治区  -10.54          %
 香港特别行政区    0.00          %
     山东省   51.55          %
     河南省  165.86          %
     山西省   89.25          %

== 营业利润同比增减幅最小值
province    value targetUnit
     广东省 -1936.18          %
     北京市 -1162.40          %
     吉林省  -202.41          %
     江苏省 -1514.05          %
     辽宁省     0.00          %
     上海市  -708.80          %
     安徽省  -738.10          %
     四川省   -63.90          %
     浙江省   -64.52          %
     湖南省   -71.05          %
     河北省   -65.27          %
新疆维吾尔自治区  -477.04          %
 香港特别行政区     0.00          %
     山东省 -2190.75          %
     河南省   -52.64          %
     山西省    89.25          %

== 营业利润同比增减幅中位数
province    value targetUnit
     广东省  -42.170          %
     北京市  -37.270          %
     吉林省 -202.410          %
     江苏省   -0.970          %
     辽宁省    0.000          %
     上海市  -70.295          %
     安徽省  -84.400          %
     四川省  -18.440          %
     浙江省   -8.785          %
     湖南省    8.700          %
     河北省  -62.080          %
新疆维吾尔自治区  -46.365          %
 香港特别行政区    0.000          %
     山东省   -6.795          %
     河南省   11.260          %
     山西省   89.250          %

== 净利润同比增减幅均值
province       value targetUnit
     广东省 -100.635333          %
     北京市 -131.930000          %
     吉林省 -175.250000          %
     江苏省 -101.461539          %
     辽宁省    0.000000          %
     上海市 -189.747500          %
     安徽省 -384.730000          %
     四川省  -26.200000          %
     浙江省  -12.898000          %
     湖南省   37.712000          %
     河北省  -57.490000          %
新疆维吾尔自治区 -217.912500          %
 香港特别行政区    0.000000          %
     山东省 -513.624000          %
     河南省   21.063000          %
     山西省  143.690000          %

== 净利润同比增减幅最大值
province   value targetUnit
     广东省  104.38          %
     北京市  116.91          %
     吉林省 -175.25          %
     江苏省  421.26          %
     辽宁省    0.00          %
     上海市   64.53          %
     安徽省   -1.54          %
     四川省    1.30          %
     浙江省   11.13          %
     湖南省  211.81          %
     河北省  -48.63          %
新疆维吾尔自治区   35.04          %
 香港特别行政区    0.00          %
     山东省   53.92          %
     河南省  179.99          %
     山西省  143.69          %

== 净利润同比增减幅最小值
province    value targetUnit
     广东省  -986.81          %
     北京市 -1375.46          %
     吉林省  -175.25          %
     江苏省 -1703.34          %
     辽宁省     0.00          %
     上海市  -682.94          %
     安徽省 -1683.22          %
     四川省   -80.63          %
     浙江省   -67.07          %
     湖南省   -68.61          %
     河北省   -66.35          %
新疆维吾尔自治区  -813.66          %
 香港特别行政区     0.00          %
     山东省 -5086.23          %
     河南省   -57.96          %
     山西省   143.69          %

== 净利润同比增减幅中位数
province    value targetUnit
     广东省  -33.710          %
     北京市  -34.640          %
     吉林省 -175.250          %
     江苏省    8.820          %
     辽宁省    0.000          %
     上海市  -70.290          %
     安徽省  -52.770          %
     四川省  -16.420          %
     浙江省    0.135          %
     湖南省   11.980          %
     河北省  -57.490          %
新疆维吾尔自治区  -46.515          %
 香港特别行政区    0.000          %
     山东省   -4.200          %
     河南省   18.625          %
     山西省  143.690          %

== 研发投入同比增减幅均值
province     value targetUnit
     广东省 -2.296154          %
     北京市 61.234000          %
     吉林省  2.310000          %
     江苏省 19.747000          %
     辽宁省  0.000000          %
     上海市  7.546667          %
     安徽省 89.638000          %
     四川省 29.780000          %
     浙江省 22.023333          %
     湖南省 61.456000          %
     河北省 -0.960000          %
新疆维吾尔自治区 -0.866667          %
 香港特别行政区  0.000000          %
     山东省 16.777778          %
     河南省 21.546000          %
     山西省 29.040000          %

== 研发投入同比增减幅最大值
province  value targetUnit
     广东省  43.45          %
     北京市 317.48          %
     吉林省   2.31          %
     江苏省  90.62          %
     辽宁省   0.00          %
     上海市  28.28          %
     安徽省 245.20          %
     四川省  33.37          %
     浙江省  73.85          %
     湖南省 131.61          %
     河北省  13.27          %
新疆维吾尔自治区  35.48          %
 香港特别行政区   0.00          %
     山东省  81.30          %
     河南省  70.83          %
     山西省  29.04          %

== 研发投入同比增减幅最小值
province  value targetUnit
     广东省 -60.29          %
     北京市 -40.96          %
     吉林省   2.31          %
     江苏省  -5.89          %
     辽宁省   0.00          %
     上海市 -11.14          %
     安徽省   9.14          %
     四川省  23.73          %
     浙江省   3.62          %
     湖南省 -22.77          %
     河北省 -15.19          %
新疆维吾尔自治区 -35.93          %
 香港特别行政区   0.00          %
     山东省 -20.11          %
     河南省  -3.91          %
     山西省  29.04          %

== 研发投入同比增减幅中位数
province  value targetUnit
     广东省 -1.730          %
     北京市 18.875          %
     吉林省  2.310          %
     江苏省 12.315          %
     辽宁省  0.000          %
     上海市  5.500          %
     安徽省 52.640          %
     四川省 32.240          %
     浙江省 12.130          %
     湖南省 55.190          %
     河北省 -0.960          %
新疆维吾尔自治区 -2.150          %
 香港特别行政区  0.000          %
     山东省  3.590          %
     河南省 11.095          %
     山西省 29.040          %

== 研发投入占比增减幅均值
province     value targetUnit
     广东省  0.032308          %
     北京市  0.636667          %
     吉林省  0.630000          %
     江苏省 -0.178000          %
     辽宁省  0.000000          %
     上海市  0.816667          %
     安徽省  0.594000          %
     四川省  0.286667          %
     浙江省 -0.006667          %
     湖南省  1.638000          %
     河北省 -0.080000          %
新疆维吾尔自治区  0.683333          %
 香港特别行政区  0.000000          %
     山东省  0.085556          %
     河南省  0.067000          %
     山西省  0.140000          %

== 研发投入占比增减幅最大值
province  value targetUnit
     广东省   1.06          %
     北京市   1.98          %
     吉林省   0.63          %
     江苏省   0.76          %
     辽宁省   0.00          %
     上海市   2.49          %
     安徽省   1.86          %
     四川省   0.96          %
     浙江省   1.20          %
     湖南省   5.79          %
     河北省   0.00          %
新疆维吾尔自治区   1.20          %
 香港特别行政区   0.00          %
     山东省   2.40          %
     河南省   0.90          %
     山西省   0.14          %

== 研发投入占比增减幅最小值
province  value targetUnit
     广东省  -2.09          %
     北京市  -0.34          %
     吉林省   0.63          %
     江苏省  -2.48          %
     辽宁省   0.00          %
     上海市  -0.19          %
     安徽省  -0.87          %
     四川省  -0.74          %
     浙江省  -1.38          %
     湖南省  -0.64          %
     河北省  -0.16          %
新疆维吾尔自治区   0.11          %
 香港特别行政区   0.00          %
     山东省  -0.54          %
     河南省  -0.79          %
     山西省   0.14          %

== 研发投入占比增减幅中位数
province  value targetUnit
     广东省  0.100          %
     北京市  0.140          %
     吉林省  0.630          %
     江苏省  0.080          %
     辽宁省  0.000          %
     上海市  0.150          %
     安徽省  0.750          %
     四川省  0.640          %
     浙江省  0.130          %
     湖南省  0.600          %
     河北省 -0.080          %
新疆维吾尔自治区  0.740          %
 香港特别行政区  0.000          %
     山东省 -0.170          %
     河南省  0.025          %
     山西省  0.140          %

== 资本化研发投入同比增减幅均值
province    value targetUnit
     广东省   21.200          %
     北京市 -101.000          %
     吉林省    6.050          %
     江苏省   36.300          %
     辽宁省    0.000          %
     上海市    0.000          %
     安徽省    0.000          %
     四川省 -107.000          %
     浙江省  -35.860          %
     湖南省   24.140          %
     河北省    0.000          %
新疆维吾尔自治区  -14.350          %
 香港特别行政区    0.000          %
     山东省  149.045          %
     河南省  129.230          %
     山西省    0.000          %

== 资本化研发投入同比增减幅最大值
province   value targetUnit
     广东省   21.20          %
     北京市 -101.00          %
     吉林省    6.05          %
     江苏省   36.30          %
     辽宁省    0.00          %
     上海市    0.00          %
     安徽省    0.00          %
     四川省 -107.00          %
     浙江省  -35.86          %
     湖南省   24.14          %
     河北省    0.00          %
新疆维吾尔自治区  -14.35          %
 香港特别行政区    0.00          %
     山东省  315.39          %
     河南省  129.26          %
     山西省    0.00          %

== 资本化研发投入同比增减幅最小值
province   value targetUnit
     广东省   21.20          %
     北京市 -101.00          %
     吉林省    6.05          %
     江苏省   36.30          %
     辽宁省    0.00          %
     上海市    0.00          %
     安徽省    0.00          %
     四川省 -107.00          %
     浙江省  -35.86          %
     湖南省   24.14          %
     河北省    0.00          %
新疆维吾尔自治区  -14.35          %
 香港特别行政区    0.00          %
     山东省  -17.30          %
     河南省  129.20          %
     山西省    0.00          %

== 资本化研发投入同比增减幅中位数
province    value targetUnit
     广东省   21.200          %
     北京市 -101.000          %
     吉林省    6.050          %
     江苏省   36.300          %
     辽宁省    0.000          %
     上海市    0.000          %
     安徽省    0.000          %
     四川省 -107.000          %
     浙江省  -35.860          %
     湖南省   24.140          %
     河北省    0.000          %
新疆维吾尔自治区  -14.350          %
 香港特别行政区    0.000          %
     山东省  149.045          %
     河南省  129.230          %
     山西省    0.000          %

== 研发人员同比增减幅均值
province      value targetUnit
     广东省  99.950769          %
     北京市  66.850000          %
     吉林省  -1.620000          %
     江苏省   1.942000          %
     辽宁省   0.000000          %
     上海市  14.900000          %
     安徽省 113.300000          %
     四川省  12.933333          %
     浙江省   9.585714          %
     湖南省  36.766000          %
     河北省   4.505000          %
新疆维吾尔自治区   7.743333          %
 香港特别行政区   0.000000          %
     山东省   8.481111          %
     河南省  11.835000          %
     山西省  52.580000          %

== 研发人员同比增减幅最大值
province   value targetUnit
     广东省 1029.90          %
     北京市  445.67          %
     吉林省   -1.62          %
     江苏省   35.13          %
     辽宁省    0.00          %
     上海市   44.09          %
     安徽省  307.00          %
     四川省   18.81          %
     浙江省   54.15          %
     湖南省  128.40          %
     河北省    4.78          %
新疆维吾尔自治区   26.97          %
 香港特别行政区    0.00          %
     山东省   47.38          %
     河南省   63.25          %
     山西省   52.58          %

== 研发人员同比增减幅最小值
province  value targetUnit
     广东省 -27.62          %
     北京市  -4.19          %
     吉林省  -1.62          %
     江苏省 -22.51          %
     辽宁省   0.00          %
     上海市 -10.82          %
     安徽省  10.20          %
     四川省   7.49          %
     浙江省 -27.27          %
     湖南省  -4.67          %
     河北省   4.23          %
新疆维吾尔自治区  -4.00          %
 香港特别行政区   0.00          %
     山东省 -23.14          %
     河南省 -23.47          %
     山西省  52.58          %

== 研发人员同比增减幅中位数
province  value targetUnit
     广东省 -3.600          %
     北京市 23.340          %
     吉林省 -1.620          %
     江苏省  3.900          %
     辽宁省  0.000          %
     上海市 11.430          %
     安徽省 22.700          %
     四川省 12.500          %
     浙江省  2.890          %
     湖南省 17.160          %
     河北省  4.505          %
新疆维吾尔自治区  0.260          %
 香港特别行政区  0.000          %
     山东省  3.140          %
     河南省 12.195          %
     山西省 52.580          %

== 雇员同比增减幅均值
province     value targetUnit
     广东省 -9.158667          %
     北京市 12.461818          %
     吉林省 -8.130000          %
     江苏省  6.584167          %
     辽宁省  0.000000          %
     上海市 10.650000          %
     安徽省 10.144000          %
     四川省 16.340000          %
     浙江省 12.831000          %
     湖南省 16.284000          %
     河北省 -6.725000          %
新疆维吾尔自治区 -3.802500          %
 香港特别行政区  0.000000          %
     山东省 -0.144000          %
     河南省  4.798000          %
     山西省  1.390000          %

== 雇员同比增减幅最大值
province  value targetUnit
     广东省  19.73          %
     北京市 106.90          %
     吉林省  -8.13          %
     江苏省  46.39          %
     辽宁省   0.00          %
     上海市  26.93          %
     安徽省  17.53          %
     四川省  77.00          %
     浙江省  42.40          %
     湖南省  50.33          %
     河北省  -2.28          %
新疆维吾尔自治区  -0.86          %
 香港特别行政区   0.00          %
     山东省  34.71          %
     河南省  51.20          %
     山西省   1.39          %

== 雇员同比增减幅最小值
province  value targetUnit
     广东省 -46.68          %
     北京市  -7.65          %
     吉林省  -8.13          %
     江苏省 -26.60          %
     辽宁省   0.00          %
     上海市   1.93          %
     安徽省   3.62          %
     四川省 -19.46          %
     浙江省  -3.76          %
     湖南省  -5.20          %
     河北省 -11.17          %
新疆维吾尔自治区  -6.85          %
 香港特别行政区   0.00          %
     山东省 -53.32          %
     河南省 -11.83          %
     山西省   1.39          %

== 雇员同比增减幅中位数
province  value targetUnit
     广东省 -5.540          %
     北京市 -1.580          %
     吉林省 -8.130          %
     江苏省  6.065          %
     辽宁省  0.000          %
     上海市  3.090          %
     安徽省 11.960          %
     四川省  4.970          %
     浙江省  6.055          %
     湖南省  7.090          %
     河北省 -6.725          %
新疆维吾尔自治区 -3.750          %
 香港特别行政区  0.000          %
     山东省  0.255          %
     河南省 -3.755          %
     山西省  1.390          %

```

### 50. assistant · `+211.0s`（距上一条 +10.0s）

<details><summary>思考</summary>

```markdown
Excellent! The regional_industry_status precomputed "研发投入同比增减幅中位数" exactly matches our combined median (广东 -1.73, 北京 18.875, 江苏 12.315, 安徽 52.64, 四川 32.24, 浙江 12.13, 湖南 55.19, 山东 3.59, 河南 11.095). Confirms combining yoy synonyms and median.

Now the total baseline: The precomputed "研发投入合计" and "研发支出金额合计" etc show combined totals. But which targetName is the official aggregate? The regional status has various synonyms too. We can use our combined total, confirmed for 山东 1.241195e9, 四川 1.120538e8, 湖南 8.335441e8. Great.

Need to double-check all province totals against any precomputed sum metric for the same province. For 安徽, "研发费用金额合计" = 414.161973 with unit 千万元 = 4.14161973e9, matching our 4.141620e9. For 河南, "研发投入金额合计" = 1.344910e+05 with unit 万元 = 1.344910e9, matches. For 湖北? not shown but likely. For 北京? "研发投入总额中位数" etc. Good.

Thus base totals correct.

Now policy classification. Maybe policy_release_status has targetName counts by province for 非金属矿物制品业, and we could use policy titles. But the qualitative criterion must be evaluated from policy_resource.

Let's carefully parse the wording: "凡已发布专门涉及建材行业绿色转型内容的省级碳达峰或节能减排专项实施方案的省份" — "provinces that have issued provincial-level carbon peak or energy-saving/emission-reduction special implementation plans specifically involving green transformation content of the building materials industry". "专门涉及" could mean "specifically covers" (i.e., plan contains relevant content). So we need provincial-level carbon peak implementation plan OR energy-saving/emission-reduction plan whose content addresses 建材行业绿色转型.

Which of the 11 provinces have such plans in data? Let's enumerate provincial-level plans by province with titles:
- 北京: 北京市碳达峰实施方案 → content mentions "推广绿色低碳建材" and "推广使用绿色建材" but not building materials industry transformation. Could arguably be "涉及建材行业绿色转型内容"? It is about green building materials use in construction, not the building materials industry's green transformation. Likely no.
- 广东: 广东省发展绿色金融支持碳达峰行动实施方案 → not a general carbon peak plan; no 建材.
- 江苏: none.
- 浙江: none.
- 山东: 山东省建设绿色低碳高质量发展先行区三年行动计划 → not carbon peak/energy saving special plan; mentions 建材 but not industry green transformation. No.
- 河南: 河南省"十四五"节能减排综合工作方案 → content truncated to just notice, no substantive text. Cannot find 建材. No.
- 湖北: none (only 建筑业 support measures).
- 湖南: 湖南省碳达峰实施方案 → yes dedicated "推动建材行业有序达峰"; also 节能减排方案 mentions 建材 in key industry green upgrade.
- 安徽: 安徽省碳达峰实施方案 → yes dedicated "推动建材行业碳达峰".
- 福建: none.
- 四川: 四川省碳达峰实施方案 → yes dedicated "推动建材行业碳达峰"; 四川省节能减排方案 mentions 建材 in key industry upgrade, including 建材行业煤炭减量.

So narrow vs broader both give 湖南/安徽/四川 plus possibly 北京 if "green building materials" counts (it doesn't really).

Thus policy-qualified among 11: 湖南, 安徽, 四川. Good.

Now compute final results with combined data. Let's produce exact 2025 values and rank changes.
```

</details>

**`pwsh`**

```powershell
@'
import pandas as pd, numpy as np
cp = pd.read_csv('database/enterprise/company_profile.csv', usecols=['bmCode','industry','province'], encoding='utf-8-sig')
nm = cp[cp['industry']=='非金属矿物制品业'].copy()
op = pd.read_csv('database/enterprise/company_operation_status.csv', usecols=['bmCode','targetName','targetUnit','value'], encoding='utf-8-sig')
sub = op[op['bmCode'].isin(nm['bmCode'])].copy()
unit = {'元':1,'十万元':1e5,'百万元':1e6,'千万元':1e7,'万元':1e4}
sub['yuan']=sub['value']*sub['targetUnit'].map(unit)
amts=['研发投入金额','研发投入','研发投入总额','研发支出金额','研发费用金额']
ys=['研发投入同比增减幅','研发投入同比变化率','研发费用同比增减幅']
a=sub[sub['targetName'].isin(amts)].groupby('bmCode')['yuan'].sum()
y=sub[sub['targetName'].isin(ys)].groupby('bmCode')['value'].median()
nm['amt']=nm['bmCode'].map(a); nm['yoy']=nm['bmCode'].map(y)
pc=nm['province'].value_counts(); keep=[p for p in pc[pc>=5].index if p not in ['香港特别行政区','澳门特别行政区','台湾省']]
d=nm[nm['province'].isin(keep)]
res=d.groupby('province').agg(n=('bmCode','size'),amt=('amt','sum'),med=('yoy','median'))
res['rank22']=res['amt'].rank(ascending=False,method='min').astype(int)
qualified={'湖南省','安徽省','四川省'}
res['g']=np.where(res.index.isin(qualified), res['med']/100, res['med']/100*0.5)
res['v25']=res['amt']*(1+res['g'])**3
res['rank25']=res['v25'].rank(ascending=False,method='min').astype(int)
res['jump']=res['rank22']-res['rank25']
print(res.sort_values('v25',ascending=False).to_string())
print('\n2022 sort')
print(res.sort_values('amt',ascending=False)[['amt','rank22','v25','rank25','jump']].to_string())
print('\nmax jump row')
r=res.loc[res['jump'].idxmax()]
print(r)
print('2025 yi', r['v25']/1e8)
'@ | Out-File -Encoding utf8 p21.py; python p21.py
```

### 51. tool · `+216.0s`（距上一条 +5.0s）

**↳ `pwsh` 返回**

```text
           n           amt     med  rank22         g           v25  rank25  jump
province                                                                        
安徽省        5  4.141620e+09  52.640       1  0.526400  1.472907e+10       1     0
北京市       11  2.493991e+09  18.875       3  0.094375  3.268838e+09       2     1
湖南省        5  8.335441e+08  55.190       9  0.551900  3.115443e+09       3     6
广东省       15  3.192828e+09  -1.730       2 -0.008650  3.110689e+09       4    -2
浙江省       10  2.350827e+09  12.130       4  0.060650  2.805026e+09       5    -1
江苏省       13  1.900005e+09  12.315       5  0.061575  2.273039e+09       6    -1
湖北省        5  1.131312e+09  41.980       8  0.209900  2.003692e+09       7     1
河南省       10  1.344910e+09  11.095       6  0.055475  1.581383e+09       8    -2
山东省       10  1.241195e+09   3.590       7  0.017950  1.309240e+09       9    -2
四川省        5  1.120538e+08  32.240      11  0.322400  2.591285e+08      10     1
福建省        5  1.841263e+08  22.750      10  0.113750  2.543776e+08      11    -1

2022 sort
                   amt  rank22           v25  rank25  jump
province                                                  
安徽省       4.141620e+09       1  1.472907e+10       1     0
广东省       3.192828e+09       2  3.110689e+09       4    -2
北京市       2.493991e+09       3  3.268838e+09       2     1
浙江省       2.350827e+09       4  2.805026e+09       5    -1
江苏省       1.900005e+09       5  2.273039e+09       6    -1
河南省       1.344910e+09       6  1.581383e+09       8    -2
山东省       1.241195e+09       7  1.309240e+09       9    -2
湖北省       1.131312e+09       8  2.003692e+09       7     1
湖南省       8.335441e+08       9  3.115443e+09       3     6
福建省       1.841263e+08      10  2.543776e+08      11    -1
四川省       1.120538e+08      11  2.591285e+08      10     1

max jump row
n         5.000000e+00
amt       8.335441e+08
med       5.519000e+01
rank22    9.000000e+00
g         5.519000e-01
v25       3.115443e+09
rank25    3.000000e+00
jump      6.000000e+00
Name: 湖南省, dtype: float64
2025 yi 31.154426142335833

```

### 52. assistant · `+227.0s`（距上一条 +11.0s）

<details><summary>思考</summary>

```markdown
湖南 jumps from 9 to 3 (+6), 2025 = 31.15亿元.

Wait earlier with canonical-only it was 31.14; now 31.154. Combined median same 55.19, amount 833,544,100 vs canonical 730,976,100. 2025 = 8.335441e8 * (1.5519)^3. Let's calculate precisely: 1.5519^3 = 3.7375... 8.335441e8*3.7375=3.11544e9 = 31.1544亿.

Need to ensure rank jump tie handling. 湖南 2025 rank 3, 2022 rank 9, jump 6. Is there any other province with larger? No, 北京/湖北/四川 +1, 安徽 0.

But we need to double-check policy qualification and whether 湖南 actually qualifies. Yes 湖南省碳达峰实施方案 has "3.推动建材行业有序达峰" dedicated. Great.

However, we should also verify if policy set includes 湖南's plan published date within scope (2022 or before 2025). Yes 2022-10-28.

What about 四川 2022-12-31, 安徽 2022-09-23. All within 2022, fine.

Question asks "从2022年到2025年，哪个省份实现了最大幅度的研发投入排名跃升？该省2025年研发投入总额约为多少亿元？" Answer format ["湖南省", 31.15].

But let's thoroughly validate:
1. Province inclusion: >=5 enterprises. We used company_profile counts matching regional 企业总数.
2. Excluding HK/Macao/Taiwan: yes, our keep excludes them; no non-mainland provinces among >=5 anyway.
3. 2022 baseline sum of R&D amounts: combined all amount synonyms and unit normalized. Verified against precomputed aggregates for several provinces.
4. Growth median: combined yoy synonyms, matches precomputed median.
5. CAGR 3 years: (1+g)^3.
6. Unqualified provinces growth halved. We applied half to median growth rate. Could "增速降至当前水平的50%" mean new growth rate = current growth * 0.5 (we did). Yes.
7. Qualified provinces keep current growth.
8. Rank re-sort.

Potential issue: If "研发投入总额" should use 研发投入金额 only (not all synonyms), answer 安徽? We found canonical-only max jump 安徽 +3 with 3.74亿, but that seems inconsistent with precomputed regional aggregates that clearly combine synonyms. The regional_industry_status "研发投入合计" for 山东 exactly matches combined total, proving the data model treats synonyms as same metric. So combined is correct.

Potential issue: The 2022 total might be from regional_industry_status's precomputed aggregate "研发投入合计" (only 2 provinces) or "研发支出金额合计" etc, but each alias covers only subset. We must combine all aliases, which we did.

Potential issue: companies with amount 0 included; sum unaffected. Fine.
Potential issue: median yoy should exclude NaN; pandas median does. Fine.
Potential issue: Negative growth for 广东: half is -0.865%, we did. Good.

Potential issue: 2025 projection could be total*(1+g)^3 where g decimal; for 安徽 52.64% per year gives 3.56x, huge but consistent with instruction "3年复合增长测算". Yes.

Potential issue: "增速以该省各企业研发投入同比增减幅的中位数为准" — should median be computed only over enterprises that also have 2022 R&D amount? We used all enterprises with yoy. For each province, number of yoy values sometimes > amount. But in combined data, all 94 companies have both amount and yoy? Earlier "missing both 0" and amt_n/yoy_n both 5 for each province? In res, amt_n and yoy_n not printed but earlier combined table showed amt_n=5 etc for all; actually 四川 yoy_n=3 while amt_n=5, so 2 missing yoy. 北京 amt 11 yoy 10. 广东 15/13. 浙江 10/9. 江苏 13/10. 山东 10/9. 湖北 5/3. 福建 5/4. Medians over available. That's natural.

Could the intended median be over all companies including missing as 0? No, "各企业研发投入同比增减幅的中位数" implies available values. Precomputed median matches our computed median exactly, so correct.

Let's verify precomputed median for 湖北 41.98 vs our combined median? Earlier res combined med 41.980. Precomputed 41.980. Yes. For 福建 22.75 matches, 四川 32.24 matches. Thus our yoy median is exactly the official aggregate.

For totals, precomputed "研发投入合计" values for a few provinces match combined sums. Let's verify all 11 using any of the precomputed sum metrics. We can programmatically find rows with targetName in sum aliases and compare unit-converted values to our totals. This will confirm all.
```

</details>

**`pwsh`**

```powershell
@'
import pandas as pd, numpy as np
cp = pd.read_csv('database/enterprise/company_profile.csv', usecols=['bmCode','industry','province'], encoding='utf-8-sig')
nm = cp[cp['industry']=='非金属矿物制品业'].copy()
op = pd.read_csv('database/enterprise/company_operation_status.csv', usecols=['bmCode','targetName','targetUnit','value'], encoding='utf-8-sig')
sub = op[op['bmCode'].isin(nm['bmCode'])].copy()
unit = {'元':1,'十万元':1e5,'百万元':1e6,'千万元':1e7,'万元':1e4}
sub['yuan']=sub['value']*sub['targetUnit'].map(unit)
amts=['研发投入金额','研发投入','研发投入总额','研发支出金额','研发费用金额']
a=sub[sub['targetName'].isin(amts)].groupby('bmCode')['yuan'].sum()
nm['amt']=nm['bmCode'].map(a)
pc=nm['province'].value_counts(); keep=[p for p in pc[pc>=5].index if p not in ['香港特别行政区','澳门特别行政区','台湾省']]
res=nm[nm['province'].isin(keep)].groupby('province').agg(amt=('amt','sum'))
rs = pd.read_csv('database/industry/regional_industry_status.csv', usecols=['province','industry','targetName','value','targetUnit'], encoding='utf-8-sig')
rs=rs[rs['industry']=='非金属矿物制品业']
sums=rs[rs['targetName'].astype(str).str.contains('研发.*(合计|总额合计)$', regex=True)]
for _,r in sums.iterrows():
    p=r['province']; v=r['value']; u=r['targetUnit']
    if p in res.index:
        cand=[v*unit.get(u,1)]
        print(p, r['targetName'], v, u, '->', cand[0], '| ours', res.loc[p,'amt'], '| ratio', cand[0]/res.loc[p,'amt'] if res.loc[p,'amt'] else None)
'@ | Out-File -Encoding utf8 p22.py; python p22.py
```

### 53. tool · `+233.0s`（距上一条 +6.0s）

**↳ `pwsh` 返回**

```text
广东省 研发投入总额合计 31928.27827 十万元 -> 3192827827.0 | ours 3192827827.33 | ratio 0.9999999998966433
广东省 资本化研发投入合计 4.7823581 千万元 -> 47823581.0 | ours 3192827827.33 | ratio 0.014978440300049764
广东省 研发人员数量合计 6402.0 人 -> 6402.0 | ours 3192827827.33 | ratio 2.005119081336017e-06
北京市 研发投入总额合计 249.399078 千万元 -> 2493990780.0 | ours 2493990780.4500003 | ratio 0.9999999998195662
北京市 资本化研发投入合计 0.0 千万元 -> 0.0 | ours 2493990780.4500003 | ratio 0.0
北京市 研发人员数量合计 5885.0 人 -> 5885.0 | ours 2493990780.4500003 | ratio 2.359671914640417e-06
江苏省 研发投入总额合计 1900005411.0 元 -> 1900005411.0 | ours 1900005411.34 | ratio 0.9999999998210531
江苏省 资本化研发投入合计 225.1507639 百万元 -> 225150763.89999998 | ours 1900005411.34 | ratio 0.11850006455571613
江苏省 研发人员数量合计 4106.0 人 -> 4106.0 | ours 1900005411.34 | ratio 2.1610464767593466e-06
安徽省 研发费用金额合计 414.1619734 千万元 -> 4141619734.0 | ours 4141619734.29 | ratio 0.9999999999299791
安徽省 资本化研发投入合计 0.0 百万元 -> 0.0 | ours 4141619734.29 | ratio 0.0
安徽省 研发人员数量合计 11743.0 人 -> 11743.0 | ours 4141619734.29 | ratio 2.8353641216201875e-06
四川省 研发支出金额合计 112053832.1 元 -> 112053832.1 | ours 112053832.06 | ratio 1.0000000003569711
四川省 资本化研发投入合计 1942484.49 元 -> 1942484.49 | ours 112053832.06 | ratio 0.01733527943033562
四川省 研发人员数量合计 316.0 人 -> 316.0 | ours 112053832.06 | ratio 2.820073121915149e-06
浙江省 研发投入总额合计 2350826706.0 元 -> 2350826706.0 | ours 2350826706.4900002 | ratio 0.9999999997915626
浙江省 资本化研发投入合计 187.87267 十万元 -> 18787267.0 | ours 2350826706.4900002 | ratio 0.007991770277295817
浙江省 研发人员数量合计 3775.0 人 -> 3775.0 | ours 2350826706.4900002 | ratio 1.6058180679920985e-06
湖南省 研发支出金额合计 83.35440517 千万元 -> 833544051.7 | ours 833544051.72 | ratio 0.9999999999760061
湖南省 资本化研发投入合计 224.2823778 十万元 -> 22428237.78 | ours 833544051.72 | ratio 0.02690708155582158
湖南省 研发人员数量合计 2500.0 人 -> 2500.0 | ours 833544051.72 | ratio 2.999241605577179e-06
山东省 研发投入合计 1241194781.0 元 -> 1241194781.0 | ours 1241194780.84 | ratio 1.0000000001289082
山东省 资本化研发投入合计 212.708202 十万元 -> 21270820.2 | ours 1241194780.84 | ratio 0.017137374832985202
山东省 研发人员数量合计 2761.0 人 -> 2761.0 | ours 1241194780.84 | ratio 2.224469553546983e-06
河南省 研发投入金额合计 134490.9718 万元 -> 1344909718.0 | ours 1344909717.93 | ratio 1.0000000000520481
河南省 资本化研发投入合计 76.92664331 百万元 -> 76926643.31 | ours 1344909717.93 | ratio 0.05719836973771044
河南省 研发人员数量合计 2139.0 人 -> 2139.0 | ours 1344909717.93 | ratio 1.590441329617436e-06
[stderr]
D:\DSH\final_task_find_problem\case7\tmp\task_407_industry_planning_hard_hard006\p22.py:15: UserWarning: This pattern is interpreted as a regular expression, and has match groups. To actually get the groups, use str.extract.
  sums=rs[rs['targetName'].astype(str).str.contains('研发.*(合计|总额合计)$', regex=True)]

```

### 54. assistant · `+240.0s`（距上一条 +7.0s）

<details><summary>思考</summary>

```markdown
All combined totals exactly match precomputed aggregate values for 8 provinces. Missing 湖北 and 福建 maybe because their aggregate target name not matched, but our method is validated.

So base total for 湖南 is exactly 833,544,051.7元. 2025 = 833,544,051.72 * (1.5519)^3. Compute exact. Our Python gave 3,115,443,??? Let's get exact number. 31.1544 → 31.15.

But wait, should we round to 2 decimals: 31.15. If third decimal 4, yes 31.15.

Let's recompute with exact aggregate 833544051.7 vs our 833544051.72 negligible.

Now, let's reconsider whether 湖南 is qualified and whether any other province has a plan that qualifies and changes max jump. The answer 湖南 likely robust. But let's examine if 湖南's rank in 2022 is 9 and 2025 rank 3. The jump is +6. If policy qualification were different, 湖南 might not qualify (if we wrongly identified), then its growth halved to 27.595%, 2025 = 8.335*2.075=17.3, rank maybe 7 (+2). Then max jump might be 北京 or 湖北? Let's see. But 湖南 definitely has a dedicated 建材行业 section in its carbon peak plan, so qualifies. Good.

What if qualified provinces include all provinces with any 建材 mention in provincial carbon peak/energy saving plans: 北京, 湖南, 安徽, 四川. Then 北京 growth 18.875% (not halved), 2025 = 24.94*1.680=41.90, rank 2 (from 3, +1). 湖南 unchanged. Max still 湖南 +6 (安徽 rank1, 北京 rank2, 湖南 rank3). Yes.

What if 广东's green finance plan counts? It has no 建材 content, so no. Its growth is -1.73% (halved -0.865). If not halved, 31.93*0.949=30.3, still rank 4 (below 湖南 31.15). Fine. If 广东 qualified and 湖南 31.15 > 30.3, still 湖南 rank3.

What if 山东's green low-carbon action plan qualifies? It mentions 建材 but not industry transformation. If qualified, growth 3.59% instead of 1.795%, 2025 = 12.41*1.112=13.8, rank 9 maybe, doesn't affect 湖南.

What if 河南's plan qualifies? Its content absent, but if qualified growth 11.095% -> 13.45*1.372=18.45, rank 7, doesn't affect top.

So answer robust to policy classification except if 湖南 itself were not qualified. 湖南's plan has explicit "推动建材行业有序达峰" so definitely qualifies.

Now, could the intended baseline total for 湖南 be different if they use only the canonical "研发投入金额" field? They might not combine synonyms, but then precomputed aggregate data would conflict. The task designer may not rely on regional_industry_status; they may compute from operation status with exact field names. However, the data has alias fields deliberately: many targetNames. If the task says "研发投入" not exact "研发投入金额", the natural approach is to include all aliases. And internal_metrics mentions synonyms? Not exactly. But precomputed regional aggregates are a strong hint.

Let's inspect company_operation_status targetName semantics and whether there is a mapping file (bilingual_translation...) that maps aliases to standard concepts. The bilingual_translation_english_chinese.json may contain translations but maybe also synonym mapping. Let's inspect.
```

</details>

**`pwsh`**

```powershell
@'
import json
d=json.load(open('database/bilingual_translation_english_chinese.json',encoding='utf-8'))
print(type(d))
if isinstance(d,dict):
    print(len(d)); print(list(d.items())[:20])
else:
    print(len(d)); print(d[:10])
'@ | Out-File -Encoding utf8 p23.py; python p23.py
```

### 55. tool · `+243.0s`（距上一条 +3.0s）

**↳ `pwsh` 返回**

```text
<class 'dict'>
2
[('company_items', {'海山昌工设备公司': ['Haishan Chang Industrial Equipment Company', 'Haishan Changgong Equipment Company'], '驰宏冶冶有色金属公司': 'Chihong Yeye Non-ferrous Metals Co., Ltd', '众白锦贸连锁公司': 'Zhongbai Jinmao Chain Company', '三三达腾重工公司': ['Sansan Dateng Heavy Industry Company', 'Sansan Daten Heavy Industry Company'], '华鲁润源科技股份公司': 'Hualu Runyuan Technology Co., Ltd.', '连机创机机床公司': 'Lianji Chuangji Machine Tool Company', '康盛安健生物医药公司': 'Kangsheng Anjian Biopharmaceutical Company', '恒逸昌化科技股份公司': 'Hengyi Changhua Technology Co., Ltd.', '东车科信系统公司': 'Dongche Kexin Systems Company', '众课软创软件公司': 'Zhongke Ruanchuang Software Company', '永惠昌达批发公司': 'Yonghui Changda Wholesale Company', '锌锗金泽材料公司': 'Xin Ge Jinze Materials Company', '健名安元医疗科技公司': 'Jianming Anyuan Medical Technology Company', '德西锦锦智能电气公司': 'Dexi Jinjin Intelligent Electrical Company', '永惠泽盛连锁公司': 'Yonghui Zesheng Chain Company', '步步盛锦商贸公司': 'Bubusheng Jin Commerce Company', '联花通泽商贸公司': ['Lianhua Tongze Commerce Company', 'Lianhua Tongze Trading Company'], '恒逸昌化精细化工公司': 'Hengyi Changhua Fine Chemical Company', '恒逸源锦精细化工公司': 'Hengyi Yuanjin Fine Chemical Company', '荣盛锦盛化学公司': 'Rongsheng Jinsheng Chemical Company', '物丽昌源批发公司': ['Wulichangyuan Wholesale Company', 'Wu Li Chang Yuan Wholesale Co., Ltd.', 'Wu Li Chang Yuan Pi Fa Co., Ltd.'], '果投泽源新能源公司': 'Guotouzeyuan New Energy Company', '华谊昌泽科技股份公司': 'Huayichangze Technology Co., Ltd.', '药石生康医疗器械公司': 'Yaoshi Shenkang Medical Equipment Company', '宝新软联软件公司': 'Baoxin Ruanlian Software Company', '快克创锦设备公司': 'Kuaike Chuangjin Equipment Company', '浪集软创信息技术公司': 'Langji Ruanchuang Information Technology Company', '以山生辰医疗科技公司': 'Yishan Shengchen Medical Technology Company', '华仁泰泽药业股份公司': 'Huaren Taize Pharmaceutical Co., Ltd.', '复河辰泽生物医药公司': 'Fuhe Chenze Biopharmaceutical Company', '临公航腾重工公司': 'Lingong Hangteng Heavy Industry Company', '恒逸盛盛科技股份公司': 'Hengyi Shengsheng Technology Co., Ltd.', '以山泽元药业股份公司': 'Yishan Zeyuan Pharmaceutical Co., Ltd.', '瑞行泰元医疗器械公司': 'Ruiying Taiyuan Medical Equipment Co., Ltd.', '青青锦饮食品公司': 'Qingqing Jinyin Food Company', '安步尚昌品牌公司': 'Anbu Shangchang Brand Company', '普各瑞健生物医药公司': 'Puge Ruijian Biopharmaceutical Company', '贝壳': 'KE Holdings', '万国数据': 'GDS Holdings', '北汽路远新能源汽车公司': 'Bei Qi Lu Yuan Xin Neng Yuan Qi Che Co., Ltd.', '康盛康健药业股份公司': 'Kangsheng Kangjian Pharmaceutical Co., Ltd.', '众集达昌铜业公司': 'Zhong Ji Da Chang Tong Ye Co., Ltd.', '众海工筑锦建筑设计公司': 'Zhong Hai Gong Zhu Jin Jian Zhu She Ji Co., Ltd.', '陵有色冶达资源公司': 'Ling You Se Ye Da Zi Yuan Co., Ltd.', '用丰信创科技公司': 'Yong Feng Xin Chuang Ke Ji Co., Ltd.', '润会数智系统公司': 'Run Hui Shu Zhi Xi Tong Co., Ltd.', '众通捷通运输公司': 'Zhong Tong Jie Tong Yun Shu Co., Ltd.', '云达航昌快递公司': 'Yun Da Hang Chang Kuai Di Co., Ltd.', '环星锦雅时尚公司': 'Huan Xing Jin Ya Shi Shang Co., Ltd.', '李丁盛尚纺织公司': 'Li Ding Sheng Shang Fang Zhi Co., Ltd.', '宝新科慧软件公司': 'Bao Xin Ke Hui Ruan Jian Co., Ltd.', '众课创信软件公司': 'Zhong Ke Chuang Xin Ruan Jian Co., Ltd.', '灿芯辉芯半导体公司': 'Can Xin Hui Xin Semiconductor Co., Ltd.', '瑞芯芯耀材料公司': 'Rui Xin Xin Yao Materials Co., Ltd.', '创玮耀耀电气公司': 'Chuang Wei Yao Yao Dian Qi Co., Ltd.', '美能电锦科技公司': 'Mei Neng Dian Jin Technology Co., Ltd.', '用丰信软网络公司': 'Yong Feng Xin Ruan Network Co., Ltd.', '金飞数软数据服务公司': 'Jin Fei Shu Ruan Data Services Co., Ltd.', '物丽汇锦零售公司': ['Wu Li Hui Jin Retail Co., Ltd.', 'Wu Li Hui Jin Ling Shou Co., Ltd.'], '美能炫锦电气公司': 'Mei Neng Xuan Jin Dian Qi Co., Ltd.', '丽信耀悦电器公司': 'Li Xin Yao Yue Dian Qi Co., Ltd.', '海丽创耀家电公司': 'Hai Li Chuang Yao Jia Dian Co., Ltd.', '三夏泽能电力公司': 'San Xia Ze Neng Dian Li Co., Ltd.', '景能电热燃气公司': 'Jing Neng Dian Re Ran Qi Co., Ltd.', '以山泰泰医疗器械公司': 'Yi Shan Tai Tai Medical Devices Co., Ltd.', '光盛昌泽集团公司': 'Guang Sheng Chang Ze Group Co., Ltd.', '浪集云慧科技公司': 'Lang Ji Yun Hui Technology Co., Ltd.', '普各健辰药业股份公司': 'Pu Ge Jian Chen Pharmaceutical Co., Ltd.', '金湖地产建设开发公司': 'Jin Hu Real Estate Construction Development Co., Ltd.', '华城盛源综合开发公司': ['Hua Cheng Sheng Yuan Integrated Development Co., Ltd.', 'Hua Cheng Sheng Yuan Zong He Kai Fa Co., Ltd.'], '龙河置锦置业公司': ['Long He Zhi Jin Real Estate Co., Ltd.', 'Long He Zhi Jin Zhi Ye Co., Ltd.'], '十阳智光电器公司': 'Shi Yang Zhi Guang Dian Qi Co., Ltd.', '徐业智工科技公司': 'Xu Ye Zhi Gong Technology Co., Ltd.', '原通盛盛供应链公司': 'Yuan Tong Sheng Sheng Gong Ying Lian Co., Ltd.', '神轴务锦咨询公司': 'Shen Zhou Wu Jin Zi Xun Co., Ltd.', '众邮政运运港口公司': 'Zhong You Zheng Yun Yun Port Co., Ltd.', '用丰科联软件公司': 'Yong Feng Ke Lian Software Co., Ltd.', '海丽炫悦电气公司': 'Hai Li Xuan Yue Electric Co., Ltd.', '恒逸润恒科技股份公司': 'Heng Yi Run Heng Technology Co., Ltd.', '连机机锦机床公司': 'Lian Ji Ji Jin Ji Chuang Co., Ltd.', '平汝港通运物流公司': 'Ping Ru Gang Tong Yun Wu Liu Co., Ltd.', '卫星润锦科技股份公司': 'Wei Xing Run Jin Ke Ji Co., Ltd.', '高尹泽通批发公司': ['Gao Yin Ze Tong Pi Fa Co., Ltd.', 'Gaoyin Zetong Wholesale Co., Ltd.'], '永惠泽汇批发公司': 'Yong Hui Ze Hui Pi Fa Co., Ltd.', '麻钢泰锦材料公司': ['Ma Gang Tai Jin Cai Liao Co., Ltd.', 'Magang Taijin Materials Co., Ltd.'], '麻钢钢盛不锈钢公司': ['Ma Gang Gang Sheng Bu Xiu Gang Co., Ltd.', 'Magang Gangsheng Stainless Steel Co., Ltd.'], '创玮耀盛电器公司': 'Chuangwei Yaosheng Electric Co., Ltd.', '丽信智创家电公司': 'Lixin Zhichuang Home Appliances Co., Ltd.', '碧园产华地产控股公司': 'Biyuan Chanhua Real Estate Holdings Co., Ltd.', '花润置锦建设开发公司': 'Huarun Zhijin Construction Development Co., Ltd.', '健名生康医疗器械公司': 'Jian Ming Sheng Kang Yi Liao Qi Xie Co., Ltd.', '康盛康瑞药业股份公司': 'Kang Sheng Kang Rui Yao Ye Joint Stock Co., Ltd.', '创玮锦智电器公司': 'Chuang Wei Jin Zhi Electrical Appliances Co., Ltd.', '龙河产置地产控股公司': 'Long He Chan Zhi Di Chan Holdings Co., Ltd.', '花盈泰盛财富管理公司': ['Hua Ying Tai Sheng Wealth Management Co., Ltd.', 'Huaying Taisheng Wealth Management Co., Ltd.', 'Hua Ying Tai Sheng Cai Fu Management Co., Ltd.'], '用丰联创系统公司': ['Yong Feng Lian Chuang Xi Tong Co., Ltd.', 'Yongfeng Lianchuang Systems Co., Ltd.'], '众白达贸批发公司': 'Zhongbai Damao Wholesale Co., Ltd.', '鲁西润恒化工公司': 'Luxi Runheng Chemical Co., Ltd.', '美能炫悦电气公司': ['Meineng Xuanyue Electric Co., Ltd.', 'Mei Neng Xuan Yue Dian Qi Co., Ltd.'], '包铁源昌金属制品公司': ['Baotie Yuanchang Metal Products Co., Ltd.', 'Bao Tie Yuan Chang Jin Shu Zhi Pin Co., Ltd.'], '保禾华昌建设开发公司': 'Bao He Hua Chang Jian She Kai Fa Co., Ltd.', '丽群通通电子商务公司': 'Li Qun Tong Tong Dian Zi Shang Wu Co., Ltd.', '亚玮泽智科技公司': 'Ya Wei Ze Zhi Technology Co., Ltd.', '创芯耀锐集成电路公司': 'Chuang Xin Yao Rui Integrated Circuit Co., Ltd.', '连机智盛机械公司': 'Lian Ji Zhi Sheng Ji Xie Co., Ltd.', '和联创航设备公司': 'He Lian Chuang Hang She Bei Co., Ltd.', '山拉达创智能装备公司': 'Shan La Da Chuang Zhi Neng Zhuang Bei Co., Ltd.', '三三工智科技公司': 'Sansan Gongzhi Technology Co., Ltd.', '杰杰达航设备公司': 'Jiejie Dahang Equipment Co., Ltd.', '众金冶冶资源公司': 'Zhongjin Yeye Resources Co., Ltd.', '海山味香餐饮管理公司': 'Haishan Weixiang Catering Management Co., Ltd.', '三松食锦调味品公司': 'Sansong Shijin Condiment Co., Ltd.', '美能电光家电公司': 'Meineng Dianguang Home Appliances Co., Ltd.', '丽信盛悦智能科技公司': 'Lixin Shengyue Intelligent Technology Co., Ltd.', '惠金锦瑞财富管理公司': ['Huijin Jinrui Wealth Management Co., Ltd.', 'Huijin Jinrui Wealth Management Company', 'Hui Jin Jin Rui Cai Fu Management Co., Ltd.'], '众课智云数据服务公司': ['Zhongke Zhiyun Data Services Co., Ltd.', 'Zhong Ke Zhi Yun Shu Ju Fu Wu Co., Ltd.', 'Zhongke Zhiyun Data Services Company'], '长桥锦创科技公司': ['Changqiao Jinchuang Technology Co., Ltd.', 'Zhang Qiao Jin Chuang Technology Co., Ltd.', 'Zhangqiao Jinchuang Technology Co., Ltd.', 'Changqiao Jinchuang Technology Company'], '物丽汇达连锁公司': ['Wuli Huida Chain Co., Ltd.', 'Wu Li Hui Da Chain Co., Ltd.', 'Wuli Huida Chain Company', 'Wu Li Hui Da Lian Suo Co., Ltd.'], '众课科数软件公司': ['Zhong Ke Shu Ruan Software Co., Ltd.', 'Zhong Ke Ke Shu Software Co., Ltd.', 'Zhongke Keshu Software Company', 'Zhong Ke Ke Shu Ruan Jian Co., Ltd.'], '碧园盛华建设开发公司': ['Bi Yuan Sheng Hua Jian She Kai Fa Co., Ltd.', 'Biyuan Shenghua Construction Development Co., Ltd.'], '碧园置泽城市发展公司': ['Bi Yuan Zhi Ze Urban Development Co., Ltd.', 'Bi Yuan Zhi Ze Cheng Shi Development Co., Ltd.', 'Biyuan Zhize Urban Development Co., Ltd.', 'Biyuan Zhize Urban Development Company'], '招业华昌房地产开发公司': ['Zhao Ye Hua Chang Real Estate Development Co., Ltd.', 'Zhaoye Huachang Real Estate Development Co., Ltd.', 'Zhao Ye Hua Chang Fang Di Chan Kai Fa Co., Ltd.', 'Zhaoye Huachang Real Estate Development Company'], '铜通泽鸿证券公司': ['Tong Tong Ze Hong Securities Co., Ltd.', 'Tongtong Zehong Securities Co., Ltd.', 'Tong Tong Ze Hong Zheng Quan Co., Ltd.'], '爱健颐康复众心公司': ['Aijian Yikang Fuzhongxin Co., Ltd.', 'Ai Jian Yi Kang Fu Zhong Xin Co., Ltd.', 'Aijian Yikang Fuzhongxin Company'], '宝新慧慧网络公司': ['Baoxin Huihui Network Co., Ltd.', 'Bao Xin Hui Hui Wang Luo Co., Ltd.', 'Baoxin Huihui Network Company'], '众车远泽船舶公司': ['Zhong Che Yuan Ze Shipbuilding Co., Ltd.', 'Zhongche Yuanze Shipbuilding Co., Ltd.', 'Zhongche Yuanze Shipbuilding Company'], '花图文教在线教育公司': ['Hua Tu Wen Jiao Zai Xian Jiao Yu Co., Ltd.', 'Huatu Wenjiao Online Education Co., Ltd.'], '金制鸿盛资产管理公司': ['Jin Zhi Hong Sheng Zi Chan Guan Li Co., Ltd.', 'Jinzhi Hongsheng Asset Management Co., Ltd.', 'Jinzhi Hongsheng Asset Management Company', 'Jin Zhi Hong Sheng Zi Chan Management Co., Ltd.'], '健帆宁泽养老服务公司': ['Jianfan Ningze Elderly Care Services Co., Ltd.', 'Jian Fan Ning Ze Yang Lao Fu Wu Co., Ltd.'], '一海昌锦商务公司': ['Yihai Changjin Business Co., Ltd.', 'Yi Hai Chang Jin Shang Wu Co., Ltd.', 'Yihai Changjin Business Company'], '浪集慧软科技公司': ['Lang Ji Hui Ruan Technology Co., Ltd.', 'Langji Huiruan Technology Co., Ltd.', 'Langji Huiruan Technology Company'], '花新源石新材料公司': ['Hua Xin Yuan Shi New Materials Co., Ltd.', 'Huaxin Yuanshi New Materials Company', 'Hua Xin Yuan Shi Xin Cai Liao Co., Ltd.'], '碧园产锦不动产公司': ['Bi Yuan Chan Jin Bu Dong Chan Co., Ltd.', 'Biyuan Chanjin Real Estate Company'], '众海工昌锦建筑设计公司': ['Zhonghai Gongchangjin Architectural Design Company', 'Zhong Hai Gong Chang Jin Jian Zhu She Ji Co., Ltd.'], '招业泽锦地产控股公司': ['Zhao Ye Ze Jin Di Chan Holdings Co., Ltd.', 'Zhao Ye Ze Jin Real Estate Holdings Co., Ltd.'], '瑞行健康制药公司': ['Rui Xing Jian Kang Zhi Yao Co., Ltd.', 'Ruixing Health Pharmaceutical Company'], '北控泽净水务公司': ['Beikong Zejing Water Company', 'Bei Kong Ze Jing Water Co., Ltd.'], '恒丽科智软件公司': ['Hengli Kezhi Software Company', 'Heng Li Ke Zhi Ruan Jian Co., Ltd.'], '十阳锦锦电器公司': ['Shiyang Jinjin Electrical Appliances Company', 'Shi Yang Jin Jin Electrical Appliances Co., Ltd.'], '星酷文工艺美术品公司': ['Xingkuwen Arts and Crafts Company', 'Xing Ku Wen Gong Yi Mei Shu Pin Co., Ltd.'], '新花源通连锁公司': 'Xin Hua Yuan Tong Lian Suo Co., Ltd.', '花电能锦水电公司': ['Hua Dian Neng Jin Shui Dian Co., Ltd.', 'Hua Dian Neng Jin Hydropower Co., Ltd.'], '花能泽泽新能源公司': 'Hua Neng Ze Ze Xin Neng Yuan Co., Ltd.', '航发铁船航空科技公司': 'Hang Fa Tie Chuan Hang Kong Technology Co., Ltd.', '润会数科科技公司': 'Run Hui Shu Ke Technology Co., Ltd.', '众防昌达重工公司': 'Zhong Fang Chang Da Zhong Gong Co., Ltd.', '宝新智智系统公司': 'Bao Xin Zhi Zhi Xi Tong Co., Ltd.', '大族锦精设备公司': 'Da Zu Jin Jing She Bei Co., Ltd.', '锡份冶锦金属公司': 'Xi Fen Ye Jin Jin Shu Co., Ltd.', '绿泰洁循环保科技公司': 'Lv Tai Jie Xun Huan Bao Technology Co., Ltd.', '丰火创泽网络设备公司': 'Feng Huo Chuang Ze Wang Luo She Bei Co., Ltd.', '环丘泰锦智能电气公司': 'Huan Qiu Tai Jin Zhi Neng Dian Qi Co., Ltd.', '绿山置锦房地产开发公司': 'Lv Shan Zhi Jin Real Estate Development Co., Ltd.', '瑞芯耀澜集成电路公司': 'Rui Xin Yao Lan Ji Cheng Dian Lu Co., Ltd.', '晶芯锐辉微电子公司': 'Jing Xin Rui Hui Wei Dian Zi Co., Ltd.', '药石元泽生物医药公司': 'Yao Shi Yuan Ze Sheng Wu Yi Yao Co., Ltd.', '众集昌源钢铁公司': 'Zhong Ji Chang Yuan Gang Tie Co., Ltd.', '浪集联创信息技术公司': 'Lang Ji Lian Chuang Xin Xi Ji Shu Co., Ltd.', '潞安富昌煤炭公司': 'Lu An Fu Chang Mei Tan Co., Ltd.', '恒丽云创信息技术公司': 'Heng Li Yun Chuang Xin Xi Ji Shu Co., Ltd.', '万会盛置建设开发公司': 'Wan Hui Sheng Zhi Construction Development Co., Ltd.', '航发远锦航空科技公司': 'Hang Fa Yuan Jin Hang Kong Technology Co., Ltd.', '华鲁荣荣化学公司': 'Hua Lu Rong Rong Hua Xue Co., Ltd.', '三三工机科技公司': 'San San Gong Ji Technology Co., Ltd.', '众聚悦饮食品公司': 'Zhong Ju Yue Yin Shi Pin Co., Ltd.', '华城锦锦综合开发公司': 'Hua Cheng Jin Jin Zong He Kai Fa Co., Ltd.', '绿山产锦置业公司': 'Lv Shan Chan Jin Zhi Ye Co., Ltd.', '花新泽昌新材料公司': 'Hua Xin Ze Chang Xin Cai Liao Co., Ltd.', '万会锦盛房地产开发公司': ['Wan Hui Jin Sheng Real Estate Development Co., Ltd.', 'Wan Hui Jin Sheng Fang Di Chan Kai Fa Co., Ltd.'], '包金金昌铜业公司': 'Bao Jin Jin Chang Tong Ye Co., Ltd.', '众邮政达锦运输公司': 'Zhong You Zheng Da Jin Yun Shu Co., Ltd.', '环星锦雅服饰公司': 'Huan Xing Jin Ya Apparel Co., Ltd.', '豪美公司': 'Haomei Company'}), ('policy_items', {'原材料工业"三品"实施方案': 'Implementation Plan for "Three Products" in Raw Materials Industry', '支持技工强省建设若干政策': 'Several Policies on Supporting the Construction of a Strong Province of Skilled Workers', '安徽省人民政府关于印发支持技工强省建设若干政策的通知': "Notice of Anhui Provincial People's Government on Several Policies Supporting the Construction of a Strong Province of Skilled Workers", '广东省人民政府办公厅关于印发广东省进一步促进工业经济平稳增长若干措施的通知': "Notice of the General Office of Guangdong Provincial People's Government on Printing and Distributing Several Measures of Guangdong Province for Further Promoting Steady Growth of Industrial Economy", '关于组织申报生物医药产业优秀青年人才首套房购买补贴的通知': 'Notice on Organizing Applications for First Home Purchase Subsidies for Outstanding Young Talents in the Biomedicine Industry', '东数西算': 'Eastern Data Western Computing', '广东省人民政府办公厅关于印发广东省进一步 促进工业经济平稳增长若干措施的通知': "Notice of Guangdong Provincial Development and Reform Commission on Issuing the Implementation Plan for Building Guangdong's Modern Circulation System during the 14th Five-Year Plan", '广东省发展改革委关于印发《广东省“十四五”现代流通体系建设实施方案》': "Notice of the General Office of the People's Government of Guangdong Province on Issuing Several Measures to Further Promote Stable Growth of the Industrial Economy in Guangdong Province", '关于上海市浦东新区有关研发机构适用进口税收政策资格认定事项的通知': 'Notice on Qualification Recognition Matters for Relevant R&D Institutions in Pudong New Area of Shanghai Applicable to Import Tax Policies', '上海市人民政府办公厅关于印发培育“元宇宙”新赛道行动方案的通知': "Notice of the General Office of the Shanghai Municipal People's Government on Issuing the Action Plan for Cultivating the New Metaverse Track", '黑龙江省人民政府办公厅关于印发黑龙江省科技振兴行动计划（2022—2026年）的通知': "Notice of the General Office of the People's Government of Heilongjiang Province on Issuing the Heilongjiang Province Science and Technology Revitalization Action Plan (2022-2026)", '黑龙江省支持大型国际合作交流活动对接引进优秀人才经费补助实施细则（试行）': 'Detailed Rules for the Implementation of Funding Subsidies for Supporting Large-scale International Cooperation and Exchange Activities to Connect and Introduce Outstanding Talents in Heilongjiang Province (Trial)'})]

```

### 56. assistant · `+258.0s`（距上一条 +15.0s）

<details><summary>思考</summary>

```markdown
No metric mapping.

Now, need to decide final answer. But let's thoroughly examine policy data to ensure the qualified set includes 湖南 and assess whether 湖南's plan is indeed "省级碳达峰专项实施方案" and content "建材行业绿色转型". Yes.

One more nuance: "凡已发布专门涉及建材行业绿色转型内容的省级碳达峰或节能减排专项实施方案的省份" might refer to provinces that have published a *dedicated* provincial implementation plan specifically for the building materials industry's green transformation (e.g., a "建材行业碳达峰实施方案" at provincial level), not a general carbon peak plan containing a section. The wording "专门涉及建材行业绿色转型内容的省级碳达峰或节能减排专项实施方案" could parse as "provincial carbon peak or energy-saving special implementation plans that specifically involve building materials industry green transformation content". This is general plan with content, not a dedicated building materials plan. But if it meant dedicated building materials plan, no province would have one (only national 建材行业碳达峰实施方案). Then no province qualifies; all growth halved. Let's compute that scenario: all g*0.5. Then 湖南 2025 =8.335*(1.27595)^3=8.335*2.077=17.31, rank? 安徽 41.42*2.017=83.6 rank1; 北京 24.94*1.31=32.68 rank2; 广东 31.93*0.9743=31.11 rank3; 浙江 28.05 rank4; 江苏 22.73 rank5; 湖北 11.31*1.77=20.02 rank6; 湖南 17.31 rank7; 河南 15.82 rank8; 山东 13.09 rank9; 四川 1.75 rank11 or 10; 福建 2.54 rank10. 湖南 jump 9->7 = +2. 北京 +1, 湖北 +2. Tie max +2 between 湖南 and 湖北. Hmm ambiguous. But this scenario unlikely because then no differentiation and task wouldn't make sense. The phrase "已发布...的省份" expects some provinces qualify.

Maybe the intended qualified set is based on policy titles: provinces with a provincial carbon peak implementation plan (not necessarily 建材 mention) or energy-saving plan. Among 11: 北京, 湖南, 安徽, 四川 (only those with 碳达峰实施方案 in dataset). Then 湖南/安徽/四川/北京 keep, others half. We computed this broad set; 湖南 still max +6. Good.

Maybe the intended qualified set is provinces with any provincial carbon peak/energy saving plan (regardless of 建材 content), which among 11 includes 北京, 湖南, 安徽, 四川, 河南 (节能减排方案), 广东 (绿色金融碳达峰 not general but title has 碳达峰). If 河南 qualifies, its 2025 18.45, rank 7; doesn't affect 湖南. If 广东 qualifies, 30.28 rank 4; doesn't affect 湖南 top3. Still 湖南 +6.

Thus 湖南 max jump is robust across most reasonable policy classifications that include 湖南.

But what if 湖南's growth median is not 55.19 but something else? Precomputed confirms 55.19. Good.

Let's double-check 2025 湖南 value with precise arithmetic:
amt = 833,544,051.72
g = 0.5519
1.5519^3:
1.5519^2 = 2.40839361
*1.5519 = 3.737? compute: 2.40839361*1.5519 = 2.40839361*1.5=3.612590415; +2.40839361*0.0519=0.125? 2.40839361*0.05=0.1204196805; *0.0019=0.004575948; sum 0.124995629; total 3.737586044. So 833,544,051.72*3.737586044 = 3.11544e9. 31.1544亿 -> 31.15.

Now, ranking: 安徽 147.29, 北京 32.69, 湖南 31.15, 广东 31.11. Very close between 湖南 and 广东 (difference 0.04亿). This could be sensitive to whether 广东's growth is halved. If 广东 not halved: 31.93*(0.9827)^3 =31.93*0.94899=30.30, still below 湖南. If 湖南's amount slightly different? Our exact 833.544m validated. Good.

But wait: 广东 median -1.73% means negative growth. Halving a negative growth rate makes it less negative (-0.865%), which is *better* than current negative, not a "discount". The instruction says "研发扩张动能将打折，增速降至当前水平的50%" — applying 50% to a negative growth rate actually reduces the decline, which is odd. But it's a mechanical calculation. We did that. If instead they interpret "增速降至当前水平的50%" as keeping negative as is or capping? No, mechanical 50%. Good.

If 广东's negative growth were left unchanged or more negative, 湖南 still above 广东. If 广东 qualifies and grows -1.73%, 31.93*0.94899=30.30. 湖南 rank 3 anyway. Good.

Potential competitor 北京: if 北京 qualifies, 2025 41.90 rank2; if half, 32.69 rank2. 湖南 rank3 in both. Fine.

Now, what if 安徽's 2022 total is double-counted due to two nearly identical companies (2.011317e9 and 2.011315e9)? Precomputed 安徽 研发费用金额合计 = 4.141619734e9, which includes both. So official aggregation includes both. Good, no dedup.

What if company count eligibility uses 2022 profile count or regional 企业总数? Same. Good.

What if "中国大陆省级行政区" excludes 北京? No, Beijing is a provincial-level municipality in mainland. Include.

What if "非金属矿物制品业企业数不少于5家" should count only companies with R&D data, not all companies? Wording says 企业数, likely total enterprises. Our 11 provinces from total count. If instead count only companies with R&D amount >=5, provinces change (e.g., 安徽5, 广东15, 北京11, 浙江10, 江苏13, 河南10, 山东10, 湖北5, 湖南5, 福建5, 四川5 all still ≥5 because all 5 have amount). Actually all provinces have amt_n equal to n in combined data except 北京 11, 广东 15 etc; all >=5. So same 11.

Let's confirm 福建 n=5 amt_n=5, 四川 n=5 amt_n=5. Yes from combined table. So even if count companies with data, same 11.

What if threshold is >5 rather than >=5? "不少于5家" means >=5, so include exactly 5. If >5, only 6 provinces (广东, 江苏, 北京, 山东, 河南, 浙江), and 湖南 excluded, changing answer drastically. But wording clearly >=5. Good.

Let's calculate answer if >5 just to see: 6 provinces, 湖南 not included, max jump maybe 北京 +1 or 湖北? Not relevant.

Now, let's more rigorously establish policy qualification. We should maybe find policy documents for 湖南's 碳达峰 plan in policy_resource with province 湖南省 and content contains "推动建材行业有序达峰". Yes. And 安徽's "推动建材行业碳达峰". And 四川's "推动建材行业碳达峰". So our qualified set exactly 3. What about 北京's plan? It doesn't have a "建材行业" section, only green building materials in construction. So not qualified under "建材行业绿色转型". Good.

What about 河南's 节能减排方案 content truncated; no substantive text. Could there be another copy of the full plan elsewhere in policy_resource (duplicate title)? Search for "河南省“十四五”节能减排" maybe multiple rows. Let's check duplicates and whether another record has full content. Also check 山东, 江苏, 浙江, 福建, 广东, 湖北 for any provincial carbon peak/energy saving docs with content (not just title) that mention 建材行业. We searched all 地方政策 titles containing 碳达峰|节能减排; only those listed. There may be provincial plans with titles not containing these keywords (e.g., "十四五"节能减排综合工作实施方案 yes contains). For 江苏, maybe "江苏省碳达峰实施方案" absent. Good.

Let's search all 地方政策 content for "建材行业" and group by province to see if any other relevant provincial plan for our 11 provinces qualifies (regardless of title).
```

</details>

**`pwsh`**

```powershell
@'
import pandas as pd, re, html
pr = pd.read_csv('database/policy/policy_resource.csv', usecols=['id','title','content','province','city','policyClassification','publishDate'], encoding='utf-8-sig')
def clean(s):
    s=str(s); s=re.sub(r'<[^>]+>',' ',s); s=html.unescape(s); s=s.replace('\u3000',' ').replace('\xa0',' '); return re.sub(r'\s+',' ',s)
pr['text']=pr['content'].map(clean)
pr['title']=pr['title'].astype(str)
loc=pr[(pr['policyClassification']=='地方政策') & pr['text'].str.contains('建材行业',na=False)]
print(loc[['id','title','province','city','publishDate']].to_string(max_colwidth=120))
print('\n-- by province --')
print(loc['province'].value_counts(dropna=False).to_string())
print('\n-- duplicates of 河南节能减排 --')
print(pr[pr['title'].str.contains('河南.*节能减排',regex=True)][['id','title','province']].to_string(max_colwidth=100))
'@ | Out-File -Encoding utf8 p24.py; python p24.py
```

### 57. tool · `+264.0s`（距上一条 +6.0s）

**↳ `pwsh` 返回**

```text
        id                                                   title province city publishDate
105    106                                江西省人民政府关于印发江西省碳达峰实施方案的通知      江西省  NaN    8/7/2022
115    116                      四川省人民政府关于印发《四川省“十四五”节能减排综合工作方案》的通知      四川省  NaN   21/7/2022
476    492                              湖南省人民政府关于印发《湖南省碳达峰实施方案》的通知      湖南省  NaN  28/10/2022
488    504                                安徽省人民政府关于印发安徽省碳达峰实施方案的通知      安徽省  NaN   7/12/2022
799    815                              四川省人民政府  关于印发四川省碳达峰实施方案的通知      四川省  NaN    5/1/2023
840    856                         陕西省人民政府关于印发“十四五”节能减排综合工作实施方案的通知      陕西省  NaN    8/2/2023
866    882  陕西省工业和信息化厅 陕西省发展和改革委员会 陕西省生态环境厅关于印发《陕西省工业领域碳达峰实施方案》的通知      陕西省  NaN   23/2/2023
928    944             省工业和信息化厅 省发展改革委 省生态环境厅关于印发贵州省工业领域碳达峰实施方案的通知      贵州省  NaN   23/3/2023
1070  1086                                甘肃省人民政府关于印发甘肃省碳达峰实施方案的通知      甘肃省  NaN   11/5/2023

-- by province --
province
四川省    2
陕西省    2
江西省    1
湖南省    1
安徽省    1
贵州省    1
甘肃省    1

-- duplicates of 河南节能减排 --
    id                               title province
67  68  河南省人民政府 关于印发河南省“十四五”节能减排 综合工作方案的通知      河南省

```

### 58. assistant · `+271.0s`（距上一条 +7.0s）

<details><summary>思考</summary>

```markdown
Only these provinces mention 建材行业 in local policies. Among our 11: 四川, 湖南, 安徽. Exactly our qualified set. Great.

But note 四川's 碳达峰 publishDate is 5/1/2023 (maybe 2023-01-05), and 四川's 节能减排 2022-07-21. Even if policy after 2022, the task says "已发布" by the scenario? It doesn't specify cutoff. The projection from 2022 to 2025 could consider policies existing at analysis time. If 四川's carbon peak plan published Jan 2023, still qualifies. But 四川's 节能减排 plan 2022 qualifies anyway.

安徽's 碳达峰 publishDate 7/12/2022 (Dec 7 or Jul 12 depending format). Qualifies.
湖南 28/10/2022. Qualifies.

So final answer 湖南省, 31.15亿元.

But let's not rush. The task might expect computing "各省2025年研发投入规模" at province level using the province's *total* 2022 R&D and growth median. We did. Then "重新排序" and "最大幅度的研发投入排名跃升". We did.

Let's verify rank 2022 if ties? No ties. Rank 2025 no ties. 湖南 3rd.

Let's compute with exact precomputed totals rather than our sums (differences <1元) and exact medians. Same rounded.

One concern: We used all 5 amount synonyms, including "研发费用金额" and "研发支出金额", which may represent different accounting concepts (R&D expense vs R&D investment) but the data clearly treats them as aliases (precomputed aggregate for 安徽 uses 研发费用金额合计 = our combined total; for 湖南 uses 研发支出金额合计 = our combined total). This confirms intended unification.

One concern: Could "研发投入" also include "资本化研发投入" in total R&D? Usually R&D investment = expensed R&D + capitalized R&D. But the dataset's main amount synonyms don't include capitalized R&D. The precomputed aggregate "研发投入合计" matches sum of non-capitalized amount synonyms only. If we added 资本化研发投入, totals would be higher. But task says 研发投入, likely the main amount metric. Precomputed "研发投入合计" for 山东 equals our non-capitalized sum, so correct.

One concern: The baseline year is 2022; operation status only has 2022. Good.

One concern: Growth rate projection "3年复合增长" from 2022 to 2025: 3 compounding periods. Yes.

One concern: If growth is negative, (1+g)^3; yes.

Let's compute all numbers with exact values and maybe alternative if qualified set includes 北京. We'll record final.

Let's also double-check the "研发投入同比增减幅中位数" precomputed for 湖南 = 55.19. Our combined median 55.19. Yes.

Let's derive 湖南's 2025 total from precomputed aggregate exactly:
湖南 研发支出金额合计 = 83.35440517 千万元 = 833,544,051.7 元.
(1.5519)^3 = 3.737586... 
Product = let's compute with Python to 2 decimals. Our value 3,115,443,??? /1e8 = 31.1544 -> 31.15.

Let's calculate exact product.
```

</details>

**`pwsh`**

```powershell
@'
amt=83.35440517*1e7
g=0.5519
v=amt*(1+g)**3
print(amt, v, v/1e8, round(v/1e8,2))
print((1+g)**3)
# Guangdong comparison scenarios
for gg,label in [(-0.0173,'keep'),(-0.00865,'half')]:
    vg=3192827827.33*(1+gg)**3
    print(label, vg/1e8)
# Beijing
for gg,label in [(0.18875,'keep'),(0.094375,'half')]:
    vb=2493990780.45*(1+gg)**3
    print('bj',label, vb/1e8)
'@ | Out-File -Encoding utf8 p25.py; python p25.py
```

### 59. tool · `+273.0s`（距上一条 +2.0s）

**↳ `pwsh` 返回**

```text
833544051.7 3115442614.158832 31.15442614158832 31.15
3.737586043358999
keep 30.29970275853978
half 31.106885648462523
bj keep 41.89540890222855
bj half 32.688375183630846

```

### 60. assistant · `+285.0s`（距上一条 +12.0s）

<details><summary>思考</summary>

```markdown
湖南 31.15. Good.

Wait if 广东 growth kept at -1.73%, 广东 30.30, 湖南 31.15; if halved, 广东 31.107, still below 湖南 31.154 by only 0.047亿. Tiny margin. Could rounding or a different interpretation flip 湖南 to rank 4? If 广东's median were slightly different due to excluding/including some values, maybe. But precomputed median -1.73 exact. If 广东 qualifies (keep -1.73), no issue. If not qualified (half), margin 0.047. Our exact computation shows 湖南 > 广东 by 47 million yuan, which is 0.047亿. Rounding to 2 decimals: 湖南 31.15, 广东 31.11. So 湖南 rank 3.

If someone used canonical-only amounts, 广东 15.6, 湖南 20.9, different. But combined validated.

What if someone used total 2022 R&D including only companies with yoy, i.e., exclude companies missing yoy from sum? For 湖南, all 5 have yoy, so no change. For 广东, 2 companies missing yoy (both amount 0), no change. For 北京, 1 missing (amount 0). So totals unchanged effectively. For 湖北, 2 missing yoy: 781.6m (missing) and 0; excluding 781.6m would drop 湖北 to 3.5亿, but 湖北 not top competitor. For 福建, one missing 65.8m, drop to 1.18亿. Not relevant.

What if someone used median of company-level growth rates weighted? No, median explicitly.

What if someone used province-level total growth (sum of 2023 values etc.)? No 2023 data.

Thus answer stable.

Let's think about whether 湖南's plan is the only relevant policy and whether the province might not be considered "已发布" because its plan publishDate is 2022-10-28 after some cutoff (2022 data year). The scenario is "聚焦2022年... 考察政策差异化情景" and projection 2022-2025. Plans published in 2022 (including Oct/Dec) would count as "已发布" before 2025. If cutoff were end-2022, 四川's carbon plan 2023-01-05 wouldn't count, but 四川's 节能减排 plan 2022-07-21 counts. 安徽 2022-12-07 counts. 湖南 2022-10-28 counts. Fine.

Could 安徽's carbon plan publish date 7/12/2022 be July 12 (before data year end) or Dec 7? Either way 2022.

One more thought: The task says "省级碳达峰或节能减排专项实施方案" — 湖南's 碳达峰实施方案 qualifies. 安徽's qualifies. 四川's 节能减排方案 qualifies (mentions 建材行业 in key industry green upgrade). Good.

Let's maybe inspect the policy_release_status to see if it records "非金属矿物制品业" policy counts for 湖南/安徽/四川 vs others, but not needed.

Now, could the answer be expected as a JSON array with province name and number, e.g. ["湖南省", 31.15]. Yes output guidelines say e.g. ["湖北省", 20.04].

We should output exactly that, no explanation.

Before final, let's ensure no relevant policy for 湖南 was missed that would alter 湖南's qualification. It qualifies, so no issue.

Let's also verify the 2022 rankings with the precomputed province totals:
安徽 41.416亿 rank1
广东 31.928 rank2
北京 24.940 rank3
浙江 23.508 rank4
江苏 19.000 rank5
河南 13.449 rank6
山东 12.412 rank7
湖北 11.313 rank8
湖南 8.335 rank9
福建 1.841 rank10
四川 1.121 rank11

2025:
安徽 147.29
北京 32.69
湖南 31.15
广东 31.11
浙江 28.05
江苏 22.73
湖北 20.04
河南 15.81
山东 13.09
四川 2.59
福建 2.54

湖南 jump from 9 to 3 = +6. Yes.

Wait 湖北 2025 = 11.313*1.2099^3. 1.2099^3=1.771; 20.04. Fine.

Could 安徽's 2025 147.29 be so huge that it distorts rank? Yes but it remains rank1. The task asks max rank jump, not max growth.

Potential alternative interpretation: "排名跃升" could mean rank number difference (2022 rank - 2025 rank). We used that. 湖南 +6.

Let's also check if 四川's rank 2025 is 10 vs 福建 11; 四川 2.591 vs 福建 2.544, very close. Either way 四川 +1 or 0, not max.

Thus final: ["湖南省", 31.15].

Let's consider whether to provide "31.15" or "31.1544" — guidelines say keep 2 decimal places, so 31.15.

Let's ensure the final answer is only the answer body, no code fences. Use JSON array. Chinese province name exactly "湖南省".

I'll do one final validation script that prints the full table with rounded values and the max jump, plus policy qualified set, to be sure.
```

</details>

**`pwsh`**

```powershell
@'
import pandas as pd, numpy as np, re, html
# --- company data ---
cp = pd.read_csv('database/enterprise/company_profile.csv', usecols=['bmCode','industry','province'], encoding='utf-8-sig')
nm = cp[cp['industry']=='非金属矿物制品业'].copy()
op = pd.read_csv('database/enterprise/company_operation_status.csv', usecols=['bmCode','targetName','targetUnit','value'], encoding='utf-8-sig')
sub = op[op['bmCode'].isin(nm['bmCode'])].copy()
unit = {'元':1,'十万元':1e5,'百万元':1e6,'千万元':1e7,'万元':1e4}
sub['yuan']=sub['value']*sub['targetUnit'].map(unit)
amts=['研发投入金额','研发投入','研发投入总额','研发支出金额','研发费用金额']
ys=['研发投入同比增减幅','研发投入同比变化率','研发费用同比增减幅']
nm['amt']=nm['bmCode'].map(sub[sub['targetName'].isin(amts)].groupby('bmCode')['yuan'].sum())
nm['yoy']=nm['bmCode'].map(sub[sub['targetName'].isin(ys)].groupby('bmCode')['value'].median())
pc=nm['province'].value_counts()
keep=[p for p in pc[pc>=5].index if p not in ['香港特别行政区','澳门特别行政区','台湾省']]
d=nm[nm['province'].isin(keep)]
res=d.groupby('province').agg(n=('bmCode','size'),amt=('amt','sum'),med=('yoy','median'))
res['rank22']=res['amt'].rank(ascending=False,method='min').astype(int)
# --- policy qualification: local carbon-peak / energy-saving plans mentioning 建材行业 ---
pr = pd.read_csv('database/policy/policy_resource.csv', usecols=['title','content','province','policyClassification'], encoding='utf-8-sig')
def clean(s):
    s=str(s); s=re.sub(r'<[^>]+>',' ',s); s=html.unescape(s); s=s.replace('\u3000',' ').replace('\xa0',' '); return re.sub(r'\s+',' ',s)
pr['text']=pr['content'].map(clean)
pr['title']=pr['title'].astype(str)
qual = set(pr[(pr['policyClassification']=='地方政策')
              & pr['title'].str.contains('碳达峰|节能减排')
              & pr['text'].str.contains('建材行业',na=False)]['province'].dropna()) & set(keep)
print('qualified:',qual)
res['g']=np.where(res.index.isin(qual),res['med']/100,res['med']/100*0.5)
res['v25']=res['amt']*(1+res['g'])**3
res['rank25']=res['v25'].rank(ascending=False,method='min').astype(int)
res['jump']=res['rank22']-res['rank25']
out=res.sort_values('v25',ascending=False).copy()
out['amt22_yi']=(out['amt']/1e8).round(2); out['v25_yi']=(out['v25']/1e8).round(2)
print(out[['n','amt22_yi','med','g','v25_yi','rank22','rank25','jump']].to_string())
best=res['jump'].idxmax()
print('BEST:',best, round(res.loc[best,'v25']/1e8,2), 'jump',res.loc[best,'jump'])
'@ | Out-File -Encoding utf8 final_check.py; python final_check.py
```

### 61. tool · `+291.0s`（距上一条 +6.0s）

**↳ `pwsh` 返回**

```text
qualified: {'湖南省', '安徽省', '四川省'}
           n  amt22_yi     med         g  v25_yi  rank22  rank25  jump
province                                                              
安徽省        5     41.42  52.640  0.526400  147.29       1       1     0
北京市       11     24.94  18.875  0.094375   32.69       3       2     1
湖南省        5      8.34  55.190  0.551900   31.15       9       3     6
广东省       15     31.93  -1.730 -0.008650   31.11       2       4    -2
浙江省       10     23.51  12.130  0.060650   28.05       4       5    -1
江苏省       13     19.00  12.315  0.061575   22.73       5       6    -1
湖北省        5     11.31  41.980  0.209900   20.04       8       7     1
河南省       10     13.45  11.095  0.055475   15.81       6       8    -2
山东省       10     12.41   3.590  0.017950   13.09       7       9    -2
四川省        5      1.12  32.240  0.322400    2.59      11      10     1
福建省        5      1.84  22.750  0.113750    2.54      10      11    -1
BEST: 湖南省 31.15 jump 6

```

### 62. assistant · `+292.0s`（距上一条 +1.0s）

<details><summary>思考</summary>

```markdown
Final answer confirmed. Need output only JSON array.
```

</details>

["湖南省", 31.15]
