# 轨迹：task_480_risk_assessment_hard_hard012

- 来源：`logs/task_480_risk_assessment_hard_hard012.json`
- 题目 id：`task_480_risk_assessment_hard_hard012`（risk_assessment，hard）
- 模型：`deepseek-v4.1-flash-1017`（provider：`qwen-tokenplan`，patch：`qwen.patch.yml`）
- 结果：**答对**，判定路径 `json`
- 轮数 15，总耗时 143.8s（工具 72.2s，模型 71.6s）
- 模型答案：`15.78`
- 金标：`15.78`

## 题面

In 2022, in the chemical raw materials and chemical products manufacturing industry, comprehensively assess each province's ability to withstand external shocks. What is the comprehensive score of the lowest-scoring province? (Assessment indicators: Profit Diversification 30%, Financial Safety Cushion 35%, Policy Buffer 35%. Profit Diversification = 1 − (largest enterprise operating profit / total operating profit) normalized score; Financial Safety Cushion = (total operating profit / total liabilities) normalized score; Policy Buffer = (total operating profit / (total government subsidies + 1)) normalized score; each dimension min-max normalized to 0–100; only provinces with total enterprises>=15 are included)

Output guidelines:
Answer format: numeric value (2 decimal places). If relevant data cannot be found, please answer "No relevant data found"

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

In 2022, in the chemical raw materials and chemical products manufacturing industry, comprehensively assess each province's ability to withstand external shocks. What is the comprehensive score of the lowest-scoring province? (Assessment indicators: Profit Diversification 30%, Financial Safety Cushion 35%, Policy Buffer 35%. Profit Diversification = 1 − (largest enterprise operating profit / total operating profit) normalized score; Financial Safety Cushion = (total operating profit / total liabilities) normalized score; Policy Buffer = (total operating profit / (total government subsidies + 1)) normalized score; each dimension min-max normalized to 0–100; only provinces with total enterprises>=15 are included)

Output guidelines:
Answer format: numeric value (2 decimal places). If relevant data cannot be found, please answer "No relevant data found"

Only use files under `./database/`.

### 3. user · `+0.0s`（距上一条 +0.0s）

<system-reminder>
The following information describes your current session:

Current working directory: "D:\\DSH\\final_task_find_problem\\case7\\tmp\\task_480_risk_assessment_hard_hard012".

Current DSH file policy: workspace-write. Any available operation enforced by the DSH file sandbox may modify files under the session workspace: "D:\\DSH\\final_task_find_problem\\case7\\tmp\\task_480_risk_assessment_hard_hard012". Some platform temporary areas may also be writable.

Approval prompts are enabled in this session: operations that require approval may ask through the configured answerers; without an available answerer, the request fails closed.
</system-reminder>

### 4. assistant · `+1.0s`（距上一条 +1.0s）

**`glob`**

```text
database/**/*
```

### 5. tool · `+1.0s`（距上一条 +0.0s）

**↳ `glob` 返回**

```text
database\bilingual_translation_english_chinese.json
database\industry\national_industry_status.csv
database\industry\national_industry_status_detail.csv
database\industry\national_industry_yearly_status.csv
database\industry\regional_industry_status.csv
database\industry\regional_industry_status_detail.csv
database\industry\regional_industry_yearly_status.csv
database\internal_metrics.csv
database\policy\policy_release_status.csv
database\policy\policy_resource.csv
database\enterprise\company_core.csv
database\enterprise\company_operation_status.csv
database\enterprise\company_operation_status_detail.csv
database\enterprise\company_operation_yearly_status.csv
database\enterprise\company_profile.csv
database\enterprise\company_profile_as.csv
database\enterprise\company_profile_eu.csv
database\enterprise\company_profile_na.csv
database\enterprise\company_profile_oc.csv
```

### 6. assistant · `+3.0s`（距上一条 +2.0s）

**`pwsh`**

```powershell
Get-ChildItem database -Recurse -File | Select-Object FullName, Length | Format-Table -AutoSize
```

**`read`**

```text
{"file_path": "database/industry/regional_industry_yearly_status.csv", "limit": 3}
```

### 7. tool · `+6.0s`（距上一条 +3.0s）

**↳ `pwsh` 返回**

```text

FullName                                                                                                               
--------                                                                                                               
D:\DSH\final_task_find_problem\case7\tmp\task_480_risk_assessment_hard_hard012\database\bilingual_translation_englis...
D:\DSH\final_task_find_problem\case7\tmp\task_480_risk_assessment_hard_hard012\database\internal_metrics.csv           
D:\DSH\final_task_find_problem\case7\tmp\task_480_risk_assessment_hard_hard012\database\enterprise\company_core.csv    
D:\DSH\final_task_find_problem\case7\tmp\task_480_risk_assessment_hard_hard012\database\enterprise\company_operation...
D:\DSH\final_task_find_problem\case7\tmp\task_480_risk_assessment_hard_hard012\database\enterprise\company_operation...
D:\DSH\final_task_find_problem\case7\tmp\task_480_risk_assessment_hard_hard012\database\enterprise\company_operation...
D:\DSH\final_task_find_problem\case7\tmp\task_480_risk_assessment_hard_hard012\database\enterprise\company_profile.csv 
D:\DSH\final_task_find_problem\case7\tmp\task_480_risk_assessment_hard_hard012\database\enterprise\company_profile_a...
D:\DSH\final_task_find_problem\case7\tmp\task_480_risk_assessment_hard_hard012\database\enterprise\company_profile_e...
D:\DSH\final_task_find_problem\case7\tmp\task_480_risk_assessment_hard_hard012\database\enterprise\company_profile_n...
D:\DSH\final_task_find_problem\case7\tmp\task_480_risk_assessment_hard_hard012\database\enterprise\company_profile_o...
D:\DSH\final_task_find_problem\case7\tmp\task_480_risk_assessment_hard_hard012\database\industry\national_industry_s...
D:\DSH\final_task_find_problem\case7\tmp\task_480_risk_assessment_hard_hard012\database\industry\national_industry_s...
D:\DSH\final_task_find_problem\case7\tmp\task_480_risk_assessment_hard_hard012\database\industry\national_industry_y...
D:\DSH\final_task_find_problem\case7\tmp\task_480_risk_assessment_hard_hard012\database\industry\regional_industry_s...
D:\DSH\final_task_find_problem\case7\tmp\task_480_risk_assessment_hard_hard012\database\industry\regional_industry_s...
D:\DSH\final_task_find_problem\case7\tmp\task_480_risk_assessment_hard_hard012\database\industry\regional_industry_y...
D:\DSH\final_task_find_problem\case7\tmp\task_480_risk_assessment_hard_hard012\database\policy\policy_release_status...
D:\DSH\final_task_find_problem\case7\tmp\task_480_risk_assessment_hard_hard012\database\policy\policy_resource.csv     



```

### 8. tool · `+6.0s`（距上一条 +0.0s）

**↳ `read` 返回**

```text
<path>D:\DSH\final_task_find_problem\case7\tmp\task_480_risk_assessment_hard_hard012\database\industry\regional_industry_yearly_status.csv</path>
<type>file</type>
<content>
1: id,province,industryId,industry,year,targetName,targetUnit,value
2: 280,广东省,,,2022,商品房:成交面积:广州（2022年2月19日）,万平方米,0.02
3: 283,广东省,,,2022,商品房:成交面积:广州（2022年2月21日）,万平方米,0.02

(Showing lines 1-3 of 3208. Use offset=4 to continue.)
</content>
```

### 9. assistant · `+8.0s`（距上一条 +2.0s）

<details><summary>思考</summary>

```markdown
Let's inspect all headers and sizes properly.
```

</details>

**`pwsh`**

```powershell
Get-ChildItem database -Recurse -File | ForEach-Object { "{0} : {1} bytes" -f $_.FullName, $_.Length }
```

**`pwsh`**

```powershell
python -c "
import pandas as pd, glob
for f in sorted(glob.glob('database/**/*.csv', recursive=True)):
    df=pd.read_csv(f, nrows=3)
    print('===',f)
    print(list(df.columns))
    print(df.to_string(max_colwidth=40))
"
```

### 10. tool · `+11.0s`（距上一条 +3.0s）

**↳ `pwsh` 返回**

```text
D:\DSH\final_task_find_problem\case7\tmp\task_480_risk_assessment_hard_hard012\database\bilingual_translation_english_chinese.json : 19720 bytes
D:\DSH\final_task_find_problem\case7\tmp\task_480_risk_assessment_hard_hard012\database\internal_metrics.csv : 2238 bytes
D:\DSH\final_task_find_problem\case7\tmp\task_480_risk_assessment_hard_hard012\database\enterprise\company_core.csv : 27416418 bytes
D:\DSH\final_task_find_problem\case7\tmp\task_480_risk_assessment_hard_hard012\database\enterprise\company_operation_status.csv : 34717208 bytes
D:\DSH\final_task_find_problem\case7\tmp\task_480_risk_assessment_hard_hard012\database\enterprise\company_operation_status_detail.csv : 70022647 bytes
D:\DSH\final_task_find_problem\case7\tmp\task_480_risk_assessment_hard_hard012\database\enterprise\company_operation_yearly_status.csv : 65472033 bytes
D:\DSH\final_task_find_problem\case7\tmp\task_480_risk_assessment_hard_hard012\database\enterprise\company_profile.csv : 1783742 bytes
D:\DSH\final_task_find_problem\case7\tmp\task_480_risk_assessment_hard_hard012\database\enterprise\company_profile_as.csv : 242816 bytes
D:\DSH\final_task_find_problem\case7\tmp\task_480_risk_assessment_hard_hard012\database\enterprise\company_profile_eu.csv : 228500 bytes
D:\DSH\final_task_find_problem\case7\tmp\task_480_risk_assessment_hard_hard012\database\enterprise\company_profile_na.csv : 152112 bytes
D:\DSH\final_task_find_problem\case7\tmp\task_480_risk_assessment_hard_hard012\database\enterprise\company_profile_oc.csv : 79246 bytes
D:\DSH\final_task_find_problem\case7\tmp\task_480_risk_assessment_hard_hard012\database\industry\national_industry_status.csv : 1472926 bytes
D:\DSH\final_task_find_problem\case7\tmp\task_480_risk_assessment_hard_hard012\database\industry\national_industry_status_detail.csv : 3631383 bytes
D:\DSH\final_task_find_problem\case7\tmp\task_480_risk_assessment_hard_hard012\database\industry\national_industry_yearly_status.csv : 55980 bytes
D:\DSH\final_task_find_problem\case7\tmp\task_480_risk_assessment_hard_hard012\database\industry\regional_industry_status.csv : 22504920 bytes
D:\DSH\final_task_find_problem\case7\tmp\task_480_risk_assessment_hard_hard012\database\industry\regional_industry_status_detail.csv : 287796 bytes
D:\DSH\final_task_find_problem\case7\tmp\task_480_risk_assessment_hard_hard012\database\industry\regional_industry_yearly_status.csv : 289546 bytes
D:\DSH\final_task_find_problem\case7\tmp\task_480_risk_assessment_hard_hard012\database\policy\policy_release_status.csv : 1109101 bytes
D:\DSH\final_task_find_problem\case7\tmp\task_480_risk_assessment_hard_hard012\database\policy\policy_resource.csv : 20833614 bytes

```

### 11. tool · `+16.0s`（距上一条 +5.0s）

**↳ `pwsh` 返回**

```text
=== database\enterprise\company_core.csv
['id', 'bmCode', 'year', 'hasRun', 'bmCoreVieContent', 'isDelete', 'createTime', 'updateTime']
      id  bmCode  year  hasRun                         bmCoreVieContent  isDelete          createTime          updateTime
0  16058  764661  2022       1  以山安泽医疗科技公司    三、核心竞争力分析 （一）微生态活菌产品业务...         0  11/9/2025 12:02:49  16/9/2025 17:37:19
1  16059  323008  2022       1  牧原禾禾牧业公司    三、核心竞争力分析 1.主业经营规模效益日趋明显...         0  11/9/2025 12:02:49  16/9/2025 17:38:38
2  16060  528020  2022       1  云帆青锦造纸公司    三、核心竞争力分析 （一）区域优势 公司地处西北...         0  11/9/2025 12:02:49  16/9/2025 17:38:55
=== database\enterprise\company_operation_status.csv
['id', 'year', 'bmCode', 'secondTargetNum', 'targetName', 'targetUnit', 'value', 'createTime', 'updateTime']
   id  year  bmCode secondTargetNum targetName targetUnit         value         createTime         updateTime
0   1  2022  707889          Y_EC_1      总资产金额          元  5.321515e+12  7/9/2025 20:09:53  7/9/2025 20:09:53
1   2  2022  707889          Y_EC_2       净利润额        十万元  4.551607e+05  7/9/2025 20:09:54  7/9/2025 20:09:54
2   3  2022  707889          Y_EC_4       雇员总数          人  4.422200e+04  7/9/2025 20:09:54  7/9/2025 20:09:54
=== database\enterprise\company_operation_status_detail.csv
['id', 'bmCode', 'targetName', 'targetUnit', 'value']
   id  bmCode              targetName targetUnit         value
0   1       1  一般风险准备(资产负债表)(一季度)(银行)          元  2.752800e+10
1   2       1  一般风险准备(资产负债表)(三季度)(银行)          元  2.752800e+10
2   3       1    业务及管理费(利润表)(一季度)(银行)          元  8.080000e+09
=== database\enterprise\company_operation_yearly_status.csv
['id', 'bmCode', 'targetName', 'targetUnit', 'value']
   id  bmCode              targetName targetUnit         value
0   1       1  一般风险准备(资产负债表)(半年度)(银行)          元  2.752800e+10
1   2       1   一般风险准备(资产负债表)(年报)(银行)          元  3.446800e+10
2   3       1    业务及管理费(利润表)(半年度)(银行)          元  1.577400e+10
=== database\enterprise\company_profile.csv
['id', 'year', 'bmCode', 'companyType', 'bmCompanyName', 'completedDate', 'listingDate', 'delistingDate', 'industryId', 'secondIndustryId', 'firstClassificationId', 'secondClassificationId', 'secondClassification', 'firstClassification', 'secondIndustry', 'industry', 'province', 'city', 'area', 'exchange', 'plate', 'ownership', 'multipleList', 'isResult', 'country', 'isDelete', 'companyStatusType', 'createTime', 'updateTime']
   id  year  bmCode companyType bmCompanyName completedDate listingDate  delistingDate  industryId  secondIndustryId  firstClassificationId  secondClassificationId  secondClassification  firstClassification secondIndustry         industry province city area exchange plate ownership  multipleList  isResult country  isDelete  companyStatusType         createTime          updateTime
0   1  2022  707889          沪深    花盈泰盛财富管理公司      2/7/1987  26/10/1991            NaN           7                34                      0                       0                   NaN                  NaN             银行              金融业      广东省  深圳市  罗湖区      深交所    主板      民营企业             0         1      中国         0                  0  7/9/2025 11:59:09  10/9/2025 14:24:34
1   2  2022  593565          沪深   万会锦盛房地产开发公司     11/4/1984   14/5/1991            NaN           4                 7                      0                       0                   NaN                  NaN             住宅             房地产业      广东省  深圳市  盐田区      深交所    主板    地方国有企业             1         1      中国         0                  0  7/9/2025 11:59:10  10/9/2025 14:24:34
2   3  2022  122887          沪深      众课科数软件公司    21/11/1989   18/5/1990            NaN           3                 1                      0                       0                   NaN                  NaN      软件和信息技术服务  信息传输、软件和信息技术服务业      广东省  深圳市  南山区      深交所    主板      民营企业             0         1      中国         0                  0  7/9/2025 11:59:11  10/9/2025 14:26:04
=== database\enterprise\company_profile_as.csv
['id', 'year', 'bmCode', 'companyType', 'bmCompanyName', 'completedDate', 'listingDate', 'delistingDate', 'industryId', 'secondIndustryId', 'firstClassificationId', 'secondClassificationId', 'secondClassification', 'firstClassification', 'secondIndustry', 'industry', 'province', 'city', 'area', 'exchange', 'plate', 'ownership', 'multipleList', 'isResult', 'country', 'isDelete', 'companyStatusType', 'createTime', 'updateTime']
   id  year  bmCode companyType bmCompanyName  completedDate  listingDate  delistingDate  industryId  secondIndustryId  firstClassificationId  secondClassificationId  secondClassification  firstClassification secondIndustry         industry    province       city  area exchange   plate  ownership  multipleList  isResult country  isDelete  companyStatusType          createTime          updateTime
0   2  2022       2          国外  长禾盛房地产开发发展公司            NaN          NaN            NaN         NaN               NaN                      0                       0                   NaN                  NaN             住宅             房地产业     Ontario  Frankfurt   NaN      TSE     NaN        NaN             0         1      日本         0                  0  23/3/2026 09:32:16  23/3/2026 09:32:16
1   4  2022       4          国外     招晋昌通信股份公司            NaN          NaN            NaN         NaN               NaN                      0                       0                   NaN                  NaN      软件和信息技术服务  信息传输、软件和信息技术服务业     Ontario    Toronto   NaN      LSE  Growth        NaN             0         1     NaN         0                  0  23/3/2026 09:32:16  23/3/2026 09:32:16
2   5  2022       5          国外     十控泽传媒发展公司            NaN          NaN            NaN         NaN               NaN                      0                       0                   NaN                  NaN  水利、环境和公共设施管理业    水利、环境和公共设施管理业  California  Frankfurt   NaN      LSE  Growth        NaN             0         1      日本         0                  0  23/3/2026 09:32:16  23/3/2026 09:32:16
=== database\enterprise\company_profile_eu.csv
['id', 'year', 'bmCode', 'companyType', 'bmCompanyName', 'completedDate', 'listingDate', 'delistingDate', 'industryId', 'secondIndustryId', 'firstClassificationId', 'secondClassificationId', 'secondClassification', 'firstClassification', 'secondIndustry', 'industry', 'province', 'city', 'area', 'exchange', 'plate', 'ownership', 'multipleList', 'isResult', 'country', 'isDelete', 'companyStatusType', 'createTime', 'updateTime']
   id  year  bmCode companyType bmCompanyName  completedDate  listingDate  delistingDate  industryId  secondIndustryId  firstClassificationId  secondClassificationId  secondClassification  firstClassification secondIndustry              industry         province       city  area exchange     plate  ownership  multipleList  isResult country  isDelete  companyStatusType          createTime          updateTime
0   3  2022  200002          国外     比阳澜实业股份公司            NaN          NaN            NaN         NaN               NaN                      0                       0                   NaN                  NaN            房地产                   NaN              NaN    Toronto   NaN     NYSE       NaN        NaN             0         1      德国         0                  0  23/3/2026 09:32:16  23/3/2026 09:32:16
1   6  2022       6          国外     冀会润水电有限公司            NaN          NaN            NaN         NaN               NaN                      0                       0                   NaN                  NaN             住宅                  房地产业  New South Wales     Sydney   NaN      LSE  Standard        NaN             0         1      英国         0                  0  23/3/2026 09:32:16  23/3/2026 09:32:16
2   8  2022       8          国外     十环拓批发股份公司            NaN          NaN            NaN         NaN               NaN                      0                       0                   NaN                  NaN             铁路  铁路、船舶、航空航天和其他运输设备制造业           Zurich  Frankfurt   NaN   NASDAQ    Growth        NaN             0         1      英国         0                  0  23/3/2026 09:32:16  23/3/2026 09:32:16
=== database\enterprise\company_profile_na.csv
['id', 'year', 'bmCode', 'companyType', 'bmCompanyName', 'completedDate', 'listingDate', 'delistingDate', 'industryId', 'secondIndustryId', 'firstClassificationId', 'secondClassificationId', 'secondClassification', 'firstClassification', 'secondIndustry', 'industry', 'province', 'city', 'area', 'exchange', 'plate', 'ownership', 'multipleList', 'isResult', 'country', 'isDelete', 'companyStatusType', 'createTime', 'updateTime']
   id  year  bmCode companyType bmCompanyName  completedDate  listingDate  delistingDate  industryId  secondIndustryId  firstClassificationId  secondClassificationId  secondClassification  firstClassification secondIndustry industry         province       city  area exchange                 plate  ownership  multipleList  isResult country  isDelete  companyStatusType          createTime          updateTime
0   1  2022       1          国外       碧通创置业公司            NaN          NaN            NaN         NaN               NaN                      0                       0                   NaN                  NaN             银行      金融业           Zurich     Sydney   NaN      LSE                   NaN        NaN             0         1      美国         0                  0  23/3/2026 09:32:16  23/3/2026 09:32:16
1   7  2022       7          国外  万锦泽房地产开发集团公司            NaN          NaN            NaN         NaN               NaN                      0                       0                   NaN                  NaN           商业地产     房地产业  New South Wales   New York   NaN   NASDAQ  NASDAQ Global Select        NaN             0         1     加拿大         0                  0  23/3/2026 09:32:16  23/3/2026 09:32:16
2   9  2022       9          国外     凯禾创贸易发展公司            NaN          NaN            NaN         NaN               NaN                      0                       0                   NaN                  NaN             综合       综合       California  Frankfurt   NaN    XETRA  NASDAQ Global Select        NaN             0         1     加拿大         0                  0  23/3/2026 09:32:16  23/3/2026 09:32:16
=== database\enterprise\company_profile_oc.csv
['id', 'year', 'bmCode', 'companyType', 'bmCompanyName', 'completedDate', 'listingDate', 'delistingDate', 'industryId', 'secondIndustryId', 'firstClassificationId', 'secondClassificationId', 'secondClassification', 'firstClassification', 'secondIndustry', 'industry', 'province', 'city', 'area', 'exchange', 'plate', 'ownership', 'multipleList', 'isResult', 'country', 'isDelete', 'companyStatusType', 'createTime', 'updateTime']
   id  year  bmCode companyType bmCompanyName  completedDate  listingDate  delistingDate  industryId  secondIndustryId  firstClassificationId  secondClassificationId  secondClassification  firstClassification secondIndustry  industry province       city  area exchange                 plate  ownership  multipleList  isResult country  isDelete  companyStatusType          createTime          updateTime
0  12  2022  200011          国外   凯新科生物科技有限公司            NaN          NaN            NaN         NaN               NaN                      0                       0                   NaN                  NaN            房地产       NaN      NaN        NaN   NaN      ASX                Growth        NaN             0         1    澳大利亚         0                  0  23/3/2026 09:32:16  23/3/2026 09:32:16
1  23  2022  200019          国外   恒环创环境科技股份公司            NaN          NaN            NaN         NaN               NaN                      0                       0                   NaN                  NaN           食品饮料       NaN      NaN   New York   NaN      ASX  NASDAQ Global Select        NaN             0         1    澳大利亚         0                  0  23/3/2026 09:32:16  23/3/2026 09:32:16
2  33  2022  200025          国外     华车创水电科技公司            NaN          NaN            NaN         NaN               NaN                      0                       0                   NaN                  NaN             汽车       NaN  Bavaria  Frankfurt   NaN      TSX                   NaN        NaN             0         1    澳大利亚         0                  0  23/3/2026 09:32:16  23/3/2026 09:32:16
=== database\industry\national_industry_status.csv
['id', 'industryId', 'industry', 'targetName', 'targetUnit', 'value', 'createTime', 'updateTime', 'year']
   id  industryId industry targetName  targetUnit  value          createTime          updateTime  year
0   1           0      全行业       企业总数         NaN   6895  12/9/2025 10:26:13  5/11/2025 08:56:03  2022
1   2           7      金融业    金融业企业数量         NaN    297  12/9/2025 10:26:13  12/9/2025 10:26:13  2022
2   3           4     房地产业   房地产业企业数量         NaN    295  12/9/2025 10:26:13  12/9/2025 10:26:13  2022
=== database\industry\national_industry_status_detail.csv
['id', 'industryId', 'industry', 'year', 'targetName', 'targetUnit', 'value']
   id  industryId  industry  year         targetName targetUnit  value
0   1         NaN       NaN  2022  CPI:当月同比（2022年1月）          %    1.5
1   2         NaN       NaN  2022  CPI:当月同比（2022年2月）          %    2.9
2   3         NaN       NaN  2022  CPI:当月同比（2022年3月）          %    2.1
=== database\industry\national_industry_yearly_status.csv
['id', 'industryId', 'industry', 'year', 'targetName', 'targetUnit', 'value']
   id  industryId  industry  year                    targetName targetUnit  value
0   1         NaN       NaN  2022                  CPI:当月同比（年度）          %   2.02
1   2         NaN       NaN  2022              CPI:消费品:当月同比（年度）          %   1.54
2   3         NaN       NaN  2022  TFT液晶面板:大尺寸:出货量:平板电脑:当月值（年度）        百万片  30.80
=== database\industry\regional_industry_status.csv
['id', 'province', 'industryId', 'year', 'industry', 'targetName', 'value', 'createTime', 'updateTime', 'targetUnit']
   id province  industryId  year industry targetName  value          createTime          updateTime  targetUnit
0   1      广东省           1  2022    医药制造业       企业总数     51  17/9/2025 10:47:08  17/9/2025 10:47:08         NaN
1   2      广东省           0  2022      全行业    深交所企业数量    652  17/9/2025 10:47:08  5/11/2025 08:59:33         NaN
2   3      广东省           0  2022      全行业    港交所企业数量    352  17/9/2025 10:47:08  5/11/2025 08:59:33         NaN
=== database\industry\regional_industry_status_detail.csv
['id', 'province', 'industryId', 'industry', 'year', 'targetName', 'targetUnit', 'value']
   id province  industryId  industry  year               targetName targetUnit  value
0   1      上海市         NaN       NaN  2022  商品房:成交面积:上海（2022年1月10日）       万平方米   5.23
1   2      上海市         NaN       NaN  2022  商品房:成交面积:上海（2022年1月11日）       万平方米   4.52
2   3      上海市         NaN       NaN  2022  商品房:成交面积:上海（2022年1月12日）       万平方米   4.30
=== database\industry\regional_industry_yearly_status.csv
['id', 'province', 'industryId', 'industry', 'year', 'targetName', 'targetUnit', 'value']
    id province  industryId  industry  year               targetName targetUnit  value
0  280      广东省         NaN       NaN  2022  商品房:成交面积:广州（2022年2月19日）       万平方米   0.02
1  283      广东省         NaN       NaN  2022  商品房:成交面积:广州（2022年2月21日）       万平方米   0.02
2  402      广东省         NaN       NaN  2022  商品房:成交面积:深圳（2022年2月11日）       万平方米   0.02
=== database\internal_metrics.csv
['id', 'interal_knowladge']
   id                        interal_knowladge
0   1  Concentration CRn: the proportion of...
1   2  Enterprise concentration is measured...
2   3  HHI计算方式：将各指标报告占总报告值的比例记为份额，HHI=各份额的平...
=== database\policy\policy_release_status.csv
['id', 'industryId', 'industry', 'targetName', 'value', 'createTime', 'updateTime', 'year', 'province']
   id  industryId  industry targetName  value          createTime          updateTime  year  province
0   1         NaN       NaN     发布政策数量    602  17/9/2025 11:04:50  17/9/2025 11:04:50  2022       NaN
1   2         NaN       NaN  国务院政策政策数量     23  17/9/2025 11:04:50  17/9/2025 11:04:50  2022       NaN
2   3         NaN       NaN   地方政策政策数量    392  17/9/2025 11:04:50  17/9/2025 11:04:50  2022       NaN
=== database\policy\policy_resource.csv
['id', 'title', 'content', 'clearContent', 'summary', 'attachmentList', 'originalUrl', 'writtenDate', 'publishDate', 'policyClassification', 'province', 'city', 'area', 'issueAuthor', 'createTime', 'updateTime', 'isDelete', 'machineSummary', 'industry']
   id                       title                                  content                             clearContent                                  summary                           attachmentList                              originalUrl writtenDate publishDate policyClassification province  city  area                              issueAuthor         createTime          updateTime  isDelete                           machineSummary                                 industry
0   1     四部门关于印发原材料工业“三品”实施方案的通知  <p><strong>工业和信息化部办公厅 国务院国有资产监督管理委员会...  工业和信息化部办公厅 国务院国有资产监督管理委员会办公厅 国家市场监督管...  工业和信息化部办公厅 国务院国有资产监督管理委员会办公厅 国家市场监督管...  [{"url": "http://allreport.oss-cn-be...  https://www.miit.gov.cn/zwgk/zcwj/wj...   17/8/2022   14/9/2022                 部委政策      NaN   NaN   NaN  工业和信息化部办公厅，国务院国有资产监督管理委员会办公厅，国家市场监督管...  8/9/2025 21:17:49  12/9/2025 16:11:15         0  工业和信息化部办公厅 国务院国有资产监督管理委员会办公厅 国家市场监督管...  化学原料和化学制品制造业；非金属矿物制品业；橡胶和塑料制品业；金属制品业...
1   2     《关于新时代进一步加强科学技术普及工作的意见》  <p>科学技术普及（以下简称科普）是国家和社会普及科学技术知识、弘扬科学...  科学技术普及（以下简称科普）是国家和社会普及科学技术知识、弘扬科学精神、...  科学技术普及（以下简称科普）是国家和社会普及科学技术知识、弘扬科学精神、...                                       {}  http://www.gov.cn/zhengce/2022-09/04...    4/9/2022    4/9/2022                国务院政策      NaN   NaN   NaN                           中共中央办公厅，国务院办公厅  8/9/2025 21:17:49  12/9/2025 16:11:22         0  （十）广大科技工作者要增强科普责任感和使命感。（十四）加强科普作品创作。...                               科学研究和技术服务业
2   3  安徽省人民政府关于印发支持技工强省建设若干政策的通知  <p style="font-weight: 400;">各市、县人民政...  各市、县人民政府，省政府各部门、各直属机构：\n\n现将《支持技工强省建...  各市、县人民政府，省政府各部门、各直属机构：\n现将《支持技工强省建设若...  [{"url": "http://allreport.oss-cn-be...  https://www.ah.gov.cn/public/1681/55...   29/8/2022   13/9/2022                 地方政策      安徽省   NaN   NaN                                  安徽省人民政府  8/9/2025 21:17:49  12/9/2025 16:11:23         0  （责任单位：省人力资源社会保障厅） 十、强化技能人才服务保障 完善政府人...                                       教育

```

### 12. assistant · `+19.0s`（距上一条 +3.0s）

<details><summary>思考</summary>

```markdown
We need understand data. Task: 2022, chemical raw materials and chemical products manufacturing industry (化学原料和化学制品制造业). For each province, assess ability to withstand external shocks. Indicators: profit diversification 30%, financial safety cushion 35%, policy buffer 35%.

Profit Diversification = 1 − (largest enterprise operating profit / total operating profit) normalized score.
Financial Safety Cushion = (total operating profit / total liabilities) normalized score.
Policy Buffer = (total operating profit / (total government subsidies + 1)) normalized score.
Each dimension min-max normalized to 0-100; only provinces with total enterprises>=15.

We need determine sources:
- company_profile: industry classification per company and province, year.
- company_operation_yearly_status or company_operation_status: target names for operating profit, total liabilities, government subsidies.
- policy_resource: government subsidies? Actually "政府补助" likely in operation status. Policy Buffer uses total government subsidies +1. Could be policy counts? Name "Policy Buffer" but formula uses government subsidies. Hmm maybe "政府补助" is enterprise data. Let's inspect target names.

Let's inspect internal_metrics.csv (knowledge hints) and relevant target names in operation files.
```

</details>

**`read`**

```text
{"file_path": "database/internal_metrics.csv"}
```

**`pwsh`**

```powershell
python -c "
import pandas as pd
for f in ['database/enterprise/company_operation_status.csv','database/enterprise/company_operation_yearly_status.csv','database/enterprise/company_operation_status_detail.csv']:
    df=pd.read_csv(f, usecols=['targetName'])
    u=df['targetName'].dropna().unique()
    print('===',f,len(u))
    for x in u:
        if any(k in str(x) for k in ['营业利润','负债','补助','补贴','利润总额','营业收入']):
            print(repr(x))
"
```

### 13. tool · `+19.0s`（距上一条 +0.0s）

**↳ `read` 返回**

```text
<path>D:\DSH\final_task_find_problem\case7\tmp\task_480_risk_assessment_hard_hard012\database\internal_metrics.csv</path>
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

### 14. tool · `+27.0s`（距上一条 +8.0s）

**↳ `pwsh` 返回**

```text
产负债表)(半年度)(一般工商业)'
'流动资产合计(资产负债表)(年报)(一般工商业)'
'盈余公积(资产负债表)(半年度)(一般工商业)'
'盈余公积(资产负债表)(年报)(一般工商业)'
'短期借款(资产负债表)(半年度)(一般工商业)'
'短期借款(资产负债表)(年报)(一般工商业)'
'营业利润(亏损以“－”号填列)(利润表)(半年度)(一般工商业)'
'营业利润(亏损以“－”号填列)(利润表)(年报)(一般工商业)'
'营业收入(利润表)(半年度)(一般工商业)'
'营业收入(利润表)(年报)(一般工商业)'
'衍生金融资产(资产负债表)(半年度)(一般工商业)'
'衍生金融资产(资产负债表)(年报)(一般工商业)'
'负债合计(资产负债表)(半年度)(一般工商业)'
'负债合计(资产负债表)(年报)(一般工商业)'
'负债和所有者权益(或股东权益)总计(资产负债表)(半年度)(一般工商业)'
'负债和所有者权益(或股东权益)总计(资产负债表)(年报)(一般工商业)'
'货币资金(资产负债表)(半年度)(一般工商业)'
'货币资金(资产负债表)(年报)(一般工商业)'
'资产总计(资产负债表)(半年度)(一般工商业)'
'资产总计(资产负债表)(年报)(一般工商业)'
'资本公积(资产负债表)(半年度)(一般工商业)'
'资本公积(资产负债表)(年报)(一般工商业)'
'递延所得税负债(资产负债表)(半年度)(一般工商业)'
'递延所得税负债(资产负债表)(年报)(一般工商业)'
'递延所得税资产(资产负债表)(半年度)(一般工商业)'
'递延所得税资产(资产负债表)(年报)(一般工商业)'
'长期借款(资产负债表)(半年度)(一般工商业)'
'长期借款(资产负债表)(年报)(一般工商业)'
'长期待摊费用(资产负债表)(半年度)(一般工商业)'
'长期待摊费用(资产负债表)(年报)(一般工商业)'
'长期股权投资(资产负债表)(半年度)(一般工商业)'
'长期股权投资(资产负债表)(年报)(一般工商业)'
'非流动负债合计(资产负债表)(半年度)(一般工商业)'
'非流动负债合计(资产负债表)(年报)(一般工商业)'
'非流动资产合计(资产负债表)(半年度)(一般工商业)'
'非流动资产合计(资产负债表)(年报)(一般工商业)'
'预付款项(资产负债表)(半年度)(一般工商业)'
'预付款项(资产负债表)(年报)(一般工商业)'
'预收款项(资产负债表)(半年度)(一般工商业)'
'预收款项(资产负债表)(年报)(一般工商业)'
'预计负债(资产负债表)(半年度)(一般工商业)'
'预计负债(资产负债表)(年报)(一般工商业)'
'专项应付款(资产负债表)(半年度)(一般工商业)'
'专项应付款(资产负债表)(年报)(一般工商业)'
'应付股利(资产负债表)(半年度)(一般工商业)'
'应付股利(资产负债表)(年报)(一般工商业)'
'应收票据(资产负债表)(半年度)(一般工商业)'
'应收票据(资产负债表)(年报)(一般工商业)'
'递延收益(资产负债表)(年报)(一般工商业)'
'长期应收款(资产负债表)(半年度)(一般工商业)'
'长期应收款(资产负债表)(年报)(一般工商业)'
'其他流动负债(资产负债表)(年报)(一般工商业)'
'减:库存股(资产负债表)(年报)(一般工商业)'
'固定资产清理(资产负债表)(年报)(一般工商业)'
'工程物资(资产负债表)(年报)(一般工商业)'
'应收股利(资产负债表)(年报)(一般工商业)'
'持有至到期投资(资产负债表)(年报)(一般工商业)'
'油气资产(资产负债表)(年报)(一般工商业)'
'生产性生物资产(资产负债表)(年报)(一般工商业)'
'研发支出(资产负债表)(年报)(一般工商业)'
'交易性金融资产(资产负债表)(半年度)(一般工商业)'
'交易性金融资产(资产负债表)(年报)(一般工商业)'
'一年内到期的非流动资产(资产负债表)(半年度)(一般工商业)'
'一年内到期的非流动资产(资产负债表)(年报)(一般工商业)'
'专项储备(资产负债表)(半年度)(一般工商业)'
'专项储备(资产负债表)(年报)(一般工商业)'
'应收利息(资产负债表)(年报)(一般工商业)'
'研发支出(资产负债表)(半年度)(一般工商业)'
'递延收益(资产负债表)(半年度)(一般工商业)'
'划分为持有待售的资产(资产负债表)(半年度)(一般工商业)'
'划分为持有待售的资产(资产负债表)(年报)(一般工商业)'
'发放委托贷款及垫款(资产负债表)(半年度)(一般工商业)'
'发放委托贷款及垫款(资产负债表)(年报)(一般工商业)'
'应收利息(资产负债表)(半年度)(一般工商业)'
'应收股利(资产负债表)(半年度)(一般工商业)'
'长期应付款(资产负债表)(半年度)(一般工商业)'
'长期应付款(资产负债表)(年报)(一般工商业)'
'其他流动负债(资产负债表)(半年度)(一般工商业)'
'交易性金融负债(资产负债表)(半年度)(一般工商业)'
'交易性金融负债(资产负债表)(年报)(一般工商业)'
'长期应付职工薪酬(资产负债表)(半年度)(一般工商业)'
'长期应付职工薪酬(资产负债表)(年报)(一般工商业)'
'资产的调整金额(资产负债表)(半年度)(一般工商业)'
'生产性生物资产(资产负债表)(半年度)(一般工商业)'
'衍生金融负债(资产负债表)(半年度)(一般工商业)'
'衍生金融负债(资产负债表)(年报)(一般工商业)'
'吸收存款(资产负债表)(半年度)(一般工商业)'
'吸收存款(资产负债表)(年报)(一般工商业)'
'工程物资(资产负债表)(半年度)(一般工商业)'
'影响营业利润的特殊项目(利润表)(年报)(一般工商业)'
'流动资产的特殊项目(资产负债表)(年报)(一般工商业)'
'其他权益工具(资产负债表)(年报)(一般工商业)'
'减:库存股(资产负债表)(半年度)(一般工商业)'
'其他权益工具(资产负债表)(半年度)(一般工商业)'
'固定资产清理(资产负债表)(半年度)(一般工商业)'
'永续债(资产负债表)(年报)(一般工商业)'
'流动负债的特殊项目(资产负债表)(年报)(一般工商业)'
'非流动负债的特殊项目(资产负债表)(半年度)(一般工商业)'
'非流动负债的特殊项目(资产负债表)(年报)(一般工商业)'
'非流动资产的特殊项目(资产负债表)(半年度)(一般工商业)'
'非流动资产的特殊项目(资产负债表)(年报)(一般工商业)'
'一般风险准备(资产负债表)(半年度)(一般工商业)'
'一般风险准备(资产负债表)(年报)(一般工商业)'
'买入返售金融资产(资产负债表)(半年度)(一般工商业)'
'买入返售金融资产(资产负债表)(年报)(一般工商业)'
'代理买卖证券款(资产负债表)(半年度)(一般工商业)'
'代理买卖证券款(资产负债表)(年报)(一般工商业)'
'保险合同准备金(资产负债表)(半年度)(一般工商业)'
'保险合同准备金(资产负债表)(年报)(一般工商业)'
'卖出回购金融资产款(资产负债表)(半年度)(一般工商业)'
'卖出回购金融资产款(资产负债表)(年报)(一般工商业)'
'应付分保账款(资产负债表)(半年度)(一般工商业)'
'应付分保账款(资产负债表)(年报)(一般工商业)'
'应付手续费及佣金(资产负债表)(半年度)(一般工商业)'
'应付手续费及佣金(资产负债表)(年报)(一般工商业)'
'应收保费(资产负债表)(半年度)(一般工商业)'
'应收保费(资产负债表)(年报)(一般工商业)'
'应收分保合同准备金(资产负债表)(半年度)(一般工商业)'
'应收分保合同准备金(资产负债表)(年报)(一般工商业)'
'应收分保账款(资产负债表)(半年度)(一般工商业)'
'应收分保账款(资产负债表)(年报)(一般工商业)'
'拆入资金(资产负债表)(年报)(一般工商业)'
'持有至到期投资(资产负债表)(半年度)(一般工商业)'
'流动负债的特殊项目(资产负债表)(半年度)(一般工商业)'
'流动资产的特殊项目(资产负债表)(半年度)(一般工商业)'
'结算备付金(资产负债表)(半年度)(一般工商业)'
'结算备付金(资产负债表)(年报)(一般工商业)'
'归属于母公司所有者权益特殊项目(资产负债表)(半年度)(一般工商业)'
'拆出资金(资产负债表)(半年度)(一般工商业)'
'拆出资金(资产负债表)(年报)(一般工商业)'
'所有者权益特殊项目(资产负债表)(年报)(一般工商业)'
'永续债(资产负债表)(半年度)(一般工商业)'
'划分为持有待售的负债(资产负债表)(年报)(一般工商业)'
'向中央银行借款(资产负债表)(半年度)(一般工商业)'
'向中央银行借款(资产负债表)(年报)(一般工商业)'
'代理承销证券款(资产负债表)(年报)(一般工商业)'
'一般风险准备(资产负债表)(半年度)(证券)'
'一般风险准备(资产负债表)(年报)(证券)'
'买入返售金融资产(资产负债表)(半年度)(证券)'
'买入返售金融资产(资产负债表)(年报)(证券)'
'交易性金融负债(资产负债表)(半年度)(证券)'
'交易性金融负债(资产负债表)(年报)(证券)'
'交易性金融资产(资产负债表)(半年度)(证券)'
'交易性金融资产(资产负债表)(年报)(证券)'
'代理买卖证券款(资产负债表)(半年度)(证券)'
'代理买卖证券款(资产负债表)(年报)(证券)'
'其中:客户备付金(资产负债表)(半年度)(证券)'
'其中:客户备付金(资产负债表)(年报)(证券)'
'其中:客户资金存款(资产负债表)(半年度)(证券)'
'其中:客户资金存款(资产负债表)(年报)(证券)'
'其他综合收益(资产负债表)(半年度)(证券)'
'其他综合收益(资产负债表)(年报)(证券)'
'其他负债(资产负债表)(半年度)(证券)'
'其他负债(资产负债表)(年报)(证券)'
'其他资产(资产负债表)(半年度)(证券)'
'其他资产(资产负债表)(年报)(证券)'
'利润总额(亏损总额以“－”号填列)(利润表)(半年度)(证券)'
'利润总额(亏损总额以“－”号填列)(利润表)(年报)(证券)'
'卖出回购金融资产款(资产负债表)(半年度)(证券)'
'卖出回购金融资产款(资产负债表)(年报)(证券)'
'可供出售金融资产(资产负债表)(半年度)(证券)'
'可供出售金融资产(资产负债表)(年报)(证券)'
'固定资产(资产负债表)(半年度)(证券)'
'固定资产(资产负债表)(年报)(证券)'
'存出保证金(资产负债表)(半年度)(证券)'
'存出保证金(资产负债表)(年报)(证券)'
'实收资本(或股本)(资产负债表)(半年度)(证券)'
'实收资本(或股本)(资产负债表)(年报)(证券)'
'少数股东权益(资产负债表)(半年度)(证券)'
'少数股东权益(资产负债表)(年报)(证券)'
'应交税费(资产负债表)(半年度)(证券)'
'应交税费(资产负债表)(年报)(证券)'
'应付债券(资产负债表)(半年度)(证券)'
'应付债券(资产负债表)(年报)(证券)'
'应付利息(资产负债表)(半年度)(证券)'
'应付利息(资产负债表)(年报)(证券)'
'应付职工薪酬(资产负债表)(半年度)(证券)'
'应付职工薪酬(资产负债表)(年报)(证券)'
'应收利息(资产负债表)(半年度)(证券)'
'应收利息(资产负债表)(年报)(证券)'
'归属于母公司所有者权益合计(资产负债表)(半年度)(证券)'
'归属于母公司所有者权益合计(资产负债表)(年报)(证券)'
'所有者权益(或股东权益)合计(资产负债表)(半年度)(证券)'
'所有者权益(或股东权益)合计(资产负债表)(年报)(证券)'
'投资性房地产(资产负债表)(半年度)(证券)'
'投资性房地产(资产负债表)(年报)(证券)'
'拆入资金(资产负债表)(半年度)(证券)'
'拆入资金(资产负债表)(年报)(证券)'
'无形资产(资产负债表)(半年度)(证券)'
'无形资产(资产负债表)(年报)(证券)'
'未分配利润(资产负债表)(半年度)(证券)'
'未分配利润(资产负债表)(年报)(证券)'
'盈余公积(资产负债表)(半年度)(证券)'
'盈余公积(资产负债表)(年报)(证券)'
'短期借款(资产负债表)(半年度)(证券)'
'短期借款(资产负债表)(年报)(证券)'
'结算备付金(资产负债表)(半年度)(证券)'
'结算备付金(资产负债表)(年报)(证券)'
'营业利润(亏损以“－”号填列)(利润表)(半年度)(证券)'
'营业利润(亏损以“－”号填列)(利润表)(年报)(证券)'
'营业收入(利润表)(半年度)(证券)'
'营业收入(利润表)(年报)(证券)'
'衍生金融负债(资产负债表)(半年度)(证券)'
'衍生金融负债(资产负债表)(年报)(证券)'
'衍生金融资产(资产负债表)(半年度)(证券)'
'衍生金融资产(资产负债表)(年报)(证券)'
'负债合计(资产负债表)(半年度)(证券)'
'负债合计(资产负债表)(年报)(证券)'
'负债和所有者权益(或股东权益)总计(资产负债表)(半年度)(证券)'
'负债和所有者权益(或股东权益)总计(资产负债表)(年报)(证券)'
'负债的特殊项目(资产负债表)(半年度)(证券)'
'负债的特殊项目(资产负债表)(年报)(证券)'
'货币资金(资产负债表)(半年度)(证券)'
'货币资金(资产负债表)(年报)(证券)'
'资产总计(资产负债表)(半年度)(证券)'
'资产总计(资产负债表)(年报)(证券)'
'资产的特殊项目(资产负债表)(半年度)(证券)'
'资产的特殊项目(资产负债表)(年报)(证券)'
'资本公积(资产负债表)(半年度)(证券)'
'资本公积(资产负债表)(年报)(证券)'
'递延所得税负债(资产负债表)(半年度)(证券)'
'递延所得税负债(资产负债表)(年报)(证券)'
'递延所得税资产(资产负债表)(半年度)(证券)'
'递延所得税资产(资产负债表)(年报)(证券)'
'长期借款(资产负债表)(半年度)(证券)'
'长期借款(资产负债表)(年报)(证券)'
'长期股权投资(资产负债表)(半年度)(证券)'
'长期股权投资(资产负债表)(年报)(证券)'
'划分为持有待售的负债(资产负债表)(半年度)(一般工商业)'
'其中：优先股(资产负债表)(半年度)(一般工商业)'
'其中：优先股(资产负债表)(年报)(一般工商业)'
'代理承销证券款(资产负债表)(半年度)(一般工商业)'
'影响营业利润的特殊项目(利润表)(半年度)(一般工商业)'
'拆入资金(资产负债表)(半年度)(一般工商业)'
'归属于母公司所有者权益特殊项目(资产负债表)(年报)(一般工商业)'
'影响利润总额的调整金额(利润表)(年报)(一般工商业)'
'影响营业利润的调整金额(利润表)(年报)(一般工商业)'
'利润总额(亏损总额以“－”号填列)(利润表)(年报)(保险)'
'营业利润(亏损以“－”号填列)(利润表)(年报)(保险)'
'营业收入(利润表)(年报)(保险)'
'营业收入的特殊项目(利润表)(年报)(保险)'
'非流动资产的调整金额(资产负债表)(半年度)(一般工商业)'
'预计负债(资产负债表)(年报)(证券)'
'油气资产(资产负债表)(半年度)(一般工商业)'
'减:库存股(资产负债表)(半年度)(证券)'
'持有至到期投资(资产负债表)(半年度)(证券)'
'持有至到期投资(资产负债表)(年报)(证券)'
'预计负债(资产负债表)(半年度)(证券)'
'交易风险准备(资产负债表)(半年度)(证券)'
'交易风险准备(资产负债表)(年报)(证券)'
'流动资产的调整金额(资产负债表)(半年度)(一般工商业)'
'营业收入的特殊项目(利润表)(年报)(证券)'
'在建工程(资产负债表)(半年度)(银行)'
'在建工程(资产负债表)(年报)(银行)'
'少数股东权益(资产负债表)(半年度)(银行)'
'少数股东权益(资产负债表)(年报)(银行)'
'负债的特殊项目(资产负债表)(年报)(银行)'
'递延所得税负债(资产负债表)(半年度)(银行)'
'外币报表折算差额(资产负债表)(半年度)(一般工商业)'
'流动负债的调整项目(资产负债表)(半年度)(一般工商业)'
'负债和所有者权益合计调整金额(资产负债表)(半年度)(一般工商业)'
'负债的调整金额(资产负债表)(半年度)(一般工商业)'
'所有者权益调整金额(资产负债表)(半年度)(一般工商业)'
'代理承销证券款(资产负债表)(年报)(证券)'
'代理承销证券款(资产负债表)(半年度)(证券)'
'其他权益工具(资产负债表)(半年度)(证券)'
'其他权益工具(资产负债表)(年报)(证券)'
'拆出资金(资产负债表)(半年度)(证券)'
'永续债(资产负债表)(半年度)(证券)'
'永续债(资产负债表)(年报)(证券)'
'归属于母公司所有者权益特殊项目(资产负债表)(半年度)(证券)'
'影响营业利润的调整金额(利润表)(半年度)(银行)'
'所有者权益调整金额(资产负债表)(年报)(银行)'
'营业收入的调整金额(利润表)(年报)(银行)'
'负债和所有者权益合计调整金额(资产负债表)(半年度)(银行)'
'负债的调整金额(资产负债表)(半年度)(银行)'
'资产的调整金额(资产负债表)(半年度)(银行)'
'资产的调整金额(资产负债表)(年报)(银行)'
'递延所得税负债(资产负债表)(年报)(银行)'
'长期股权投资(资产负债表)(年报)(银行)'
'归属于母公司所有者权益调整金额(资产负债表)(半年度)(一般工商业)'
'非流动负债的调整项目(资产负债表)(半年度)(一般工商业)'
'影响营业利润的特殊项目(利润表)(半年度)(银行)'
'归属于母公司所有者权益调整金额(资产负债表)(年报)(一般工商业)'
'资产的调整金额(资产负债表)(年报)(一般工商业)'
'非流动资产的调整金额(资产负债表)(年报)(一般工商业)'
'负债和所有者权益合计调整金额(资产负债表)(年报)(一般工商业)'
'影响营业利润的调整金额(利润表)(半年度)(一般工商业)'
'买入返售金融资产(资产负债表)(半年度)(保险)'
'买入返售金融资产(资产负债表)(年报)(保险)'
'交易性金融资产(资产负债表)(半年度)(保险)'
'交易性金融资产(资产负债表)(年报)(保险)'
'保户储金及投资款(资产负债表)(半年度)(保险)'
'保户储金及投资款(资产负债表)(年报)(保险)'
'其他综合收益(资产负债表)(半年度)(保险)'
'其他综合收益(资产负债表)(年报)(保险)'
'其他负债(资产负债表)(半年度)(保险)'
'其他负债(资产负债表)(年报)(保险)'
'其他资产(资产负债表)(半年度)(保险)'
'其他资产(资产负债表)(年报)(保险)'
'利润总额(亏损总额以“－”号填列)(利润表)(半年度)(保险)'
'卖出回购金融资产款(资产负债表)(年报)(保险)'
'可供出售金融资产(资产负债表)(半年度)(保险)'
'可供出售金融资产(资产负债表)(年报)(保险)'
'固定资产(资产负债表)(半年度)(保险)'
'固定资产(资产负债表)(年报)(保险)'
'存出资本保证金(资产负债表)(半年度)(保险)'
'存出资本保证金(资产负债表)(年报)(保险)'
'定期存款(资产负债表)(半年度)(保险)'
'定期存款(资产负债表)(年报)(保险)'
'实收资本(或股本)(资产负债表)(半年度)(保险)'
'实收资本(或股本)(资产负债表)(年报)(保险)'
'少数股东权益(资产负债表)(半年度)(保险)'
'少数股东权益(资产负债表)(年报)(保险)'
'应交税费(资产负债表)(半年度)(保险)'
'应交税费(资产负债表)(年报)(保险)'
'应付债券(资产负债表)(半年度)(保险)'
'应付债券(资产负债表)(年报)(保险)'
'应付分保账款(资产负债表)(半年度)(保险)'
'应付分保账款(资产负债表)(年报)(保险)'
'应付手续费及佣金(资产负债表)(半年度)(保险)'
'应付手续费及佣金(资产负债表)(年报)(保险)'
'应付职工薪酬(资产负债表)(半年度)(保险)'
'应付职工薪酬(资产负债表)(年报)(保险)'
'应付赔付款(资产负债表)(半年度)(保险)'
'应付赔付款(资产负债表)(年报)(保险)'
'应收代位追偿款(资产负债表)(半年度)(保险)'
'应收代位追偿款(资产负债表)(年报)(保险)'
'应收保费(资产负债表)(半年度)(保险)'
'应收保费(资产负债表)(年报)(保险)'
'应收分保未决赔款准备金(资产负债表)(半年度)(保险)'
'应收分保未决赔款准备金(资产负债表)(年报)(保险)'
'应收分保未到期责任准备金(资产负债表)(半年度)(保险)'
'应收分保未到期责任准备金(资产负债表)(年报)(保险)'
'应收分保账款(资产负债表)(半年度)(保险)'
'应收分保账款(资产负债表)(年报)(保险)'
'应收利息(资产负债表)(半年度)(保险)'
'应收利息(资产负债表)(年报)(保险)'
'归属于母公司所有者权益合计(资产负债表)(半年度)(保险)'
'归属于母公司所有者权益合计(资产负债表)(年报)(保险)'
'所有者权益(或股东权益)合计(资产负债表)(半年度)(保险)'
'所有者权益(或股东权益)合计(资产负债表)(年报)(保险)'
'持有至到期投资(资产负债表)(半年度)(保险)'
'持有至到期投资(资产负债表)(年报)(保险)'
'无形资产(资产负债表)(半年度)(保险)'
'无形资产(资产负债表)(年报)(保险)'
'未决赔款准备金(资产负债表)(半年度)(保险)'
'未决赔款准备金(资产负债表)(年报)(保险)'
'未分配利润(资产负债表)(半年度)(保险)'
'未分配利润(资产负债表)(年报)(保险)'
'未到期责任准备金(资产负债表)(半年度)(保险)'
'未到期责任准备金(资产负债表)(年报)(保险)'
'盈余公积(资产负债表)(半年度)(保险)'
'盈余公积(资产负债表)(年报)(保险)'
'短期借款(资产负债表)(半年度)(保险)'
'短期借款(资产负债表)(年报)(保险)'
'营业利润(亏损以“－”号填列)(利润表)(半年度)(保险)'
'营业收入(利润表)(半年度)(保险)'
'衍生金融资产(资产负债表)(年报)(保险)'
'负债合计(资产负债表)(半年度)(保险)'
'负债合计(资产负债表)(年报)(保险)'
'负债和所有者权益(或股东权益)总计(资产负债表)(半年度)(保险)'
'负债和所有者权益(或股东权益)总计(资产负债表)(年报)(保险)'
'负债的特殊项目(资产负债表)(半年度)(保险)'
'负债的特殊项目(资产负债表)(年报)(保险)'
'货币资金(资产负债表)(半年度)(保险)'
'货币资金(资产负债表)(年报)(保险)'
'资产总计(资产负债表)(半年度)(保险)'
'资产总计(资产负债表)(年报)(保险)'
'资产的特殊项目(资产负债表)(半年度)(保险)'
'资产的特殊项目(资产负债表)(年报)(保险)'
'资本公积(资产负债表)(半年度)(保险)'
'资本公积(资产负债表)(年报)(保险)'
'递延所得税负债(资产负债表)(半年度)(保险)'
'递延所得税负债(资产负债表)(年报)(保险)'
'递延所得税资产(资产负债表)(半年度)(保险)'
'递延所得税资产(资产负债表)(年报)(保险)'
'长期股权投资(资产负债表)(半年度)(保险)'
'长期股权投资(资产负债表)(年报)(保险)'
'预收保费(资产负债表)(半年度)(保险)'
'预收保费(资产负债表)(年报)(保险)'
'拆出资金(资产负债表)(年报)(证券)'
'应收融资租赁款(资产负债表)(年报)(银行)'
'负债和所有者权益合计调整金额(资产负债表)(年报)(证券)'
'负债的调整金额(资产负债表)(年报)(证券)'
'资产的调整金额(资产负债表)(年报)(证券)'
'影响利润总额的特殊项目(利润表)(半年度)(证券)'
'营业收入的特殊项目(利润表)(半年度)(证券)'
'归属于母公司所有者权益调整金额(资产负债表)(半年度)(银行)'
'应收融资租赁款(资产负债表)(半年度)(银行)'
'归属于母公司所有者权益特殊项目(资产负债表)(半年度)(银行)'
'一般风险准备(资产负债表)(半年度)(保险)'
'一般风险准备(资产负债表)(年报)(保险)'
'交易性金融负债(资产负债表)(半年度)(保险)'
'交易性金融负债(资产负债表)(年报)(保险)'
'保户质押贷款(资产负债表)(半年度)(保险)'
'保户质押贷款(资产负债表)(年报)(保险)'
'卖出回购金融资产款(资产负债表)(半年度)(保险)'
'应付保单红利(资产负债表)(半年度)(保险)'
'应付保单红利(资产负债表)(年报)(保险)'
'投资性房地产(资产负债表)(半年度)(保险)'
'投资性房地产(资产负债表)(年报)(保险)'
'拆入资金(资产负债表)(半年度)(保险)'
'拆入资金(资产负债表)(年报)(保险)'
'拆出资金(资产负债表)(半年度)(保险)'
'拆出资金(资产负债表)(年报)(保险)'
'独立账户负债(资产负债表)(半年度)(保险)'
'独立账户负债(资产负债表)(年报)(保险)'
'独立账户资产(资产负债表)(半年度)(保险)'
'独立账户资产(资产负债表)(年报)(保险)'
'营业收入的特殊项目(利润表)(半年度)(保险)'
'衍生金融负债(资产负债表)(半年度)(保险)'
'衍生金融负债(资产负债表)(年报)(保险)'
'衍生金融资产(资产负债表)(半年度)(保险)'
'长期借款(资产负债表)(半年度)(保险)'
'长期借款(资产负债表)(年报)(保险)'
'营业收入的特殊项目(利润表)(半年度)(银行)'
'营业收入的特殊项目(利润表)(年报)(银行)'
'寿险责任准备金(资产负债表)(半年度)(保险)'
'寿险责任准备金(资产负债表)(年报)(保险)'
'应收分保寿险责任准备金(资产负债表)(半年度)(保险)'
'应收分保寿险责任准备金(资产负债表)(年报)(保险)'
'应收分保长期健康险责任准备金(资产负债表)(半年度)(保险)'
'应收分保长期健康险责任准备金(资产负债表)(年报)(保险)'
'长期健康险责任准备金(资产负债表)(半年度)(保险)'
'长期健康险责任准备金(资产负债表)(年报)(保险)'
'其中:交易席位费(资产负债表)(半年度)(证券)'
'减:库存股(资产负债表)(年报)(证券)'
'其他权益工具(资产负债表)(半年度)(保险)'
'其他权益工具(资产负债表)(年报)(保险)'
'资产的调整金额(资产负债表)(半年度)(证券)'
'归属于母公司所有者权益调整金额(资产负债表)(半年度)(证券)'
'减:库存股(资产负债表)(半年度)(银行)'
'减:库存股(资产负债表)(年报)(银行)'
'归属于母公司所有者权益调整金额(资产负债表)(年报)(证券)'
'影响利润总额的调整金额(利润表)(年报)(证券)'
'营业收入的调整金额(利润表)(年报)(证券)'
=== database/enterprise/company_operation_status_detail.csv 1707
'一般风险准备(资产负债表)(一季度)(银行)'
'一般风险准备(资产负债表)(三季度)(银行)'
'买入返售金融资产(资产负债表)(一季度)(银行)'
'买入返售金融资产(资产负债表)(三季度)(银行)'
'交易性金融负债(资产负债表)(一季度)(银行)'
'交易性金融负债(资产负债表)(三季度)(银行)'
'交易性金融资产(资产负债表)(一季度)(银行)'
'交易性金融资产(资产负债表)(三季度)(银行)'
'其中：优先股(资产负债表)(三季度)(银行)'
'其他权益工具(资产负债表)(一季度)(银行)'
'其他权益工具(资产负债表)(三季度)(银行)'
'其他综合收益(资产负债表)(一季度)(银行)'
'其他综合收益(资产负债表)(三季度)(银行)'
'其他负债(资产负债表)(一季度)(银行)'
'其他负债(资产负债表)(三季度)(银行)'
'其他资产(资产负债表)(一季度)(银行)'
'其他资产(资产负债表)(三季度)(银行)'
'利润总额(亏损总额以“－”号填列)(利润表)(一季度)(银行)'
'利润总额(亏损总额以“－”号填列)(利润表)(三季度)(银行)'
'卖出回购金融资产款(资产负债表)(一季度)(银行)'
'发放委托贷款及垫款(资产负债表)(一季度)(银行)'
'发放委托贷款及垫款(资产负债表)(三季度)(银行)'
'可供出售金融资产(资产负债表)(一季度)(银行)'
'可供出售金融资产(资产负债表)(三季度)(银行)'
'同业及其他金融机构存放款项(资产负债表)(一季度)(银行)'
'同业及其他金融机构存放款项(资产负债表)(三季度)(银行)'
'向中央银行借款(资产负债表)(一季度)(银行)'
'向中央银行借款(资产负债表)(三季度)(银行)'
'吸收存款(资产负债表)(一季度)(银行)'
'吸收存款(资产负债表)(三季度)(银行)'
'商誉(资产负债表)(一季度)(银行)'
'商誉(资产负债表)(三季度)(银行)'
'固定资产(资产负债表)(一季度)(银行)'
'固定资产(资产负债表)(三季度)(银行)'
'存放同业款项(资产负债表)(一季度)(银行)'
'存放同业款项(资产负债表)(三季度)(银行)'
'实收资本(或股本)(资产负债表)(一季度)(银行)'
'实收资本(或股本)(资产负债表)(三季度)(银行)'
'应交税费(资产负债表)(一季度)(银行)'
'应交税费(资产负债表)(三季度)(银行)'
'应付债券(资产负债表)(一季度)(银行)'
'应付债券(资产负债表)(三季度)(银行)'
'应付利息(资产负债表)(一季度)(银行)'
'应付利息(资产负债表)(三季度)(银行)'
'应付职工薪酬(资产负债表)(一季度)(银行)'
'应付职工薪酬(资产负债表)(三季度)(银行)'
'应收利息(资产负债表)(一季度)(银行)'
'应收利息(资产负债表)(三季度)(银行)'
'应收款项类投资(资产负债表)(一季度)(银行)'
'应收款项类投资(资产负债表)(三季度)(银行)'
'归属于母公司所有者权益合计(资产负债表)(一季度)(银行)'
'归属于母公司所有者权益合计(资产负债表)(三季度)(银行)'
'所有者权益(或股东权益)合计(资产负债表)(一季度)(银行)'
'所有者权益(或股东权益)合计(资产负债表)(三季度)(银行)'
'投资性房地产(资产负债表)(一季度)(银行)'
'投资性房地产(资产负债表)(三季度)(银行)'
'拆入资金(资产负债表)(一季度)(银行)'
'拆入资金(资产负债表)(三季度)(银行)'
'拆出资金(资产负债表)(一季度)(银行)'
'拆出资金(资产负债表)(三季度)(银行)'
'持有至到期投资(资产负债表)(一季度)(银行)'
'持有至到期投资(资产负债表)(三季度)(银行)'
'无形资产(资产负债表)(一季度)(银行)'
'无形资产(资产负债表)(三季度)(银行)'
'未分配利润(资产负债表)(一季度)(银行)'
'未分配利润(资产负债表)(三季度)(银行)'
'现金及存放中央银行款项(资产负债表)(一季度)(银行)'
'现金及存放中央银行款项(资产负债表)(三季度)(银行)'
'盈余公积(资产负债表)(一季度)(银行)'
'盈余公积(资产负债表)(三季度)(银行)'
'营业利润(亏损以“－”号填列)(利润表)(一季度)(银行)'
'营业利润(亏损以“－”号填列)(利润表)(三季度)(银行)'
'营业收入(利润表)(一季度)(银行)'
'营业收入(利润表)(三季度)(银行)'
'衍生金融负债(资产负债表)(一季度)(银行)'
'衍生金融负债(资产负债表)(三季度)(银行)'
'衍生金融资产(资产负债表)(一季度)(银行)'
'衍生金融资产(资产负债表)(三季度)(银行)'
'负债合计(资产负债表)(一季度)(银行)'
'负债合计(资产负债表)(三季度)(银行)'
'负债和所有者权益(或股东权益)总计(资产负债表)(一季度)(银行)'
'负债和所有者权益(或股东权益)总计(资产负债表)(三季度)(银行)'
'负债的特殊项目(资产负债表)(一季度)(银行)'
'贵金属(资产负债表)(一季度)(银行)'
'贵金属(资产负债表)(三季度)(银行)'
'资产总计(资产负债表)(一季度)(银行)'
'资产总计(资产负债表)(三季度)(银行)'
'资产的特殊项目(资产负债表)(一季度)(银行)'
'资产的特殊项目(资产负债表)(三季度)(银行)'
'资本公积(资产负债表)(一季度)(银行)'
'资本公积(资产负债表)(三季度)(银行)'
'递延所得税资产(资产负债表)(一季度)(银行)'
'递延所得税资产(资产负债表)(三季度)(银行)'
'长期股权投资(资产负债表)(一季度)(银行)'
'长期股权投资(资产负债表)(三季度)(银行)'
'预计负债(资产负债表)(一季度)(银行)'
'预计负债(资产负债表)(三季度)(银行)'
'一年内到期的非流动负债(资产负债表)(一季度)(一般工商业)'
'一年内到期的非流动负债(资产负债表)(三季度)(一般工商业)'
'交易性金融资产(资产负债表)(一季度)(一般工商业)'
'其他应付款(资产负债表)(一季度)(一般工商业)'
'其他应付款(资产负债表)(三季度)(一般工商业)'
'其他应收款(资产负债表)(一季度)(一般工商业)'
'其他应收款(资产负债表)(三季度)(一般工商业)'
'其他流动资产(资产负债表)(一季度)(一般工商业)'
'其他流动资产(资产负债表)(三季度)(一般工商业)'
'其他综合收益(资产负债表)(一季度)(一般工商业)'
'其他综合收益(资产负债表)(三季度)(一般工商业)'
'其他非流动负债(资产负债表)(一季度)(一般工商业)'
'其他非流动负债(资产负债表)(三季度)(一般工商业)'
'其他非流动资产(资产负债表)(一季度)(一般工商业)'
'其他非流动资产(资产负债表)(三季度)(一般工商业)'
'利润总额(亏损总额以“－”号填列)(利润表)(一季度)(一般工商业)'
'利润总额(亏损总额以“－”号填列)(利润表)(三季度)(一般工商业)'
'可供出售金融资产(资产负债表)(一季度)(一般工商业)'
'可供出售金融资产(资产负债表)(三季度)(一般工商业)'
'商誉(资产负债表)(一季度)(一般工商业)'
'商誉(资产负债表)(三季度)(一般工商业)'
'固定资产(资产负债表)(一季度)(一般工商业)'
'固定资产(资产负债表)(三季度)(一般工商业)'
'在建工程(资产负债表)(一季度)(一般工商业)'
'在建工程(资产负债表)(三季度)(一般工商业)'
'存货(资产负债表)(一季度)(一般工商业)'
'存货(资产负债表)(三季度)(一般工商业)'
'实收资本(或股本)(资产负债表)(一季度)(一般工商业)'
'实收资本(或股本)(资产负债表)(三季度)(一般工商业)'
'少数股东权益(资产负债表)(一季度)(一般工商业)'
'少数股东权益(资产负债表)(三季度)(一般工商业)'
'应交税费(资产负债表)(一季度)(一般工商业)'
'应交税费(资产负债表)(三季度)(一般工商业)'
'应付债券(资产负债表)(一季度)(一般工商业)'
'应付债券(资产负债表)(三季度)(一般工商业)'
'应付利息(资产负债表)(一季度)(一般工商业)'
'应付利息(资产负债表)(三季度)(一般工商业)'
'应付票据(资产负债表)(一季度)(一般工商业)'
'应付票据(资产负债表)(三季度)(一般工商业)'
'应付职工薪酬(资产负债表)(一季度)(一般工商业)'
'应付职工薪酬(资产负债表)(三季度)(一般工商业)'
'应付账款(资产负债表)(一季度)(一般工商业)'
'应付账款(资产负债表)(三季度)(一般工商业)'
'应收账款(资产负债表)(一季度)(一般工商业)'
'应收账款(资产负债表)(三季度)(一般工商业)'
'归属于母公司所有者权益合计(资产负债表)(一季度)(一般工商业)'
'归属于母公司所有者权益合计(资产负债表)(三季度)(一般工商业)'
'所有者权益(或股东权益)合计(资产负债表)(一季度)(一般工商业)'
'所有者权益(或股东权益)合计(资产负债表)(三季度)(一般工商业)'
'投资性房地产(资产负债表)(一季度)(一般工商业)'
'投资性房地产(资产负债表)(三季度)(一般工商业)'
'无形资产(资产负债表)(一季度)(一般工商业)'
'无形资产(资产负债表)(三季度)(一般工商业)'
'未分配利润(资产负债表)(一季度)(一般工商业)'
'未分配利润(资产负债表)(三季度)(一般工商业)'
'流动负债合计(资产负债表)(一季度)(一般工商业)'
'流动负债合计(资产负债表)(三季度)(一般工商业)'
'流动资产合计(资产负债表)(一季度)(一般工商业)'
'流动资产合计(资产负债表)(三季度)(一般工商业)'
'盈余公积(资产负债表)(一季度)(一般工商业)'
'盈余公积(资产负债表)(三季度)(一般工商业)'
'短期借款(资产负债表)(一季度)(一般工商业)'
'短期借款(资产负债表)(三季度)(一般工商业)'
'营业利润(亏损以“－”号填列)(利润表)(一季度)(一般工商业)'
'营业利润(亏损以“－”号填列)(利润表)(三季度)(一般工商业)'
'营业收入(利润表)(一季度)(一般工商业)'
'营业收入(利润表)(三季度)(一般工商业)'
'衍生金融负债(资产负债表)(三季度)(一般工商业)'
'衍生金融资产(资产负债表)(三季度)(一般工商业)'
'负债合计(资产负债表)(一季度)(一般工商业)'
'负债合计(资产负债表)(三季度)(一般工商业)'
'负债和所有者权益(或股东权益)总计(资产负债表)(一季度)(一般工商业)'
'负债和所有者权益(或股东权益)总计(资产负债表)(三季度)(一般工商业)'
'货币资金(资产负债表)(一季度)(一般工商业)'
'货币资金(资产负债表)(三季度)(一般工商业)'
'资产总计(资产负债表)(一季度)(一般工商业)'
'资产总计(资产负债表)(三季度)(一般工商业)'
'资本公积(资产负债表)(一季度)(一般工商业)'
'资本公积(资产负债表)(三季度)(一般工商业)'
'递延所得税负债(资产负债表)(一季度)(一般工商业)'
'递延所得税负债(资产负债表)(三季度)(一般工商业)'
'递延所得税资产(资产负债表)(一季度)(一般工商业)'
'递延所得税资产(资产负债表)(三季度)(一般工商业)'
'长期借款(资产负债表)(一季度)(一般工商业)'
'长期借款(资产负债表)(三季度)(一般工商业)'
'长期待摊费用(资产负债表)(一季度)(一般工商业)'
'长期待摊费用(资产负债表)(三季度)(一般工商业)'
'长期股权投资(资产负债表)(一季度)(一般工商业)'
'长期股权投资(资产负债表)(三季度)(一般工商业)'
'非流动负债合计(资产负债表)(一季度)(一般工商业)'
'非流动负债合计(资产负债表)(三季度)(一般工商业)'
'非流动资产合计(资产负债表)(一季度)(一般工商业)'
'非流动资产合计(资产负债表)(三季度)(一般工商业)'
'预付款项(资产负债表)(一季度)(一般工商业)'
'预付款项(资产负债表)(三季度)(一般工商业)'
'预收款项(资产负债表)(一季度)(一般工商业)'
'预收款项(资产负债表)(三季度)(一般工商业)'
'预计负债(资产负债表)(一季度)(一般工商业)'
'预计负债(资产负债表)(三季度)(一般工商业)'
'专项应付款(资产负债表)(一季度)(一般工商业)'
'专项应付款(资产负债表)(三季度)(一般工商业)'
'应付股利(资产负债表)(一季度)(一般工商业)'
'应付股利(资产负债表)(三季度)(一般工商业)'
'应收票据(资产负债表)(一季度)(一般工商业)'
'应收票据(资产负债表)(三季度)(一般工商业)'
'长期应收款(资产负债表)(一季度)(一般工商业)'
'长期应收款(资产负债表)(三季度)(一般工商业)'
'影响营业利润的特殊项目(利润表)(三季度)(一般工商业)'
'交易性金融资产(资产负债表)(三季度)(一般工商业)'
'一年内到期的非流动资产(资产负债表)(一季度)(一般工商业)'
'一年内到期的非流动资产(资产负债表)(三季度)(一般工商业)'
'专项储备(资产负债表)(一季度)(一般工商业)'
'专项储备(资产负债表)(三季度)(一般工商业)'
'研发支出(资产负债表)(一季度)(一般工商业)'
'研发支出(资产负债表)(三季度)(一般工商业)'
'递延收益(资产负债表)(一季度)(一般工商业)'
'递延收益(资产负债表)(三季度)(一般工商业)'
'其他流动负债(资产负债表)(一季度)(一般工商业)'
'划分为持有待售的资产(资产负债表)(一季度)(一般工商业)'
'划分为持有待售的资产(资产负债表)(三季度)(一般工商业)'
'发放委托贷款及垫款(资产负债表)(一季度)(一般工商业)'
'发放委托贷款及垫款(资产负债表)(三季度)(一般工商业)'
'固定资产清理(资产负债表)(一季度)(一般工商业)'
'工程物资(资产负债表)(一季度)(一般工商业)'
'应收利息(资产负债表)(一季度)(一般工商业)'
'应收利息(资产负债表)(三季度)(一般工商业)'
'应收股利(资产负债表)(一季度)(一般工商业)'
'应收股利(资产负债表)(三季度)(一般工商业)'
'持有至到期投资(资产负债表)(一季度)(一般工商业)'
'长期应付款(资产负债表)(一季度)(一般工商业)'
'长期应付款(资产负债表)(三季度)(一般工商业)'
'其他流动负债(资产负债表)(三季度)(一般工商业)'
'交易性金融负债(资产负债表)(一季度)(一般工商业)'
'交易性金融负债(资产负债表)(三季度)(一般工商业)'
'长期应付职工薪酬(资产负债表)(一季度)(一般工商业)'
'长期应付职工薪酬(资产负债表)(三季度)(一般工商业)'
'流动资产的特殊项目(资产负债表)(一季度)(一般工商业)'
'生产性生物资产(资产负债表)(一季度)(一般工商业)'
'生产性生物资产(资产负债表)(三季度)(一般工商业)'
'归属于母公司所有者权益调整金额(资产负债表)(一季度)(一般工商业)'
'负债和所有者权益合计调整金额(资产负债表)(一季度)(一般工商业)'
'衍生金融负债(资产负债表)(一季度)(一般工商业)'
'衍生金融资产(资产负债表)(一季度)(一般工商业)'
'归属于母公司所有者权益特殊项目(资产负债表)(一季度)(一般工商业)'
'卖出回购金融资产款(资产负债表)(一季度)(一般工商业)'
'吸收存款(资产负债表)(一季度)(一般工商业)'
'吸收存款(资产负债表)(三季度)(一般工商业)'
'工程物资(资产负债表)(三季度)(一般工商业)'
'拆入资金(资产负债表)(一季度)(一般工商业)'
'拆入资金(资产负债表)(三季度)(一般工商业)'
'持有至到期投资(资产负债表)(三季度)(一般工商业)'
'固定资产清理(资产负债表)(三季度)(一般工商业)'
'流动资产的调整金额(资产负债表)(一季度)(一般工商业)'
'流动负债的特殊项目(资产负债表)(一季度)(一般工商业)'
'减:库存股(资产负债表)(一季度)(一般工商业)'
'减:库存股(资产负债表)(三季度)(一般工商业)'
'其他权益工具(资产负债表)(一季度)(一般工商业)'
'其他权益工具(资产负债表)(三季度)(一般工商业)'
'永续债(资产负债表)(一季度)(一般工商业)'
'永续债(资产负债表)(三季度)(一般工商业)'
'非流动负债的特殊项目(资产负债表)(一季度)(一般工商业)'
'非流动负债的特殊项目(资产负债表)(三季度)(一般工商业)'
'非流动资产的特殊项目(资产负债表)(一季度)(一般工商业)'
'非流动资产的特殊项目(资产负债表)(三季度)(一般工商业)'
'一般风险准备(资产负债表)(一季度)(一般工商业)'
'一般风险准备(资产负债表)(三季度)(一般工商业)'
'买入返售金融资产(资产负债表)(一季度)(一般工商业)'
'买入返售金融资产(资产负债表)(三季度)(一般工商业)'
'代理买卖证券款(资产负债表)(一季度)(一般工商业)'
'代理买卖证券款(资产负债表)(三季度)(一般工商业)'
'保险合同准备金(资产负债表)(一季度)(一般工商业)'
'保险合同准备金(资产负债表)(三季度)(一般工商业)'
'卖出回购金融资产款(资产负债表)(三季度)(一般工商业)'
'应付分保账款(资产负债表)(一季度)(一般工商业)'
'应付分保账款(资产负债表)(三季度)(一般工商业)'
'应付手续费及佣金(资产负债表)(一季度)(一般工商业)'
'应付手续费及佣金(资产负债表)(三季度)(一般工商业)'
'应收保费(资产负债表)(一季度)(一般工商业)'
'应收保费(资产负债表)(三季度)(一般工商业)'
'应收分保合同准备金(资产负债表)(一季度)(一般工商业)'
'应收分保合同准备金(资产负债表)(三季度)(一般工商业)'
'应收分保账款(资产负债表)(一季度)(一般工商业)'
'应收分保账款(资产负债表)(三季度)(一般工商业)'
'流动负债的特殊项目(资产负债表)(三季度)(一般工商业)'
'流动资产的特殊项目(资产负债表)(三季度)(一般工商业)'
'结算备付金(资产负债表)(一季度)(一般工商业)'
'结算备付金(资产负债表)(三季度)(一般工商业)'
'代理承销证券款(资产负债表)(一季度)(一般工商业)'
'划分为持有待售的负债(资产负债表)(一季度)(一般工商业)'
'向中央银行借款(资产负债表)(一季度)(一般工商业)'
'拆出资金(资产负债表)(一季度)(一般工商业)'
'拆出资金(资产负债表)(三季度)(一般工商业)'
'归属于母公司所有者权益特殊项目(资产负债表)(三季度)(一般工商业)'
'向中央银行借款(资产负债表)(三季度)(一般工商业)'
'一般风险准备(资产负债表)(一季度)(证券)'
'一般风险准备(资产负债表)(三季度)(证券)'
'买入返售金融资产(资产负债表)(一季度)(证券)'
'买入返售金融资产(资产负债表)(三季度)(证券)'
'交易性金融负债(资产负债表)(一季度)(证券)'
'交易性金融负债(资产负债表)(三季度)(证券)'
'交易性金融资产(资产负债表)(一季度)(证券)'
'交易性金融资产(资产负债表)(三季度)(证券)'
'代理买卖证券款(资产负债表)(一季度)(证券)'
'代理买卖证券款(资产负债表)(三季度)(证券)'
'其中:客户备付金(资产负债表)(一季度)(证券)'
'其中:客户备付金(资产负债表)(三季度)(证券)'
'其中:客户资金存款(资产负债表)(一季度)(证券)'
'其中:客户资金存款(资产负债表)(三季度)(证券)'
'其他综合收益(资产负债表)(一季度)(证券)'
'其他综合收益(资产负债表)(三季度)(证券)'
'其他负债(资产负债表)(一季度)(证券)'
'其他负债(资产负债表)(三季度)(证券)'
'其他资产(资产负债表)(一季度)(证券)'
'其他资产(资产负债表)(三季度)(证券)'
'利润总额(亏损总额以“－”号填列)(利润表)(一季度)(证券)'
'利润总额(亏损总额以“－”号填列)(利润表)(三季度)(证券)'
'卖出回购金融资产款(资产负债表)(一季度)(证券)'
'卖出回购金融资产款(资产负债表)(三季度)(证券)'
'可供出售金融资产(资产负债表)(一季度)(证券)'
'可供出售金融资产(资产负债表)(三季度)(证券)'
'固定资产(资产负债表)(一季度)(证券)'
'固定资产(资产负债表)(三季度)(证券)'
'存出保证金(资产负债表)(一季度)(证券)'
'存出保证金(资产负债表)(三季度)(证券)'
'实收资本(或股本)(资产负债表)(一季度)(证券)'
'实收资本(或股本)(资产负债表)(三季度)(证券)'
'少数股东权益(资产负债表)(一季度)(证券)'
'少数股东权益(资产负债表)(三季度)(证券)'
'应交税费(资产负债表)(一季度)(证券)'
'应交税费(资产负债表)(三季度)(证券)'
'应付债券(资产负债表)(一季度)(证券)'
'应付债券(资产负债表)(三季度)(证券)'
'应付利息(资产负债表)(一季度)(证券)'
'应付利息(资产负债表)(三季度)(证券)'
'应付职工薪酬(资产负债表)(一季度)(证券)'
'应付职工薪酬(资产负债表)(三季度)(证券)'
'应收利息(资产负债表)(一季度)(证券)'
'应收利息(资产负债表)(三季度)(证券)'
'归属于母公司所有者权益合计(资产负债表)(一季度)(证券)'
'归属于母公司所有者权益合计(资产负债表)(三季度)(证券)'
'所有者权益(或股东权益)合计(资产负债表)(一季度)(证券)'
'所有者权益(或股东权益)合计(资产负债表)(三季度)(证券)'
'投资性房地产(资产负债表)(一季度)(证券)'
'投资性房地产(资产负债表)(三季度)(证券)'
'拆入资金(资产负债表)(一季度)(证券)'
'拆入资金(资产负债表)(三季度)(证券)'
'持有至到期投资(资产负债表)(一季度)(证券)'
'无形资产(资产负债表)(一季度)(证券)'
'无形资产(资产负债表)(三季度)(证券)'
'未分配利润(资产负债表)(一季度)(证券)'
'未分配利润(资产负债表)(三季度)(证券)'
'盈余公积(资产负债表)(一季度)(证券)'
'盈余公积(资产负债表)(三季度)(证券)'
'短期借款(资产负债表)(一季度)(证券)'
'短期借款(资产负债表)(三季度)(证券)'
'结算备付金(资产负债表)(一季度)(证券)'
'结算备付金(资产负债表)(三季度)(证券)'
'营业利润(亏损以“－”号填列)(利润表)(一季度)(证券)'
'营业利润(亏损以“－”号填列)(利润表)(三季度)(证券)'
'营业收入(利润表)(一季度)(证券)'
'营业收入(利润表)(三季度)(证券)'
'衍生金融负债(资产负债表)(一季度)(证券)'
'衍生金融负债(资产负债表)(三季度)(证券)'
'衍生金融资产(资产负债表)(一季度)(证券)'
'衍生金融资产(资产负债表)(三季度)(证券)'
'负债合计(资产负债表)(一季度)(证券)'
'负债合计(资产负债表)(三季度)(证券)'
'负债和所有者权益(或股东权益)总计(资产负债表)(一季度)(证券)'
'负债和所有者权益(或股东权益)总计(资产负债表)(三季度)(证券)'
'负债的特殊项目(资产负债表)(一季度)(证券)'
'负债的特殊项目(资产负债表)(三季度)(证券)'
'货币资金(资产负债表)(一季度)(证券)'
'货币资金(资产负债表)(三季度)(证券)'
'资产总计(资产负债表)(一季度)(证券)'
'资产总计(资产负债表)(三季度)(证券)'
'资产的特殊项目(资产负债表)(一季度)(证券)'
'资产的特殊项目(资产负债表)(三季度)(证券)'
'资本公积(资产负债表)(一季度)(证券)'
'资本公积(资产负债表)(三季度)(证券)'
'递延所得税负债(资产负债表)(一季度)(证券)'
'递延所得税负债(资产负债表)(三季度)(证券)'
'递延所得税资产(资产负债表)(一季度)(证券)'
'递延所得税资产(资产负债表)(三季度)(证券)'
'长期借款(资产负债表)(一季度)(证券)'
'长期借款(资产负债表)(三季度)(证券)'
'长期股权投资(资产负债表)(一季度)(证券)'
'长期股权投资(资产负债表)(三季度)(证券)'
'划分为持有待售的负债(资产负债表)(三季度)(一般工商业)'
'其中：优先股(资产负债表)(三季度)(一般工商业)'
'代理承销证券款(资产负债表)(三季度)(一般工商业)'
'油气资产(资产负债表)(一季度)(一般工商业)'
'油气资产(资产负债表)(三季度)(一般工商业)'
'利润总额(亏损总额以“－”号填列)(利润表)(一季度)(保险)'
'利润总额(亏损总额以“－”号填列)(利润表)(三季度)(保险)'
'营业利润(亏损以“－”号填列)(利润表)(一季度)(保险)'
'营业利润(亏损以“－”号填列)(利润表)(三季度)(保险)'
'营业收入(利润表)(一季度)(保险)'
'营业收入(利润表)(三季度)(保险)'
'营业收入的特殊项目(利润表)(一季度)(保险)'
'营业收入的特殊项目(利润表)(三季度)(保险)'
'代理承销证券款(资产负债表)(一季度)(证券)'
'减:库存股(资产负债表)(一季度)(证券)'
'持有至到期投资(资产负债表)(三季度)(证券)'
'预计负债(资产负债表)(一季度)(证券)'
'预计负债(资产负债表)(三季度)(证券)'
'代理承销证券款(资产负债表)(三季度)(证券)'
'交易风险准备(资产负债表)(一季度)(证券)'
'交易风险准备(资产负债表)(三季度)(证券)'
'外币报表折算差额(资产负债表)(一季度)(一般工商业)'
'外币报表折算差额(资产负债表)(三季度)(一般工商业)'
'卖出回购金融资产款(资产负债表)(三季度)(银行)'
'在建工程(资产负债表)(一季度)(银行)'
'在建工程(资产负债表)(三季度)(银行)'
'少数股东权益(资产负债表)(一季度)(银行)'
'少数股东权益(资产负债表)(三季度)(银行)'
'递延所得税负债(资产负债表)(一季度)(银行)'
'递延所得税负债(资产负债表)(三季度)(银行)'
'非流动资产的调整金额(资产负债表)(三季度)(一般工商业)'
'流动负债的调整项目(资产负债表)(三季度)(一般工商业)'
'流动负债的调整项目(资产负债表)(一季度)(一般工商业)'
'负债的调整金额(资产负债表)(一季度)(一般工商业)'
'其他权益工具(资产负债表)(一季度)(证券)'
'其他权益工具(资产负债表)(三季度)(证券)'
'永续债(资产负债表)(一季度)(证券)'
'永续债(资产负债表)(三季度)(证券)'
'归属于母公司所有者权益特殊项目(资产负债表)(一季度)(证券)'
'归属于母公司所有者权益特殊项目(资产负债表)(三季度)(证券)'
'资产的调整金额(资产负债表)(一季度)(一般工商业)'
'所有者权益调整金额(资产负债表)(一季度)(银行)'
'营业收入的调整金额(利润表)(一季度)(银行)'
'负债的调整金额(资产负债表)(三季度)(银行)'
'影响营业利润的特殊项目(利润表)(三季度)(银行)'
'其中：优先股(资产负债表)(一季度)(一般工商业)'
'归属于母公司所有者权益调整金额(资产负债表)(三季度)(一般工商业)'
'预提费用(资产负债表)(三季度)(一般工商业)'
'影响营业利润的调整金额(利润表)(三季度)(一般工商业)'
'归属于母公司所有者权益特殊项目(资产负债表)(一季度)(银行)'
'负债的特殊项目(资产负债表)(三季度)(银行)'
'买入返售金融资产(资产负债表)(一季度)(保险)'
'买入返售金融资产(资产负债表)(三季度)(保险)'
'交易性金融资产(资产负债表)(一季度)(保险)'
'交易性金融资产(资产负债表)(三季度)(保险)'
'保户储金及投资款(资产负债表)(一季度)(保险)'
'保户储金及投资款(资产负债表)(三季度)(保险)'
'其他综合收益(资产负债表)(一季度)(保险)'
'其他综合收益(资产负债表)(三季度)(保险)'
'其他负债(资产负债表)(一季度)(保险)'
'其他负债(资产负债表)(三季度)(保险)'
'其他资产(资产负债表)(一季度)(保险)'
'其他资产(资产负债表)(三季度)(保险)'
'可供出售金融资产(资产负债表)(一季度)(保险)'
'可供出售金融资产(资产负债表)(三季度)(保险)'
'固定资产(资产负债表)(一季度)(保险)'
'固定资产(资产负债表)(三季度)(保险)'
'存出资本保证金(资产负债表)(一季度)(保险)'
'存出资本保证金(资产负债表)(三季度)(保险)'
'定期存款(资产负债表)(一季度)(保险)'
'定期存款(资产负债表)(三季度)(保险)'
'实收资本(或股本)(资产负债表)(一季度)(保险)'
'实收资本(或股本)(资产负债表)(三季度)(保险)'
'少数股东权益(资产负债表)(一季度)(保险)'
'少数股东权益(资产负债表)(三季度)(保险)'
'应交税费(资产负债表)(一季度)(保险)'
'应交税费(资产负债表)(三季度)(保险)'
'应付债券(资产负债表)(一季度)(保险)'
'应付债券(资产负债表)(三季度)(保险)'
'应付分保账款(资产负债表)(一季度)(保险)'
'应付分保账款(资产负债表)(三季度)(保险)'
'应付手续费及佣金(资产负债表)(一季度)(保险)'
'应付手续费及佣金(资产负债表)(三季度)(保险)'
'应付职工薪酬(资产负债表)(一季度)(保险)'
'应付职工薪酬(资产负债表)(三季度)(保险)'
'应付赔付款(资产负债表)(一季度)(保险)'
'应付赔付款(资产负债表)(三季度)(保险)'
'应收代位追偿款(资产负债表)(一季度)(保险)'
'应收代位追偿款(资产负债表)(三季度)(保险)'
'应收保费(资产负债表)(一季度)(保险)'
'应收保费(资产负债表)(三季度)(保险)'
'应收分保未决赔款准备金(资产负债表)(一季度)(保险)'
'应收分保未决赔款准备金(资产负债表)(三季度)(保险)'
'应收分保未到期责任准备金(资产负债表)(一季度)(保险)'
'应收分保未到期责任准备金(资产负债表)(三季度)(保险)'
'应收分保账款(资产负债表)(一季度)(保险)'
'应收分保账款(资产负债表)(三季度)(保险)'
'应收利息(资产负债表)(一季度)(保险)'
'应收利息(资产负债表)(三季度)(保险)'
'归属于母公司所有者权益合计(资产负债表)(一季度)(保险)'
'归属于母公司所有者权益合计(资产负债表)(三季度)(保险)'
'所有者权益(或股东权益)合计(资产负债表)(一季度)(保险)'
'所有者权益(或股东权益)合计(资产负债表)(三季度)(保险)'
'持有至到期投资(资产负债表)(一季度)(保险)'
'持有至到期投资(资产负债表)(三季度)(保险)'
'无形资产(资产负债表)(一季度)(保险)'
'无形资产(资产负债表)(三季度)(保险)'
'未决赔款准备金(资产负债表)(一季度)(保险)'
'未决赔款准备金(资产负债表)(三季度)(保险)'
'未分配利润(资产负债表)(一季度)(保险)'
'未分配利润(资产负债表)(三季度)(保险)'
'未到期责任准备金(资产负债表)(一季度)(保险)'
'未到期责任准备金(资产负债表)(三季度)(保险)'
'盈余公积(资产负债表)(一季度)(保险)'
'盈余公积(资产负债表)(三季度)(保险)'
'短期借款(资产负债表)(一季度)(保险)'
'短期借款(资产负债表)(三季度)(保险)'
'负债合计(资产负债表)(一季度)(保险)'
'负债合计(资产负债表)(三季度)(保险)'
'负债和所有者权益(或股东权益)总计(资产负债表)(一季度)(保险)'
'负债和所有者权益(或股东权益)总计(资产负债表)(三季度)(保险)'
'负债的特殊项目(资产负债表)(一季度)(保险)'
'负债的特殊项目(资产负债表)(三季度)(保险)'
'货币资金(资产负债表)(一季度)(保险)'
'货币资金(资产负债表)(三季度)(保险)'
'资产总计(资产负债表)(一季度)(保险)'
'资产总计(资产负债表)(三季度)(保险)'
'资产的特殊项目(资产负债表)(一季度)(保险)'
'资产的特殊项目(资产负债表)(三季度)(保险)'
'资本公积(资产负债表)(一季度)(保险)'
'资本公积(资产负债表)(三季度)(保险)'
'递延所得税负债(资产负债表)(一季度)(保险)'
'递延所得税负债(资产负债表)(三季度)(保险)'
'递延所得税资产(资产负债表)(一季度)(保险)'
'递延所得税资产(资产负债表)(三季度)(保险)'
'长期股权投资(资产负债表)(一季度)(保险)'
'长期股权投资(资产负债表)(三季度)(保险)'
'预收保费(资产负债表)(一季度)(保险)'
'预收保费(资产负债表)(三季度)(保险)'
'外币报表折算差额(资产负债表)(一季度)(证券)'
'流动资产的调整金额(资产负债表)(三季度)(一般工商业)'
'拆出资金(资产负债表)(一季度)(证券)'
'拆出资金(资产负债表)(三季度)(证券)'
'归属于母公司所有者权益调整金额(资产负债表)(一季度)(银行)'
'负债和所有者权益合计调整金额(资产负债表)(一季度)(银行)'
'资产的调整金额(资产负债表)(一季度)(银行)'
'其中：优先股(资产负债表)(一季度)(银行)'
'应收融资租赁款(资产负债表)(一季度)(银行)'
'应收融资租赁款(资产负债表)(三季度)(银行)'
'一般风险准备(资产负债表)(一季度)(保险)'
'一般风险准备(资产负债表)(三季度)(保险)'
'交易性金融负债(资产负债表)(一季度)(保险)'
'交易性金融负债(资产负债表)(三季度)(保险)'
'保户质押贷款(资产负债表)(一季度)(保险)'
'保户质押贷款(资产负债表)(三季度)(保险)'
'卖出回购金融资产款(资产负债表)(一季度)(保险)'
'卖出回购金融资产款(资产负债表)(三季度)(保险)'
'应付保单红利(资产负债表)(一季度)(保险)'
'应付保单红利(资产负债表)(三季度)(保险)'
'投资性房地产(资产负债表)(一季度)(保险)'
'投资性房地产(资产负债表)(三季度)(保险)'
'拆入资金(资产负债表)(一季度)(保险)'
'拆入资金(资产负债表)(三季度)(保险)'
'拆出资金(资产负债表)(一季度)(保险)'
'拆出资金(资产负债表)(三季度)(保险)'
'独立账户负债(资产负债表)(一季度)(保险)'
'独立账户负债(资产负债表)(三季度)(保险)'
'独立账户资产(资产负债表)(一季度)(保险)'
'独立账户资产(资产负债表)(三季度)(保险)'
'衍生金融负债(资产负债表)(一季度)(保险)'
'衍生金融负债(资产负债表)(三季度)(保险)'
'衍生金融资产(资产负债表)(一季度)(保险)'
'衍生金融资产(资产负债表)(三季度)(保险)'
'长期借款(资产负债表)(一季度)(保险)'
'长期借款(资产负债表)(三季度)(保险)'
'营业收入的特殊项目(利润表)(一季度)(银行)'
'营业收入的特殊项目(利润表)(三季度)(银行)'
'寿险责任准备金(资产负债表)(一季度)(保险)'
'寿险责任准备金(资产负债表)(三季度)(保险)'
'应收分保寿险责任准备金(资产负债表)(一季度)(保险)'
'应收分保寿险责任准备金(资产负债表)(三季度)(保险)'
'应收分保长期健康险责任准备金(资产负债表)(一季度)(保险)'
'应收分保长期健康险责任准备金(资产负债表)(三季度)(保险)'
'归属于母公司所有者权益特殊项目(资产负债表)(一季度)(保险)'
'长期健康险责任准备金(资产负债表)(一季度)(保险)'
'长期健康险责任准备金(资产负债表)(三季度)(保险)'
'影响利润总额的特殊项目(利润表)(一季度)(证券)'
'影响利润总额的特殊项目(利润表)(三季度)(证券)'
'减:库存股(资产负债表)(三季度)(证券)'
'永续债(资产负债表)(三季度)(银行)'
'其他权益工具(资产负债表)(三季度)(保险)'
'负债的调整金额(资产负债表)(三季度)(证券)'
'资产的调整金额(资产负债表)(三季度)(证券)'
'非流动负债的调整项目(资产负债表)(三季度)(一般工商业)'
'减:库存股(资产负债表)(一季度)(银行)'
'减:库存股(资产负债表)(三季度)(银行)'
'负债和所有者权益合计调整金额(资产负债表)(三季度)(一般工商业)'
'资产的调整金额(资产负债表)(三季度)(一般工商业)'
'影响利润总额的特殊项目(利润表)(一季度)(一般工商业)'
'影响营业利润的调整金额(利润表)(一季度)(一般工商业)'

[output truncated; full output: C:\Users\jrtat\AppData\Local\Temp\dsh-subprocess-fJPPEY\dsh-subprocess-17892-1-f37e9a5e2d06-stdout.log]
```

### 15. assistant · `+30.0s`（距上一条 +3.0s）

<details><summary>思考</summary>

```markdown
Output flooded. Keywords didn't include subsidy because likely "政府补助" maybe not in these? My keyword list had '补助' but output didn't show any? It printed huge list due '负债'. No subsidy rows perhaps targetName different, e.g. "政府奖励资金、补贴". Let's inspect unique target names in company_operation_status (short labels) and search for 补贴/补助/政府.
```

</details>

**`pwsh`**

```powershell
python -c "
import pandas as pd
f='database/enterprise/company_operation_status.csv'
df=pd.read_csv(f, usecols=['targetName'])
u=df['targetName'].dropna().unique()
print('unique',len(u))
for x in u:
    if any(k in str(x) for k in ['补助','补贴','政府','奖励','营业利润','负债合计','企业总数']):
        print(repr(x))
print('---all short names---')
print([x for x in u if len(str(x))<20])
"
```

**`pwsh`**

```powershell
python -c "
import pandas as pd
f='database/industry/regional_industry_status.csv'
df=pd.read_csv(f)
print(df['industry'].dropna().unique())
print(df[df.industry.astype(str).str.contains('化学原料')]['targetName'].dropna().unique())
"
```

### 16. tool · `+34.0s`（距上一条 +4.0s）

**↳ `pwsh` 返回**

```text
unique 1012
'营业利润'
'营业利润同比变化率'
'政府补助资金'
'营业利润金额'
'营业利润同比增减幅'
'政府奖励资金或补贴'
'政府补贴'
'政府奖励或补贴'
'营业利润总额'
'负债合计'
'营业利润(亏损以“－”号填列)(利润表)(半年度)(银行)'
'营业利润(亏损以“－”号填列)(利润表)(年报)(银行)'
'负债合计(资产负债表)(半年度)(银行)'
'负债合计(资产负债表)(年报)(银行)'
'流动负债合计(资产负债表)(半年度)(一般工商业)'
'流动负债合计(资产负债表)(年报)(一般工商业)'
'营业利润(亏损以“－”号填列)(利润表)(半年度)(一般工商业)'
'营业利润(亏损以“－”号填列)(利润表)(年报)(一般工商业)'
'负债合计(资产负债表)(半年度)(一般工商业)'
'负债合计(资产负债表)(年报)(一般工商业)'
'非流动负债合计(资产负债表)(半年度)(一般工商业)'
'非流动负债合计(资产负债表)(年报)(一般工商业)'
'影响营业利润的特殊项目(利润表)(年报)(一般工商业)'
'营业利润(亏损以“－”号填列)(利润表)(半年度)(证券)'
'营业利润(亏损以“－”号填列)(利润表)(年报)(证券)'
'负债合计(资产负债表)(半年度)(证券)'
'负债合计(资产负债表)(年报)(证券)'
---all short names---
['总资产金额', '净利润额', '雇员总数', '营收金额', '资产负债率', '研发投入总额', '营业收入同比增减幅', '营业利润', '营业利润同比变化率', '净利同比增减幅', '研发投入同比变化率', '研发投入占比', '研发投入占比增减幅', '研发资本化金额', '资本化研发同比变化率', '研发人员数量', '研发人员数量同比增减幅', '雇员同比增减幅', '政府补助资金', '公司市值', '中国专利累计申请数', 'PCT专利累计申请数', '累计中国发明专利授权数', '累计中国发明专利失效数', '累计PCT发明专利失效数', '当年中国专利申请数', '年度PCT专利申请量', '年度中国发明专利申请量', '当年PCT发明专利申请数', '当年中国专利授权数', '年度中国发明专利授权数', '研发人员比例', '国家科技奖', '国家技术发明奖项', '省部级科技进步奖', '部级技术发明奖', '行业国际奖', '国家自然科学奖', '省部级自然科学奖', '省部级科学技术奖', '省级企业创新奖', '负债总额', '累计所有专利被引用数', '累计核心专利被引次数', '累计中国发明专利申请数', '国际发明专利申请累计', '国标起草参与', '参与起草行业标准', '总资产', '雇员人数', '营业收入金额', '研发投入', '营业利润金额', '营业利润同比增减幅', '净利润同比增减幅', '研发费用同比增减幅', '研发费用占比增减幅', '资本化研发投入', '研发人员总数', '累计中国专利申请数', '中国发明专利授权累计数', '中国发明专利失效累计数', '国际发明专利失效累计', '年度PCT专利申请数', '年度中国发明专利申请数', '年度PCT发明专利申请数', '年度中国专利授权数', '研发人员占员工比', '国家科技进步奖项', '省或部级科技进步奖', '省级技术发明奖', '国际行业奖', '国家级自然科学奖', '总负债', '核心专利引用累计', 'PCT发明专利申请累计数', '参与国家标准起草', '资产总额', '净利润金额', '在职员工数', '营业收入', '负债率', '研发投入金额', '经营利润金额', '经营利润同比增减幅', '研发投入同比增减幅', '研发投入比例', '资本化研发投入同比增减幅', '研发人员同比变化率', '政府奖励资金或补贴', '国内专利申请累计', '累计PCT专利申请数', '国内发明专利失效累计', '年度PCT发明专利申请量', '年度中国专利授权量', '年度中国发明专利授权量', '研发人员占比', '国家科技进步奖', '国家级技术发明奖', '省级科技进步奖', '省或部级技术发明奖', '国际奖项', '国家自然科学奖项', '省或部级自然科学奖', '省级科学技术奖', '省企业科技创新奖', '专利被引用累计数', '中国发明专利申请累计数', '参与起草国家标准', '行业标准起草参与数', '营业收入总额', '员工同比增减幅', '政府补贴', '公司总市值', '中国专利申请累计数', '国际专利申请累计', '国内发明专利授权累计', '年度中国专利申请量', '国家技术发明奖', '部级科技进步奖', '省级自然科学奖', '省或部级科学技术奖', '省级科技创新奖', '累计PCT发明专利申请数', '员工总数', '研发费用金额', '营收同比变动幅度', '净利润同比变化率', '研发支出占比', '研发投入占比同比变化', '资本化研发费用', '职工同比变化率', 'PCT发明专利失效累计数', '年度中国专利申请数', '年度国际专利申请数', '省级企业科技创新奖', '国内发明专利申请累计', '资产总额度', '净利润总额', '营收额', '总负债率', '营收同比增减幅', '年度国内专利授权数', '国际行业奖项', '部级自然科学奖', '负债总额度', '专利引用累计数', '资产合计', '研发费用占比', '研发资本化同比增减幅', '政府奖励或补贴', '市场价值', '当年PCT专利申请数', '省部级技术发明奖', '部级科学技术奖', '资产负债比率', '市值', '当年中国发明专利申请数', '国家级科技进步奖', '净利金额', '营业利润总额', '研发人员数', '研发人员同比增减幅', 'PCT专利申请累计数', '参与行业标准起草', '职工总数', '核心专利被引累计次数', '国家标准起草参与数', '净利润', '研发支出金额', '当年中国发明专利授权数', '负债合计', '营业收入同比变化率', '所有专利被引次数累计', '行标起草参与', '研发人员比重', '研发人员规模', '年度国内专利申请数', '雇员数量同比变动', '资本化研发支出', '总负债金额', '业务及管理费(利润表)(年报)(银行)', '其他业务收入(利润表)(年报)(银行)', '其他综合收益(利润表)(年报)(银行)', '其他负债(资产负债表)(年报)(银行)', '其他资产(资产负债表)(年报)(银行)', '利息净收入(利润表)(半年度)(银行)', '利息净收入(利润表)(年报)(银行)', '利息支出(利润表)(半年度)(银行)', '利息支出(利润表)(年报)(银行)', '利息收入(利润表)(半年度)(银行)', '利息收入(利润表)(年报)(银行)', '吸收存款(资产负债表)(年报)(银行)', '商誉(资产负债表)(半年度)(银行)', '商誉(资产负债表)(年报)(银行)', '固定资产(资产负债表)(年报)(银行)', '基本每股收益(利润表)(年报)(银行)', '市值(年度:取年末最后交易日所在月)', '应交税费(资产负债表)(年报)(银行)', '应付债券(资产负债表)(年报)(银行)', '应付利息(资产负债表)(年报)(银行)', '应收利息(资产负债表)(年报)(银行)', '成交量(年度合计:由月度加总)', '成交金额(年度合计:由月度加总)', '所得税费用(利润表)(半年度)(银行)', '所得税费用(利润表)(年报)(银行)', '拆入资金(资产负债表)(年报)(银行)', '拆出资金(资产负债表)(年报)(银行)', '收盘价(年度:取年末最后交易日所在月)', '无形资产(资产负债表)(年报)(银行)', '盈余公积(资产负债表)(年报)(银行)', '稀释每股收益(利润表)(年报)(银行)', '综合收益总额(利润表)(年报)(银行)', '营业外支出(利润表)(半年度)(银行)', '营业外支出(利润表)(年报)(银行)', '营业外收入(利润表)(半年度)(银行)', '营业外收入(利润表)(年报)(银行)', '营业支出(利润表)(半年度)(银行)', '营业支出(利润表)(年报)(银行)', '营业收入(利润表)(半年度)(银行)', '营业收入(利润表)(年报)(银行)', '负债合计(资产负债表)(年报)(银行)', '贵金属(资产负债表)(半年度)(银行)', '贵金属(资产负债表)(年报)(银行)', '资产减值损失(利润表)(年报)(银行)', '资产总计(资产负债表)(年报)(银行)', '资本公积(资产负债表)(年报)(银行)', '预计负债(资产负债表)(年报)(银行)', '退保金(利润表)(年报)(一般工商业)', '业务及管理费(利润表)(年报)(证券)', '其他业务成本(利润表)(年报)(证券)', '其他业务收入(利润表)(年报)(证券)', '其他综合收益(利润表)(年报)(证券)', '其他负债(资产负债表)(年报)(证券)', '其他资产(资产负债表)(年报)(证券)', '利息净收入(利润表)(半年度)(证券)', '利息净收入(利润表)(年报)(证券)', '固定资产(资产负债表)(年报)(证券)', '基本每股收益(利润表)(年报)(证券)', '少数股东损益(利润表)(年报)(证券)', '应交税费(资产负债表)(年报)(证券)', '应付债券(资产负债表)(年报)(证券)', '应付利息(资产负债表)(年报)(证券)', '应收利息(资产负债表)(年报)(证券)', '所得税费用(利润表)(半年度)(证券)', '所得税费用(利润表)(年报)(证券)', '拆入资金(资产负债表)(年报)(证券)', '无形资产(资产负债表)(年报)(证券)', '盈余公积(资产负债表)(年报)(证券)', '短期借款(资产负债表)(年报)(证券)', '稀释每股收益(利润表)(年报)(证券)', '综合收益总额(利润表)(年报)(证券)', '营业外支出(利润表)(半年度)(证券)', '营业外支出(利润表)(年报)(证券)', '营业外收入(利润表)(半年度)(证券)', '营业外收入(利润表)(年报)(证券)', '营业支出(利润表)(半年度)(证券)', '营业支出(利润表)(年报)(证券)', '营业收入(利润表)(半年度)(证券)', '营业收入(利润表)(年报)(证券)', '负债合计(资产负债表)(年报)(证券)', '货币资金(资产负债表)(年报)(证券)', '资产减值损失(利润表)(年报)(证券)', '资产处置收益(利润表)(年报)(证券)', '资产总计(资产负债表)(年报)(证券)', '资本公积(资产负债表)(年报)(证券)', '长期借款(资产负债表)(年报)(证券)']

```

### 17. tool · `+39.0s`（距上一条 +5.0s）

**↳ `pwsh` 返回**

```text
<ArrowStringArray>
[               '医药制造业',                  '全行业',         '化学原料和化学制品制造业',
      '信息传输、软件和信息技术服务业',                 '房地产业',              '专用设备制造业',
             '消费电子及电气业',                  '金融业',         '商业电气机械和器材制造业',
               '批发和零售业',                '食品饮料业',                '汽车制造业',
     '电力、热力、燃气及水生产和供应业',                  '采矿业',                '纺织鞋服业',
                  '建筑业',          '交通运输、仓储和邮政业',              '通用设备制造业',
                 '半导体业',             '租赁和商务服务业',              '通信传输设备业',
             '非金属矿物制品业',             '橡胶和塑料制品业',                   '综合',
                '其他制造业',                '金属制品业', '铁路、船舶、航空航天和其他运输设备制造业',
        '水利、环境和公共设施管理业',           '金属冶炼和压延加工业',           '科学研究和技术服务业',
                   '教育',              '仪器仪表制造业',            '文化、体育和娱乐业',
             '农、林、牧、渔业',              '卫生和社会工作',              '造纸和纸制品业',
               '住宿和餐饮业',                '家具制造业',           '印刷和记录媒介复制业',
     '文教、工美、体育和娱乐用品制造业',              '化学纤维制造业',       '石油加工、炼焦和核燃料加工业',
            '废弃资源综合利用业',    '木材加工和木、竹、藤、棕、草制品业',        '居民服务、修理和其他服务业']
Length: 45, dtype: str
<ArrowStringArray>
[                       '企业总数',     '化学原料和化学制品制造业-地方国有企业企业数量',
       '化学原料和化学制品制造业-民营企业企业数量',       '化学原料和化学制品制造业-外资企业企业数量',
   '化学原料和化学制品制造业-中外合资经营企业企业数量',        '化学原料和化学制品制造业-深交所企业数量',
        '化学原料和化学制品制造业-港交所企业数量',        '化学原料和化学制品制造业-上交所企业数量',
        '化学原料和化学制品制造业-北交所企业数量', '化学原料和化学制品制造业-地方国有企业-深交所企业数量',
 ...
                     '研发投入中位数',                      '净利金额合计',
                      '净利润额均值',                   '营业收入总额最大值',
                    '研发投入总额均值',                    '研发费用金额合计',
                   '营业利润总额最大值',                      '净利金额均值',
                      '净利润最小值',                    '营业收入总额均值']
Length: 371, dtype: str

```

### 18. assistant · `+41.0s`（距上一条 +2.0s）

<details><summary>思考</summary>

```markdown
The company_operation_status has many alias target names. Likely for each company several different names representing same metric. Need aggregate carefully. Also regional_industry_status may have precomputed province-industry aggregates including enterprise count, total operating profit, maybe total liabilities, subsidies, etc. We should inspect targets for chemical industry in regional_industry_status to see whether all needed metrics are precomputed there. That's likely easier and canonical.

Let's inspect all target names for chemical industry and values per province.
```

</details>

**`pwsh`**

```powershell
python -c "
import pandas as pd
pd.set_option('display.max_rows',500)
df=pd.read_csv('database/industry/regional_industry_status.csv')
d=df[df.industry=='化学原料和化学制品制造业']
print('rows',len(d),'provinces',d.province.nunique())
print(d.targetName.value_counts().to_string())
"
```

### 19. tool · `+46.0s`（距上一条 +5.0s）

**↳ `pwsh` 返回**

```text
rows 3857 provinces 34
targetName
企业总数                             34
化学原料和化学制品制造业-民营企业企业数量            28
化学原料和化学制品制造业-深交所企业数量             28
化学原料和化学制品制造业-地方国有企业企业数量          25
化学原料和化学制品制造业-上交所企业数量             25
化学原料和化学制品制造业-民营企业-深交所企业数量        25
化学原料和化学制品制造业-民营企业-上交所企业数量        18
化学原料和化学制品制造业-地方国有企业-深交所企业数量      17
化学原料和化学制品制造业-地方国有企业-上交所企业数量      17
总资产合计                            16
雇员总数合计                           16
雇员总数均值                           16
雇员总数最大值                          16
雇员总数最小值                          16
雇员总数中位数                          16
资产负债率均值                          16
资产负债率最大值                         16
资产负债率最小值                         16
资产负债率中位数                         16
营业收入同比增减幅均值                      16
营业收入同比增减幅最大值                     16
营业收入同比增减幅最小值                     16
营业收入同比增减幅中位数                     16
营业利润同比增减幅均值                      16
营业利润同比增减幅最大值                     16
营业利润同比增减幅最小值                     16
营业利润同比增减幅中位数                     16
净利润同比增减幅均值                       16
净利润同比增减幅最大值                      16
净利润同比增减幅最小值                      16
净利润同比增减幅中位数                      16
研发投入同比增减幅均值                      16
研发投入同比增减幅最大值                     16
研发投入同比增减幅最小值                     16
研发投入同比增减幅中位数                     16
研发投入占比均值                         16
研发投入占比最大值                        16
研发投入占比最小值                        16
研发投入占比中位数                        16
研发投入占比增减幅均值                      16
研发投入占比增减幅最大值                     16
研发投入占比增减幅最小值                     16
研发投入占比增减幅中位数                     16
资本化研发投入合计                        16
资本化研发投入均值                        16
资本化研发投入最大值                       16
资本化研发投入最小值                       16
资本化研发投入中位数                       16
资本化研发投入同比增减幅均值                   16
资本化研发投入同比增减幅最大值                  16
资本化研发投入同比增减幅最小值                  16
资本化研发投入同比增减幅中位数                  16
研发人员数量合计                         16
研发人员数量均值                         16
研发人员数量最大值                        16
研发人员数量最小值                        16
研发人员数量中位数                        16
研发人员同比增减幅均值                      16
研发人员同比增减幅最大值                     16
研发人员同比增减幅最小值                     16
研发人员同比增减幅中位数                     16
雇员同比增减幅均值                        16
雇员同比增减幅最大值                       16
雇员同比增减幅最小值                       16
雇员同比增减幅中位数                       16
政府奖励资金、补贴合计                      16
政府奖励资金、补贴均值                      16
政府奖励资金、补贴最大值                     16
政府奖励资金、补贴最小值                     16
政府奖励资金、补贴中位数                     16
累计中国专利申请数合计                      16
累计中国专利申请数均值                      16
累计中国专利申请数最大值                     16
累计中国专利申请数最小值                     16
累计中国专利申请数中位数                     16
累计PCT专利申请数合计                     16
累计PCT专利申请数均值                     16
累计PCT专利申请数最大值                    16
累计PCT专利申请数最小值                    16
累计PCT专利申请数中位数                    16
累计中国发明专利授权数合计                    16
累计中国发明专利授权数均值                    16
累计中国发明专利授权数最大值                   16
累计中国发明专利授权数最小值                   16
累计中国发明专利授权数中位数                   16
累计中国发明专利失效数合计                    15
累计中国发明专利失效数均值                    15
累计中国发明专利失效数最大值                   15
累计中国发明专利失效数最小值                   15
累计中国发明专利失效数中位数                   15
累计PCT发明专利失效数合计                   15
累计PCT发明专利失效数均值                   15
累计PCT发明专利失效数最大值                  15
累计PCT发明专利失效数最小值                  15
累计PCT发明专利失效数中位数                  15
年度中国专利申请数合计                      15
年度中国专利申请数均值                      15
年度中国专利申请数最大值                     15
年度中国专利申请数最小值                     15
年度中国专利申请数中位数                     15
年度PCT专利申请数合计                     15
年度PCT专利申请数均值                     15
年度PCT专利申请数最大值                    15
年度PCT专利申请数最小值                    15
年度PCT专利申请数中位数                    15
年度中国发明专利申请数合计                    15
年度中国发明专利申请数均值                    15
年度中国发明专利申请数最大值                   15
年度中国发明专利申请数最小值                   15
年度中国发明专利申请数中位数                   15
年度PCT发明专利申请数合计                   15
年度PCT发明专利申请数均值                   15
年度PCT发明专利申请数最大值                  15
年度PCT发明专利申请数最小值                  15
年度PCT发明专利申请数中位数                  15
年度中国专利授权数合计                      15
年度中国专利授权数均值                      15
年度中国专利授权数最大值                     15
年度中国专利授权数最小值                     15
年度中国专利授权数中位数                     15
年度中国发明专利授权数合计                    15
年度中国发明专利授权数均值                    15
年度中国发明专利授权数最大值                   15
年度中国发明专利授权数最小值                   15
年度中国发明专利授权数中位数                   15
研发人员占比均值                         15
研发人员占比最大值                        15
研发人员占比最小值                        15
研发人员占比中位数                        15
国家科技进步奖合计                        15
国家科技进步奖均值                        15
国家科技进步奖最大值                       15
国家科技进步奖最小值                       15
国家科技进步奖中位数                       15
国家技术发明奖合计                        15
国家技术发明奖均值                        15
国家技术发明奖最大值                       15
国家技术发明奖最小值                       15
国家技术发明奖中位数                       15
省/部级科技进步奖合计                      15
省/部级科技进步奖均值                      15
省/部级科技进步奖最大值                     15
省/部级科技进步奖最小值                     15
省/部级科技进步奖中位数                     15
省/部级技术发明奖合计                      15
省/部级技术发明奖均值                      15
省/部级技术发明奖最大值                     15
省/部级技术发明奖最小值                     15
省/部级技术发明奖中位数                     15
国际行业奖项合计                         15
国际行业奖项均值                         15
国际行业奖项最大值                        15
国际行业奖项最小值                        15
国际行业奖项中位数                        15
国家自然科学奖合计                        15
国家自然科学奖均值                        15
国家自然科学奖最大值                       15
国家自然科学奖最小值                       15
国家自然科学奖中位数                       15
省/部级自然科学奖合计                      15
省/部级自然科学奖均值                      15
省/部级自然科学奖最大值                     15
省/部级自然科学奖最小值                     15
省/部级自然科学奖中位数                     15
省/部级科学技术奖合计                      15
省/部级科学技术奖均值                      15
省/部级科学技术奖最大值                     15
省/部级科学技术奖最小值                     15
省/部级科学技术奖中位数                     15
省级企业科技创新奖合计                      15
省级企业科技创新奖均值                      15
省级企业科技创新奖最大值                     15
省级企业科技创新奖最小值                     15
省级企业科技创新奖中位数                     15
总负债合计                            15
累计所有专利被引用数合计                     15
累计所有专利被引用数均值                     15
累计所有专利被引用数最大值                    15
累计所有专利被引用数最小值                    15
累计所有专利被引用数中位数                    15
累计核心专利被引次数合计                     15
累计核心专利被引次数均值                     15
累计核心专利被引次数最大值                    15
累计核心专利被引次数最小值                    15
累计核心专利被引次数中位数                    15
累计中国发明专利申请数合计                    15
累计中国发明专利申请数均值                    15
累计中国发明专利申请数最大值                   15
累计中国发明专利申请数最小值                   15
累计中国发明专利申请数中位数                   15
累计PCT发明专利申请数合计                   15
累计PCT发明专利申请数均值                   15
累计PCT发明专利申请数最大值                  15
累计PCT发明专利申请数最小值                  15
累计PCT发明专利申请数中位数                  15
参与起草国家标准合计                       15
参与起草国家标准均值                       15
参与起草国家标准最大值                      15
参与起草国家标准最小值                      15
参与起草国家标准中位数                      15
参与起草行业标准合计                       15
参与起草行业标准均值                       15
参与起草行业标准最大值                      15
参与起草行业标准最小值                      15
参与起草行业标准中位数                      15
化学原料和化学制品制造业-港交所企业数量             14
化学原料和化学制品制造业-中央国有企业企业数量          13
化学原料和化学制品制造业-民营企业-港交所企业数量        12
净利润金额均值                          11
总资产最大值                           10
总负债最小值                           10
总资产中位数                            9
研发投入金额均值                          9
营业利润金额最大值                         9
营业收入金额均值                          9
营业收入金额中位数                         9
化学原料和化学制品制造业-外资企业企业数量             8
化学原料和化学制品制造业-中央国有企业-深交所企业数量       8
研发投入金额中位数                         8
总负债最大值                            8
研发投入金额最小值                         8
化学原料和化学制品制造业-北交所企业数量              7
净利润金额合计                           7
净利润金额最小值                          7
营业利润总额均值                          7
营业利润金额中位数                         7
总负债中位数                            7
净利润金额最大值                          7
营业收入金额合计                          7
研发投入金额最大值                         7
公司市值合计                            7
公司市值最小值                           7
营业收入金额最大值                         6
营业利润金额合计                          6
总负债均值                             6
总资产最小值                            6
营业利润金额均值                          6
营业利润最小值                           6
公司市值中位数                           6
市值最大值                             6
资产总额度均值                           6
研发投入金额合计                          6
化学原料和化学制品制造业-外资企业-深交所企业数量         5
化学原料和化学制品制造业-民营企业-北交所企业数量         5
化学原料和化学制品制造业-中央国有企业-上交所企业数量       5
净利润金额中位数                          5
营业收入总额合计                          5
研发费用金额最大值                         5
市值均值                              5
净利润额中位数                           5
营业利润总额中位数                         5
市场价值中位数                           5
公司市值最大值                           5
营业利润合计                            5
公司总市值均值                           5
总负债金额中位数                          5
净利润额合计                            5
化学原料和化学制品制造业-外资企业-上交所企业数量         4
资产总额均值                            4
资产总额最小值                           4
研发投入总额合计                          4
市场价值最大值                           4
总资产金额均值                           4
营收金额最小值                           4
研发费用金额均值                          4
经营利润金额最小值                         4
营业收入金额最小值                         4
公司市值均值                            4
研发支出金额中位数                         4
市值合计                              4
总负债金额均值                           4
营业收入均值                            4
总资产金额中位数                          4
化学原料和化学制品制造业-外资企业-港交所企业数量         3
净利润总额均值                           3
营业收入总额最小值                         3
研发投入总额最小值                         3
营业利润金额最小值                         3
市场价值最小值                           3
市值中位数                             3
营业收入最大值                           3
研发支出金额合计                          3
公司总市值合计                           3
负债总额最大值                           3
资产总额度最小值                          3
净利润总额最大值                          3
营收金额最大值                           3
营业利润总额合计                          3
市值最小值                             3
净利润总额最小值                          3
营收金额中位数                           3
资产总额中位数                           3
净利金额最大值                           3
净利润额最小值                           3
净利润总额中位数                          3
营收额最小值                            3
经营利润金额均值                          3
营业利润最大值                           3
负债合计均值                            3
营业利润总额最小值                         3
公司总市值最小值                          3
负债总额度最小值                          3
化学原料和化学制品制造业-中央国有企业-港交所企业数量       2
化学原料和化学制品制造业-地方国有企业-北交所企业数量       2
化学原料和化学制品制造业-国有企业（院所）企业数量         2
化学原料和化学制品制造业-国有企业（院所）-深交所企业数量     2
化学原料和化学制品制造业-地方国有企业-港交所企业数量       2
净利润最大值                            2
营业收入中位数                           2
市场价值合计                            2
经营利润金额最大值                         2
负债合计最小值                           2
负债总额中位数                           2
净利润总额合计                           2
净利金额中位数                           2
研发支出金额最小值                         2
经营利润金额中位数                         2
总负债金额最大值                          2
研发投入合计                            2
营业利润中位数                           2
资产合计最大值                           2
营收额最大值                            2
研发费用金额中位数                         2
总资产均值                             2
营收额合计                             2
资产合计最小值                           2
营业收入最小值                           2
营业收入总额中位数                         2
研发投入总额最大值                         2
总资产金额最大值                          2
经营利润金额合计                          2
市场价值均值                            2
资产总额最大值                           2
净利金额最小值                           2
研发费用金额最小值                         2
负债合计最大值                           2
公司总市值中位数                          2
营业收入总额最大值                         2
营业利润总额最大值                         2
化学原料和化学制品制造业-中外合资经营企业企业数量         1
化学原料和化学制品制造业-中外合资经营企业-深交所企业数量     1
化学原料和化学制品制造业-国有企业（其他）企业数量         1
化学原料和化学制品制造业-国有企业（其他）-上交所企业数量     1
化学原料和化学制品制造业-集体企业企业数量             1
化学原料和化学制品制造业-集体企业-深交所企业数量         1
营收额均值                             1
研发投入最小值                           1
研发投入总额中位数                         1
研发支出金额最大值                         1
负债总额度均值                           1
净利润中位数                            1
负债总额均值                            1
总资产金额最小值                          1
研发投入最大值                           1
研发支出金额均值                          1
负债合计中位数                           1
营业收入合计                            1
研发投入均值                            1
净利润额最大值                           1
营收金额合计                            1
公司总市值最大值                          1
净利润合计                             1
营收金额均值                            1
研发投入中位数                           1
净利金额合计                            1
净利润额均值                            1
研发投入总额均值                          1
研发费用金额合计                          1
净利金额均值                            1
净利润最小值                            1
营业收入总额均值                          1

```

### 20. assistant · `+51.0s`（距上一条 +5.0s）

<details><summary>思考</summary>

```markdown
Interesting: regional_industry_status has only 16 provinces with aggregates like 政府奖励资金、补贴合计, 总负债合计, but operating profit total? There is 营业利润总额... various aliases. Need inspect which provinces and values. Maybe some provinces have "营业利润总额合计" but only 3? Yet we need total operating profit, total liabilities, subsidies, largest enterprise operating profit. Some may be computed from company data.

Perhaps the cleanest: use company_profile (2022, industry chemical raw materials) for province mapping and enterprise counts, and company_operation_status (2022) for per-company values. Note company_operation_status has year. But there are alias target names. Need inspect how values are stored across targets for chemical companies.

First, understand data structure: company_operation_status likely contains multiple rows per company-year, with targetName aliases. Values may use varying units? Need check targetUnit. Let's load company_profile 2022 and filter chemical industry. Also count provinces.

Let's do exploratory script: filter profile for industry == chemical and year 2022, isDelete 0 maybe. Check duplicates bmCode, provinces, counts, and operation targets for those companies.
```

</details>

**`pwsh`**

```powershell
python -c "
import pandas as pd
p='database/enterprise/company_profile.csv'
df=pd.read_csv(p, usecols=['year','bmCode','industry','province','isDelete','companyStatusType','bmCompanyName'])
d=df[(df.year==2022)&(df.industry=='化学原料和化学制品制造业')]
print('rows',len(d),'unique bmCode',d.bmCode.nunique(),'provinces',d.province.nunique())
print(d.isDelete.value_counts(dropna=False))
print(d.companyStatusType.value_counts(dropna=False))
print(d.province.value_counts(dropna=False).to_string())
print('dups bmcode', d.bmCode.duplicated().sum())
"
```

**`pwsh`**

```powershell
python -c "
import pandas as pd
df=pd.read_csv('database/industry/regional_industry_status.csv')
d=df[df.industry=='化学原料和化学制品制造业']
# provinces with 企业总数
print(d[d.targetName=='企业总数'][['province','value']].sort_values('value',ascending=False).to_string(index=False))
print('--- aggregate presence ---')
for t in ['政府奖励资金、补贴合计','总负债合计','总资产合计','营业利润总额合计','营业利润合计','营业利润总额均值','营业利润金额合计','营业利润金额均值','营业利润总额最大值','营业利润金额最大值','资产总额度合计']:
    x=d[d.targetName==t]
    if len(x): print(t, len(x), x[['province','value']].to_dict('records'))
"
```

### 21. tool · `+55.0s`（距上一条 +4.0s）

**↳ `pwsh` 返回**

```text
rows 390 unique bmCode 390 provinces 39
isDelete
0    390
Name: count, dtype: int64
companyStatusType
0    389
1      1
Name: count, dtype: int64
province
江苏省                55
浙江省                47
广东省                41
山东省                41
上海市                24
四川省                19
安徽省                14
湖北省                11
辽宁省                 9
湖南省                 9
河南省                 9
河北省                 9
陕西省                 8
江西省                 7
北京市                 7
香港特别行政区             7
山西省                 5
福建省                 5
New South Wales     5
Bavaria             5
内蒙古自治区              4
贵州省                 4
广西壮族自治区             4
天津市                 4
NaN                 4
青海省                 3
重庆市                 3
新疆维吾尔自治区            3
云南省                 3
Ontario             3
Zurich              3
甘肃省                 2
西藏自治区               2
宁夏回族自治区             2
California          2
Tokyo               2
England             2
吉林省                 1
黑龙江省                1
海南省                 1
dups bmcode 0

```

### 22. tool · `+59.0s`（距上一条 +4.0s）

**↳ `pwsh` 返回**

```text
province  value
     江苏省   55.0
     浙江省   47.0
     山东省   41.0
     广东省   41.0
     上海市   24.0
     四川省   19.0
     安徽省   14.0
     湖北省   11.0
     河南省    9.0
     湖南省    9.0
     辽宁省    9.0
     河北省    9.0
     陕西省    8.0
     北京市    7.0
     江西省    7.0
 香港特别行政区    7.0
     山西省    5.0
     福建省    5.0
 广西壮族自治区    4.0
     天津市    4.0
     贵州省    4.0
  内蒙古自治区    4.0
     云南省    3.0
     青海省    3.0
新疆维吾尔自治区    3.0
     重庆市    3.0
     甘肃省    2.0
   西藏自治区    2.0
 宁夏回族自治区    2.0
     吉林省    1.0
     海南省    1.0
    黑龙江省    1.0
 澳门特别行政区    0.0
     台湾省    0.0
--- aggregate presence ---
政府奖励资金、补贴合计 16 [{'province': '广东省', 'value': 480.48899442}, {'province': '北京市', 'value': 736.7748482}, {'province': '吉林省', 'value': 15144588.18}, {'province': '江苏省', 'value': 69754.26017200001}, {'province': '辽宁省', 'value': 22.001275458}, {'province': '上海市', 'value': 17630.40673}, {'province': '安徽省', 'value': 76790.19729}, {'province': '四川省', 'value': 52630.00759}, {'province': '浙江省', 'value': 1535.19145}, {'province': '湖南省', 'value': 718.9898801999999}, {'province': '河北省', 'value': 108015030.4}, {'province': '新疆维吾尔自治区', 'value': 1718.9024767}, {'province': '香港特别行政区', 'value': 478.1737574}, {'province': '山东省', 'value': 16001.57118}, {'province': '河南省', 'value': 229.3976506}, {'province': '山西省', 'value': 11.28380701}]
总负债合计 15 [{'province': '广东省', 'value': 71340.52174}, {'province': '北京市', 'value': 2707.001574}, {'province': '吉林省', 'value': 1207.219789}, {'province': '江苏省', 'value': 11129.676285307}, {'province': '辽宁省', 'value': 1280.033628}, {'province': '上海市', 'value': 115589.25125816}, {'province': '安徽省', 'value': 3237.664788}, {'province': '四川省', 'value': 6543953.931255001}, {'province': '浙江省', 'value': 18230.941795704}, {'province': '湖南省', 'value': 12343221685.0}, {'province': '河北省', 'value': 24423357865.0}, {'province': '新疆维吾尔自治区', 'value': 60354.5897}, {'province': '香港特别行政区', 'value': 2340.150452}, {'province': '山东省', 'value': 24336725.490862}, {'province': '河南省', 'value': 6917388.337}]
总资产合计 16 [{'province': '广东省', 'value': 17692.624016903}, {'province': '北京市', 'value': 55773676321.0}, {'province': '吉林省', 'value': 3084.130361}, {'province': '江苏省', 'value': 2507430.0662233}, {'province': '辽宁省', 'value': 36948.08597}, {'province': '上海市', 'value': 230472.52890023}, {'province': '安徽省', 'value': 9077.140743}, {'province': '四川省', 'value': 16660954.446449}, {'province': '浙江省', 'value': 4016447.989}, {'province': '湖南省', 'value': 291102.867}, {'province': '河北省', 'value': 56362457167.0}, {'province': '新疆维吾尔自治区', 'value': 108859.51150812}, {'province': '香港特别行政区', 'value': 24658.1076203}, {'province': '山东省', 'value': 544109686731.85}, {'province': '河南省', 'value': 12269181.928611}, {'province': '山西省', 'value': 41306.2986}]
营业利润总额合计 3 [{'province': '吉林省', 'value': -1663.000716}, {'province': '河南省', 'value': 1049.641726}, {'province': '山西省', 'value': 11976.3920111}]
营业利润合计 5 [{'province': '江苏省', 'value': 1787628.766}, {'province': '上海市', 'value': 7810352949.0}, {'province': '安徽省', 'value': 7937788552.0}, {'province': '浙江省', 'value': 32258113026.0}, {'province': '香港特别行政区', 'value': -2984.178765}]
营业利润总额均值 7 [{'province': '广东省', 'value': 285132893.943415}, {'province': '北京市', 'value': 30.906874449142897}, {'province': '江苏省', 'value': 32.5023411953636}, {'province': '辽宁省', 'value': 153.451190831111}, {'province': '安徽省', 'value': 5669.848965785721}, {'province': '浙江省', 'value': 68634.2830332553}, {'province': '河北省', 'value': 451.133650252222}]
营业利润金额合计 6 [{'province': '广东省', 'value': 11690448652.0}, {'province': '北京市', 'value': 216.3481211}, {'province': '辽宁省', 'value': 13810.60717}, {'province': '湖南省', 'value': 259.6971052}, {'province': '新疆维吾尔自治区', 'value': 39649.18846}, {'province': '山东省', 'value': 58310553614.0}]
营业利润金额均值 6 [{'province': '吉林省', 'value': -166300071.6}, {'province': '四川省', 'value': 1088242391.0}, {'province': '湖南省', 'value': 288552339.1}, {'province': '新疆维吾尔自治区', 'value': 13216.3961532667}, {'province': '香港特别行政区', 'value': -42631.12521}, {'province': '河南省', 'value': 116626.858442556}]
营业利润总额最大值 2 [{'province': '山东省', 'value': 19838503328.0}, {'province': '河南省', 'value': 408560.9724}]
营业利润金额最大值 9 [{'province': '广东省', 'value': 687167.1152}, {'province': '吉林省', 'value': -166.3000716}, {'province': '江苏省', 'value': 221213.5547}, {'province': '辽宁省', 'value': 461.62498196}, {'province': '四川省', 'value': 552038.9627779999}, {'province': '浙江省', 'value': 641119.6789}, {'province': '湖南省', 'value': 7829.498079}, {'province': '河北省', 'value': 17102.22209}, {'province': '山西省', 'value': 765555577.9}]

```

### 23. assistant · `+63.0s`（距上一条 +4.0s）

<details><summary>思考</summary>

```markdown
Regional aggregates have units mixed wildly. Better compute from company operation data. Data units may be inconsistent across rows (targetUnit). Need inspect company_operation_status for chemical companies. The target names include canonical variants and units. Let's load operation status filtered bmCode in chemical set, year 2022. Need examine targetName x targetUnit x counts. Also verify company_profile has 390 companies, but regional 企业总数 counts sum maybe 390? Let's sum values: 34 provinces; China provinces plus HK etc. 390 likely matches. Only provinces with >=15: 江苏55, 浙江47, 广东41, 山东41, 上海24, 四川19 = 6 provinces. Minimum threshold >=15. Note 安徽14 excluded. So likely 6 provinces. Need total profit/liabilities/subsidies and largest profit per company.

But operation data may have values in weird units and aliases. Need inspect dataset structure. company_operation_status has targetName, targetUnit, value. For each company, multiple targets. Use canonical target names? There are many aliases because data from varied source forms. Need identify which aliases each company uses, and units. Let's examine chemical companies' operation rows grouped by targetName and unit counts.
```

</details>

**`pwsh`**

```powershell
python -c "
import pandas as pd
p=pd.read_csv('database/enterprise/company_profile.csv', usecols=['year','bmCode','industry','province'])
chem=p[(p.year==2022)&(p.industry=='化学原料和化学制品制造业')]
codes=set(chem.bmCode)
cols=['year','bmCode','targetName','targetUnit','value']
df=pd.read_csv('database/enterprise/company_operation_status.csv', usecols=cols)
d=df[(df.year==2022)&(df.bmCode.isin(codes))]
print('rows',len(d),'companies',d.bmCode.nunique())
print('targetName unique',d.targetName.nunique())
# focus profit, liability, subsidy
for k in ['营业利润','负债','政府补助','政府补贴','政府奖励','经营利润']:
    x=d[d.targetName.str.contains(k,na=False)]
    print('===',k, len(x))
    print(x.groupby(['targetName','targetUnit'],dropna=False).size().to_string())
"
```

### 24. tool · `+68.0s`（距上一条 +5.0s）

**↳ `pwsh` 返回**

```text
rows 17563 companies 365
targetName unique 273
=== 营业利润 546
targetName  targetUnit
营业利润        万元             13
            元              12
            十万元            15
            千万元            14
            百万元             9
营业利润同比变化率   %             114
营业利润同比增减幅   %             141
营业利润总额      万元             12
            元              13
            十万元            18
            千万元            12
            百万元            17
营业利润金额      万元             33
            元              36
            十万元            35
            千万元            30
            百万元            22
=== 负债 770
targetName                         targetUnit
一年内到期的非流动资产(资产负债表)(半年度)(一般工商业)     元               1
一年内到期的非流动资产(资产负债表)(年报)(一般工商业)      元               1
其他应付款(资产负债表)(半年度)(一般工商业)           元               1
其他应付款(资产负债表)(年报)(一般工商业)            元               1
其他应收款(资产负债表)(半年度)(一般工商业)           元               1
其他应收款(资产负债表)(年报)(一般工商业)            元               1
其他综合收益(资产负债表)(半年度)(一般工商业)          元               1
其他综合收益(资产负债表)(年报)(一般工商业)           元               1
其他非流动负债(资产负债表)(半年度)(一般工商业)         元               1
其他非流动负债(资产负债表)(年报)(一般工商业)          元               1
其他非流动资产(资产负债表)(半年度)(一般工商业)         元               1
其他非流动资产(资产负债表)(年报)(一般工商业)          元               1
可供出售金融资产(资产负债表)(半年度)(一般工商业)        元               1
可供出售金融资产(资产负债表)(年报)(一般工商业)         元               1
固定资产(资产负债表)(半年度)(一般工商业)            元               1
固定资产(资产负债表)(年报)(一般工商业)             元               1
在建工程(资产负债表)(半年度)(一般工商业)            元               1
存货(资产负债表)(半年度)(一般工商业)              元               1
存货(资产负债表)(年报)(一般工商业)               元               1
实收资本(或股本)(资产负债表)(半年度)(一般工商业)       元               1
实收资本(或股本)(资产负债表)(年报)(一般工商业)        元               1
少数股东权益(资产负债表)(半年度)(一般工商业)          元               1
少数股东权益(资产负债表)(年报)(一般工商业)           元               1
应交税费(资产负债表)(半年度)(一般工商业)            元               1
应交税费(资产负债表)(年报)(一般工商业)             元               1
应付利息(资产负债表)(半年度)(一般工商业)            元               1
应付职工薪酬(资产负债表)(半年度)(一般工商业)          元               1
应付职工薪酬(资产负债表)(年报)(一般工商业)           元               1
应付股利(资产负债表)(半年度)(一般工商业)            元               1
应付股利(资产负债表)(年报)(一般工商业)             元               1
应付账款(资产负债表)(半年度)(一般工商业)            元               1
应付账款(资产负债表)(年报)(一般工商业)             元               1
应收票据(资产负债表)(半年度)(一般工商业)            元               1
应收账款(资产负债表)(半年度)(一般工商业)            元               1
应收账款(资产负债表)(年报)(一般工商业)             元               1
归属于母公司所有者权益合计(资产负债表)(半年度)(一般工商业)   元               1
归属于母公司所有者权益合计(资产负债表)(年报)(一般工商业)    元               1
总负债                                万元             29
                                   元              22
                                   十万元            34
                                   千万元            27
                                   百万元            27
总负债率                               %              57
总负债金额                              万元              6
                                   元              13
                                   十万元             9
                                   千万元             9
                                   百万元            13
所有者权益(或股东权益)合计(资产负债表)(半年度)(一般工商业)  元               1
所有者权益(或股东权益)合计(资产负债表)(年报)(一般工商业)   元               1
投资性房地产(资产负债表)(半年度)(一般工商业)          元               1
投资性房地产(资产负债表)(年报)(一般工商业)           元               1
无形资产(资产负债表)(半年度)(一般工商业)            元               1
负债合计                               万元             16
                                   元              15
                                   十万元             9
                                   千万元            13
                                   百万元            14
负债总额                               万元              8
                                   元               6
                                   十万元            10
                                   千万元            11
                                   百万元            12
负债总额度                              万元             12
                                   元              17
                                   十万元            12
                                   千万元            14
                                   百万元             6
负债率                                %              78
资产负债比率                             %              64
资产负债率                              %             165
=== 政府补助 75
targetName  targetUnit
政府补助资金      万元            14
            元             20
            十万元           15
            千万元           15
            百万元           11
=== 政府补贴 76
targetName  targetUnit
政府补贴        万元            18
            元             17
            十万元           21
            千万元           11
            百万元            9
=== 政府奖励 213
targetName  targetUnit
政府奖励或补贴     万元            13
            元              6
            十万元           22
            千万元           13
            百万元           11
政府奖励资金或补贴   万元            32
            元             39
            十万元           16
            千万元           32
            百万元           29
=== 经营利润 182
targetName  targetUnit
经营利润同比增减幅   %             109
经营利润金额      万元             19
            元              11
            十万元            14
            千万元            12
            百万元            17

```

### 25. assistant · `+73.0s`（距上一条 +5.0s）

<details><summary>思考</summary>

```markdown
Each company likely has exactly one of the aliases per metric, assigned random names and units. Need harmonize units to yuan. Values likely random values appropriate to unit. So convert.

365 of 390 chemical companies have operation status data. But threshold on total enterprises likely from profile (390). Only provinces >=15 are big ones likely all have data.

Need investigate mapping: each company likely has exactly one profit target among 营业利润/营业利润总额/营业利润金额/经营利润金额? Could have multiple? Let's count per company across aliases. Also liabilities aliases include 总负债, 负债合计, 负债总额, 负债总额度, 总负债金额 maybe one each. Subsidy aliases: 政府补助资金, 政府补贴, 政府奖励或补贴, 政府奖励资金或补贴 maybe one. Need determine duplicates per company and whether values are consistent if multiple.

Let's explore per company counts and values for these alias sets. Use profile count 390; operation status rows for 365. Check missing province companies.

Also note there might be two datasets: company_operation_status and company_operation_yearly_status. Company_operation_status has year; yearly status no year but likely latest? Maybe company_operation_yearly_status holds the annual report detailed data and operation_status is summary. Need understand. For canonical short aliases, company_operation_status likely is the one to use. Company_operation_yearly_status includes detailed balance sheet/income statement items (年报) for companies, maybe richer. But our data appears summary indicators in operation_status.

Let's analyze duplicates per company.
```

</details>

**`pwsh`**

```powershell
python -c "
import pandas as pd
p=pd.read_csv('database/enterprise/company_profile.csv', usecols=['year','bmCode','industry','province'])
chem=p[(p.year==2022)&(p.industry=='化学原料和化学制品制造业')]
codes=set(chem.bmCode)
df=pd.read_csv('database/enterprise/company_operation_status.csv', usecols=['year','bmCode','targetName','targetUnit','value'])
d=df[(df.year==2022)&(df.bmCode.isin(codes))].copy()
sets={
 'profit':['营业利润','营业利润总额','营业利润金额','经营利润金额'],
 'liab':['总负债','负债合计','负债总额','负债总额度','总负债金额'],
 'sub':['政府补助资金','政府补贴','政府奖励或补贴','政府奖励资金或补贴'],
}
for k,names in sets.items():
    x=d[d.targetName.isin(names)]
    print('===',k,'rows',len(x),'companies',x.bmCode.nunique())
    c=x.groupby('bmCode').size()
    print('count per company:',c.value_counts().sort_index().to_dict())
    print('target combos:',x.groupby('bmCode').targetName.nunique().value_counts().to_dict())
    print(x.groupby('targetName').size().to_dict())
# missing operation companies by province
have=set(d.bmCode)
miss=chem[~chem.bmCode.isin(have)]
print('missing',len(miss))
print(miss.province.value_counts().to_string())
print(miss[['bmCode','province']].to_string(index=False))
"
```

### 26. tool · `+78.0s`（距上一条 +5.0s）

**↳ `pwsh` 返回**

```text
=== profit rows 364 companies 364
count per company: {1: 364}
target combos: {1: 364}
{'经营利润金额': 73, '营业利润': 63, '营业利润总额': 72, '营业利润金额': 156}
=== liab rows 364 companies 364
count per company: {1: 364}
target combos: {1: 364}
{'总负债': 139, '总负债金额': 50, '负债合计': 67, '负债总额': 47, '负债总额度': 61}
=== sub rows 364 companies 364
count per company: {1: 364}
target combos: {1: 364}
{'政府奖励或补贴': 65, '政府奖励资金或补贴': 148, '政府补助资金': 75, '政府补贴': 76}
missing 25
province
Bavaria            5
New South Wales    4
Ontario            3
Zurich             3
California         2
Tokyo              2
England            2
 bmCode        province
    920         Ontario
   2748         Ontario
 300522      California
   2136           Tokyo
 600135          Zurich
    792           Tokyo
 603360             NaN
    822 New South Wales
 603188 New South Wales
 600796         England
 300437         Bavaria
 600486 New South Wales
 600078         Bavaria
   2408         Ontario
   2810         Bavaria
   2068         England
   2648      California
 300398             NaN
 603077         Bavaria
   2054             NaN
 300665 New South Wales
   2637          Zurich
 600423         Bavaria
 603041          Zurich
 603630             NaN

```

### 27. assistant · `+85.0s`（距上一条 +7.0s）

<details><summary>思考</summary>

```markdown
Great: 364 companies have all three exactly. All missing are foreign/NaN, not relevant. So six provinces >=15 all Chinese, and all their companies likely have data. Need count operation coverage by province.

But units: values each randomly in 万元/元/十万元/千万元/百万元, must convert to yuan. Need confirm values magnitude makes sense after unit conversion. Let's build DataFrame with conversion factors:
元=1, 十万元=1e5, 百万元=1e6, 千万元=1e7, 万元=1e4.

Then per province: total enterprises = count from profile (or operation?), total operating profit = sum profit, largest enterprise operating profit = max profit, total liabilities = sum liab, total government subsidies = sum sub. Compute dimensions, min-max across only provinces >=15.

But policy buffer has formula total operating profit/(total subsidies+1). Note units: subsidies in yuan, +1 negligible. Fine.

Need be careful about "total government subsidies" maybe 政府补助资金 vs "政府奖励资金、补贴". But aliases collectively represent the same concept; each company has one. Good.

Potential issue: profit can be negative for companies and provinces; largest profit among companies = max (could positive). "largest enterprise operating profit / total operating profit" if total profit positive. If province total negative, ratio could weird. Let's compute and see.

Need verify province counts: profile count sums 390 across 39 incl foreign; six >=15. Operation data count by province might similar. Check all.

Also maybe "only provinces with total enterprises>=15" means use total enterprises from regional status (企业总数) which includes 34 province-level and exactly matches profile counts? It showed same counts e.g. Jiangsu 55 etc. Yes.

Let's compute. But first inspect data for six provinces, results.
```

</details>

**`pwsh`**

```powershell
python -c "
import pandas as pd, numpy as np
p=pd.read_csv('database/enterprise/company_profile.csv', usecols=['year','bmCode','industry','province'])
chem=p[(p.year==2022)&(p.industry=='化学原料和化学制品制造业')].copy()
codes=set(chem.bmCode)
df=pd.read_csv('database/enterprise/company_operation_status.csv', usecols=['year','bmCode','targetName','targetUnit','value'])
d=df[(df.year==2022)&(df.bmCode.isin(codes))].copy()
profit_names=['营业利润','营业利润总额','营业利润金额','经营利润金额']
liab_names=['总负债','负债合计','负债总额','负债总额度','总负债金额']
sub_names=['政府补助资金','政府补贴','政府奖励或补贴','政府奖励资金或补贴']
def pick(names):
    return d[d.targetName.isin(names)][['bmCode','targetName','targetUnit','value']].rename(columns={'targetName':'t','targetUnit':'u','value':'v'})
pr=pick(profit_names); li=pick(liab_names); su=pick(sub_names)
fac={'元':1.0,'十万元':1e5,'百万元':1e6,'千万元':1e7,'万元':1e4}
for x in (pr,li,su):
    x['v']=x['v'].astype(float)*x['u'].map(fac)
m=pr.merge(li,on='bmCode',suffixes=('_p','_l')).merge(su.rename(columns={'t':'t_s','u':'u_s','v':'v_s'}),on='bmCode')
m=m.merge(chem[['bmCode','province']],on='bmCode',how='left')
print('merged',len(m),'missing',m.isna().sum().to_dict())
g=m.groupby('province').agg(n=('bmCode','size'), total_profit=('v_p','sum'), max_profit=('v_p','max'), total_liab=('v_l','sum'), total_sub=('v_s','sum'))
g['pd']=1-g.max_profit/g.total_profit
g['fsc']=g.total_profit/g.total_liab
g['pb']=g.total_profit/(g.total_sub+1)
print(g.sort_values('n',ascending=False).to_string())
print('--- profile counts >=15 ---')
print(chem.province.value_counts()[lambda s:s>=15])
"
```

### 28. tool · `+89.0s`（距上一条 +4.0s）

**↳ `pwsh` 返回**

```text
merged 364 missing {'bmCode': 0, 't_p': 0, 'u_p': 0, 'v_p': 0, 't_l': 0, 'u_l': 0, 'v_l': 0, 't_s': 0, 'u_s': 0, 'v_s': 2, 'province': 0}
           n  total_profit    max_profit    total_liab     total_sub        pd         fsc          pb
province                                                                                              
江苏省       55  1.787629e+10  2.212136e+09  1.112968e+11  6.975426e+08  0.876253    0.160618   25.627521
浙江省       47  3.225811e+10  6.411197e+09  1.823094e+11  1.535191e+09  0.801253    0.176942   21.012437
广东省       41  1.169045e+10  6.871671e+09  7.134052e+10  4.804890e+08  0.412198    0.163868   24.330315
山东省       41  5.831055e+10  1.983850e+10  2.433673e+11  1.600157e+09  0.659779    0.239599   36.440518
上海市       24  7.810353e+09  2.684278e+09  1.155893e+11  1.763041e+09  0.656318    0.067570    4.430047
四川省       19  2.067661e+10  5.520390e+09  6.543954e+10  5.263001e+08  0.733013    0.315965   39.286723
安徽省       14  7.937789e+09  2.716278e+09  3.237665e+10  7.679020e+08  0.657804    0.245170   10.336982
湖北省       11  1.609821e+10  8.212668e+09  9.029914e+10  3.717134e+08  0.489840    0.178276   43.308120
河北省        9  4.060203e+09  1.710222e+09  2.442336e+10  1.080150e+08  0.578784    0.166243   37.589239
河南省        9  1.049642e+10  4.085610e+09  6.917388e+10  2.293977e+08  0.610761    0.151740   45.756429
辽宁省        9  1.381061e+09  4.616250e+08  1.280034e+10  2.200128e+08  0.665746    0.107893    6.277185
湖南省        9  2.596971e+09  7.829498e+08  1.234322e+10  7.189899e+07  0.698514    0.210397   36.119716
陕西省        8  3.463235e+09  1.592820e+09  7.069825e+09  8.622551e+07  0.540078    0.489862   40.164855
香港特别行政区    7 -2.984179e+09  2.119869e+08  2.340150e+10  4.781738e+07  1.071037   -0.127521  -62.407831
北京市        7  2.163481e+09  1.446059e+09  2.707002e+10  7.367748e+07  0.331606    0.079922   29.364211
江西省        7  1.924645e+09  7.297089e+08  1.469916e+10  1.216323e+08  0.620861    0.130936   15.823468
福建省        5 -1.635876e+08  3.338569e+08  1.390888e+10  1.311882e+08  3.040845   -0.011761   -1.246969
山西省        5  1.197639e+09  7.655556e+08  2.500349e+10  1.128381e+08  0.360779    0.047899   10.613787
内蒙古自治区     4  1.290843e+10  5.013170e+09  4.865092e+10  9.825113e+07  0.611636    0.265328  131.381961
贵州省        4  4.613606e+08  9.692026e+08  1.965047e+10  6.504660e+07 -1.100749    0.023478    7.092770
天津市        4  5.868338e+08  5.917537e+08  7.102688e+09  3.574839e+07 -0.008384    0.082621   16.415671
广西壮族自治区    4  7.674646e+08  5.039859e+08  4.363723e+09  8.206481e+06  0.343311    0.175874   93.519324
新疆维吾尔自治区   3  3.964919e+09  1.500881e+09  6.035459e+10  1.718902e+08  0.621460    0.065694   23.066572
云南省        3  1.018124e+10  8.559950e+09  3.609515e+10  2.677097e+08  0.159243    0.282067   38.030888
青海省        3  2.809303e+10  2.139867e+10  1.510188e+10  2.940432e+07  0.238292    1.860234  955.404876
重庆市        3  1.814720e+09  1.644994e+09  1.400175e+10  9.291619e+07  0.093527    0.129607   19.530713
西藏自治区      2  9.398303e+08  8.724248e+08  2.379663e+09  1.210827e+08  0.071721    0.394943    7.761890
宁夏回族自治区    2  7.557937e+09  7.719884e+09  2.608826e+10  3.039971e+07 -0.021427    0.289707  248.618689
甘肃省        2  7.769797e+08  7.588916e+08  5.079006e+09  1.906820e+07  0.023280    0.152979   40.747399
吉林省        1 -1.663001e+08 -1.663001e+08  1.207220e+09  1.514459e+07  0.000000   -0.137755  -10.980824
海南省        1  2.270765e+09  2.270765e+09  5.721232e+06  3.208496e+07  0.000000  396.901363   70.773487
黑龙江省       1  1.479713e+07  1.479713e+07  1.029095e+08  3.704696e+06  0.000000    0.143788    3.994153
--- profile counts >=15 ---
province
江苏省    55
浙江省    47
广东省    41
山东省    41
上海市    24
四川省    19
Name: count, dtype: int64

```

### 29. assistant · `+102.0s`（距上一条 +13.0s）

<details><summary>思考</summary>

```markdown
Merged 364 but missing sub for 2 companies? m shows total_sub sum fine? Wait missing v_s 2 but group sum ignores; company_count 364. Two companies lack subsidy rows? Actually earlier sub companies 364, but merge maybe target name duplicates? Hold on m length 364, missing v_s 2 means two rows from one or two companies? Earlier profit 364, liab 364, sub 364 so after merge should no missing. Why missing v_s? Maybe duplicate bmCode in profile? No. Wait picking su uses d[d.targetName.isin(sub_names)] which includes 364 companies, but some targetName maybe NaN? Let's inspect: m missing v_s 2 suggests maybe two companies have subsidy target with NaN value. Need inspect; if NaN then sum excludes, potentially wrong. Could be values missing legitimate. Need handle.

Also profit/liab sum perhaps values randomly generated but units conversion worked. The raw per-province ratios compare regional aggregates: Jiangsu total profit 17.876 billion, regional "营业利润合计" 1,787,628.766 likely in 万元 = 17.876 billion. Great. Liabilities Jiangsu 111.2968 billion, regional 总负债合计 11129.676285307 likely 万元? 11129.676 *1e4 =111.2968 billion, yes. Subsidies Jiangsu 697.5426 million, regional 69754.26 likely 万元. So units harmonized correctly. Good.

Now missing v_s for 2 companies: maybe they have sub target with NaN values. Need inspect chemical companies missing subsidy values. Also need check per province total enterprises vs operation count: all six have data.

Compute normalized dimensions. Need decide min-max normalization: (x - min)/(max - min)*100. Which provinces included? Those with total enterprises>=15: six. Then dimension raw values:
pd: Jiangsu .8763, Zhejiang .8013, Guangdong .4122, Shandong .6598, Shanghai .6563, Sichuan .7330.
fsc: .1606, .1769, .1639, .2396, .06757, .3160.
pb: 25.63, 21.01, 24.33, 36.44, 4.43, 39.29.

Min-max:
pd min Guangdong .4122, max Jiangsu .8763; range .4641. Scores: GD0, Zhejiang (0.3891/.4641)=83.83, Shandong 53.35, Shanghai 52.60, Sichuan 69.10, Jiangsu 100.
fsc min Shanghai .06757, max Sichuan .315965; range .248395. Scores: Jiangsu 37.47, Zhejiang 44.02, GD 38.78, SD 69.25, SH0, SC100.
pb min Shanghai 4.43, max Sichuan 39.2867; range 34.8567. Scores: Jiangsu (25.6275-4.4300)/34.8567*100=60.76, Zhejiang 47.56, GD 57.11, SD 91.82, SH0, SC100.

Weighted:
Jiangsu .3*100 + .35*37.47 + .35*60.76 = 30 +13.11+21.27 =64.38
Zhejiang .3*83.83+ .35*44.02+.35*47.56=25.15+15.41+16.65=57.20
Guangdong 0+13.57+19.99=33.56
Shandong .3*53.35 +24.24+32.14=16.01+56.38=72.39
Shanghai .3*52.60+0+0=15.78
Sichuan .3*69.10+35+35=90.73
Lowest Shanghai 15.78.

But need be precise 2 decimals. We need investigate missing subsidy values and exact computations. If missing subsidy treated 0 or excluded; for six provinces maybe any missing? likely none? Let's check missing by province. Also perhaps total enterprises includes all 390, but two provinces with >=15 unaffected.

Potential alternative: "total government subsidies" may be precomputed regional 政府奖励资金、补贴合计, which is in varying units perhaps actually 万元. Our computed sums matched regional values for some? Let's compare per province computed total_sub vs regional aggregate. For Jiangsu computed 697,542,600 yuan; regional 69754.260172 -> if 万元 =697,542,601.72 yuan, exact. Zhejiang computed 1.535191e9; regional 1535.19145 (万元) = 1.53519145e9 exact. Guangdong computed 480,488,994; regional 480.48899442 (what unit? If 万元 =4.8 billion, mismatch; if 元 =480 million, exact). Wait regional 480.48899442 vs computed 480,488,994.42 → difference 1e6. So units in regional table are not consistent; likely values stored in different units based on original targetUnit? The regional aggregate might take whatever units, not harmonized. Thus must compute from raw per-company with unit conversion.

Similarly liabilities regional Guangdong 71340.52174 vs computed 71,340,521,740 = 71340.52174 * 1e6 (百万元? or maybe 万元? 71340.5万元=713 million, not 71b). So regional aggregates indeed mixed. Our data conversion appears correct because values generated with unit-specific magnitudes. Need validate per-company values with other metrics? Perhaps values are synthetic and units consistent.

Let's inspect company profit and unit distribution examples to ensure conversion. For Jiangsu, total profit ~17.9b for 55 companies average 325m, plausible. Liabilities avg 2b, plausible. Subsidies avg 12.7m, plausible. Good.

Need investigate missing v_s.
```

</details>

**`pwsh`**

```powershell
python -c "
import pandas as pd
p=pd.read_csv('database/enterprise/company_profile.csv', usecols=['year','bmCode','industry','province'])
chem=p[(p.year==2022)&(p.industry=='化学原料和化学制品制造业')].copy()
codes=set(chem.bmCode)
df=pd.read_csv('database/enterprise/company_operation_status.csv', usecols=['year','bmCode','targetName','targetUnit','value'])
d=df[(df.year==2022)&(df.bmCode.isin(codes))].copy()
sub_names=['政府补助资金','政府补贴','政府奖励或补贴','政府奖励资金或补贴']
su=d[d.targetName.isin(sub_names)]
print('sub rows',len(su),'null v',su.value.isna().sum(),'null u',su.targetUnit.isna().sum())
print(su[su.value.isna() | su.targetUnit.isna()].to_string())
# any nulls in profit/liab
for names in [['营业利润','营业利润总额','营业利润金额','经营利润金额'],['总负债','负债合计','负债总额','负债总额度','总负债金额']]:
 x=d[d.targetName.isin(names)]
 print('nulls',x.value.isna().sum(), x.targetUnit.isna().sum(), len(x))
 print(x[x.value.isna()|x.targetUnit.isna()].to_string())
"
```

### 30. tool · `+106.0s`（距上一条 +4.0s）

**↳ `pwsh` 返回**

```text
sub rows 364 null v 2 null u 0
        year  bmCode targetName targetUnit  value
263778  2022  336890       政府补贴        十万元    NaN
269058  2022  840366  政府奖励资金或补贴          元    NaN
nulls 0 0 364
Empty DataFrame
Columns: [year, bmCode, targetName, targetUnit, value]
Index: []
nulls 0 0 364
Empty DataFrame
Columns: [year, bmCode, targetName, targetUnit, value]
Index: []

```

### 31. assistant · `+108.0s`（距上一条 +2.0s）

<details><summary>思考</summary>

```markdown
Two companies with NaN subsidy values. Need identify their provinces. If in six provinces could affect. Values missing likely should be 0 or excluded from total. Formula uses total government subsidies; if missing, treating as 0 is sensible. But maybe hidden intended: missing means no subsidy, so 0. Need see company profiles for these codes.
```

</details>

**`pwsh`**

```powershell
python -c "
import pandas as pd
p=pd.read_csv('database/enterprise/company_profile.csv', usecols=['year','bmCode','industry','province','bmCompanyName'])
print(p[(p.year==2022)&(p.bmCode.isin([336890,840366]))].to_string())
"
```

### 32. tool · `+113.0s`（距上一条 +5.0s）

**↳ `pwsh` 返回**

```text
      year  bmCode bmCompanyName      industry province
6748  2022  336890    荣盛化锦精细化工公司  化学原料和化学制品制造业      山东省
6887  2022  840366    华鲁盛盛精细化工公司  化学原料和化学制品制造业      广东省

```

### 33. assistant · `+119.0s`（距上一条 +6.0s）

<details><summary>思考</summary>

```markdown
Missing subsidy values in Shandong and Guangdong. How to treat? If total subsidies sum ignores NaN, equivalent 0 for those companies. This could matter for policy buffer. We need determine expected benchmark answer likely computed by a reference script. Need infer intended methodology. The task likely generated from a database with a known answer. We need reconstruct robustly.

We should explore other datasets, maybe precomputed target values in regional_industry_status include subsidy totals and profits, with values corresponding to correct units. Could reveal intended totals including NaN treatment. Our computed totals: Shandong total_sub 1.600157e9; regional aggregate 16001.57118. If in 万元, that's 160,015,711.8, not 1.600b. Wait our computed total_sub Shandong = 1,600,157,118 yuan. Regional value 16001.57118 → if 十万元? 16001.57*1e5 =1.600157e9. Yes. So regional aggregate unit varies randomly too because it sums raw values ignoring units? Hmm. The regional table values may be aggregating values as raw numbers but with a randomly assigned unit? Let's examine.

Computed Shandong total_sub 1,600,157,118. Regional 16001.57118 = computed/1e5 = 十万元. So if regional targetUnit maybe 十万元. Let's check regional targetUnit for these. For Jiangsu regional value 69754.26 = computed/1e4 = 万元. For Guangdong regional 480.488 = computed/1e6 = 百万元. Thus regional aggregate is computed sum in yuan divided by a randomly assigned unit factor. This is consistent: the aggregate values are synthetic and targetUnit is random, so we need convert regional with unit to get yuan. For Shandong 16001.57118 十万元 =1.600157e9. Then compare our sum including NaN ignored. Great. So regional can validate.

Similarly regional 营业利润 aggregates can validate our profit sums in six provinces if targetUnit known. Let's inspect. Earlier regional profit targets only sporadic; maybe each province has one alias and unit. We can derive each province's total profit from regional table by finding any target with alias and convert by unit. But easier from raw. Yet validation helpful.

Let's inspect regional rows for six provinces for all profit/liab/sub aggregates with targetUnit.
```

</details>

**`pwsh`**

```powershell
python -c "
import pandas as pd
df=pd.read_csv('database/industry/regional_industry_status.csv')
d=df[(df.industry=='化学原料和化学制品制造业')&(df.province.isin(['江苏省','浙江省','广东省','山东省','上海市','四川省']))]
for key in ['营业利润','总负债','政府奖励资金、补贴','总资产']:
 x=d[d.targetName.str.contains(key,na=False)]
 print('===',key)
 print(x[['province','targetName','targetUnit','value']].to_string(index=False))
"
```

### 34. tool · `+124.0s`（距上一条 +5.0s）

**↳ `pwsh` 返回**

```text
=== 营业利润
province   targetName targetUnit         value
     广东省     营业利润金额合计          元  1.169045e+10
     广东省     营业利润总额均值          元  2.851329e+08
     广东省    营业利润金额最大值         万元  6.871671e+05
     广东省    营业利润金额最小值          元 -1.178379e+09
     广东省    营业利润金额中位数        十万元  5.696280e+02
     广东省  营业利润同比增减幅均值          %  2.302122e+01
     广东省 营业利润同比增减幅最大值          %  1.908410e+03
     广东省 营业利润同比增减幅最小值          % -7.162300e+02
     广东省 营业利润同比增减幅中位数          % -1.020000e+01
     江苏省       营业利润合计         万元  1.787629e+06
     江苏省     营业利润总额均值        千万元  3.250234e+01
     江苏省    营业利润金额最大值         万元  2.212136e+05
     江苏省      营业利润中位数         万元  1.490738e+04
     江苏省  营业利润同比增减幅均值          % -1.593741e+01
     江苏省 营业利润同比增减幅最大值          %  1.945500e+02
     江苏省 营业利润同比增减幅最小值          % -5.924600e+02
     江苏省 营业利润同比增减幅中位数          %  1.295000e+00
     上海市       营业利润合计          元  7.810353e+09
     上海市      营业利润最大值        百万元  2.684278e+03
     上海市      营业利润中位数        十万元  5.762965e+02
     上海市  营业利润同比增减幅均值          %  6.325833e+00
     上海市 营业利润同比增减幅最大值          %  9.500500e+02
     上海市 营业利润同比增减幅最小值          % -1.713400e+02
     上海市 营业利润同比增减幅中位数          % -3.959000e+01
     四川省     营业利润金额均值          元  1.088242e+09
     四川省    营业利润金额最大值         万元  5.520390e+05
     四川省    营业利润总额最小值        百万元 -1.205019e+02
     四川省    营业利润金额中位数         万元  4.675991e+04
     四川省  营业利润同比增减幅均值          % -5.612684e+01
     四川省 营业利润同比增减幅最大值          %  3.700300e+02
     四川省 营业利润同比增减幅最小值          % -1.392850e+03
     四川省 营业利润同比增减幅中位数          %  1.366000e+01
     浙江省       营业利润合计          元  3.225811e+10
     浙江省     营业利润总额均值         万元  6.863428e+04
     浙江省    营业利润金额最大值         万元  6.411197e+05
     浙江省    营业利润金额最小值        百万元 -3.644817e+02
     浙江省    营业利润金额中位数        百万元  2.199482e+02
     浙江省  营业利润同比增减幅均值          %  9.407745e+01
     浙江省 营业利润同比增减幅最大值          %  4.347740e+03
     浙江省 营业利润同比增减幅最小值          % -2.082400e+02
     浙江省 营业利润同比增减幅中位数          % -1.342000e+01
     山东省     营业利润金额合计          元  5.831055e+10
     山东省    营业利润总额最大值          元  1.983850e+10
     山东省      营业利润最小值        千万元 -8.562261e+01
     山东省    营业利润总额中位数         万元  5.121797e+04
     山东省  营业利润同比增减幅均值          % -9.133863e+02
     山东省 营业利润同比增减幅最大值          %  2.413900e+02
     山东省 营业利润同比增减幅最小值          % -3.810110e+04
     山东省 营业利润同比增减幅中位数          % -1.067000e+01
=== 总负债
province targetName targetUnit        value
     广东省      总负债合计        百万元 7.134052e+04
     广东省      总负债均值         万元 1.740013e+05
     广东省     总负债最大值        百万元 1.269327e+04
     广东省     总负债最小值        百万元 6.967378e+01
     广东省     总负债中位数        十万元 8.386321e+03
     江苏省      总负债合计        千万元 1.112968e+04
     江苏省     总负债最大值         万元 9.081207e+05
     江苏省     总负债最小值        十万元 5.743113e+02
     江苏省   总负债金额中位数          元 1.117955e+09
     上海市      总负债合计        百万元 1.155893e+05
     上海市    总负债金额均值        千万元 4.816219e+02
     上海市     总负债最大值        百万元 4.371422e+04
     上海市     总负债最小值          元 3.124266e+07
     四川省      总负债合计         万元 6.543954e+06
     四川省    总负债金额均值        百万元 3.444186e+03
     四川省     总负债中位数        十万元 3.317788e+04
     浙江省      总负债合计        千万元 1.823094e+04
     浙江省    总负债金额均值        千万元 3.878924e+02
     浙江省     总负债最小值          元 9.599566e+07
     浙江省   总负债金额中位数          元 7.795379e+08
     山东省      总负债合计         万元 2.433673e+07
     山东省      总负债均值        十万元 5.935787e+04
     山东省     总负债中位数        百万元 1.769231e+03
=== 政府奖励资金、补贴
province   targetName targetUnit        value
     广东省  政府奖励资金、补贴合计        百万元 4.804890e+02
     广东省  政府奖励资金、补贴均值        十万元 1.201222e+02
     广东省 政府奖励资金、补贴最大值          元 7.130533e+07
     广东省 政府奖励资金、补贴最小值        十万元 6.376548e-01
     广东省 政府奖励资金、补贴中位数        百万元 6.786308e+00
     江苏省  政府奖励资金、补贴合计         万元 6.975426e+04
     江苏省  政府奖励资金、补贴均值          元 1.268259e+07
     江苏省 政府奖励资金、补贴最大值         万元 4.714526e+03
     江苏省 政府奖励资金、补贴最小值         万元 8.047051e+01
     江苏省 政府奖励资金、补贴中位数        百万元 9.311023e+00
     上海市  政府奖励资金、补贴合计        十万元 1.763041e+04
     上海市  政府奖励资金、补贴均值        千万元 7.346003e+00
     上海市 政府奖励资金、补贴最大值          元 7.608404e+08
     上海市 政府奖励资金、补贴最小值         万元 1.690560e+01
     上海市 政府奖励资金、补贴中位数          元 7.462595e+06
     四川省  政府奖励资金、补贴合计         万元 5.263001e+04
     四川省  政府奖励资金、补贴均值        十万元 2.770000e+02
     四川省 政府奖励资金、补贴最大值        十万元 1.156077e+03
     四川省 政府奖励资金、补贴最小值          元 2.122281e+06
     四川省 政府奖励资金、补贴中位数        千万元 1.936254e+00
     浙江省  政府奖励资金、补贴合计        百万元 1.535191e+03
     浙江省  政府奖励资金、补贴均值        千万元 3.266365e+00
     浙江省 政府奖励资金、补贴最大值        百万元 3.097002e+02
     浙江省 政府奖励资金、补贴最小值        千万元 3.496500e-02
     浙江省 政府奖励资金、补贴中位数          元 1.284757e+07
     山东省  政府奖励资金、补贴合计        十万元 1.600157e+04
     山东省  政府奖励资金、补贴均值          元 4.000393e+07
     山东省 政府奖励资金、补贴最大值        百万元 6.105851e+02
     山东省 政府奖励资金、补贴最小值        十万元 3.190733e+00
     山东省 政府奖励资金、补贴中位数        十万元 1.145104e+02
=== 总资产
province targetName targetUnit        value
     广东省      总资产合计        千万元 1.769262e+04
     广东省     总资产最大值        十万元 2.553097e+05
     广东省     总资产中位数        十万元 2.389787e+04
     江苏省      总资产合计        十万元 2.507430e+06
     江苏省    总资产金额均值         万元 4.558964e+05
     江苏省     总资产最大值        十万元 1.878658e+05
     江苏省     总资产最小值        十万元 7.476849e+03
     江苏省     总资产中位数          元 2.883846e+09
     上海市      总资产合计        百万元 2.304725e+05
     上海市      总资产均值         万元 9.603022e+05
     上海市     总资产最大值          元 7.025721e+10
     上海市     总资产最小值        千万元 1.813463e+01
     上海市     总资产中位数        千万元 2.731849e+02
     四川省      总资产合计         万元 1.666095e+07
     四川省   总资产金额最大值         万元 2.410267e+06
     四川省     总资产中位数         万元 5.845529e+05
     浙江省      总资产合计        十万元 4.016448e+06
     浙江省   总资产金额中位数          元 2.978942e+09
     山东省      总资产合计          元 5.441097e+11
     山东省    总资产金额均值         万元 1.327097e+06
     山东省     总资产最大值        百万元 2.008431e+05
     山东省     总资产最小值        千万元 7.840258e+01
     山东省   总资产金额中位数        百万元 4.959696e+03

```

### 35. assistant · `+135.0s`（距上一条 +11.0s）

<details><summary>思考</summary>

```markdown
This validates all sums match including NaN ignored:

- Guangdong total profit 1.169045e10 exactly our sum. max profit 6.871671e5万元=6.871671e9 exactly our max. Great.
- Jiangsu total profit 1.787629e6万元=1.787629e10 exactly.
- Shanghai 7.810353e9.
- Sichuan: no total profit aggregate listed, but max 5.52039e5万元=5.52039e9 exact our max. Mean 1.088242e9 *19 =2.06766e10 exact.
- Zhejiang total 3.225811e10.
- Shandong total 5.831055e10, max 1.98385e10.

Liabilities all match:
- Guangdong 7.134052e4百万元=7.134052e10 exact.
- Jiangsu 1.112968e4千万元=1.112968e11 exact.
- Shanghai 1.155893e5百万元=1.155893e11 exact.
- Sichuan 6.543954e6万元=6.543954e10 exact.
- Zhejiang 1.823094e4千万元=1.823094e11 exact.
- Shandong 2.433673e7万元=2.433673e11 exact.

Subsidies:
- Guangdong 4.80489e2百万元=4.80489e8 exact our sum.
- Jiangsu 6.975426e4万元=6.975426e8 exact.
- Shanghai 1.763041e4十万元=1.763041e9 exact.
- Sichuan 5.263001e4万元=5.263001e8 exact.
- Zhejiang 1.535191e3百万元=1.535191e9 exact.
- Shandong 1.600157e4十万元=1.600157e9 exact.

So regional aggregates confirm our sums and NaN handling (Shandong and Guangdong sums match ignoring NaN). Excellent. Thus raw calculation is right.

Now exact normalized scores. Need decide min-max normalization and handling of max/min. Straight.

But need think about whether "only provinces with total enterprises>=15 are included" means total enterprises possibly count all companies from profile including no operation data. But all six full data. Fine.

Let's compute exact scores with both possible orientations? Normalization: "each dimension min-max normalized to 0–100". For profit diversification higher = better. Financial safety cushion higher = better. Policy buffer higher = better. Yes. Weighted sum.

Let's calculate precisely using Python. Ensure min/max over 6 provinces. Output lowest score to 2 decimals.

But there may be nuance: Financial Safety Cushion formula total operating profit / total liabilities. Policy Buffer total operating profit / (total government subsidies +1). Note +1 possibly in units of 元 making negligible. In our computation, +1 negligible, but as specified. The expected answer likely uses exactly +1. Compute.

Let's run final script, also print scores. Use pandas. Ensure NaN subsidy -> 0 (fillna) since sum ignoring. Or groupby sum default skip. We'll fill 0. Also consider total enterprises >=15 from profile. Use merge.

Potential alternate interpretation: total government subsidies could use "政府补助资金" only, ignoring other aliases. But that would cover 75 companies only, clearly not. Aliases represent same metric.

Potential alternate: largest enterprise operating profit means maximum absolute operating profit? No, largest = max. If all positive in six, okay. Check min in six maybe negative, max positive. fine.

Let's compute exact.
```

</details>

**`pwsh`**

```powershell
python -c "
import pandas as pd, numpy as np
p=pd.read_csv('database/enterprise/company_profile.csv', usecols=['year','bmCode','industry','province'])
chem=p[(p.year==2022)&(p.industry=='化学原料和化学制品制造业')].copy()
codes=set(chem.bmCode)
df=pd.read_csv('database/enterprise/company_operation_status.csv', usecols=['year','bmCode','targetName','targetUnit','value'])
d=df[(df.year==2022)&(df.bmCode.isin(codes))].copy()
sets={
 'profit':['营业利润','营业利润总额','营业利润金额','经营利润金额'],
 'liab':['总负债','负债合计','负债总额','负债总额度','总负债金额'],
 'sub':['政府补助资金','政府补贴','政府奖励或补贴','政府奖励资金或补贴'],
}
fac={'元':1.0,'十万元':1e5,'百万元':1e6,'千万元':1e7,'万元':1e4}
out={}
for k,names in sets.items():
    x=d[d.targetName.isin(names)][['bmCode','targetUnit','value']].copy()
    x['v']=x.value.astype(float)*x.targetUnit.map(fac)
    out[k]=x[['bmCode','v']].rename(columns={'v':k})
m=out['profit'].merge(out['liab'],on='bmCode').merge(out['sub'],on='bmCode',how='left')
m['sub']=m['sub'].fillna(0.0)
m=m.merge(chem[['bmCode','province']],on='bmCode',how='left')
g=m.groupby('province').agg(n=('bmCode','size'), total_profit=('profit','sum'), max_profit=('profit','max'), total_liab=('liab','sum'), total_sub=('sub','sum'))
counts=chem.groupby('province').size()
g['total_enterprises']=counts
g=g[g.total_enterprises>=15].copy()
print(g.to_string())
g['d1']=1-g.max_profit/g.total_profit
g['d2']=g.total_profit/g.total_liab
g['d3']=g.total_profit/(g.total_sub+1)
for c in ['d1','d2','d3']:
    lo=g[c].min(); hi=g[c].max()
    g[c+'_score']=(g[c]-lo)/(hi-lo)*100
g['score']=0.30*g.d1_score+0.35*g.d2_score+0.35*g.d3_score
print('\n--- raw and normalized ---')
print(g[['n','d1','d2','d3','d1_score','d2_score','d3_score','score']].sort_values('score').to_string(float_format=lambda x: f'{x:.10f}'))
print('\nLOWEST',g.score.idxmin(),round(g.score.min(),2),g.score.min())
"
```

### 36. tool · `+140.0s`（距上一条 +5.0s）

**↳ `pwsh` 返回**

```text
           n  total_profit    max_profit    total_liab     total_sub  total_enterprises
province                                                                               
上海市       24  7.810353e+09  2.684278e+09  1.155893e+11  1.763041e+09                 24
四川省       19  2.067661e+10  5.520390e+09  6.543954e+10  5.263001e+08                 19
山东省       41  5.831055e+10  1.983850e+10  2.433673e+11  1.600157e+09                 41
广东省       41  1.169045e+10  6.871671e+09  7.134052e+10  4.804890e+08                 41
江苏省       55  1.787629e+10  2.212136e+09  1.112968e+11  6.975426e+08                 55
浙江省       47  3.225811e+10  6.411197e+09  1.823094e+11  1.535191e+09                 47

--- raw and normalized ---
           n           d1           d2            d3       d1_score       d2_score       d3_score         score
province                                                                                                       
上海市       24 0.6563179557 0.0675698896  4.4300469436  52.6058327465   0.0000000000   0.0000000000 15.7817498240
广东省       41 0.4121978243 0.1638682808 24.3303150819   0.0000000000  38.7682281103  57.0916974740 33.5509739545
浙江省       47 0.8012531984 0.1769415612 21.0124365938  83.8381571406  44.0313265575  47.5730661882 57.2129846032
江苏省       55 0.8762530795 0.1606182175 25.6275209412 100.0000000000  37.4598033586  60.8132395138 64.3955650053
山东省       41 0.6597785118 0.2395990111 36.4405175721  53.3515534375  69.2562371955  91.8345467720 72.3872404199
四川省       19 0.7330127691 0.3159650212 39.2867231659  69.1329192206 100.0000000000 100.0000000000 90.7398757662

LOWEST 上海市 15.78 15.781749823951902

```

### 37. assistant · `+143.0s`（距上一条 +3.0s）

<details><summary>思考</summary>

```markdown
Answer 15.78. Need ensure no hidden traps about industry classification mapping and whether province counts threshold. Could be "chemical raw materials and chemical products manufacturing" might include secondIndustry? Let's inspect profile industries. The industry column has chemical raw materials exactly. Good.

Need consider whether we should include 2022 data from company_operation_yearly_status rather than operation_status. Our sums match regional aggregates exactly, so operation_status is canonical. Good.

Let's think about possible issue with "largest enterprise operating profit / total operating profit" if total operating profit includes negative values. Six all positive. fine.

Could there be multiple rows per company in company_operation_status for same metric due to duplicates? We found exactly one alias each. Good.

Could "total enterprises>=15" count all enterprise records including foreign? For six unaffected.

Thus final numeric 15.78.

But let's thoroughly ensure normalization order and min/max are over 6 provinces. If min-max over all 32 provinces with data but then filter? The task says only provinces with total enterprises>=15 are included, implies filter first then normalize. We did.

Let's consider if score perhaps uses 0-1 normalized then weighted, still rank and values scaled? Answer 15.78 as 0-100.

Need output exact decimal places 2. Final only numeric.

Let's maybe double-check by alternate computation from regional aggregates for six to ensure no unit mistakes. Already validated.

Need final "15.78".
```

</details>

15.78
