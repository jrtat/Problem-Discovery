# 轨迹：task_015_comprehensive_decision_hard_hard009

- 来源：`logs/task_015_comprehensive_decision_hard_hard009.json`
- 题目 id：`task_015_comprehensive_decision_hard_hard009`（comprehensive_decision，hard）
- 模型：`deepseek-v4.1-flash-1017`（provider：`qwen-tokenplan`，patch：`qwen.patch.yml`）
- 结果：**答错**，判定路径 `json`
- 轮数 17，总耗时 144.7s（工具 63.1s，模型 81.6s）
- 模型答案：`2`
- 金标：`9`

## 题面

In 2022, an investment manager at a merger and acquisition fund was seeking "high R&D, low valuation" M&A targets in the textile, footwear and apparel industry, but the scope was limited to provinces covered by textile, footwear and apparel industry-related policies. The prerequisite for screening valid enterprises is: net profit amount strictly greater than zero, and both R&D investment ratio and company market cap fields have data records. On this basis, first use all valid enterprises in the industry as the benchmark population to calculate the median R&D investment ratio and the median P/E ratio respectively; then from the subset of valid enterprises located in policy-covered provinces, filter enterprises whose R&D investment ratio is higher than the industry median and whose P/E ratio is lower than the industry median. How many enterprises satisfy the above dual screening conditions? (P/E ratio = company market cap (100 million yuan) ÷ net profit amount (100 million yuan))

Output guidelines:
The answer should be an integer. Output only the number, without units or text. If relevant data cannot be found, please answer "No relevant data found"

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

In 2022, an investment manager at a merger and acquisition fund was seeking "high R&D, low valuation" M&A targets in the textile, footwear and apparel industry, but the scope was limited to provinces covered by textile, footwear and apparel industry-related policies. The prerequisite for screening valid enterprises is: net profit amount strictly greater than zero, and both R&D investment ratio and company market cap fields have data records. On this basis, first use all valid enterprises in the industry as the benchmark population to calculate the median R&D investment ratio and the median P/E ratio respectively; then from the subset of valid enterprises located in policy-covered provinces, filter enterprises whose R&D investment ratio is higher than the industry median and whose P/E ratio is lower than the industry median. How many enterprises satisfy the above dual screening conditions? (P/E ratio = company market cap (100 million yuan) ÷ net profit amount (100 million yuan))

Output guidelines:
The answer should be an integer. Output only the number, without units or text. If relevant data cannot be found, please answer "No relevant data found"

Only use files under `./database/`.

### 3. user · `+0.0s`（距上一条 +0.0s）

<system-reminder>
The following information describes your current session:

Current working directory: "D:\\DSH\\final_task_find_problem\\case7\\tmp\\task_015_comprehensive_decision_hard_hard009".

Current DSH file policy: workspace-write. Any available operation enforced by the DSH file sandbox may modify files under the session workspace: "D:\\DSH\\final_task_find_problem\\case7\\tmp\\task_015_comprehensive_decision_hard_hard009". Some platform temporary areas may also be writable.

Approval prompts are enabled in this session: operations that require approval may ask through the configured answerers; without an available answerer, the request fails closed.
</system-reminder>

### 4. assistant · `+2.0s`（距上一条 +2.0s）

I'll start by exploring the database directory.

**`glob`**

```text
database/**/*
```

**`pwsh`**

```powershell
Get-ChildItem -Recurse -File .\database | Select-Object FullName, Length
```

### 5. tool · `+2.0s`（距上一条 +0.0s）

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

### 6. tool · `+4.0s`（距上一条 +2.0s）

**↳ `pwsh` 返回**

```text

FullName                                                                                                               
--------                                                                                                               
D:\DSH\final_task_find_problem\case7\tmp\task_015_comprehensive_decision_hard_hard009\database\bilingual_translation...
D:\DSH\final_task_find_problem\case7\tmp\task_015_comprehensive_decision_hard_hard009\database\internal_metrics.csv    
D:\DSH\final_task_find_problem\case7\tmp\task_015_comprehensive_decision_hard_hard009\database\enterprise\company_co...
D:\DSH\final_task_find_problem\case7\tmp\task_015_comprehensive_decision_hard_hard009\database\enterprise\company_op...
D:\DSH\final_task_find_problem\case7\tmp\task_015_comprehensive_decision_hard_hard009\database\enterprise\company_op...
D:\DSH\final_task_find_problem\case7\tmp\task_015_comprehensive_decision_hard_hard009\database\enterprise\company_op...
D:\DSH\final_task_find_problem\case7\tmp\task_015_comprehensive_decision_hard_hard009\database\enterprise\company_pr...
D:\DSH\final_task_find_problem\case7\tmp\task_015_comprehensive_decision_hard_hard009\database\enterprise\company_pr...
D:\DSH\final_task_find_problem\case7\tmp\task_015_comprehensive_decision_hard_hard009\database\enterprise\company_pr...
D:\DSH\final_task_find_problem\case7\tmp\task_015_comprehensive_decision_hard_hard009\database\enterprise\company_pr...
D:\DSH\final_task_find_problem\case7\tmp\task_015_comprehensive_decision_hard_hard009\database\enterprise\company_pr...
D:\DSH\final_task_find_problem\case7\tmp\task_015_comprehensive_decision_hard_hard009\database\industry\national_ind...
D:\DSH\final_task_find_problem\case7\tmp\task_015_comprehensive_decision_hard_hard009\database\industry\national_ind...
D:\DSH\final_task_find_problem\case7\tmp\task_015_comprehensive_decision_hard_hard009\database\industry\national_ind...
D:\DSH\final_task_find_problem\case7\tmp\task_015_comprehensive_decision_hard_hard009\database\industry\regional_ind...
D:\DSH\final_task_find_problem\case7\tmp\task_015_comprehensive_decision_hard_hard009\database\industry\regional_ind...
D:\DSH\final_task_find_problem\case7\tmp\task_015_comprehensive_decision_hard_hard009\database\industry\regional_ind...
D:\DSH\final_task_find_problem\case7\tmp\task_015_comprehensive_decision_hard_hard009\database\policy\policy_release...
D:\DSH\final_task_find_problem\case7\tmp\task_015_comprehensive_decision_hard_hard009\database\policy\policy_resourc...



```

### 7. assistant · `+6.0s`（距上一条 +2.0s）

**`pwsh`**

```powershell
Get-ChildItem -Recurse -File .\database | ForEach-Object { "$($_.FullName) | $($_.Length)" }
```

**`pwsh`**

```powershell
python -c "
import pandas as pd, glob, os
for f in glob.glob('database/**/*.csv', recursive=True):
    df = pd.read_csv(f, nrows=3)
    print('=====', f, os.path.getsize(f))
    print(list(df.columns))
    print(df.head(3).to_string())
"
```

### 8. tool · `+8.0s`（距上一条 +2.0s）

**↳ `pwsh` 返回**

```text
D:\DSH\final_task_find_problem\case7\tmp\task_015_comprehensive_decision_hard_hard009\database\bilingual_translation_english_chinese.json | 19720
D:\DSH\final_task_find_problem\case7\tmp\task_015_comprehensive_decision_hard_hard009\database\internal_metrics.csv | 2238
D:\DSH\final_task_find_problem\case7\tmp\task_015_comprehensive_decision_hard_hard009\database\enterprise\company_core.csv | 27416418
D:\DSH\final_task_find_problem\case7\tmp\task_015_comprehensive_decision_hard_hard009\database\enterprise\company_operation_status.csv | 34717208
D:\DSH\final_task_find_problem\case7\tmp\task_015_comprehensive_decision_hard_hard009\database\enterprise\company_operation_status_detail.csv | 70022647
D:\DSH\final_task_find_problem\case7\tmp\task_015_comprehensive_decision_hard_hard009\database\enterprise\company_operation_yearly_status.csv | 65472033
D:\DSH\final_task_find_problem\case7\tmp\task_015_comprehensive_decision_hard_hard009\database\enterprise\company_profile.csv | 1783742
D:\DSH\final_task_find_problem\case7\tmp\task_015_comprehensive_decision_hard_hard009\database\enterprise\company_profile_as.csv | 242816
D:\DSH\final_task_find_problem\case7\tmp\task_015_comprehensive_decision_hard_hard009\database\enterprise\company_profile_eu.csv | 228500
D:\DSH\final_task_find_problem\case7\tmp\task_015_comprehensive_decision_hard_hard009\database\enterprise\company_profile_na.csv | 152112
D:\DSH\final_task_find_problem\case7\tmp\task_015_comprehensive_decision_hard_hard009\database\enterprise\company_profile_oc.csv | 79246
D:\DSH\final_task_find_problem\case7\tmp\task_015_comprehensive_decision_hard_hard009\database\industry\national_industry_status.csv | 1472926
D:\DSH\final_task_find_problem\case7\tmp\task_015_comprehensive_decision_hard_hard009\database\industry\national_industry_status_detail.csv | 3631383
D:\DSH\final_task_find_problem\case7\tmp\task_015_comprehensive_decision_hard_hard009\database\industry\national_industry_yearly_status.csv | 55980
D:\DSH\final_task_find_problem\case7\tmp\task_015_comprehensive_decision_hard_hard009\database\industry\regional_industry_status.csv | 22504920
D:\DSH\final_task_find_problem\case7\tmp\task_015_comprehensive_decision_hard_hard009\database\industry\regional_industry_status_detail.csv | 287796
D:\DSH\final_task_find_problem\case7\tmp\task_015_comprehensive_decision_hard_hard009\database\industry\regional_industry_yearly_status.csv | 289546
D:\DSH\final_task_find_problem\case7\tmp\task_015_comprehensive_decision_hard_hard009\database\policy\policy_release_status.csv | 1109101
D:\DSH\final_task_find_problem\case7\tmp\task_015_comprehensive_decision_hard_hard009\database\policy\policy_resource.csv | 20833614

```

### 9. tool · `+11.0s`（距上一条 +3.0s）

**↳ `pwsh` 返回**

```text
�主要社会力量作用。各级科学技术协会要履行全民科学素质行动牵头职责，强化科普工作职能，加强国际科技人文交流，提供科普决策咨询服务。有关群团组织和社会组织要根据工作对象特点，在各自领域开展科普宣传教育。</p>\n<p>（七）各类学校和科研机构要强化科普工作责任意识。发挥学校和科研机构科教资源丰富、科研设施完善的优势，加大科普资源供给。学校要加强科学教育，不断提升师生科学素质，积极组织并支持师生开展丰富多彩的科普活动。科研机构要加强科普与科研结合，为开展科普提供必要的支持和保障。</p>\n<p>（八）企业要履行科普社会责任。企业要积极开展科普活动，加大科普投入，促进科普工作与科技研发、产品推广、创新创业、技能培训等有机结合，提高员工科学素质，把科普作为履行社会责任的重要内容。</p>\n<p>（九）各类媒体要发挥传播渠道重要作用。广播、电视、报刊、网络等各类媒体要加大科技宣传力度，主流媒体要发挥示范引领作用，增加科普内容。各类新兴媒体要强化责任意识，加强对科普作品等传播内容的科学性审核。</p>\n<p>（十）广大科技工作者要增强科普责任感和使命感。发挥自身优势和专长，积极参与和支持科普事业，自觉承担科普责任。注重提升科普能力，运用公众易于理解、接受和参与的方式开展科普。积极弘扬科学家精神，恪守科学道德准则，为提高全民科学素质作出表率。鼓励和支持老科技工作者积极参与科普工作。</p>\n<p>（十一）公民要自觉提升科学素质。公民要积极参与科普活动，主动学习、掌握、运用科技知识，自觉抵制伪科学、反科学等不良现象。</p>\n<p>三、加强科普能力建设</p>\n<p>（十二）强化基层科普服务。围绕群众的教育、健康、安全等需求，深入开展科普工作，提升基层科普服务能力。依托城乡社区综合服务设施，积极动员学校、医院、科研院所、企业、社会组织等，广泛开展以科技志愿服务为重要手段的基层科普活动。建立完善跨区域科普合作和共享机制，鼓励有条件的地区开展全领域行动、全地域覆盖、全媒体传播、全民参与共享的全域科普行动。</p>\n<p>（十三）完善科普基础设施布局。加强科普基础设施在城市规划和建设中的宏观布局，促进全国科普基础设施均衡发展。鼓励建设具有地域、产业、学科等特色的科普基地。全面提升科技馆服务能力，推动有条件的地方因地制宜建设科技馆，支持和鼓励多元主体参与科技馆等科普基础设施建设，加强科普基础设施、科普产品及服务规范管理。充分利用公共文化体育设施开展科普宣传和科普活动。发挥重大科技基础设施、综合观测站等在科普中的重要作用。充分利用信息技术，深入推进科普信息化发展，大力发展线上科普。</p>\n<p>（十四）加强科普作品创作。以满足公众需求为导向，持续提升科普作品原创能力。依托现有科研、教育、文化等力量，实施科普精品工程，聚焦&ldquo;四个面向&rdquo;创作一批优秀科普作品，培育高水平科普创作中心。鼓励科技工作者与文学、艺术、教育、传媒工作者等加强交流，多形式开展科普创作。运用新技术手段，丰富科普作品形态。支持科普展品研发和科幻作品创作。加大对优秀科普作品的推广力度。</p>\n<p>（十五）提升科普活动效益。发挥重大科技活动示范引领作用，展示国家科技创新成就，举办科普惠民活动，充分展现科技创新对推动经济社会高质量发展和满足人民群众美好生活需要的支撑作用。面向群众实际需求和经济社会发展典型问题，积极开展针对性强的高质量公益科普。</p>\n<p>（十六）壮大科普人才队伍。培育一支专兼结合、素质优良、覆盖广泛的科普工作队伍。优化科普人才发展政策环境，畅通科普工作者职业发展通道，增强职业认同。合理制定专职科普工作者职称评聘标准。广泛开展科普能力培训，依托高等学校、科研院所、科普场馆等加强对科普专业人才的培养和使用，推进科普智库建设。加强科普志愿服务组织和队伍建设。</p>\n<p>（十七）推动科普产业发展。培育壮大科普产业，促进科普与文化、旅游、体育等产业融合发展。推动科普公共服务市场化改革，引入竞争机制，鼓励兴办科普企业，加大优质科普产品和服务供给。鼓励科技领军企业加大科普投入，促进科技研发、市场推广与科普有机结合。加强科普成果知识产权保护。</p>\n<p>（十八）加强科普交流合作。健全国际科普交流机制，拓宽科技人文交流渠道，实施国际科学传播行动。引进国外优秀科普成果。积极加入或牵头创建国际科普组织，开展青少年国际科普交流，策划组织国际科普活动，加强重点领域科普交流，增强国际合作共识。打造区域科普合作平台，推动优质资源共建共享。</p>\n<p>四、促进科普与科技创新协同发展</p>\n<p>（十九）发挥科技创新对科普工作的引领作用。大力推进科技资源科普化，加大具备条件的科技基础设施和科技创新基地向公众开放力度，因地制宜开展科普活动。组织实施各级各类科技计划（专项、基金）要合理设置科普工作任务，充分发挥社会效益。注重宣传国家科技发展重点方向和科技创新政策，引导社会形成理解和支持科技创新的正确导向，为科学研究和技术应用创造良好氛围。</p>\n<p>（二十）发挥科普对科技成果转化的促进作用。聚焦战略导向基础研究和前沿技术等科技创新重点领域开展针对性科普，在安全保密许可的前提下，及时向公众普及科学新发现和技术创新成果。引导社会正确认识和使用科技成果，让科技成果惠及广大人民群众。鼓励在科普中率先应用新技术，营造新技术应用良好环境。推动建设科技成果转移转化示范区、高新技术产业开发区等，搭建科技成果科普宣介平台，促进科技成果转化。</p>\n<p>五、强化科普在终身学习体系中的作用</p>\n<p>（二十一）强化基础教育和高等教育中的科普。将激发青少年好奇心、想象力，增强科学兴趣和创新意识作为素质教育重要内容，把弘扬科学精神贯穿于教育全过程。建立科学家有效参与基础教育机制，充分利用校外科技资源加强科学教育。加强幼儿园和中小学科学教育师资配备和科学类教材编用，提升教师科学素质。高等学校应设立科技相关通识课程，满足不同专业、不同学习阶段学生需求，鼓励和支持学生开展创新实践活动和科普志愿服务。</p>\n<p>（二十二）强化对领导干部和公务员的科普。在干部教育培训中增加科普内容比重，突出科学精神、科学思想培育，加强前沿科技知识和全球科技发展趋势学习，提高领导干部和公务员科学履职能力。</p>\n<p>（二十三）强化职业学校教育和职业技能培训中的科普。弘扬工匠精神，提升技能素质，培育高技能人才队伍。发挥基层农村专业技术协会、科技志愿服务等农业科技社会化服务体系作用，深入推进科技特派员制度，引导优势科普资源向农村流动，助力乡村振兴。</p>\n<p>（二十四）强化老龄工作中的科普。依托老年大学（学校、学习点）、社区学院（学校、学习点）、养老服务机构等，在老年人群中广泛普及卫生健康、网络通信、智能技术、安全应急等老年人关心、需要又相对缺乏的知识技能，提升老年人信息获取、识别、应用等能力。</p>\n<p>六、营造热爱科学、崇尚创新的社会氛围</p>\n<p>（二十五）加强科普领域舆论引导。坚持正确政治立场，强化科普舆论阵地建设和监管。增强科普领域风险防控意识和国家安全观念，强化行业自律规范。建立科技创新领域舆论引导机制，掌握科技解释权。坚决破除封建迷信思想，打击假借科普名义进行的抹黑诋毁和思想侵蚀活动，整治网络传播中以科普名义欺骗群众、扰乱社会、影响稳定的行为。</p>\n<p>（二十六）大力弘扬科学家精神。继承和发扬老一代科学家优秀品质，加大对优秀科技工作者和创新团队的宣传力度，深入挖掘精神内涵，推出一批内蕴深厚、形式多样的优秀作品，引导广大科技工作者自觉践行科学家精神，引领更多青少年投身科技事业。</p>\n<p>（二十七）加强民族地区、边疆地区、欠发达地区科普工作。推广一批实用科普产品和服务，组织实施科技下乡进村入户等科普活动，引导优质科普资源向民族地区、边疆地区、欠发达地区流动，推动形成崇尚科学的风尚，促进铸牢中华民族共同体意识和巩固拓展脱贫攻坚成果。</p>\n<p>七、加强制度保障</p>\n<p>（二十八）构建多元化投入机制。各级党委和政府要保障对科普工作的投入，将科普经费列入同级财政预算。鼓励通过购买服务、项目补贴、以奖代补等方式支持科普发展。鼓励和引导社会资金通过建设科普场馆、设立科普基金、开展科普活动等形式投入科普事业。依法制定鼓励社会力量兴办科普事业的政策措施。</p>\n<p>（二十九）完善科普奖励激励机制。对在科普工作中作出突出贡献的组织和个人按照国家有关规定给予表彰。完善科普工作者评价体系，在表彰奖励、人才计划实施中予以支持。鼓励相关单位把科普工作成效作为职工职称评聘、业绩考核的参考。合理核定科普场馆绩效工资总量，对工作成效明显的适当核增绩效工资总量。</p>\n<p>（三十）强化工作保障和监督评估。完善科普法律法规体系，推动修订《中华人民共和国科学技术普及法》，健全相关配套政策，加强政策衔接。开展科普理论和实践研究，加强科普调查统计等基础工作。加强科普规范化建设，完善科普工作标准和评估评价体系，适时开展科普督促检查。合理设置科普工作在文明城市、卫生城镇、园林城市、环保模范城市、生态文明示范区等评选体系中的比重。</p>                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  科学技术普及（以下简称科普）是国家和社会普及科学技术知识、弘扬科学精神、传播科学思想、倡导科学方法的活动，是实现创新发展的重要基础性工作。党的十八大以来，我国科普事业蓬勃发展，公民科学素质快速提高，同时还存在对科普工作重要性认识不到位、落实科学普及与科技创新同等重要的制度安排尚不完善、高质量科普产品和服务供给不足、网络伪科普流传等问题。面对新时代新要求，为进一步加强科普工作，现提出如下意见。\n\n一、总体要求\n\n（一）指导思想。以习近平新时代中国特色社会主义思想为指导，坚持把科学普及放在与科技创新同等重要的位置，强化全社会科普责任，提升科普能力和全民科学素质，推动科普全面融入经济、政治、文化、社会、生态文明建设，构建社会化协同、数字化传播、规范化建设、国际化合作的新时代科普生态，服务人的全面发展、服务创新发展、服务国家治理体系和治理能力现代化、服务推动构建人类命运共同体，为实现高水平科技自立自强、建设世界科技强国奠定坚实基础。\n\n（二）工作要求。坚持党的领导，把党的领导贯彻到科普工作全过程，突出科普工作政治属性，强化价值引领，践行社会主义核心价值观，大力弘扬科学精神和科学家精神。坚持服务大局，聚焦“四个面向”和高水平科技自立自强，全面提高全民科学素质，厚植创新沃土，以科普高质量发展更好服务党和国家中心工作。坚持统筹协同，树立大科普理念，推动科普工作融入经济社会发展各领域各环节，加强协同联动和资源共享，构建政府、社会、市场等协同推进的社会化科普发展格局。坚持开放合作，推动更大范围、更高水平、更加紧密的科普国际交流，共筑对话平台，增进开放互信、合作共享、文明互鉴，推进全球可持续发展，推动构建人类命运共同体。\n\n（三）发展目标。到2025年，科普服务创新发展的作用显著提升，科学普及与科技创新同等重要的制度安排基本形成，科普工作和科学素质建设体系优化完善，全社会共同参与的大科普格局加快形成，科普公共服务覆盖率和科研人员科普参与率显著提高，公民具备科学素质比例超过15%，全社会热爱科学、崇尚创新的氛围更加浓厚。到2035年，公民具备科学素质比例达到25%，科普服务高质量发展能效显著，科学文化软实力显著增强，为世界科技强国建设提供有力支撑。\n\n二、强化全社会科普责任\n\n（四）各级党委和政府要履行科普工作领导责任。落实科普相关法律法规，把科普工作纳入国民经济和社会发展规划、列入重要议事日程，与科技创新协同部署推进。统筹日常科普和应急科普，深入实施全民科学素质行动，为全社会开展科普工作创造良好环境和条件。\n\n（五）各行业主管部门要履行科普行政管理责任。各级科学技术行政部门要强化统筹协调，切实发挥科普工作联席会议机制作用，加强科普工作规划，强化督促检查，加强科普能力建设，按有关规定开展科普表彰奖励。各级各有关部门要加强行业领域科普工作的组织协调、服务引导、公共应急、监督考评等。\n\n（六）各级科学技术协会要发挥科普工作主要社会力量作用。各级科学技术协会要履行全民科学素质行动牵头职责，强化科普工作职能，加强国际科技人文交流，提供科普决策咨询服务。有关群团组织和社会组织要根据工作对象特点，在各自领域开展科普宣传教育。\n\n（七）各类学校和科研机构要强化科普工作责任意识。发挥学校和科研机构科教资源丰富、科研设施完善的优势，加大科普资源供给。学校要加强科学教育，不断提升师生科学素质，积极组织并支持师生开展丰富多彩的科普活动。科研机构要加强科普与科研结合，为开展科普提供必要的支持和保障。\n\n（八）企业要履行科普社会责任。企业要积极开展科普活动，加大科普投入，促进科普工作与科技研发、产品推广、创新创业、技能培训等有机结合，提高员工科学素质，把科普作为履行社会责任的重要内容。\n\n（九）各类媒体要发挥传播渠道重要作用。广播、电视、报刊、网络等各类媒体要加大科技宣传力度，主流媒体要发挥示范引领作用，增加科普内容。各类新兴媒体要强化责任意识，加强对科普作品等传播内容的科学性审核。\n\n（十）广大科技工作者要增强科普责任感和使命感。发挥自身优势和专长，积极参与和支持科普事业，自觉承担科普责任。注重提升科普能力，运用公众易于理解、接受和参与的方式开展科普。积极弘扬科学家精神，恪守科学道德准则，为提高全民科学素质作出表率。鼓励和支持老科技工作者积极参与科普工作。\n\n（十一）公民要自觉提升科学素质。公民要积极参与科普活动，主动学习、掌握、运用科技知识，自觉抵制伪科学、反科学等不良现象。\n\n三、加强科普能力建设\n\n（十二）强化基层科普服务。围绕群众的教育、健康、安全等需求，深入开展科普工作，提升基层科普服务能力。依托城乡社区综合服务设施，积极动员学校、医院、科研院所、企业、社会组织等，广泛开展以科技志愿服务为重要手段的基层科普活动。建立完善跨区域科普合作和共享机制，鼓励有条件的地区开展全领域行动、全地域覆盖、全媒体传播、全民参与共享的全域科普行动。\n\n（十三）完善科普基础设施布局。加强科普基础设施在城市规划和建设中的宏观布局，促进全国科普基础设施均衡发展。鼓励建设具有地域、产业、学科等特色的科普基地。全面提升科技馆服务能力，推动有条件的地方因地制宜建设科技馆，支持和鼓励多元主体参与科技馆等科普基础设施建设，加强科普基础设施、科普产品及服务规范管理。充分利用公共文化体育设施开展科普宣传和科普活动。发挥重大科技基础设施、综合观测站等在科普中的重要作用。充分利用信息技术，深入推进科普信息化发展，大力发展线上科普。\n\n（十四）加强科普作品创作。以满足公众需求为导向，持续提升科普作品原创能力。依托现有科研、教育、文化等力量，实施科普精品工程，聚焦“四个面向”创作一批优秀科普作品，培育高水平科普创作中心。鼓励科技工作者与文学、艺术、教育、传媒工作者等加强交流，多形式开展科普创作。运用新技术手段，丰富科普作品形态。支持科普展品研发和科幻作品创作。加大对优秀科普作品的推广力度。\n\n（十五）提升科普活动效益。发挥重大科技活动示范引领作用，展示国家科技创新成就，举办科普惠民活动，充分展现科技创新对推动经济社会高质量发展和满足人民群众美好生活需要的支撑作用。面向群众实际需求和经济社会发展典型问题，积极开展针对性强的高质量公益科普。\n\n（十六）壮大科普人才队伍。培育一支专兼结合、素质优良、覆盖广泛的科普工作队伍。优化科普人才发展政策环境，畅通科普工作者职业发展通道，增强职业认同。合理制定专职科普工作者职称评聘标准。广泛开展科普能力培训，依托高等学校、科研院所、科普场馆等加强对科普专业人才的培养和使用，推进科普智库建设。加强科普志愿服务组织和队伍建设。\n\n（十七）推动科普产业发展。培育壮大科普产业，促进科普与文化、旅游、体育等产业融合发展。推动科普公共服务市场化改革，引入竞争机制，鼓励兴办科普企业，加大优质科普产品和服务供给。鼓励科技领军企业加大科普投入，促进科技研发、市场推广与科普有机结合。加强科普成果知识产权保护。\n\n（十八）加强科普交流合作。健全国际科普交流机制，拓宽科技人文交流渠道，实施国际科学传播行动。引进国外优秀科普成果。积极加入或牵头创建国际科普组织，开展青少年国际科普交流，策划组织国际科普活动，加强重点领域科普交流，增强国际合作共识。打造区域科普合作平台，推动优质资源共建共享。\n\n四、促进科普与科技创新协同发展\n\n（十九）发挥科技创新对科普工作的引领作用。大力推进科技资源科普化，加大具备条件的科技基础设施和科技创新基地向公众开放力度，因地制宜开展科普活动。组织实施各级各类科技计划（专项、基金）要合理设置科普工作任务，充分发挥社会效益。注重宣传国家科技发展重点方向和科技创新政策，引导社会形成理解和支持科技创新的正确导向，为科学研究和技术应用创造良好氛围。\n\n（二十）发挥科普对科技成果转化的促进作用。聚焦战略导向基础研究和前沿技术等科技创新重点领域开展针对性科普，在安全保密许可的前提下，及时向公众普及科学新发现和技术创新成果。引导社会正确认识和使用科技成果，让科技成果惠及广大人民群众。鼓励在科普中率先应用新技术，营造新技术应用良好环境。推动建设科技成果转移转化示范区、高新技术产业开发区等，搭建科技成果科普宣介平台，促进科技成果转化。\n\n五、强化科普在终身学习体系中的作用\n\n（二十一）强化基础教育和高等教育中的科普。将激发青少年好奇心、想象力，增强科学兴趣和创新意识作为素质教育重要内容，把弘扬科学精神贯穿于教育全过程。建立科学家有效参与基础教育机制，充分利用校外科技资源加强科学教育。加强幼儿园和中小学科学教育师资配备和科学类教材编用，提升教师科学素质。高等学校应设立科技相关通识课程，满足不同专业、不同学习阶段学生需求，鼓励和支持学生开展创新实践活动和科普志愿服务。\n\n（二十二）强化对领导干部和公务员的科普。在干部教育培训中增加科普内容比重，突出科学精神、科学思想培育，加强前沿科技知识和全球科技发展趋势学习，提高领导干部和公务员科学履职能力。\n\n（二十三）强化职业学校教育和职业技能培训中的科普。弘扬工匠精神，提升技能素质，培育高技能人才队伍。发挥基层农村专业技术协会、科技志愿服务等农业科技社会化服务体系作用，深入推进科技特派员制度，引导优势科普资源向农村流动，助力乡村振兴。\n\n（二十四）强化老龄工作中的科普。依托老年大学（学校、学习点）、社区学院（学校、学习点）、养老服务机构等，在老年人群中广泛普及卫生健康、网络通信、智能技术、安全应急等老年人关心、需要又相对缺乏的知识技能，提升老年人信息获取、识别、应用等能力。\n\n六、营造热爱科学、崇尚创新的社会氛围\n\n（二十五）加强科普领域舆论引导。坚持正确政治立场，强化科普舆论阵地建设和监管。增强科普领域风险防控意识和国家安全观念，强化行业自律规范。建立科技创新领域舆论引导机制，掌握科技解释权。坚决破除封建迷信思想，打击假借科普名义进行的抹黑诋毁和思想侵蚀活动，整治网络传播中以科普名义欺骗群众、扰乱社会、影响稳定的行为。\n\n（二十六）大力弘扬科学家精神。继承和发扬老一代科学家优秀品质，加大对优秀科技工作者和创新团队的宣传力度，深入挖掘精神内涵，推出一批内蕴深厚、形式多样的优秀作品，引导广大科技工作者自觉践行科学家精神，引领更多青少年投身科技事业。\n\n（二十七）加强民族地区、边疆地区、欠发达地区科普工作。推广一批实用科普产品和服务，组织实施科技下乡进村入户等科普活动，引导优质科普资源向民族地区、边疆地区、欠发达地区流动，推动形成崇尚科学的风尚，促进铸牢中华民族共同体意识和巩固拓展脱贫攻坚成果。\n\n七、加强制度保障\n\n（二十八）构建多元化投入机制。各级党委和政府要保障对科普工作的投入，将科普经费列入同级财政预算。鼓励通过购买服务、项目补贴、以奖代补等方式支持科普发展。鼓励和引导社会资金通过建设科普场馆、设立科普基金、开展科普活动等形式投入科普事业。依法制定鼓励社会力量兴办科普事业的政策措施。\n\n（二十九）完善科普奖励激励机制。对在科普工作中作出突出贡献的组织和个人按照国家有关规定给予表彰。完善科普工作者评价体系，在表彰奖励、人才计划实施中予以支持。鼓励相关单位把科普工作成效作为职工职称评聘、业绩考核的参考。合理核定科普场馆绩效工资总量，对工作成效明显的适当核增绩效工资总量。\n\n（三十）强化工作保障和监督评估。完善科普法律法规体系，推动修订《中华人民共和国科学技术普及法》，健全相关配套政策，加强政策衔接。开展科普理论和实践研究，加强科普调查统计等基础工作。加强科普规范化建设，完善科普工作标准和评估评价体系，适时开展科普督促检查。合理设置科普工作在文明城市、卫生城镇、园林城市、环保模范城市、生态文明示范区等评选体系中的比重。       科学技术普及（以下简称科普）是国家和社会普及科学技术知识、弘扬科学精神、传播科学思想、倡导科学方法的活动，是实现创新发展的重要基础性工作。党的十八大以来，我国科普事业蓬勃发展，公民科学素质快速提高，同时还存在对科普工作重要性认识不到位、落实科学普及与科技创新同等重要的制度安排尚不完善、高质量科普产品                                                                                                                                                                                                                                                            {}                                      http://www.gov.cn/zhengce/2022-09/04/content_5708260.htm    4/9/2022    4/9/2022                国务院政策      NaN   NaN   NaN                                         中共中央办公厅，国务院办公厅  8/9/2025 21:17:49  12/9/2025 16:11:22         0                                                                                                                                                        （十）广大科技工作者要增强科普责任感和使命感。（十四）加强科普作品创作。（十六）壮大科普人才队伍。（十八）加强科普交流合作。（十五）提升科普活动效益。（十三）完善科普基础设施布局。（十七）推动科普产业发展。（十一）公民要自觉提升科学素质。（六）各级科学技术协会要发挥科普工作主要社会力量作用。（八）企业要履行科普社会责任。（五）各行业主管部门要履行科普行政管理责任。（二）工作要求                                                                                        科学研究和技术服务业
2   3  安徽省人民政府关于印发支持技工强省建设若干政策的通知  <p style="font-weight: 400;">各市、县人民政府，省政府各部门、各直属机构：</p>\n<p style="font-weight: 400;">现将《支持技工强省建设若干政策》印发给你们，请认真贯彻执行。</p>\n<p style="font-weight: 400;">&nbsp;</p>\n<p style="font-weight: 400;">&nbsp;</p>\n<p style="font-weight: 400;">安徽省人民政府</p>\n<p style="font-weight: 400;">2022年8月29日</p>\n<p style="font-weight: 400;">&nbsp;</p>\n<p style="font-weight: 400;"><strong>&nbsp;</strong></p>\n<p style="font-weight: 400;">支持技工强省建设若干政策</p>\n<p style="font-weight: 400;">&nbsp;</p>\n<p style="font-weight: 400;">为巩固技工大省建设成果，推进落实省第十一次党代会关于&ldquo;深入开展技能安徽行动&rdquo;的决策部署，深化产业工人队伍建设改革，充分发挥技工强省对我省三次产业高质量协同发展的支撑作用，促进劳动者高质量就业，实施以下政策。</p>\n<p style="font-weight: 400;">一、做大做强做精职业技能培训</p>\n<p style="font-weight: 400;">聚焦新一代信息技术、人工智能、高端装备制造等十大新兴产业，依托企业、职业学校（含技工院校，下同）和职业培训机构等，精准开展岗位技能培训，按规定给予培训补贴。（责任单位：省人力资源社会保障厅，配合单位：省教育厅、省财政厅）面向农民工、高校毕业生、下岗失业人员、退役军人、脱贫劳动力（含防返贫监测对象）、退捕渔民、就业援助对象（含残疾人）、未升学的应届初高中毕业生（简称&ldquo;两后生&rdquo;）等开展政府补贴性就业技能培训，按规定给予培训补贴，并给予脱贫劳动力（含防返贫监测对象）、退捕渔民、退役军人、就业援助对象（含残疾人）、&ldquo;两后生&rdquo;培训期间生活补助。（责任单位：省人力资源社会保障厅，配合单位：省退役军人厅、省乡村振兴局、省残联、省财政厅等）深入实施&ldquo;新徽菜&bull;名徽厨&rdquo;行动。（责任单位：省人力资源社会保障厅）依托皖事通、安徽职业培训在线学习平台，健全劳动者终身职业技能培训制度和&ldquo;互联网+&rdquo;职业培训新模式。（责任单位：省人力资源社会保障厅）依法支持和规范职业培训市场发展，对职业技能培训机构采取购买服务、政府补贴、基金奖励、捐资激励等措施予以扶持。（责任单位：省人力资源社会保障厅，配合单位：各市、县人民政府）建立职业培训师资库，推进职业培训师资共享。（责任单位：省人力资源社会保障厅）鼓励公办职业学校开展社会化职业技能培训和评价，培训、评价收费按照经营性收费管理，相关收支纳入部门预算管理。（责任单位：省财政厅，配合单位：省发展改革委、省人力资源社会保障厅、省教育厅）到2025年底，全省技能人才总量达到700万人，其中高技能人才达到210万人。（责任单位：省人力资源社会保障厅）</p>\n<p style="font-weight: 400;">二、推动现代职业教育高质量发展</p>\n<p style="font-weight: 400;">落实职业学校布局结构调整规划，优化布局结构，鼓励产业和人口集中度高的市、县利用财政资金或地方政府专项债券等新建、改建、扩建职教园区或职业学校，改善办学条件。（责任单位：省教育厅，配合单位：各市、县人民政府）有序引导企业特别是十大新兴产业上市企业举办或参与举办职业学校，按规定落实财税优惠政策，并通过政府购买紧缺技能人才培养服务方式予以支持。（责任单位：省教育厅，配合单位：省人力资源社会保障厅、省财政厅、省税务局）企业投资举办职业学校的建设用地，按科教用地管理；利用存量房产、土地资源发展国家支持的教育事业的，可享受5年内不改变用地主体和规划条件的过渡期支持政策。（责任单位：省自然资源厅，配合单位：省发展改革委、省教育厅、省人力资源社会保障厅）完善职业学校收费政策，政府举办的职业学校收费按照行政事业性收费管理，国有企业举办的职业学校收费参照非营利性民办职业学校收费管理，营利性民办职业学校收费实行市场调节价，建立健全收费标准动态调整机制。（责任单位：省发展改革委，配合单位：省财政厅、省教育厅、省人力资源社会保障厅）坚持产教融合、校企合作，重点建设新一代信息技术、人工智能、高端装备制造等十大新兴产业相关专业。（责任单位：省教育厅，配合单位：省人力资源社会保障厅）探索建立基于专业大类的差异化生均拨款制度。（责任单位：省财政厅，配合单位：省教育厅、省人力资源社会保障厅）大力发展技工教育，建设一批高水平技师学院、优质技工学校和工学一体的高水平专业（群），提升技工教育内涵和质量，发挥技工院校在技工培养、职业培训方面的主阵地作用。（责任单位：省人力资源社会保障厅，配合单位：省财政厅）大力实施&ldquo;雨露计划&rdquo;职业教育补助，提高新成长劳动力就业创业能力。（责任单位：省乡村振兴局，配合单位：省教育厅、省人力资源社会保障厅）鼓励和支持普通中小学增加职业教育相关教学内容，进行职业启蒙、职业认知、职业体验，开展劳动教育。（责任单位：省教育厅）</p>\n<p style="font-weight: 400;">三、实施技能人才强企行动</p>\n<p style="font-weight: 400;">重点围绕十大新兴产业，实施技师研修培训计划，鼓励企业在岗职工参加技能研修培训，按照技师3500元/人、高级技师5000元/人的标准，给予个人技能提升补贴。到2025年底，新增技师、高级技师5万名以上。（责任单位：省人力资源社会保障厅，配合单位：省财政厅）深入推行中国特色学徒制，通过校企合作、工学结合等，大力培养符合企业岗位需求的中、高级技工等技术技能人才。（责任单位：省人力资源社会保障厅，配合单位：省教育厅）健全产教融合、校企合作机制，扎实开展产教融合型城市、产教融合型企业培育工作，落实产教融合型企业&ldquo;金融+财政+土地+信用&rdquo;组合式激励和相关税收政策。（责任单位：省发展改革委，配合单位：省教育厅、省财政厅、省人力资源社会保障厅、省自然资源厅、省税务局、省地方金融监管局等）鼓励企业加大职工教育投入，按规定落实职工教育经费税前扣除政策，重点保障一线技能岗位职工培训、技术技能比武和技能大师（劳模工匠创新）工作室建设。（责任单位：省税务局）支持上市公司、龙头企业和大型骨干企业等有条件的企业建设职工培训中心，面向本企业、本行业以及产业链企业开展职工技能培训，按规定给予培训补贴，并对符合条件的企业购买用于培训的相关设备按规定落实税收支持政策。（责任单位：省人力资源社会保障厅，配合单位：省财政厅、省税务局）</p>\n<p style="font-weight: 400;">四、优化技能人才评价格局</p>\n<p style="font-weight: 400;">实施技能评价提质扩面行动，扩大用人单位自主评价权，力争到2025年底全省以技能岗位为主的国有大中型企业、百强民营企业实现技能评价全覆盖，培育选树100家左右评价工作走在前列的规范企业。（责任单位：省人力资源社会保障厅）鼓励企业、院校、行业（职业）协会等开发或参与开发国家职业技能标准、行业评价规范、专项职业能力考核规范和国家级、省级评价题库，通过购买服务方式予以支持。（责任单位：省人力资源社会保障厅，配合单位：省教育厅、省财政厅）统筹推进各类职业技能评价机构发展，加强评价人员专业能力建设，加快培育一批省级行业（职业）协会等第三方社会评价组织，支持组建评价机构联盟或行业协会，强化行业自律和社会监督，推动评价服务业做强做优。（责任单位：省人力资源社会保障厅，配合单位：省教育厅）完善全省技能人才信息服务平台，建立技能人才评价档案，建立评价质量全过程追溯机制。强化评价质量监管和过程督导，加强技能人才管理服务队伍能力建设，建立评价机构及评价人员市场退出机制。（责任单位：省人力资源社会保障厅）</p>\n<p style="font-weight: 400;">五、强化技能竞赛引领作用</p>\n<p style="font-weight: 400;">构建科学化、专业化、市场化的职业技能竞赛体系，完善竞赛管理办法和经费保障机制，每两年举办一届全省性综合职业技能大赛，每年支持举办若干项行业技能竞赛、专项技能竞赛和企业职工劳动竞赛，并给予办赛经费补助，每两年通过竞赛选拔300名左右安徽省技术能手。（责任单位：省人力资源社会保障厅，配合单位：省总工会、省财政厅）积极参与世界技能大赛、中华人民共和国职业技能大赛，依托省级选拔赛的承赛单位或参赛单位设立省级集训基地，开展参赛选手集训，按规定给予集训补助，提高我省竞赛水平。（责任单位：省人力资源社会保障厅，配合单位：省财政厅）完善职业技能竞赛激励政策，对参加世界技能大赛获得金、银、铜牌和优胜奖的选手，分别给予50万元、30万元、15万元、10万元奖励；对参加中华人民共和国职业技能大赛获得金、银、铜牌和优胜奖的选手，分别给予5万元、4万元、3万元、1万元奖励；对参加国家部委举办的全国行业或专项职业技能竞赛获得金牌或第1名的选手，给予3万元奖励；给予上述获奖选手的专家团队对应奖励。（责任单位：省人力资源社会保障厅，配合单位：省财政厅）对为我省选手参加世界技能大赛、中华人民共和国职业技能大赛、世界职业院校技能大赛取得佳绩作出贡献的单位，以省人民政府名义予以表扬激励。（责任单位：省人力资源社会保障厅，配合单位：省教育厅）</p>\n<p style="font-weight: 400;">六、提高技术工人待遇</p>\n<p style="font-weight: 400;">突出&ldquo;高精尖缺&rdquo;导向，大力提高高技能领军人才各项待遇，探索实行高技能领军人才在工会等群团组织中挂职和兼职。（责任单位：省人力资源社会保障厅，配合单位：省总工会、团省委、省妇联等）鼓励企业参照《技能人才薪酬分配指引》，建立多层级的技能人才职业发展通道，建立健全体现技能价值激励导向的工资分配制度。鼓励有条件的市、县为取得高级工、技师、高级技师职业资格或技能等级的企业高技能人才，发放一定的岗位补助或其他补助。（责任单位：省人力资源社会保障厅，配合单位：各市、县人民政府）完善高技能人才评选表彰制度，每两年评选100名安徽省技能大奖获得者、50名&ldquo;江淮杰出工匠&rdquo;，颁发荣誉证书，分别给予每人5万元、20万元奖励。分别给予全国技术能手、中华技能大奖获得者2万元、10万元追加奖励。（责任单位：省人力资源社会保障厅，配合单位：省财政厅）鼓励行业主管部门、群团组织、行业协会、企业及社会各方面力量，以多种方式对技能人才进行奖励，在劳动模范、五一劳动奖章、五四青年奖章、三八红旗手等评选中向技术工人倾斜。（责任单位：省人力资源社会保障厅，配合单位：省总工会、团省委、省妇联等）定期组织企业高技能人才开展疗养休假活动。（责任单位：省人力资源社会保障厅，配合单位：省总工会）</p>\n<p style="font-weight: 400;">七、统筹推进区域技能人才协调发展</p>\n<p style="font-weight: 400;">深化长三角区域技能交流合作，鼓励市、县制定企业急需紧缺高技能人才引进政策，引导外出务工的技能劳动者有序回流，对企业从省外引进高级工、技师、高级技师给予适当的引才补助。（责任单位：省人力资源社会保障厅，配合单位：各市、县人民政府）探索与沪苏浙联合举办区域职业技能竞赛，健全技能人才评价和竞赛标准、资源共建共享机制，推动评价信息互通。（责任单位：省人力资源社会保障厅）推动皖北地区&ldquo;四化同步&rdquo;发展，省级技工强省建设项目对大别山等革命老区、皖北地区、沿淮行蓄洪区、乡村振兴重点县（区）转移支付补助金额上浮20%。（责任单位：省人力资源社会保障厅，配合单位：省财政厅）</p>\n<p style="font-weight: 400;">八、增强平台载体支撑能力</p>\n<p style="font-weight: 400;">高质量、高标准建设世界技能大赛中国集训基地，对国家首次认定的主集训基地给予500万元补助，对再次被认定的主集训基地给予300万元补助，对国家认定的每届世界技能大赛副集训基地给予200万元补助。（责任单位：省人力资源社会保障厅，配合单位：省财政厅）到2025年底，建设20个省级高技能人才培训竞赛基地、160个省级技能大师工作室、300个省级劳模工匠创新工作室，分别给予200万元、20万元和5万元建设补助。（责任单位：省人力资源社会保障厅，配合单位：省财政厅、省总工会）鼓励有条件的市、县利用财政资金、政府专项债券等建设共建共享型公共实训基地、产教融合实训基地、乡村创业致富带头人实训基地、农村劳动力就业创业实训基地等，依托高水平技师学院和职业学校建设5个示范性公共实训基地。（责任单位：省发展改革委，配合单位：省教育厅、省人力资源社会保障厅、省乡村振兴局，各市、县人民政府）加大金融信贷支持力度，对高技能人才培养平台载体建设项目，按相关规定享受政策性贷款。（责任单位：省发展改革委，配合单位：省地方金融监管局）</p>\n<p style="font-weight: 400;">九、深化技能人才体制机制改革</p>\n<p style="font-weight: 400;">扩大职业学校办学自主权，支持有条件的地方整合资源组建职业（或技工）教育集团，支持职业学校合作引进优质企业资源，可按规定统筹使用学校预算收入向企业支付合作费用。（责任单位：省教育厅，配合单位：省人力资源社会保障厅、省财政厅）完善职业教育考试选拔制度，全面采取&ldquo;文化素质+职业技能&rdquo;的评价选拔方式。（责任单位：省教育厅）深化职业学校人事制度改革，对符合条件的企业高技能人才、竞赛优胜选手等，可按规定以直接考察方式公开招聘到与其专业技能或所获技能奖项相关的岗位任教，并按规定破格晋升职称。（责任单位：省人力资源社会保障厅，配合单位：省教育厅）建立符合类型教育、跨界教育特点的绩效工资制度，对承担培训任务较重、年培训量超过学制教育在校生人数、培训收入稳定的公办职业学校可以突破当地公务员津贴补贴平均水平2倍封顶限制，不作为下一年度绩效工资总量的基数。（责任单位：省人力资源社会保障厅，配合单位：省教育厅、省财政厅）有序推进学历证书、职业资格证书、职业技能等级证书衔接互通，建设安徽省&ldquo;学分银行&rdquo;，推动普通教育、职业教育、继续教育学分或课程互认，培养&ldquo;技能+学历&rdquo;的复合型技能人才。（责任单位：省教育厅，配合单位：省人力资源社会保障厅）推行新时代技能人才职业技能等级制度，开展特级技师、首席技师评聘工作，拓宽专业技术人才与高技能人才职业发展贯通通道。（责任单位：省人力资源社会保障厅）</p>\n<p style="font-weight: 400;">十、强化技能人才服务保障</p>\n<p style="font-weight: 400;">完善政府人才公共服务体系，优化技能人才的招聘求职、人事代理、社会保险代理、劳动纠纷调处、档案管理等服务。健全技工&ldquo;蓝卡&rdquo;数据库，实现技能人才实名制管理服务，为引导技能人才合理流动、高效配置，促进产业链、创新链与人才链有效衔接提供数据支撑。鼓励各地制定措施为技能人才提供就业、教育、住房、医疗等公共服务。（责任单位：省人力资源社会保障厅，配合单位：各市、县人民政府）</p>\n<p style="font-weight: 400;">省人力资源社会保障厅牵头会同省财政厅等部门制定具体实施细则和配套政策文件，各地结合实际细化落实举措，进一步明确申报流程、简化申报材料，充分利用信息化手段推动政策落实。</p>\n<p style="font-weight: 400;">本通知自发布之日起施行，有效期至2025年12月31日。《安徽省人民政府关于印发支持技工大省建设若干政策的通知》（皖政〔2017〕54号）同时废止。</p>  各市、县人民政府，省政府各部门、各直属机构：\n\n现将《支持技工强省建设若干政策》印发给你们，请认真贯彻执行。\n\n安徽省人民政府\n\n2022年8月29日\n\n支持技工强省建设若干政策\n\n为巩固技工大省建设成果，推进落实省第十一次党代会关于“深入开展技能安徽行动”的决策部署，深化产业工人队伍建设改革，充分发挥技工强省对我省三次产业高质量协同发展的支撑作用，促进劳动者高质量就业，实施以下政策。\n\n一、做大做强做精职业技能培训\n\n聚焦新一代信息技术、人工智能、高端装备制造等十大新兴产业，依托企业、职业学校（含技工院校，下同）和职业培训机构等，精准开展岗位技能培训，按规定给予培训补贴。（责任单位：省人力资源社会保障厅，配合单位：省教育厅、省财政厅）面向农民工、高校毕业生、下岗失业人员、退役军人、脱贫劳动力（含防返贫监测对象）、退捕渔民、就业援助对象（含残疾人）、未升学的应届初高中毕业生（简称“两后生”）等开展政府补贴性就业技能培训，按规定给予培训补贴，并给予脱贫劳动力（含防返贫监测对象）、退捕渔民、退役军人、就业援助对象（含残疾人）、“两后生”培训期间生活补助。（责任单位：省人力资源社会保障厅，配合单位：省退役军人厅、省乡村振兴局、省残联、省财政厅等）深入实施“新徽菜?名徽厨”行动。（责任单位：省人力资源社会保障厅）依托皖事通、安徽职业培训在线学习平台，健全劳动者终身职业技能培训制度和“互联网+”职业培训新模式。（责任单位：省人力资源社会保障厅）依法支持和规范职业培训市场发展，对职业技能培训机构采取购买服务、政府补贴、基金奖励、捐资激励等措施予以扶持。（责任单位：省人力资源社会保障厅，配合单位：各市、县人民政府）建立职业培训师资库，推进职业培训师资共享。（责任单位：省人力资源社会保障厅）鼓励公办职业学校开展社会化职业技能培训和评价，培训、评价收费按照经营性收费管理，相关收支纳入部门预算管理。（责任单位：省财政厅，配合单位：省发展改革委、省人力资源社会保障厅、省教育厅）到2025年底，全省技能人才总量达到700万人，其中高技能人才达到210万人。（责任单位：省人力资源社会保障厅）\n\n二、推动现代职业教育高质量发展\n\n落实职业学校布局结构调整规划，优化布局结构，鼓励产业和人口集中度高的市、县利用财政资金或地方政府专项债券等新建、改建、扩建职教园区或职业学校，改善办学条件。（责任单位：省教育厅，配合单位：各市、县人民政府）有序引导企业特别是十大新兴产业上市企业举办或参与举办职业学校，按规定落实财税优惠政策，并通过政府购买紧缺技能人才培养服务方式予以支持。（责任单位：省教育厅，配合单位：省人力资源社会保障厅、省财政厅、省税务局）企业投资举办职业学校的建设用地，按科教用地管理；利用存量房产、土地资源发展国家支持的教育事业的，可享受5年内不改变用地主体和规划条件的过渡期支持政策。（责任单位：省自然资源厅，配合单位：省发展改革委、省教育厅、省人力资源社会保障厅）完善职业学校收费政策，政府举办的职业学校收费按照行政事业性收费管理，国有企业举办的职业学校收费参照非营利性民办职业学校收费管理，营利性民办职业学校收费实行市场调节价，建立健全收费标准动态调整机制。（责任单位：省发展改革委，配合单位：省财政厅、省教育厅、省人力资源社会保障厅）坚持产教融合、校企合作，重点建设新一代信息技术、人工智能、高端装备制造等十大新兴产业相关专业。（责任单位：省教育厅，配合单位：省人力资源社会保障厅）探索建立基于专业大类的差异化生均拨款制度。（责任单位：省财政厅，配合单位：省教育厅、省人力资源社会保障厅）大力发展技工教育，建设一批高水平技师学院、优质技工学校和工学一体的高水平专业（群），提升技工教育内涵和质量，发挥技工院校在技工培养、职业培训方面的主阵地作用。（责任单位：省人力资源社会保障厅，配合单位：省财政厅）大力实施“雨露计划”职业教育补助，提高新成长劳动力就业创业能力。（责任单位：省乡村振兴局，配合单位：省教育厅、省人力资源社会保障厅）鼓励和支持普通中小学增加职业教育相关教学内容，进行职业启蒙、职业认知、职业体验，开展劳动教育。（责任单位：省教育厅）\n\n三、实施技能人才强企行动\n\n重点围绕十大新兴产业，实施技师研修培训计划，鼓励企业在岗职工参加技能研修培训，按照技师3500元/人、高级技师5000元/人的标准，给予个人技能提升补贴。到2025年底，新增技师、高级技师5万名以上。（责任单位：省人力资源社会保障厅，配合单位：省财政厅）深入推行中国特色学徒制，通过校企合作、工学结合等，大力培养符合企业岗位需求的中、高级技工等技术技能人才。（责任单位：省人力资源社会保障厅，配合单位：省教育厅）健全产教融合、校企合作机制，扎实开展产教融合型城市、产教融合型企业培育工作，落实产教融合型企业“金融+财政+土地+信用”组合式激励和相关税收政策。（责任单位：省发展改革委，配合单位：省教育厅、省财政厅、省人力资源社会保障厅、省自然资源厅、省税务局、省地方金融监管局等）鼓励企业加大职工教育投入，按规定落实职工教育经费税前扣除政策，重点保障一线技能岗位职工培训、技术技能比武和技能大师（劳模工匠创新）工作室建设。（责任单位：省税务局）支持上市公司、龙头企业和大型骨干企业等有条件的企业建设职工培训中心，面向本企业、本行业以及产业链企业开展职工技能培训，按规定给予培训补贴，并对符合条件的企业购买用于培训的相关设备按规定落实税收支持政策。（责任单位：省人力资源社会保障厅，配合单位：省财政厅、省税务局）\n\n四、优化技能人才评价格局\n\n实施技能评价提质扩面行动，扩大用人单位自主评价权，力争到2025年底全省以技能岗位为主的国有大中型企业、百强民营企业实现技能评价全覆盖，培育选树100家左右评价工作走在前列的规范企业。（责任单位：省人力资源社会保障厅）鼓励企业、院校、行业（职业）协会等开发或参与开发国家职业技能标准、行业评价规范、专项职业能力考核规范和国家级、省级评价题库，通过购买服务方式予以支持。（责任单位：省人力资源社会保障厅，配合单位：省教育厅、省财政厅）统筹推进各类职业技能评价机构发展，加强评价人员专业能力建设，加快培育一批省级行业（职业）协会等第三方社会评价组织，支持组建评价机构联盟或行业协会，强化行业自律和社会监督，推动评价服务业做强做优。（责任单位：省人力资源社会保障厅，配合单位：省教育厅）完善全省技能人才信息服务平台，建立技能人才评价档案，建立评价质量全过程追溯机制。强化评价质量监管和过程督导，加强技能人才管理服务队伍能力建设，建立评价机构及评价人员市场退出机制。（责任单位：省人力资源社会保障厅）\n\n五、强化技能竞赛引领作用\n\n构建科学化、专业化、市场化的职业技能竞赛体系，完善竞赛管理办法和经费保障机制，每两年举办一届全省性综合职业技能大赛，每年支持举办若干项行业技能竞赛、专项技能竞赛和企业职工劳动竞赛，并给予办赛经费补助，每两年通过竞赛选拔300名左右安徽省技术能手。（责任单位：省人力资源社会保障厅，配合单位：省总工会、省财政厅）积极参与世界技能大赛、中华人民共和国职业技能大赛，依托省级选拔赛的承赛单位或参赛单位设立省级集训基地，开展参赛选手集训，按规定给予集训补助，提高我省竞赛水平。（责任单位：省人力资源社会保障厅，配合单位：省财政厅）完善职业技能竞赛激励政策，对参加世界技能大赛获得金、银、铜牌和优胜奖的选手，分别给予50万元、30万元、15万元、10万元奖励；对参加中华人民共和国职业技能大赛获得金、银、铜牌和优胜奖的选手，分别给予5万元、4万元、3万元、1万元奖励；对参加国家部委举办的全国行业或专项职业技能竞赛获得金牌或第1名的选手，给予3万元奖励；给予上述获奖选手的专家团队对应奖励。（责任单位：省人力资源社会保障厅，配合单位：省财政厅）对为我省选手参加世界技能大赛、中华人民共和国职业技能大赛、世界职业院校技能大赛取得佳绩作出贡献的单位，以省人民政府名义予以表扬激励。（责任单位：省人力资源社会保障厅，配合单位：省教育厅）\n\n六、提高技术工人待遇\n\n突出“高精尖缺”导向，大力提高高技能领军人才各项待遇，探索实行高技能领军人才在工会等群团组织中挂职和兼职。（责任单位：省人力资源社会保障厅，配合单位：省总工会、团省委、省妇联等）鼓励企业参照《技能人才薪酬分配指引》，建立多层级的技能人才职业发展通道，建立健全体现技能价值激励导向的工资分配制度。鼓励有条件的市、县为取得高级工、技师、高级技师职业资格或技能等级的企业高技能人才，发放一定的岗位补助或其他补助。（责任单位：省人力资源社会保障厅，配合单位：各市、县人民政府）完善高技能人才评选表彰制度，每两年评选100名安徽省技能大奖获得者、50名“江淮杰出工匠”，颁发荣誉证书，分别给予每人5万元、20万元奖励。分别给予全国技术能手、中华技能大奖获得者2万元、10万元追加奖励。（责任单位：省人力资源社会保障厅，配合单位：省财政厅）鼓励行业主管部门、群团组织、行业协会、企业及社会各方面力量，以多种方式对技能人才进行奖励，在劳动模范、五一劳动奖章、五四青年奖章、三八红旗手等评选中向技术工人倾斜。（责任单位：省人力资源社会保障厅，配合单位：省总工会、团省委、省妇联等）定期组织企业高技能人才开展疗养休假活动。（责任单位：省人力资源社会保障厅，配合单位：省总工会）\n\n七、统筹推进区域技能人才协调发展\n\n深化长三角区域技能交流合作，鼓励市、县制定企业急需紧缺高技能人才引进政策，引导外出务工的技能劳动者有序回流，对企业从省外引进高级工、技师、高级技师给予适当的引才补助。（责任单位：省人力资源社会保障厅，配合单位：各市、县人民政府）探索与沪苏浙联合举办区域职业技能竞赛，健全技能人才评价和竞赛标准、资源共建共享机制，推动评价信息互通。（责任单位：省人力资源社会保障厅）推动皖北地区“四化同步”发展，省级技工强省建设项目对大别山等革命老区、皖北地区、沿淮行蓄洪区、乡村振兴重点县（区）转移支付补助金额上浮20%。（责任单位：省人力资源社会保障厅，配合单位：省财政厅）\n\n八、增强平台载体支撑能力\n\n高质量、高标准建设世界技能大赛中国集训基地，对国家首次认定的主集训基地给予500万元补助，对再次被认定的主集训基地给予300万元补助，对国家认定的每届世界技能大赛副集训基地给予200万元补助。（责任单位：省人力资源社会保障厅，配合单位：省财政厅）到2025年底，建设20个省级高技能人才培训竞赛基地、160个省级技能大师工作室、300个省级劳模工匠创新工作室，分别给予200万元、20万元和5万元建设补助。（责任单位：省人力资源社会保障厅，配合单位：省财政厅、省总工会）鼓励有条件的市、县利用财政资金、政府专项债券等建设共建共享型公共实训基地、产教融合实训基地、乡村创业致富带头人实训基地、农村劳动力就业创业实训基地等，依托高水平技师学院和职业学校建设5个示范性公共实训基地。（责任单位：省发展改革委，配合单位：省教育厅、省人力资源社会保障厅、省乡村振兴局，各市、县人民政府）加大金融信贷支持力度，对高技能人才培养平台载体建设项目，按相关规定享受政策性贷款。（责任单位：省发展改革委，配合单位：省地方金融监管局）\n\n九、深化技能人才体制机制改革\n\n扩大职业学校办学自主权，支持有条件的地方整合资源组建职业（或技工）教育集团，支持职业学校合作引进优质企业资源，可按规定统筹使用学校预算收入向企业支付合作费用。（责任单位：省教育厅，配合单位：省人力资源社会保障厅、省财政厅）完善职业教育考试选拔制度，全面采取“文化素质+职业技能”的评价选拔方式。（责任单位：省教育厅）深化职业学校人事制度改革，对符合条件的企业高技能人才、竞赛优胜选手等，可按规定以直接考察方式公开招聘到与其专业技能或所获技能奖项相关的岗位任教，并按规定破格晋升职称。（责任单位：省人力资源社会保障厅，配合单位：省教育厅）建立符合类型教育、跨界教育特点的绩效工资制度，对承担培训任务较重、年培训量超过学制教育在校生人数、培训收入稳定的公办职业学校可以突破当地公务员津贴补贴平均水平2倍封顶限制，不作为下一年度绩效工资总量的基数。（责任单位：省人力资源社会保障厅，配合单位：省教育厅、省财政厅）有序推进学历证书、职业资格证书、职业技能等级证书衔接互通，建设安徽省“学分银行”，推动普通教育、职业教育、继续教育学分或课程互认，培养“技能+学历”的复合型技能人才。（责任单位：省教育厅，配合单位：省人力资源社会保障厅）推行新时代技能人才职业技能等级制度，开展特级技师、首席技师评聘工作，拓宽专业技术人才与高技能人才职业发展贯通通道。（责任单位：省人力资源社会保障厅）\n\n十、强化技能人才服务保障\n\n完善政府人才公共服务体系，优化技能人才的招聘求职、人事代理、社会保险代理、劳动纠纷调处、档案管理等服务。健全技工“蓝卡”数据库，实现技能人才实名制管理服务，为引导技能人才合理流动、高效配置，促进产业链、创新链与人才链有效衔接提供数据支撑。鼓励各地制定措施为技能人才提供就业、教育、住房、医疗等公共服务。（责任单位：省人力资源社会保障厅，配合单位：各市、县人民政府）\n\n省人力资源社会保障厅牵头会同省财政厅等部门制定具体实施细则和配套政策文件，各地结合实际细化落实举措，进一步明确申报流程、简化申报材料，充分利用信息化手段推动政策落实。\n\n本通知自发布之日起施行，有效期至2025年12月31日。《安徽省人民政府关于印发支持技工大省建设若干政策的通知》（皖政〔2017〕54号）同时废止。  各市、县人民政府，省政府各部门、各直属机构：\n现将《支持技工强省建设若干政策》印发给你们，请认真贯彻执行。\n安徽省人民政府\n2022年8月29日\n支持技工强省建设若干政策\n为巩固技工大省建设成果，推进落实省第十一次党代会关于“深入开展技能安徽行动”的决策部署，深化产业工人队伍建设改革，充分发挥技工强                                                                      [{"url": "http://allreport.oss-cn-beijing.aliyuncs.com/policyResources/attachment/%E7%9A%96%E6%94%BF%E3%80%942022%E3%80%9572%E5%8F%B71663813015985.pdf", "fileName": "皖政〔2022〕72号.pdf"}]                                              https://www.ah.gov.cn/public/1681/554167231.html   29/8/2022   13/9/2022                 地方政策      安徽省   NaN   NaN                                                安徽省人民政府  8/9/2025 21:17:49  12/9/2025 16:11:23         0                                                                                                                                                                                                                                                                    （责任单位：省人力资源社会保障厅） 十、强化技能人才服务保障 完善政府人才公共服务体系，优化技能人才的招聘求职、人事代理、社会保险代理、劳动纠纷调处、档案管理等服务                                                                                                教育

[output truncated; full output: C:\Users\jrtat\AppData\Local\Temp\dsh-subprocess-8oWUN5\dsh-subprocess-16068-1-ff90319c83ba-stdout.log]
```

### 10. assistant · `+12.0s`（距上一条 +1.0s）

<details><summary>思考</summary>

```markdown
Output too messy. Let me inspect headers only, printing just columns per file.
```

</details>

**`pwsh`**

```powershell
python -c "
import pandas as pd, glob, os
for f in glob.glob('database/**/*.csv', recursive=True):
    df = pd.read_csv(f, nrows=2)
    print('=====', f)
    print('COLUMNS:', list(df.columns))
" 2>&1 | Select-Object -First 60
```

### 11. tool · `+15.0s`（距上一条 +3.0s）

**↳ `pwsh` 返回**

```text
===== database\internal_metrics.csv
COLUMNS: ['id', 'interal_knowladge']
===== database\enterprise\company_core.csv
COLUMNS: ['id', 'bmCode', 'year', 'hasRun', 'bmCoreVieContent', 'isDelete', 'createTime', 'updateTime']
===== database\enterprise\company_operation_status.csv
COLUMNS: ['id', 'year', 'bmCode', 'secondTargetNum', 'targetName', 'targetUnit', 'value', 'createTime', 'updateTime']
===== database\enterprise\company_operation_status_detail.csv
COLUMNS: ['id', 'bmCode', 'targetName', 'targetUnit', 'value']
===== database\enterprise\company_operation_yearly_status.csv
COLUMNS: ['id', 'bmCode', 'targetName', 'targetUnit', 'value']
===== database\enterprise\company_profile.csv
COLUMNS: ['id', 'year', 'bmCode', 'companyType', 'bmCompanyName', 'completedDate', 'listingDate', 'delistingDate', 'industryId', 'secondIndustryId', 'firstClassificationId', 'secondClassificationId', 'secondClassification', 'firstClassification', 'secondIndustry', 'industry', 'province', 'city', 'area', 'exchange', 'plate', 'ownership', 'multipleList', 'isResult', 'country', 'isDelete', 'companyStatusType', 'createTime', 'updateTime']
===== database\enterprise\company_profile_as.csv
COLUMNS: ['id', 'year', 'bmCode', 'companyType', 'bmCompanyName', 'completedDate', 'listingDate', 'delistingDate', 'industryId', 'secondIndustryId', 'firstClassificationId', 'secondClassificationId', 'secondClassification', 'firstClassification', 'secondIndustry', 'industry', 'province', 'city', 'area', 'exchange', 'plate', 'ownership', 'multipleList', 'isResult', 'country', 'isDelete', 'companyStatusType', 'createTime', 'updateTime']
===== database\enterprise\company_profile_eu.csv
COLUMNS: ['id', 'year', 'bmCode', 'companyType', 'bmCompanyName', 'completedDate', 'listingDate', 'delistingDate', 'industryId', 'secondIndustryId', 'firstClassificationId', 'secondClassificationId', 'secondClassification', 'firstClassification', 'secondIndustry', 'industry', 'province', 'city', 'area', 'exchange', 'plate', 'ownership', 'multipleList', 'isResult', 'country', 'isDelete', 'companyStatusType', 'createTime', 'updateTime']
===== database\enterprise\company_profile_na.csv
COLUMNS: ['id', 'year', 'bmCode', 'companyType', 'bmCompanyName', 'completedDate', 'listingDate', 'delistingDate', 'industryId', 'secondIndustryId', 'firstClassificationId', 'secondClassificationId', 'secondClassification', 'firstClassification', 'secondIndustry', 'industry', 'province', 'city', 'area', 'exchange', 'plate', 'ownership', 'multipleList', 'isResult', 'country', 'isDelete', 'companyStatusType', 'createTime', 'updateTime']
===== database\enterprise\company_profile_oc.csv
COLUMNS: ['id', 'year', 'bmCode', 'companyType', 'bmCompanyName', 'completedDate', 'listingDate', 'delistingDate', 'industryId', 'secondIndustryId', 'firstClassificationId', 'secondClassificationId', 'secondClassification', 'firstClassification', 'secondIndustry', 'industry', 'province', 'city', 'area', 'exchange', 'plate', 'ownership', 'multipleList', 'isResult', 'country', 'isDelete', 'companyStatusType', 'createTime', 'updateTime']
===== database\industry\national_industry_status.csv
COLUMNS: ['id', 'industryId', 'industry', 'targetName', 'targetUnit', 'value', 'createTime', 'updateTime', 'year']
===== database\industry\national_industry_status_detail.csv
COLUMNS: ['id', 'industryId', 'industry', 'year', 'targetName', 'targetUnit', 'value']
===== database\industry\national_industry_yearly_status.csv
COLUMNS: ['id', 'industryId', 'industry', 'year', 'targetName', 'targetUnit', 'value']
===== database\industry\regional_industry_status.csv
COLUMNS: ['id', 'province', 'industryId', 'year', 'industry', 'targetName', 'value', 'createTime', 'updateTime', 'targetUnit']
===== database\industry\regional_industry_status_detail.csv
COLUMNS: ['id', 'province', 'industryId', 'industry', 'year', 'targetName', 'targetUnit', 'value']
===== database\industry\regional_industry_yearly_status.csv
COLUMNS: ['id', 'province', 'industryId', 'industry', 'year', 'targetName', 'targetUnit', 'value']
===== database\policy\policy_release_status.csv
COLUMNS: ['id', 'industryId', 'industry', 'targetName', 'value', 'createTime', 'updateTime', 'year', 'province']
===== database\policy\policy_resource.csv
COLUMNS: ['id', 'title', 'content', 'clearContent', 'summary', 'attachmentList', 'originalUrl', 'writtenDate', 'publishDate', 'policyClassification', 'province', 'city', 'area', 'issueAuthor', 'createTime', 'updateTime', 'isDelete', 'machineSummary', 'industry']

```

### 12. assistant · `+18.0s`（距上一条 +3.0s）

<details><summary>思考</summary>

```markdown
Now let me understand the data model. Need:
- Enterprise financial metrics: R&D investment ratio, net profit, market cap. Likely in company_operation_status.csv (year, bmCode, targetName, value) or yearly_status. Let's look at distinct targetNames.
- Industry: textile, footwear and apparel industry. Which industry? Maybe company_profile industry/secondIndustry.
- Policy covered provinces: policy_resource with industry relating to textile/footwear/apparel, province field.

Let's inspect targetNames in operation files and industries.
```

</details>

**`pwsh`**

```powershell
python -c "
import pandas as pd
for f in ['database/enterprise/company_operation_status.csv','database/enterprise/company_operation_yearly_status.csv','database/enterprise/company_operation_status_detail.csv']:
    df=pd.read_csv(f, usecols=['targetName','targetUnit'])
    print('===',f, len(df))
    print(df.drop_duplicates().to_string())
"
```

**`pwsh`**

```powershell
python -c "
import pandas as pd
df=pd.read_csv('database/enterprise/company_profile.csv', usecols=['year','industry','province','companyType','country'])
print(df['year'].value_counts().head(20))
print('--- industry')
print(df['industry'].value_counts().head(60).to_string())
"
```

### 13. tool · `+23.0s`（距上一条 +5.0s）

**↳ `pwsh` 返回**

```text
月度:2022-03)         人次
472877                    白云机场:旅客吞吐量:当月值(月度:2022-04)         人次
472878                    白云机场:旅客吞吐量:当月值(月度:2022-05)         人次
472879                    白云机场:旅客吞吐量:当月值(月度:2022-06)         人次
472880                    白云机场:旅客吞吐量:当月值(月度:2022-07)         人次
472881                    白云机场:旅客吞吐量:当月值(月度:2022-08)         人次
472882                    白云机场:旅客吞吐量:当月值(月度:2022-09)         人次
472883                    白云机场:旅客吞吐量:当月值(月度:2022-10)         人次
472884                    白云机场:旅客吞吐量:当月值(月度:2022-11)         人次
472885                    白云机场:旅客吞吐量:当月值(月度:2022-12)         人次
472886                   白云机场:飞机起降架次:当月值(月度:2022-01)         架次
472887                   白云机场:飞机起降架次:当月值(月度:2022-02)         架次
472888                   白云机场:飞机起降架次:当月值(月度:2022-03)         架次
472889                   白云机场:飞机起降架次:当月值(月度:2022-04)         架次
472890                   白云机场:飞机起降架次:当月值(月度:2022-05)         架次
472891                   白云机场:飞机起降架次:当月值(月度:2022-06)         架次
472892                   白云机场:飞机起降架次:当月值(月度:2022-07)         架次
472893                   白云机场:飞机起降架次:当月值(月度:2022-08)         架次
472894                   白云机场:飞机起降架次:当月值(月度:2022-09)         架次
472895                   白云机场:飞机起降架次:当月值(月度:2022-10)         架次
472896                   白云机场:飞机起降架次:当月值(月度:2022-11)         架次
472897                   白云机场:飞机起降架次:当月值(月度:2022-12)         架次
473862                上海机场:飞机起降架次:国内:当月值(月度:2022-01)         架次
473863                上海机场:飞机起降架次:国内:当月值(月度:2022-02)         架次
473864                上海机场:飞机起降架次:国内:当月值(月度:2022-03)         架次
473865                上海机场:飞机起降架次:国内:当月值(月度:2022-04)         架次
473866                上海机场:飞机起降架次:国内:当月值(月度:2022-05)         架次
473867                上海机场:飞机起降架次:国内:当月值(月度:2022-06)         架次
473868                上海机场:飞机起降架次:国内:当月值(月度:2022-07)         架次
473869                上海机场:飞机起降架次:国内:当月值(月度:2022-08)         架次
473870                上海机场:飞机起降架次:国内:当月值(月度:2022-09)         架次
473871                上海机场:飞机起降架次:国内:当月值(月度:2022-10)         架次
473872                上海机场:飞机起降架次:国内:当月值(月度:2022-11)         架次
473873                上海机场:飞机起降架次:国内:当月值(月度:2022-12)         架次
473874                   上海机场:飞机起降架次:当月值(月度:2022-01)         架次
473875                   上海机场:飞机起降架次:当月值(月度:2022-02)         架次
473876                   上海机场:飞机起降架次:当月值(月度:2022-03)         架次
473877                   上海机场:飞机起降架次:当月值(月度:2022-04)         架次
473878                   上海机场:飞机起降架次:当月值(月度:2022-05)         架次
473879                   上海机场:飞机起降架次:当月值(月度:2022-06)         架次
473880                   上海机场:飞机起降架次:当月值(月度:2022-07)         架次
473881                   上海机场:飞机起降架次:当月值(月度:2022-08)         架次
473882                   上海机场:飞机起降架次:当月值(月度:2022-09)         架次
473883                   上海机场:飞机起降架次:当月值(月度:2022-10)         架次
473884                   上海机场:飞机起降架次:当月值(月度:2022-11)         架次
473885                   上海机场:飞机起降架次:当月值(月度:2022-12)         架次
474992                     吸收投资收到的现金(现金流量表)(一季度)(银行)          元
474998     处置固定资产、无形资产和其他长期资产收回的现金净额(现金流量表)(三季度)(银行)          元
475006               客户存款和同业存放款项净减少额(现金流量表)(三季度)(银行)          元
475209           其中:子公司吸收少数股东投资收到的现金(现金流量表)(一季度)(银行)          元
475210           其中:子公司吸收少数股东投资收到的现金(现金流量表)(三季度)(银行)          元
475242           取得子公司及其他营业单位支付的现金净额(现金流量表)(一季度)(银行)          元
475243           取得子公司及其他营业单位支付的现金净额(现金流量表)(三季度)(银行)          元
475267     处置固定资产、无形资产和其他长期资产收回的现金净额(现金流量表)(一季度)(银行)          元
475729                  上港集团:母港货物吞吐量:当月值(月度:2022-01)         万吨
475730                  上港集团:母港货物吞吐量:当月值(月度:2022-02)         万吨
475731                  上港集团:母港货物吞吐量:当月值(月度:2022-03)         万吨
475732                  上港集团:母港货物吞吐量:当月值(月度:2022-04)         万吨
475733                  上港集团:母港货物吞吐量:当月值(月度:2022-05)         万吨
475734                  上港集团:母港货物吞吐量:当月值(月度:2022-06)         万吨
475735                  上港集团:母港货物吞吐量:当月值(月度:2022-07)         万吨
475736                  上港集团:母港货物吞吐量:当月值(月度:2022-08)         万吨
475737                  上港集团:母港货物吞吐量:当月值(月度:2022-09)         万吨
475738                  上港集团:母港货物吞吐量:当月值(月度:2022-10)         万吨
475739                  上港集团:母港货物吞吐量:当月值(月度:2022-11)         万吨
475740                  上港集团:母港货物吞吐量:当月值(月度:2022-12)         万吨
475741                 上港集团:母港集装箱吞吐量:当月值(月度:2022-01)       万标准箱
475742                 上港集团:母港集装箱吞吐量:当月值(月度:2022-02)       万标准箱
475743                 上港集团:母港集装箱吞吐量:当月值(月度:2022-03)       万标准箱
475744                 上港集团:母港集装箱吞吐量:当月值(月度:2022-04)       万标准箱
475745                 上港集团:母港集装箱吞吐量:当月值(月度:2022-05)       万标准箱
475746                 上港集团:母港集装箱吞吐量:当月值(月度:2022-06)       万标准箱
475747                 上港集团:母港集装箱吞吐量:当月值(月度:2022-07)       万标准箱
475748                 上港集团:母港集装箱吞吐量:当月值(月度:2022-08)       万标准箱
475749                 上港集团:母港集装箱吞吐量:当月值(月度:2022-09)       万标准箱
475750                 上港集团:母港集装箱吞吐量:当月值(月度:2022-10)       万标准箱
475751                 上港集团:母港集装箱吞吐量:当月值(月度:2022-11)       万标准箱
475752                 上港集团:母港集装箱吞吐量:当月值(月度:2022-12)       万标准箱
478347                   营业总成本的特殊项目(利润表)(三季度)(一般工商业)          元
478444                  南方航空:客运量(国内):当月值(月度:2022-01)      百万客公里
478445                  南方航空:客运量(国内):当月值(月度:2022-02)      百万客公里
478446                  南方航空:客运量(国内):当月值(月度:2022-03)      百万客公里
478447                  南方航空:客运量(国内):当月值(月度:2022-04)      百万客公里
478448                  南方航空:客运量(国内):当月值(月度:2022-05)      百万客公里
478449                  南方航空:客运量(国内):当月值(月度:2022-06)      百万客公里
478450                  南方航空:客运量(国内):当月值(月度:2022-07)      百万客公里
478451                  南方航空:客运量(国内):当月值(月度:2022-08)      百万客公里
478452                  南方航空:客运量(国内):当月值(月度:2022-09)      百万客公里
478453                  南方航空:客运量(国内):当月值(月度:2022-10)      百万客公里
478454                  南方航空:客运量(国内):当月值(月度:2022-11)      百万客公里
478455                  南方航空:客运量(国内):当月值(月度:2022-12)      百万客公里
479955                    筹资活动流入调整金额(现金流量表)(三季度)(银行)          元
479957                    筹资活动流出调整金额(现金流量表)(三季度)(银行)          元
479980                       营业支出的特殊项目(利润表)(一季度)(银行)          元
479981                       营业支出的特殊项目(利润表)(三季度)(银行)          元
480817                         保利地产:签约面积(月度:2022-01)        平方米
480818                         保利地产:签约面积(月度:2022-02)        平方米
480819                         保利地产:签约面积(月度:2022-03)        平方米
480820                         保利地产:签约面积(月度:2022-04)        平方米
480821                         保利地产:签约面积(月度:2022-05)        平方米
480822                         保利地产:签约面积(月度:2022-06)        平方米
480823                         保利地产:签约面积(月度:2022-07)        平方米
480824                         保利地产:签约面积(月度:2022-08)        平方米
480825                         保利地产:签约面积(月度:2022-09)        平方米
480826                         保利地产:签约面积(月度:2022-10)        平方米
480827                         保利地产:签约面积(月度:2022-11)        平方米
480828                         保利地产:签约面积(月度:2022-12)        平方米
488941                影响综合收益总额的调整金额(利润表)(三季度)(一般工商业)          元
496639               东方航空:旅客周转量:国内航线:当月值(月度:2022-01)      百万人公里
496640               东方航空:旅客周转量:国内航线:当月值(月度:2022-02)      百万人公里
496641               东方航空:旅客周转量:国内航线:当月值(月度:2022-03)      百万人公里
496642               东方航空:旅客周转量:国内航线:当月值(月度:2022-04)      百万人公里
496643               东方航空:旅客周转量:国内航线:当月值(月度:2022-05)      百万人公里
496644               东方航空:旅客周转量:国内航线:当月值(月度:2022-06)      百万人公里
496645               东方航空:旅客周转量:国内航线:当月值(月度:2022-07)      百万人公里
496646               东方航空:旅客周转量:国内航线:当月值(月度:2022-08)      百万人公里
496647               东方航空:旅客周转量:国内航线:当月值(月度:2022-09)      百万人公里
496648               东方航空:旅客周转量:国内航线:当月值(月度:2022-10)      百万人公里
496649               东方航空:旅客周转量:国内航线:当月值(月度:2022-11)      百万人公里
496650               东方航空:旅客周转量:国内航线:当月值(月度:2022-12)      百万人公里
519822                   海南航空:旅客周转量:国内航线(月度:2022-01)       万人公里
519823                   海南航空:旅客周转量:国内航线(月度:2022-02)       万人公里
519824                   海南航空:旅客周转量:国内航线(月度:2022-03)       万人公里
519825                   海南航空:旅客周转量:国内航线(月度:2022-04)       万人公里
519826                   海南航空:旅客周转量:国内航线(月度:2022-05)       万人公里
519827                   海南航空:旅客周转量:国内航线(月度:2022-06)       万人公里
519828                   海南航空:旅客周转量:国内航线(月度:2022-07)       万人公里
519829                   海南航空:旅客周转量:国内航线(月度:2022-08)       万人公里
519830                   海南航空:旅客周转量:国内航线(月度:2022-09)       万人公里
519831                   海南航空:旅客周转量:国内航线(月度:2022-10)       万人公里
519832                   海南航空:旅客周转量:国内航线(月度:2022-11)       万人公里
519833                   海南航空:旅客周转量:国内航线(月度:2022-12)       万人公里
523892                影响综合收益总额的调整金额(利润表)(一季度)(一般工商业)          元
529986               赣粤高速:客车车流量:九景高速:当月值(月度:2022-01)          辆
529987               赣粤高速:客车车流量:九景高速:当月值(月度:2022-02)          辆
529988               赣粤高速:客车车流量:九景高速:当月值(月度:2022-03)          辆
529989               赣粤高速:客车车流量:九景高速:当月值(月度:2022-04)          辆
529990               赣粤高速:客车车流量:九景高速:当月值(月度:2022-05)          辆
529991               赣粤高速:客车车流量:九景高速:当月值(月度:2022-06)          辆
529992               赣粤高速:客车车流量:九景高速:当月值(月度:2022-07)          辆
529993               赣粤高速:客车车流量:九景高速:当月值(月度:2022-08)          辆
529994               赣粤高速:客车车流量:九景高速:当月值(月度:2022-09)          辆
529995               赣粤高速:客车车流量:九景高速:当月值(月度:2022-10)          辆
529996               赣粤高速:客车车流量:九景高速:当月值(月度:2022-11)          辆
529997               赣粤高速:客车车流量:九景高速:当月值(月度:2022-12)          辆
529998               赣粤高速:客车车流量:奉铜高速:当月值(月度:2022-01)          辆
529999               赣粤高速:客车车流量:奉铜高速:当月值(月度:2022-02)          辆
530000               赣粤高速:客车车流量:奉铜高速:当月值(月度:2022-03)          辆
530001               赣粤高速:客车车流量:奉铜高速:当月值(月度:2022-04)          辆
530002               赣粤高速:客车车流量:奉铜高速:当月值(月度:2022-05)          辆
530003               赣粤高速:客车车流量:奉铜高速:当月值(月度:2022-06)          辆
530004               赣粤高速:客车车流量:奉铜高速:当月值(月度:2022-07)          辆
530005               赣粤高速:客车车流量:奉铜高速:当月值(月度:2022-08)          辆
530006               赣粤高速:客车车流量:奉铜高速:当月值(月度:2022-09)          辆
530007               赣粤高速:客车车流量:奉铜高速:当月值(月度:2022-10)          辆
530008               赣粤高速:客车车流量:奉铜高速:当月值(月度:2022-11)          辆
530009               赣粤高速:客车车流量:奉铜高速:当月值(月度:2022-12)          辆
530010               赣粤高速:客车车流量:彭湖高速:当月值(月度:2022-01)          辆
530011               赣粤高速:客车车流量:彭湖高速:当月值(月度:2022-02)          辆
530012               赣粤高速:客车车流量:彭湖高速:当月值(月度:2022-03)          辆
530013               赣粤高速:客车车流量:彭湖高速:当月值(月度:2022-04)          辆
530014               赣粤高速:客车车流量:彭湖高速:当月值(月度:2022-05)          辆
530015               赣粤高速:客车车流量:彭湖高速:当月值(月度:2022-06)          辆
530016               赣粤高速:客车车流量:彭湖高速:当月值(月度:2022-07)          辆
530017               赣粤高速:客车车流量:彭湖高速:当月值(月度:2022-08)          辆
530018               赣粤高速:客车车流量:彭湖高速:当月值(月度:2022-09)          辆
530019               赣粤高速:客车车流量:彭湖高速:当月值(月度:2022-10)          辆
530020               赣粤高速:客车车流量:彭湖高速:当月值(月度:2022-11)          辆
530021               赣粤高速:客车车流量:彭湖高速:当月值(月度:2022-12)          辆
530022               赣粤高速:客车车流量:昌奉高速:当月值(月度:2022-01)          辆
530023               赣粤高速:客车车流量:昌奉高速:当月值(月度:2022-02)          辆
530024               赣粤高速:客车车流量:昌奉高速:当月值(月度:2022-03)          辆
530025               赣粤高速:客车车流量:昌奉高速:当月值(月度:2022-04)          辆
530026               赣粤高速:客车车流量:昌奉高速:当月值(月度:2022-05)          辆
530027               赣粤高速:客车车流量:昌奉高速:当月值(月度:2022-06)          辆
530028               赣粤高速:客车车流量:昌奉高速:当月值(月度:2022-07)          辆
530029               赣粤高速:客车车流量:昌奉高速:当月值(月度:2022-08)          辆
530030               赣粤高速:客车车流量:昌奉高速:当月值(月度:2022-09)          辆
530031               赣粤高速:客车车流量:昌奉高速:当月值(月度:2022-10)          辆
530032               赣粤高速:客车车流量:昌奉高速:当月值(月度:2022-11)          辆
530033               赣粤高速:客车车流量:昌奉高速:当月值(月度:2022-12)          辆
530034               赣粤高速:客车车流量:昌樟高速:当月值(月度:2022-01)          辆
530035               赣粤高速:客车车流量:昌樟高速:当月值(月度:2022-02)          辆
530036               赣粤高速:客车车流量:昌樟高速:当月值(月度:2022-03)          辆
530037               赣粤高速:客车车流量:昌樟高速:当月值(月度:2022-04)          辆
530038               赣粤高速:客车车流量:昌樟高速:当月值(月度:2022-05)          辆
530039               赣粤高速:客车车流量:昌樟高速:当月值(月度:2022-06)          辆
530040               赣粤高速:客车车流量:昌樟高速:当月值(月度:2022-07)          辆
530041               赣粤高速:客车车流量:昌樟高速:当月值(月度:2022-08)          辆
530042               赣粤高速:客车车流量:昌樟高速:当月值(月度:2022-09)          辆
530043               赣粤高速:客车车流量:昌樟高速:当月值(月度:2022-10)          辆
530044               赣粤高速:客车车流量:昌樟高速:当月值(月度:2022-11)          辆
530045               赣粤高速:客车车流量:昌樟高速:当月值(月度:2022-12)          辆
530046               赣粤高速:客车车流量:昌泰高速:当月值(月度:2022-01)          辆
530047               赣粤高速:客车车流量:昌泰高速:当月值(月度:2022-02)          辆
530048               赣粤高速:客车车流量:昌泰高速:当月值(月度:2022-03)          辆
530049               赣粤高速:客车车流量:昌泰高速:当月值(月度:2022-04)          辆
530050               赣粤高速:客车车流量:昌泰高速:当月值(月度:2022-05)          辆
530051               赣粤高速:客车车流量:昌泰高速:当月值(月度:2022-06)          辆
530052               赣粤高速:客车车流量:昌泰高速:当月值(月度:2022-07)          辆
530053               赣粤高速:客车车流量:昌泰高速:当月值(月度:2022-08)          辆
530054               赣粤高速:客车车流量:昌泰高速:当月值(月度:2022-09)          辆
530055               赣粤高速:客车车流量:昌泰高速:当月值(月度:2022-10)          辆
530056               赣粤高速:客车车流量:昌泰高速:当月值(月度:2022-11)          辆
530057               赣粤高速:客车车流量:昌泰高速:当月值(月度:2022-12)          辆
530058               赣粤高速:客车车流量:温厚高速:当月值(月度:2022-01)          辆
530059               赣粤高速:客车车流量:温厚高速:当月值(月度:2022-02)          辆
530060               赣粤高速:客车车流量:温厚高速:当月值(月度:2022-03)          辆
530061               赣粤高速:客车车流量:温厚高速:当月值(月度:2022-04)          辆
530062               赣粤高速:客车车流量:温厚高速:当月值(月度:2022-05)          辆
530063               赣粤高速:客车车流量:温厚高速:当月值(月度:2022-06)          辆
530064               赣粤高速:客车车流量:温厚高速:当月值(月度:2022-07)          辆
530065               赣粤高速:客车车流量:温厚高速:当月值(月度:2022-08)          辆
530066               赣粤高速:客车车流量:温厚高速:当月值(月度:2022-09)          辆
530067               赣粤高速:客车车流量:温厚高速:当月值(月度:2022-10)          辆
530068               赣粤高速:客车车流量:温厚高速:当月值(月度:2022-11)          辆
530069               赣粤高速:客车车流量:温厚高速:当月值(月度:2022-12)          辆
534870                      买入返售金融资产(资产负债表)(一季度)(保险)          元
534871                      买入返售金融资产(资产负债表)(三季度)(保险)          元
534872                       交易性金融资产(资产负债表)(一季度)(保险)          元
534873                       交易性金融资产(资产负债表)(三季度)(保险)          元
534874                      保户储金及投资款(资产负债表)(一季度)(保险)          元
534875                      保户储金及投资款(资产负债表)(三季度)(保险)          元
534878                  保户储金及投资款净增加额(现金流量表)(三季度)(保险)          元
534879                          保险业务收入(利润表)(一季度)(保险)          元
534883                     偿还债务支付的现金(现金流量表)(三季度)(保险)          元
534884             公允价值变动收益(损失以“－”号填列)(利润表)(一季度)(保险)          元
534886                        其中:分保费收入(利润表)(一季度)(保险)          元
534887                        其中:分保费收入(利润表)(三季度)(保险)          元
534890           其中:子公司吸收少数股东投资收到的现金(现金流量表)(三季度)(保险)          元
534891              其中:对联营企业和合营企业的投资收益(利润表)(三季度)(保险)          元
534898                        其他综合收益(资产负债表)(一季度)(保险)          元
534899                        其他综合收益(资产负债表)(三季度)(保险)          元
534900                          其他负债(资产负债表)(一季度)(保险)          元
534901                          其他负债(资产负债表)(三季度)(保险)          元
534902                          其他资产(资产负债表)(一季度)(保险)          元
534903                          其他资产(资产负债表)(三季度)(保险)          元
534906                          减:分出保费(利润表)(一季度)(保险)          元
534909                     减:摊回保险责任准备金(利润表)(三季度)(保险)          元
534913                        减:摊回赔付支出(利润表)(三季度)(保险)          元
534914                            分保费用(利润表)(一季度)(保险)          元
534915                            分保费用(利润表)(三季度)(保险)          元
534918             分配股利、利润或偿付利息支付的现金(现金流量表)(三季度)(保险)          元
534923                加:期初现金及现金等价物余额(现金流量表)(三季度)(保险)          元
534926                     取得借款收到的现金(现金流量表)(三季度)(保险)          元
534929           取得子公司及其他营业单位支付的现金净额(现金流量表)(三季度)(保险)          元
534932                   取得投资收益收到的现金(现金流量表)(三季度)(保险)          元
534933                      可供出售金融资产(资产负债表)(一季度)(保险)          元
534934                      可供出售金融资产(资产负债表)(三季度)(保险)          元
534937                     吸收投资收到的现金(现金流量表)(三季度)(保险)          元
534938                          固定资产(资产负债表)(一季度)(保险)          元
534939                          固定资产(资产负债表)(三季度)(保险)          元
534944     处置固定资产、无形资产和其他长期资产收回的现金净额(现金流量表)(三季度)(保险)          元
534945                       存出资本保证金(资产负债表)(一季度)(保险)          元
534946                       存出资本保证金(资产负债表)(三季度)(保险)          元
534947                          定期存款(资产负债表)(一季度)(保险)          元
534948                          定期存款(资产负债表)(三季度)(保险)          元
534949                     实收资本(或股本)(资产负债表)(一季度)(保险)          元
534950                     实收资本(或股本)(资产负债表)(三季度)(保险)          元
534953                        少数股东权益(资产负债表)(一季度)(保险)          元
534954                        少数股东权益(资产负债表)(三季度)(保险)          元
534969                          应交税费(资产负债表)(一季度)(保险)          元
534970                          应交税费(资产负债表)(三季度)(保险)          元
534971                          应付债券(资产负债表)(一季度)(保险)          元
534972                          应付债券(资产负债表)(三季度)(保险)          元
534973                        应付分保账款(资产负债表)(一季度)(保险)          元
534974                        应付分保账款(资产负债表)(三季度)(保险)          元
534975                      应付手续费及佣金(资产负债表)(一季度)(保险)          元
534976                      应付手续费及佣金(资产负债表)(三季度)(保险)          元
534977                        应付职工薪酬(资产负债表)(一季度)(保险)          元
534978                        应付职工薪酬(资产负债表)(三季度)(保险)          元
534979                         应付赔付款(资产负债表)(一季度)(保险)          元
534980                         应付赔付款(资产负债表)(三季度)(保险)          元
534981                       应收代位追偿款(资产负债表)(一季度)(保险)          元
534982                       应收代位追偿款(资产负债表)(三季度)(保险)          元
534983                          应收保费(资产负债表)(一季度)(保险)          元
534984                          应收保费(资产负债表)(三季度)(保险)          元
534985                   应收分保未决赔款准备金(资产负债表)(一季度)(保险)          元
534986                   应收分保未决赔款准备金(资产负债表)(三季度)(保险)          元
534987                  应收分保未到期责任准备金(资产负债表)(一季度)(保险)          元
534988                  应收分保未到期责任准备金(资产负债表)(三季度)(保险)          元
534989                        应收分保账款(资产负债表)(一季度)(保险)          元
534990                        应收分保账款(资产负债表)(三季度)(保险)          元
534991                          应收利息(资产负债表)(一季度)(保险)          元
534992                          应收利息(资产负债表)(三季度)(保险)          元
534999                 归属于母公司所有者权益合计(资产负债表)(一季度)(保险)          元
535000                 归属于母公司所有者权益合计(资产负债表)(三季度)(保险)          元
535027                所有者权益(或股东权益)合计(资产负债表)(一季度)(保险)          元
535028                所有者权益(或股东权益)合计(资产负债表)(三季度)(保险)          元
535033                       投资支付的现金(现金流量表)(三季度)(保险)          元
535038                 投资活动产生的现金流量净额(现金流量表)(三季度)(保险)          元
535041                    投资活动现金流入小计(现金流量表)(三季度)(保险)          元
535044                    投资活动现金流出小计(现金流量表)(三季度)(保险)          元
535045                       持有至到期投资(资产负债表)(一季度)(保险)          元
535046                       持有至到期投资(资产负债表)(三季度)(保险)          元
535049                      提取未到期责任准备金(利润表)(一季度)(保险)          元
535053                支付其他与投资活动有关的现金(现金流量表)(三季度)(保险)          元
535056                支付其他与筹资活动有关的现金(现金流量表)(三季度)(保险)          元
535059                支付其他与经营活动有关的现金(现金流量表)(三季度)(保险)          元
535062                支付利息、手续费及佣金的现金(现金流量表)(三季度)(保险)          元
535065                支付原保险合同赔付款项的现金(现金流量表)(三季度)(保险)          元
535068                       支付的各项税费(现金流量表)(三季度)(保险)          元
535071               支付给职工以及为职工支付的现金(现金流量表)(三季度)(保险)          元
535074                收到其他与投资活动有关的现金(现金流量表)(三季度)(保险)          元
535076                收到其他与筹资活动有关的现金(现金流量表)(三季度)(保险)          元
535079                收到其他与经营活动有关的现金(现金流量表)(三季度)(保险)          元
535082                   收到再保险业务现金净额(现金流量表)(三季度)(保险)          元
535085                收到原保险合同保费取得的现金(现金流量表)(三季度)(保险)          元
535088                     收回投资收到的现金(现金流量表)(三季度)(保险)          元
535101                          无形资产(资产负债表)(一季度)(保险)          元
535102                          无形资产(资产负债表)(三季度)(保险)          元
535105                  期末现金及现金等价物余额(现金流量表)(三季度)(保险)          元
535106                       未决赔款准备金(资产负债表)(一季度)(保险)          元
535107                       未决赔款准备金(资产负债表)(三季度)(保险)          元
535108                         未分配利润(资产负债表)(一季度)(保险)          元
535109                         未分配利润(资产负债表)(三季度)(保险)          元
535110                      未到期责任准备金(资产负债表)(一季度)(保险)          元
535111                      未到期责任准备金(资产负债表)(三季度)(保险)          元
535116              汇率变动对现金及现金等价物的影响(现金流量表)(三季度)(保险)          元
535119                  现金及现金等价物净增加额(现金流量表)(三季度)(保险)          元
535120                          盈余公积(资产负债表)(一季度)(保险)          元
535121                          盈余公积(资产负债表)(三季度)(保险)          元
535122                          短期借款(资产负债表)(一季度)(保险)          元
535123                          短期借款(资产负债表)(三季度)(保险)          元
535128                 筹资活动产生的现金流量净额(现金流量表)(三季度)(保险)          元
535131                    筹资活动现金流入小计(现金流量表)(三季度)(保险)          元
535134                    筹资活动现金流出小计(现金流量表)(三季度)(保险)          元
535137                 经营活动产生的现金流量净额(现金流量表)(三季度)(保险)          元
535138                    经营活动流入特殊项目(现金流量表)(三季度)(保险)          元
535139                    经营活动流出特殊项目(现金流量表)(三季度)(保险)          元
535142                    经营活动现金流入小计(现金流量表)(三季度)(保险)          元
535145                    经营活动现金流出小计(现金流量表)(三季度)(保险)          元
535174                          负债合计(资产负债表)(一季度)(保险)          元
535175                          负债合计(资产负债表)(三季度)(保险)          元
535176             负债和所有者权益(或股东权益)总计(资产负债表)(一季度)(保险)          元
535177             负债和所有者权益(或股东权益)总计(资产负债表)(三季度)(保险)          元
535178                       负债的特殊项目(资产负债表)(一季度)(保险)          元
535179                       负债的特殊项目(资产负债表)(三季度)(保险)          元
535180                          货币资金(资产负债表)(一季度)(保险)          元
535181                          货币资金(资产负债表)(三季度)(保险)          元
535186       购建固定资产、无形资产和其他长期资产支付的现金(现金流量表)(三季度)(保险)          元
535189                          资产总计(资产负债表)(一季度)(保险)          元
535190                          资产总计(资产负债表)(三季度)(保险)          元
535191                       资产的特殊项目(资产负债表)(一季度)(保险)          元
535192                       资产的特殊项目(资产负债表)(三季度)(保险)          元
535193                          资本公积(资产负债表)(一季度)(保险)          元
535194                          资本公积(资产负债表)(三季度)(保险)          元
535197                       递延所得税负债(资产负债表)(一季度)(保险)          元
535198                       递延所得税负债(资产负债表)(三季度)(保险)          元
535199                       递延所得税资产(资产负债表)(一季度)(保险)          元
535200                       递延所得税资产(资产负债表)(三季度)(保险)          元
535203                        长期股权投资(资产负债表)(一季度)(保险)          元
535204                        长期股权投资(资产负债表)(三季度)(保险)          元
535205                          预收保费(资产负债表)(一季度)(保险)          元
535206                          预收保费(资产负债表)(三季度)(保险)          元
551375                      外币报表折算差额(资产负债表)(一季度)(证券)          元
554758                         金地集团:签约面积(月度:2022-01)        平方米
554759                         金地集团:签约面积(月度:2022-02)        平方米
554760                         金地集团:签约面积(月度:2022-03)        平方米
554761                         金地集团:签约面积(月度:2022-04)        平方米
554762                         金地集团:签约面积(月度:2022-05)        平方米
554763                         金地集团:签约面积(月度:2022-06)        平方米
554764                         金地集团:签约面积(月度:2022-07)        平方米
554765                         金地集团:签约面积(月度:2022-08)        平方米
554766                         金地集团:签约面积(月度:2022-09)        平方米
554767                         金地集团:签约面积(月度:2022-10)        平方米
554768                         金地集团:签约面积(月度:2022-11)        平方米
554769                         金地集团:签约面积(月度:2022-12)        平方米
588059                  流动资产的调整金额(资产负债表)(三季度)(一般工商业)          元
652229                          拆出资金(资产负债表)(一季度)(证券)          元
652230                          拆出资金(资产负债表)(三季度)(证券)          元
666718               归属于母公司所有者权益调整金额(资产负债表)(一季度)(银行)          元
666719                   影响综合收益总额的调整金额(利润表)(一季度)(银行)          元
666828                负债和所有者权益合计调整金额(资产负债表)(一季度)(银行)          元
666835                       资产的调整金额(资产负债表)(一季度)(银行)          元
667511                    投资活动流出特殊项目(现金流量表)(一季度)(银行)          元
667512                    投资活动流出特殊项目(现金流量表)(三季度)(银行)          元
667520                支付其他与投资活动有关的现金(现金流量表)(三季度)(银行)          元
680218                     宁波港:货物吞吐量(预计)(月度:2022-01)         万吨
680219                     宁波港:货物吞吐量(预计)(月度:2022-02)         万吨
680220                     宁波港:货物吞吐量(预计)(月度:2022-03)         万吨
680221                     宁波港:货物吞吐量(预计)(月度:2022-04)         万吨
680222                     宁波港:货物吞吐量(预计)(月度:2022-05)         万吨
680223                     宁波港:货物吞吐量(预计)(月度:2022-06)         万吨
680224                     宁波港:货物吞吐量(预计)(月度:2022-07)         万吨
680225                     宁波港:货物吞吐量(预计)(月度:2022-08)         万吨
680226                     宁波港:货物吞吐量(预计)(月度:2022-09)         万吨
680227                     宁波港:货物吞吐量(预计)(月度:2022-10)         万吨
680228                     宁波港:货物吞吐量(预计)(月度:2022-11)         万吨
680229                     宁波港:货物吞吐量(预计)(月度:2022-12)         万吨
680230                    宁波港:集装箱吞吐量(预计)(月度:2022-01)       万TEU
680231                    宁波港:集装箱吞吐量(预计)(月度:2022-02)       万TEU
680232                    宁波港:集装箱吞吐量(预计)(月度:2022-03)       万TEU
680233                    宁波港:集装箱吞吐量(预计)(月度:2022-04)       万TEU
680234                    宁波港:集装箱吞吐量(预计)(月度:2022-05)       万TEU
680235                    宁波港:集装箱吞吐量(预计)(月度:2022-06)       万TEU
680236                    宁波港:集装箱吞吐量(预计)(月度:2022-07)       万TEU
680237                    宁波港:集装箱吞吐量(预计)(月度:2022-08)       万TEU
680238                    宁波港:集装箱吞吐量(预计)(月度:2022-09)       万TEU
680239                    宁波港:集装箱吞吐量(预计)(月度:2022-10)       万TEU
680240                    宁波港:集装箱吞吐量(预计)(月度:2022-11)       万TEU
680241                    宁波港:集装箱吞吐量(预计)(月度:2022-12)       万TEU
682104                全国煤炭铁路日均装车:神华集团:实际(月度:2022-01)       车/日均
682105                全国煤炭铁路日均装车:神华集团:实际(月度:2022-02)       车/日均
682106                全国煤炭铁路日均装车:神华集团:实际(月度:2022-03)       车/日均
682107                全国煤炭铁路日均装车:神华集团:实际(月度:2022-04)       车/日均
682108                全国煤炭铁路日均装车:神华集团:实际(月度:2022-05)       车/日均
682109                全国煤炭铁路日均装车:神华集团:实际(月度:2022-06)       车/日均
682110                全国煤炭铁路日均装车:神华集团:实际(月度:2022-07)       车/日均
682111                全国煤炭铁路日均装车:神华集团:实际(月度:2022-08)       车/日均
682112                全国煤炭铁路日均装车:神华集团:实际(月度:2022-09)       车/日均
682113                全国煤炭铁路日均装车:神华集团:实际(月度:2022-10)       车/日均
682114                全国煤炭铁路日均装车:神华集团:实际(月度:2022-11)       车/日均
682115                全国煤炭铁路日均装车:神华集团:实际(月度:2022-12)       车/日均
684008                   中国国航:可用座位公里:当月值(月度:2022-01)     百万座位公里
684009                   中国国航:可用座位公里:当月值(月度:2022-02)     百万座位公里
684010                   中国国航:可用座位公里:当月值(月度:2022-03)     百万座位公里
684011                   中国国航:可用座位公里:当月值(月度:2022-04)     百万座位公里
684012                   中国国航:可用座位公里:当月值(月度:2022-05)     百万座位公里
684013                   中国国航:可用座位公里:当月值(月度:2022-06)     百万座位公里
684014                   中国国航:可用座位公里:当月值(月度:2022-07)     百万座位公里
684015                   中国国航:可用座位公里:当月值(月度:2022-08)     百万座位公里
684016                   中国国航:可用座位公里:当月值(月度:2022-09)     百万座位公里
684017                   中国国航:可用座位公里:当月值(月度:2022-10)     百万座位公里
684018                   中国国航:可用座位公里:当月值(月度:2022-11)     百万座位公里
684019                   中国国航:可用座位公里:当月值(月度:2022-12)     百万座位公里
684020                 中国国航:收费客公里:国内:当月值(月度:2022-01)      百万客公里
684021                 中国国航:收费客公里:国内:当月值(月度:2022-02)      百万客公里
684022                 中国国航:收费客公里:国内:当月值(月度:2022-03)      百万客公里
684023                 中国国航:收费客公里:国内:当月值(月度:2022-04)      百万客公里
684024                 中国国航:收费客公里:国内:当月值(月度:2022-05)      百万客公里
684025                 中国国航:收费客公里:国内:当月值(月度:2022-06)      百万客公里
684026                 中国国航:收费客公里:国内:当月值(月度:2022-07)      百万客公里
684027                 中国国航:收费客公里:国内:当月值(月度:2022-08)      百万客公里
684028                 中国国航:收费客公里:国内:当月值(月度:2022-09)      百万客公里
684029                 中国国航:收费客公里:国内:当月值(月度:2022-10)      百万客公里
684030                 中国国航:收费客公里:国内:当月值(月度:2022-11)      百万客公里
684031                 中国国航:收费客公里:国内:当月值(月度:2022-12)      百万客公里
685834           其中:子公司支付给少数股东的股利、利润(现金流量表)(三季度)(银行)          元
687282                        其中：优先股(资产负债表)(一季度)(银行)          元
687385                       应收融资租赁款(资产负债表)(一季度)(银行)          元
687386                       应收融资租赁款(资产负债表)(三季度)(银行)          元
690272           取得子公司及其他营业单位支付的现金净额(现金流量表)(三季度)(证券)          元
692498                     环旭电子:月度营收:当月值(月度:2022-01)          元
692499                     环旭电子:月度营收:当月值(月度:2022-02)          元
692500                     环旭电子:月度营收:当月值(月度:2022-03)          元
692501                     环旭电子:月度营收:当月值(月度:2022-04)          元
692502                     环旭电子:月度营收:当月值(月度:2022-05)          元
692503                     环旭电子:月度营收:当月值(月度:2022-06)          元
692504                     环旭电子:月度营收:当月值(月度:2022-07)          元
692505                     环旭电子:月度营收:当月值(月度:2022-08)          元
692506                     环旭电子:月度营收:当月值(月度:2022-09)          元
692507                     环旭电子:月度营收:当月值(月度:2022-10)          元
692508                     环旭电子:月度营收:当月值(月度:2022-11)          元
692509                     环旭电子:月度营收:当月值(月度:2022-12)          元
694005                        一般风险准备(资产负债表)(一季度)(保险)          元
694006                        一般风险准备(资产负债表)(三季度)(保险)          元
694011                       交易性金融负债(资产负债表)(一季度)(保险)          元
694012                       交易性金融负债(资产负债表)(三季度)(保险)          元
694019                  保户储金及投资款净增加额(现金流量表)(一季度)(保险)          元
694021                        保户质押贷款(资产负债表)(一季度)(保险)          元
694022                        保户质押贷款(资产负债表)(三季度)(保险)          元
694025                     偿还债务支付的现金(现金流量表)(一季度)(保险)          元
694031           其中:子公司吸收少数股东投资收到的现金(现金流量表)(一季度)(保险)          元
694033           其中:子公司支付给少数股东的股利、利润(现金流量表)(一季度)(保险)          元
694034           其中:子公司支付给少数股东的股利、利润(现金流量表)(三季度)(保险)          元
694058             分配股利、利润或偿付利息支付的现金(现金流量表)(一季度)(保险)          元
694062                加:期初现金及现金等价物余额(现金流量表)(一季度)(保险)          元
694064                     卖出回购金融资产款(资产负债表)(一季度)(保险)          元
694065                     卖出回购金融资产款(资产负债表)(三季度)(保险)          元
694066                     发行债券收到的现金(现金流量表)(一季度)(保险)          元
694067                     发行债券收到的现金(现金流量表)(三季度)(保险)          元
694068                     取得借款收到的现金(现金流量表)(一季度)(保险)          元
694071                   取得投资收益收到的现金(现金流量表)(一季度)(保险)          元
694075                   向中央银行借款净增加额(现金流量表)(三季度)(保险)          元
694076                     吸收投资收到的现金(现金流量表)(一季度)(保险)          元
694082     处置固定资产、无形资产和其他长期资产收回的现金净额(现金流量表)(一季度)(保险)          元
694084           处置子公司及其他营业单位收到的现金净额(现金流量表)(一季度)(保险)          元
694087               存放中央银行和同业款项净增加额(现金流量表)(三季度)(保险)          元
694092               客户存款和同业存放款项净增加额(现金流量表)(一季度)(保险)          元
694093               客户存款和同业存放款项净增加额(现金流量表)(三季度)(保险)          元
694094                   客户贷款及垫款净增加额(现金流量表)(一季度)(保险)          元
694095                   客户贷款及垫款净增加额(现金流量表)(三季度)(保险)          元
694116                        应付保单红利(资产负债表)(一季度)(保险)          元
694117                        应付保单红利(资产负债表)(三季度)(保险)          元
694172                        投资性房地产(资产负债表)(一季度)(保险)          元
694173                        投资性房地产(资产负债表)(三季度)(保险)          元
694174                       投资支付的现金(现金流量表)(一季度)(保险)          元
694178                 投资活动产生的现金流量净额(现金流量表)(一季度)(保险)          元
694180                    投资活动流出特殊项目(现金流量表)(一季度)(保险)          元
694181                    投资活动流出特殊项目(现金流量表)(三季度)(保险)          元
694182                    投资活动现金流入小计(现金流量表)(一季度)(保险)          元
694184                    投资活动现金流出小计(现金流量表)(一季度)(保险)          元
694186                          拆入资金(资产负债表)(一季度)(保险)          元
694187                          拆入资金(资产负债表)(三季度)(保险)          元
694188                          拆出资金(资产负债表)(一季度)(保险)          元
694189                          拆出资金(资产负债表)(三季度)(保险)          元
694196                     支付保单红利的现金(现金流量表)(一季度)(保险)          元
694197                     支付保单红利的现金(现金流量表)(三季度)(保险)          元
694198                支付其他与筹资活动有关的现金(现金流量表)(一季度)(保险)          元
694200                支付其他与经营活动有关的现金(现金流量表)(一季度)(保险)          元
694202                支付利息、手续费及佣金的现金(现金流量表)(一季度)(保险)          元
694204                支付原保险合同赔付款项的现金(现金流量表)(一季度)(保险)          元
694206                       支付的各项税费(现金流量表)(一季度)(保险)          元
694208               支付给职工以及为职工支付的现金(现金流量表)(一季度)(保险)          元
694210                收到其他与投资活动有关的现金(现金流量表)(一季度)(保险)          元
694212                收到其他与筹资活动有关的现金(现金流量表)(一季度)(保险)          元
694214                收到其他与经营活动有关的现金(现金流量表)(一季度)(保险)          元
694216                收到原保险合同保费取得的现金(现金流量表)(一季度)(保险)          元
694218                收取利息、手续费及佣金的现金(现金流量表)(一季度)(保险)          元
694219                收取利息、手续费及佣金的现金(现金流量表)(三季度)(保险)          元
694220                     收回投资收到的现金(现金流量表)(一季度)(保险)          元
694236                  期末现金及现金等价物余额(现金流量表)(一季度)(保险)          元
694242              汇率变动对现金及现金等价物的影响(现金流量表)(一季度)(保险)          元
694244                        独立账户负债(资产负债表)(一季度)(保险)          元
694245                        独立账户负债(资产负债表)(三季度)(保险)          元
694246                        独立账户资产(资产负债表)(一季度)(保险)          元
694247                        独立账户资产(资产负债表)(三季度)(保险)          元
694248                  现金及现金等价物净增加额(现金流量表)(一季度)(保险)          元
694256                 筹资活动产生的现金流量净额(现金流量表)(一季度)(保险)          元
694258                    筹资活动流出特殊项目(现金流量表)(一季度)(保险)          元
694259                    筹资活动流出特殊项目(现金流量表)(三季度)(保险)          元
694260                    筹资活动现金流入小计(现金流量表)(一季度)(保险)          元
694262                    筹资活动现金流出小计(现金流量表)(一季度)(保险)          元
694264                 经营活动产生的现金流量净额(现金流量表)(一季度)(保险)          元
694266                    经营活动流入特殊项目(现金流量表)(一季度)(保险)          元
694268                    经营活动流出特殊项目(现金流量表)(一季度)(保险)          元
694270                    经营活动现金流入小计(现金流量表)(一季度)(保险)          元
694272                    经营活动现金流出小计(现金流量表)(一季度)(保险)          元
694304                        衍生金融负债(资产负债表)(一季度)(保险)          元
694305                        衍生金融负债(资产负债表)(三季度)(保险)          元
694306                        衍生金融资产(资产负债表)(一季度)(保险)          元
694307                        衍生金融资产(资产负债表)(三季度)(保险)          元
694316                      质押贷款净增加额(现金流量表)(一季度)(保险)          元
694317                      质押贷款净增加额(现金流量表)(三季度)(保险)          元
694318       购建固定资产、无形资产和其他长期资产支付的现金(现金流量表)(一季度)(保险)          元
694336                          长期借款(资产负债表)(一季度)(保险)          元
694337                          长期借款(资产负债表)(三季度)(保险)          元
694642                       营业收入的特殊项目(利润表)(一季度)(银行)          元
694643                       营业收入的特殊项目(利润表)(三季度)(银行)          元
694734                        广深铁路:客运发送量(月度:2022-06)          人
694735                        广深铁路:客运发送量(月度:2022-12)          人
694736                 广深铁路:客运发送量:广深城际列车(月度:2022-06)          人
694737                 广深铁路:客运发送量:广深城际列车(月度:2022-12)          人
694738                    广深铁路:客运发送量:直通车(月度:2022-06)          人
694739                    广深铁路:客运发送量:直通车(月度:2022-12)          人
694740                    广深铁路:客运发送量:长途车(月度:2022-06)          人
694741                    广深铁路:客运发送量:长途车(月度:2022-12)          人
694940              其中:对联营企业和合营企业的投资收益(利润表)(一季度)(保险)          元
694985                       寿险责任准备金(资产负债表)(一季度)(保险)          元
694986                       寿险责任准备金(资产负债表)(三季度)(保险)          元
695018                   应收分保寿险责任准备金(资产负债表)(一季度)(保险)          元
695019                   应收分保寿险责任准备金(资产负债表)(三季度)(保险)          元
695026                应收分保长期健康险责任准备金(资产负债表)(一季度)(保险)          元
695027                应收分保长期健康险责任准备金(资产负债表)(三季度)(保险)          元
695037               归属于母公司所有者权益特殊项目(资产负债表)(一季度)(保险)          元
695076                    投资活动流入特殊项目(现金流量表)(一季度)(保险)          元
695077                    投资活动流入特殊项目(现金流量表)(三季度)(保险)          元
695105                       收到的税费返还(现金流量表)(一季度)(保险)          元
695106                       收到的税费返还(现金流量表)(三季度)(保险)          元
695147                    筹资活动流入特殊项目(现金流量表)(一季度)(保险)          元
695148                    筹资活动流入特殊项目(现金流量表)(三季度)(保险)          元
695215                    长期健康险责任准备金(资产负债表)(一季度)(保险)          元
695216                    长期健康险责任准备金(资产负债表)(三季度)(保险)          元
695527                 经营活动流出调整金额(现金流量表)(一季度)(一般工商业)          元
696118                     影响利润总额的特殊项目(利润表)(一季度)(证券)          元
696119                     影响利润总额的特殊项目(利润表)(三季度)(证券)          元
696236                         减:库存股(资产负债表)(三季度)(证券)          元
697128           处置子公司及其他营业单位收到的现金净额(现金流量表)(三季度)(银行)          元
697252                           永续债(资产负债表)(三季度)(银行)          元
698245           取得子公司及其他营业单位支付的现金净额(现金流量表)(一季度)(证券)          元
700486           取得子公司及其他营业单位支付的现金净额(现金流量表)(一季度)(保险)          元
700498           处置子公司及其他营业单位收到的现金净额(现金流量表)(三季度)(保险)          元
700627                   收到再保险业务现金净额(现金流量表)(一季度)(保险)          元
702250                        其他权益工具(资产负债表)(三季度)(保险)          元
704751                       负债的调整金额(资产负债表)(三季度)(证券)          元
704762                       资产的调整金额(资产负债表)(三季度)(证券)          元
707138                    筹资活动流出特殊项目(现金流量表)(一季度)(证券)          元
707139                    筹资活动流出特殊项目(现金流量表)(三季度)(证券)          元
708077                   影响净利润的调整金额(利润表)(三季度)(一般工商业)          元
708183            筹资活动现金流量净额的调整金额(现金流量表)(一季度)(一般工商业)          元
708264                 非流动负债的调整项目(资产负债表)(三季度)(一般工商业)          元
710944                    投资活动流出特殊项目(现金流量表)(一季度)(证券)          元
710976                    筹资活动流入特殊项目(现金流量表)(三季度)(证券)          元
711948                        中煤能源:商品煤产量(月度:2022-01)          吨
711949                        中煤能源:商品煤产量(月度:2022-02)          吨
711950                        中煤能源:商品煤产量(月度:2022-03)          吨
711951                        中煤能源:商品煤产量(月度:2022-04)          吨
711952                        中煤能源:商品煤产量(月度:2022-05)          吨
711953                        中煤能源:商品煤产量(月度:2022-06)          吨
711954                        中煤能源:商品煤产量(月度:2022-07)          吨
711955                        中煤能源:商品煤产量(月度:2022-08)          吨
711956                        中煤能源:商品煤产量(月度:2022-09)          吨
711957                        中煤能源:商品煤产量(月度:2022-10)          吨
711958                        中煤能源:商品煤产量(月度:2022-11)          吨
711959                        中煤能源:商品煤产量(月度:2022-12)          吨
711963                全国煤炭铁路日均装车:中煤集团:实际(月度:2022-01)       车/日均
711964                全国煤炭铁路日均装车:中煤集团:实际(月度:2022-02)       车/日均
711965                全国煤炭铁路日均装车:中煤集团:实际(月度:2022-03)       车/日均
711966                全国煤炭铁路日均装车:中煤集团:实际(月度:2022-04)       车/日均
711967                全国煤炭铁路日均装车:中煤集团:实际(月度:2022-05)       车/日均
711968                全国煤炭铁路日均装车:中煤集团:实际(月度:2022-06)       车/日均
711969                全国煤炭铁路日均装车:中煤集团:实际(月度:2022-07)       车/日均
711970                全国煤炭铁路日均装车:中煤集团:实际(月度:2022-08)       车/日均
711971                全国煤炭铁路日均装车:中煤集团:实际(月度:2022-09)       车/日均
711972                全国煤炭铁路日均装车:中煤集团:实际(月度:2022-10)       车/日均
711973                全国煤炭铁路日均装车:中煤集团:实际(月度:2022-11)       车/日均
711974                全国煤炭铁路日均装车:中煤集团:实际(月度:2022-12)       车/日均
716584           其中:子公司支付给少数股东的股利、利润(现金流量表)(一季度)(银行)          元
716606                         减:库存股(资产负债表)(一季度)(银行)          元
716607                         减:库存股(资产负债表)(三季度)(银行)          元
727251                 经营活动流入调整金额(现金流量表)(三季度)(一般工商业)          元
727672                      持续经营净利润(利润表)(三季度)(一般工商业)          元
727813        影响现金及现金等价物净增加额的调整金额(现金流量表)(三季度)(一般工商业)          元
734295             负债和所有者权益合计调整金额(资产负债表)(三季度)(一般工商业)          元
734306                    资产的调整金额(资产负债表)(三季度)(一般工商业)          元
738292                  影响利润总额的特殊项目(利润表)(一季度)(一般工商业)          元
740930                   影响净利润的调整金额(利润表)(一季度)(一般工商业)          元
756942                  影响营业利润的调整金额(利润表)(一季度)(一般工商业)          元

[output truncated; full output: C:\Users\jrtat\AppData\Local\Temp\dsh-subprocess-8oWUN5\dsh-subprocess-16068-2-dfa81b580071-stdout.log]
```

### 14. tool · `+26.0s`（距上一条 +3.0s）

**↳ `pwsh` 返回**

```text
year
2022    7295
Name: count, dtype: int64
--- industry
industry
信息传输、软件和信息技术服务业         671
医药制造业                   473
专用设备制造业                 463
化学原料和化学制品制造业            390
消费电子及电气业                374
商业电气机械和器材制造业            335
房地产业                    308
金融业                     305
批发和零售业                  288
食品饮料业                   265
汽车制造业                   242
通用设备制造业                 229
电力、热力、燃气及水生产和供应业        203
纺织鞋服业                   188
交通运输、仓储和邮政业             184
半导体业                    179
建筑业                     164
金属冶炼和压延加工业              157
采矿业                     147
非金属矿物制品业                139
科学研究和技术服务业              136
通信传输设备业                 126
租赁和商务服务业                124
金属制品业                   121
橡胶和塑料制品业                114
水利、环境和公共设施管理业           109
铁路、船舶、航空航天和其他运输设备制造业    106
仪器仪表制造业                  97
文化、体育和娱乐业                91
教育                       61
其他制造业                    55
农、林、牧、渔业                 52
造纸和纸制品业                  51
家具制造业                    45
文教、工美、体育和娱乐用品制造业         40
印刷和记录媒介复制业               37
化学纤维制造业                  36
住宿和餐饮业                   35
综合                       34
卫生和社会工作                  31
废弃资源综合利用业                27
石油加工、炼焦和核燃料加工业           24
木材加工和木、竹、藤、棕、草制品业        11
居民服务、修理和其他服务业             4

```

### 15. assistant · `+29.0s`（距上一条 +3.0s）

<details><summary>思考</summary>

```markdown
Industry: 纺织鞋服业 (188 companies in 2022). Good.

Now field names for R&D investment ratio, net profit, market cap. Need to find in operation tables. Let's search targetNames containing '研发' and '净利润' and '市值'.

Also policy: policy_release_status has industryId, industry, targetName, value, year, province. This could be "policy count per province per industry". Let's inspect.

The operation tables are huge (34MB, 70MB, 65MB). Let's search distinct target names matching keywords. Better: read targetName column only from company_operation_status.csv and filter.

Actually the data model likely: company_operation_status is cross-sectional (year-level?) with year column. company_operation_yearly_status has no year column but bmCode,targetName,value - maybe used for yearly metrics but no year? Hmm.

Let's check targets containing keywords.
```

</details>

**`pwsh`**

```powershell
python -c "
import pandas as pd
for f in ['database/enterprise/company_operation_status.csv','database/enterprise/company_operation_yearly_status.csv','database/enterprise/company_operation_status_detail.csv']:
    df=pd.read_csv(f, usecols=['targetName'])
    u=df['targetName'].dropna().unique()
    print('===',f,'n_unique',len(u),'rows',len(df))
    for kw in ['研发','净利润','市值','总市值']:
        m=[x for x in u if kw in str(x)]
        print('KW',kw,len(m), m[:15])
"
```

**`pwsh`**

```powershell
python -c "
import pandas as pd
df=pd.read_csv('database/policy/policy_release_status.csv')
print(df.shape)
print(df.head(10).to_string())
print('--- industries')
print(df['industry'].value_counts().head(50).to_string())
print('--- targets')
print(df['targetName'].value_counts().head(30).to_string())
print('--- provinces')
print(df['province'].value_counts().head(40).to_string())
"
```

### 16. tool · `+34.0s`（距上一条 +5.0s）

**↳ `pwsh` 返回**

```text
=== database/enterprise/company_operation_status.csv n_unique 1012 rows 353438
KW 研发 35 ['研发投入总额', '研发投入同比变化率', '研发投入占比', '研发投入占比增减幅', '研发资本化金额', '资本化研发同比变化率', '研发人员数量', '研发人员数量同比增减幅', '研发人员比例', '研发投入', '研发费用同比增减幅', '研发费用占比增减幅', '资本化研发投入', '研发人员总数', '研发人员占员工比']
KW 净利润 25 ['净利润额', '净利润同比增减幅', '净利润金额', '净利润同比变化率', '净利润总额', '净利润', '净利润(净亏损以“－”号填列)(利润表)(半年度)(银行)', '净利润(净亏损以“－”号填列)(利润表)(年报)(银行)', '归属于母公司所有者(或股东)的净利润(利润表)(半年度)(银行)', '归属于母公司所有者(或股东)的净利润(利润表)(年报)(银行)', '持续经营净利润(利润表)(年报)(银行)', '净利润(净亏损以“－”号填列)(利润表)(半年度)(一般工商业)', '净利润(净亏损以“－”号填列)(利润表)(年报)(一般工商业)', '归属于母公司所有者(或股东)的净利润(利润表)(半年度)(一般工商业)', '归属于母公司所有者(或股东)的净利润(利润表)(年报)(一般工商业)']
KW 市值 4 ['公司市值', '公司总市值', '市值', '市值(年度:取年末最后交易日所在月)']
KW 总市值 1 ['公司总市值']
=== database/enterprise/company_operation_yearly_status.csv n_unique 1353 rows 669169
KW 研发 2 ['研发支出(资产负债表)(年报)(一般工商业)', '研发支出(资产负债表)(半年度)(一般工商业)']
KW 净利润 28 ['净利润(净亏损以“－”号填列)(利润表)(半年度)(银行)', '净利润(净亏损以“－”号填列)(利润表)(年报)(银行)', '归属于母公司所有者(或股东)的净利润(利润表)(半年度)(银行)', '归属于母公司所有者(或股东)的净利润(利润表)(年报)(银行)', '持续经营净利润(利润表)(年报)(银行)', '净利润(净亏损以“－”号填列)(利润表)(半年度)(一般工商业)', '净利润(净亏损以“－”号填列)(利润表)(年报)(一般工商业)', '归属于母公司所有者(或股东)的净利润(利润表)(半年度)(一般工商业)', '归属于母公司所有者(或股东)的净利润(利润表)(年报)(一般工商业)', '持续经营净利润(利润表)(年报)(一般工商业)', '终止经营净利润(利润表)(年报)(一般工商业)', '其中:被合并方在合并前实现的净利润(利润表)(年报)(一般工商业)', '影响净利润分配的特殊项目(利润表)(半年度)(一般工商业)', '影响净利润分配的特殊项目(利润表)(年报)(一般工商业)', '净利润(净亏损以“－”号填列)(利润表)(半年度)(证券)']
KW 市值 1 ['市值(年度:取年末最后交易日所在月)']
KW 总市值 0 []
=== database/enterprise/company_operation_status_detail.csv n_unique 1707 rows 781772
KW 研发 2 ['研发支出(资产负债表)(一季度)(一般工商业)', '研发支出(资产负债表)(三季度)(一般工商业)']
KW 净利润 25 ['净利润(净亏损以“－”号填列)(利润表)(一季度)(银行)', '净利润(净亏损以“－”号填列)(利润表)(三季度)(银行)', '归属于母公司所有者(或股东)的净利润(利润表)(一季度)(银行)', '归属于母公司所有者(或股东)的净利润(利润表)(三季度)(银行)', '净利润(净亏损以“－”号填列)(利润表)(一季度)(一般工商业)', '净利润(净亏损以“－”号填列)(利润表)(三季度)(一般工商业)', '归属于母公司所有者(或股东)的净利润(利润表)(一季度)(一般工商业)', '归属于母公司所有者(或股东)的净利润(利润表)(三季度)(一般工商业)', '影响净利润分配的特殊项目(利润表)(一季度)(一般工商业)', '影响净利润分配的特殊项目(利润表)(三季度)(一般工商业)', '净利润(净亏损以“－”号填列)(利润表)(一季度)(证券)', '净利润(净亏损以“－”号填列)(利润表)(三季度)(证券)', '归属于母公司所有者(或股东)的净利润(利润表)(一季度)(证券)', '归属于母公司所有者(或股东)的净利润(利润表)(三季度)(证券)', '净利润(净亏损以“－”号填列)(利润表)(一季度)(保险)']
KW 市值 12 ['市值(月度:2022-01)', '市值(月度:2022-02)', '市值(月度:2022-03)', '市值(月度:2022-04)', '市值(月度:2022-05)', '市值(月度:2022-06)', '市值(月度:2022-07)', '市值(月度:2022-08)', '市值(月度:2022-09)', '市值(月度:2022-10)', '市值(月度:2022-11)', '市值(月度:2022-12)']
KW 总市值 0 []

```

### 17. tool · `+36.0s`（距上一条 +2.0s）

**↳ `pwsh` 返回**

```text
(7792, 9)
   id  industryId industry               targetName  value          createTime          updateTime  year province
0   1         NaN      NaN                   发布政策数量    602  17/9/2025 11:04:50  17/9/2025 11:04:50  2022      NaN
1   2         NaN      NaN                国务院政策政策数量     23  17/9/2025 11:04:50  17/9/2025 11:04:50  2022      NaN
2   3         NaN      NaN                 地方政策政策数量    392  17/9/2025 11:04:50  17/9/2025 11:04:50  2022      NaN
3   4         NaN      NaN                 部委政策政策数量    187  17/9/2025 11:04:50  17/9/2025 11:04:50  2022      NaN
4   5         NaN      NaN         工业和信息化部办公厅发布政策数量     27  17/9/2025 11:04:50  17/9/2025 11:04:50  2022      NaN
5   6         NaN      NaN  国务院国有资产监督管理委员会办公厅发布政策数量      1  17/9/2025 11:04:50  17/9/2025 11:04:50  2022      NaN
6   7         NaN      NaN      国家市场监督管理总局办公厅发布政策数量      3  17/9/2025 11:04:51  17/9/2025 11:04:51  2022      NaN
7   8         NaN      NaN         国家知识产权局办公室发布政策数量      6  17/9/2025 11:04:51  17/9/2025 11:04:51  2022      NaN
8   9         NaN      NaN            中共中央办公厅发布政策数量      5  17/9/2025 11:04:51  17/9/2025 11:04:51  2022      NaN
9  10         NaN      NaN             国务院办公厅发布政策数量     12  17/9/2025 11:04:51  17/9/2025 11:04:51  2022      NaN
--- industries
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
造纸和纸制品业                  76
纺织鞋服业                    68
金属制品业                    66
制造业                      65
化学纤维制造业                  63
租赁和商务服务业                 57
家具制造业                    56
食品饮料业                    54
文教、工美、体育和娱乐用品制造业         49
居民服务、修理和其他服务业            48
住宿和餐饮业                   42
电气机械和器材制造业               42
消费电子及电气业                 37
木材加工和木、竹、藤、棕、草制品业        33
商业电气机械和器材制造业             31
印刷和记录媒介复制业               22
计算机、通信和其他电子设备制造业         22
综合                       18
开采辅助活动                   16
工业设计                     16
--- targets
targetName
地方政策政策数量                       771
政策数量                           740
地方政策-湖南省人民政府办公厅政策数量             78
地方政策-山东省发展和改革委员会政策数量            76
地方政策-四川省人民政府政策数量                66
地方政策-上海市经济和信息化委员会政策数量           60
地方政策-海南省工业和信息化厅政策数量             60
地方政策-辽宁省人民政府政策数量                56
地方政策-河北省人民政府办公厅政策数量             56
地方政策-河南省人民政府办公厅政策数量             54
地方政策-四川省经济和信息化厅政策数量             54
地方政策-四川省人民政府办公厅政策数量             54
地方政策-海南省财政厅政策数量                 54
地方政策-成都市经济和信息化局政策数量             52
部委政策政策数量                        51
地方政策-云南省发展和改革委员会政策数量            50
地方政策-江西省人民政府政策数量                50
地方政策-云南省工业和信息化厅政策数量             48
地方政策-云南省人民政府办公厅政策数量             48
地方政策-深圳市人民政府政策数量                48
地方政策-湖南省人民政府政策数量                46
地方政策-四川省财政厅政策数量                 44
地方政策-上海市人民政府政策数量                44
地方政策-贵州省人民政府政策数量                44
地方政策-广西壮族自治区人民政府办公厅政策数量         44
地方政策-新疆维吾尔自治区科技厅政策数量            44
部委政策-工业和信息化部政策数量                43
地方政策-上海市发展和改革委员会政策数量            42
地方政策-上海市科学技术委员会政策数量             40
地方政策-湖南省第十三届人民代表大会常务委员会政策数量     40
--- provinces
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

```

### 18. assistant · `+40.0s`（距上一条 +4.0s）

<details><summary>思考</summary>

```markdown
Policy_release_status has industry = 纺织鞋服业 with 68 rows, province. Let's look at those rows to understand: likely targetName = '政策数量' etc with province counts. We need provinces covered by textile/footwear/apparel industry policies — likely provinces where policies exist for industry 纺织鞋服业 in policy_resource.csv. But policy_release_status aggregates counts per province maybe per targetName. Let's see rows where industry == 纺织鞋服业.

Also policy_resource has industry column (may have comma separated list) and province. The task says "scope limited to provinces covered by textile, footwear and apparel industry-related policies". So probably from policy_resource where industry contains 纺织鞋服业 → set of provinces. Or from policy_release_status. Let's inspect both.

Also financial fields: R&D investment ratio is '研发投入占比' and market cap '公司市值'. Need to check which table contains them per bmCode with year. company_operation_status has year + wide target names including 研发投入占比, 公司市值, 净利润额? Let's check unique targets in that file for exact values.

Let's inspect.
```

</details>

**`pwsh`**

```powershell
python -c "
import pandas as pd
df=pd.read_csv('database/enterprise/company_operation_status.csv', usecols=['year','targetName','targetUnit','value'])
print(df['year'].value_counts().head())
for kw in ['研发投入占比','公司市值','净利润额','净利润金额','净利润总额','市值']:
    sub=df[df['targetName']==kw]
    print('TARGET',kw,'rows',len(sub),'units',sub['targetUnit'].unique()[:5],'years',sub['year'].unique()[:10])
    print(sub.head(3).to_string())
"
```

**`pwsh`**

```powershell
python -c "
import pandas as pd
df=pd.read_csv('database/policy/policy_release_status.csv')
sub=df[df['industry']=='纺织鞋服业']
print(sub.shape)
print(sub['province'].value_counts().to_string())
print('--- targetNames')
print(sub['targetName'].value_counts().to_string())
print('--- sample')
print(sub.head(20).to_string())
"
```

### 19. tool · `+43.0s`（距上一条 +3.0s）

**↳ `pwsh` 返回**

```text
year
2022    353438
Name: count, dtype: int64
TARGET 研发投入占比 rows 2753 units <ArrowStringArray>
['%']
Length: 1, dtype: str years [2022]
     year targetName targetUnit  value
11   2022     研发投入占比          %    NaN
59   2022     研发投入占比          %   0.12
155  2022     研发投入占比          %   3.71
TARGET 公司市值 rows 2700 units <ArrowStringArray>
['千万元', '万元', '十万元', '亿元', '百万元']
Length: 5, dtype: str years [2022]
     year targetName targetUnit     value
19   2022       公司市值        千万元   21700.0
67   2022       公司市值        千万元   15740.0
115  2022       公司市值         万元  200000.0
TARGET 净利润额 rows 1061 units <ArrowStringArray>
['十万元', '万元', '百万元', '千万元', '元']
Length: 5, dtype: str years [2022]
     year targetName targetUnit         value
1    2022       净利润额        十万元  455160.69520
49   2022       净利润额        十万元  375509.73260
193  2022       净利润额         万元   44804.18883
TARGET 净利润金额 rows 2755 units <ArrowStringArray>
['百万元', '万元', '千万元', '元', '十万元']
Length: 5, dtype: str years [2022]
     year targetName targetUnit          value
97   2022      净利润金额        百万元    -595.953812
145  2022      净利润金额         万元  -16094.495010
337  2022      净利润金额         万元  246801.846637
TARGET 净利润总额 rows 1044 units <ArrowStringArray>
['百万元', '千万元', '万元', '十万元', '元']
Length: 5, dtype: str years [2022]
     year targetName targetUnit       value
241  2022      净利润总额        百万元   -6.328996
289  2022      净利润总额        百万元 -847.262664
961  2022      净利润总额        千万元  247.269283
TARGET 市值 rows 1359 units <ArrowStringArray>
['万元', '十万元', '百万元', '千万元', '亿元']
Length: 5, dtype: str years [2022]
      year targetName targetUnit      value
355   2022         市值         万元  3100000.0
691   2022         市值        十万元    83000.0
1027  2022         市值        百万元    22000.0

```

### 20. tool · `+45.0s`（距上一条 +2.0s）

**↳ `pwsh` 返回**

```text
(68, 9)
province
四川省         5
广东省         4
山东省         3
湖南省         3
福建省         3
新疆维吾尔自治区    3
陕西省         3
上海市         3
广西壮族自治区     3
辽宁省         3
河北省         3
--- targetNames
targetName
政策数量                             12
地方政策政策数量                         12
地方政策-广东省人民政府办公厅政策数量               2
地方政策-福建省工业和信息化厅政策数量               2
地方政策-上海市经济和信息化委员会政策数量             2
地方政策-四川省人民政府政策数量                  2
地方政策-深圳市人民政府政策数量                  2
地方政策-辽宁省人民政府政策数量                  2
地方政策-成都市经济和信息化局政策数量               2
地方政策-广西壮族自治区人民政府办公厅政策数量           2
地方政策-山东省发展和改革委员会政策数量              2
地方政策-湖南省工业和信息化厅   政策数量            2
地方政策-陕西省淘汰落后产能工作协调领导小组办公室政策数量     2
地方政策-四川省人民政府办公厅政策数量               2
地方政策-河北省人民政府办公厅政策数量               2
地方政策-新疆维吾尔自治区科技厅政策数量              2
部委政策政策数量                          1
国务院政策政策数量                         1
部委政策-生态环境部政策数量                    1
部委政策-国家发展和改革委员会政策数量               1
部委政策-工业和信息化部政策数量                  1
部委政策-交通运输部政策数量                    1
部委政策-住房和城乡建设部政策数量                 1
部委政策-农业农村部政策数量                    1
部委政策-人力资源社会保障部政策数量                1
部委政策-商务部政策数量                      1
部委政策-消费品工业司政策数量                   1
部委政策-工业和信息化部办公厅政策数量               1
部委政策-国家知识产权局政策数量                  1
部委政策-国家药品监督管理局政策数量                1
国务院政策-国务院办公厅政策数量                  1
部委政策-国家发展改革委政策数量                  1
--- sample
        id  industryId industry             targetName  value          createTime           updateTime  year province
501    503        15.0    纺织鞋服业                   政策数量     21  17/9/2025 11:05:29  21/10/2025 13:26:53  2022      NaN
1079  1082        15.0    纺织鞋服业               地方政策政策数量     14  17/9/2025 11:06:03  21/10/2025 13:26:53  2022      NaN
1114  1117        15.0    纺织鞋服业               部委政策政策数量      6  17/9/2025 11:06:05  21/10/2025 13:26:53  2022      NaN
1139  1142        15.0    纺织鞋服业              国务院政策政策数量      1  17/9/2025 11:06:07  21/10/2025 13:26:53  2022      NaN
1265  1269        15.0    纺织鞋服业    地方政策-广东省人民政府办公厅政策数量      1  17/9/2025 11:06:16  21/10/2025 13:26:53  2022      NaN
1323  1327        15.0    纺织鞋服业    地方政策-福建省工业和信息化厅政策数量      1  17/9/2025 11:06:20  21/10/2025 13:26:53  2022      NaN
1763  1767        15.0    纺织鞋服业  地方政策-上海市经济和信息化委员会政策数量      1  17/9/2025 11:06:46  21/10/2025 13:26:53  2022      NaN
1949  1953        15.0    纺织鞋服业       地方政策-四川省人民政府政策数量      1  17/9/2025 11:06:57  21/10/2025 13:26:53  2022      NaN
1972  1976        15.0    纺织鞋服业         部委政策-生态环境部政策数量      2  17/9/2025 11:06:58  21/10/2025 13:26:53  2022      NaN
1988  1992        15.0    纺织鞋服业    部委政策-国家发展和改革委员会政策数量      1  17/9/2025 11:06:59  21/10/2025 13:26:53  2022      NaN
1999  2003        15.0    纺织鞋服业       部委政策-工业和信息化部政策数量      4  17/9/2025 11:06:59  21/10/2025 13:26:53  2022      NaN
2007  2011        15.0    纺织鞋服业         部委政策-交通运输部政策数量      1  17/9/2025 11:07:00  21/10/2025 13:26:53  2022      NaN
2022  2026        15.0    纺织鞋服业      部委政策-住房和城乡建设部政策数量      1  17/9/2025 11:07:01  21/10/2025 13:26:53  2022      NaN
2037  2041        15.0    纺织鞋服业         部委政策-农业农村部政策数量      1  17/9/2025 11:07:02  21/10/2025 13:26:53  2022      NaN
2136  2140        15.0    纺织鞋服业     部委政策-人力资源社会保障部政策数量      1  17/9/2025 11:07:07  21/10/2025 13:26:53  2022      NaN
2146  2150        15.0    纺织鞋服业           部委政策-商务部政策数量      2  17/9/2025 11:07:08  21/10/2025 13:26:53  2022      NaN
2254  2258        15.0    纺织鞋服业        部委政策-消费品工业司政策数量      2  17/9/2025 11:07:16  21/10/2025 13:26:53  2022      NaN
2258  2262        15.0    纺织鞋服业    部委政策-工业和信息化部办公厅政策数量      2  17/9/2025 11:07:16  21/10/2025 13:26:53  2022      NaN
2309  2313        15.0    纺织鞋服业       地方政策-深圳市人民政府政策数量      1  17/9/2025 11:07:20  21/10/2025 13:26:53  2022      NaN
2348  2352        15.0    纺织鞋服业       部委政策-国家知识产权局政策数量      1  17/9/2025 11:07:22  21/10/2025 13:26:53  2022      NaN

```

### 21. assistant · `+49.0s`（距上一条 +4.0s）

<details><summary>思考</summary>

```markdown
policy_release_status rows with industry=纺织鞋服业 have province NaN mostly? The value_counts showed provinces with 5,4,3 etc. But sample shows province NaN. There must be another set of rows: maybe province-level counts with targetName="政策数量" and province filled, total 68 rows? Wait value_counts of province in sub shows only 11 provinces totaling? 5+4+3*9 = 36. The rest NaN (32). Hmm and targetNames "政策数量" 12 rows, "地方政策政策数量" 12. Some rows with province set.

Actually wait, province value_counts shows 四川省 5, 广东省 4, etc. Those probably correspond to targetName "地方政策-XX" rows where province is set? But sample shows province NaN for 地方政策-广东省... Hmm. Perhaps there are duplicates: one set with province NaN (aggregated by issuer) and another set with province filled. 68 = 32 target-based + 36 province rows? Let's inspect explicitly.

Better approach: policy_resource.csv is the raw policy list with industry field. For policies related to textile/footwear/apparel, get provinces. That's likely the intended "provinces covered by textile, footwear and apparel industry-related policies". Let's inspect policy_resource industry values and how textile appears.

Let's examine policy_release_status sub fully to understand province rows; and policy_resource for 纺织 in industry.
```

</details>

**`pwsh`**

```powershell
python -c "
import pandas as pd
df=pd.read_csv('database/policy/policy_release_status.csv')
sub=df[df['industry']=='纺织鞋服业']
print(sub[['id','targetName','value','year','province']].to_string())
"
```

**`pwsh`**

```powershell
python -c "
import pandas as pd
df=pd.read_csv('database/policy/policy_resource.csv', usecols=['id','title','writtenDate','publishDate','policyClassification','province','city','industry'])
print(df.shape)
print(df['industry'].head(20).tolist())
m=df['industry'].astype(str).str.contains('纺织', na=False)
print('textile rows', m.sum())
print(df[m]['province'].value_counts(dropna=False).to_string())
print(df[m][['title','publishDate','province','industry']].head(30).to_string())
"
```

### 22. tool · `+52.0s`（距上一条 +3.0s）

**↳ `pwsh` 返回**

```text
        id                     targetName  value  year  province
501    503                           政策数量     21  2022       NaN
1079  1082                       地方政策政策数量     14  2022       NaN
1114  1117                       部委政策政策数量      6  2022       NaN
1139  1142                      国务院政策政策数量      1  2022       NaN
1265  1269            地方政策-广东省人民政府办公厅政策数量      1  2022       NaN
1323  1327            地方政策-福建省工业和信息化厅政策数量      1  2022       NaN
1763  1767          地方政策-上海市经济和信息化委员会政策数量      1  2022       NaN
1949  1953               地方政策-四川省人民政府政策数量      1  2022       NaN
1972  1976                 部委政策-生态环境部政策数量      2  2022       NaN
1988  1992            部委政策-国家发展和改革委员会政策数量      1  2022       NaN
1999  2003               部委政策-工业和信息化部政策数量      4  2022       NaN
2007  2011                 部委政策-交通运输部政策数量      1  2022       NaN
2022  2026              部委政策-住房和城乡建设部政策数量      1  2022       NaN
2037  2041                 部委政策-农业农村部政策数量      1  2022       NaN
2136  2140             部委政策-人力资源社会保障部政策数量      1  2022       NaN
2146  2150                   部委政策-商务部政策数量      2  2022       NaN
2254  2258                部委政策-消费品工业司政策数量      2  2022       NaN
2258  2262            部委政策-工业和信息化部办公厅政策数量      2  2022       NaN
2309  2313               地方政策-深圳市人民政府政策数量      1  2022       NaN
2348  2352               部委政策-国家知识产权局政策数量      1  2022       NaN
2358  2362             部委政策-国家药品监督管理局政策数量      1  2022       NaN
2383  2387               地方政策-辽宁省人民政府政策数量      1  2022       NaN
2720  2724            地方政策-成都市经济和信息化局政策数量      1  2022       NaN
2741  2745        地方政策-广西壮族自治区人民政府办公厅政策数量      1  2022       NaN
2808  2812           地方政策-山东省发展和改革委员会政策数量      1  2022       NaN
2849  2853         地方政策-湖南省工业和信息化厅   政策数量      1  2022       NaN
3024  3028               国务院政策-国务院办公厅政策数量      1  2022       NaN
3063  3067  地方政策-陕西省淘汰落后产能工作协调领导小组办公室政策数量      1  2022       NaN
3092  3096               部委政策-国家发展改革委政策数量      1  2022       NaN
3155  3160            地方政策-四川省人民政府办公厅政策数量      1  2022       NaN
3316  3321            地方政策-河北省人民政府办公厅政策数量      1  2022       NaN
3781  3786           地方政策-新疆维吾尔自治区科技厅政策数量      1  2022       NaN
4117  4122                           政策数量      1  2022       山东省
4170  4175                       地方政策政策数量      1  2022       山东省
4226  4231           地方政策-山东省发展和改革委员会政策数量      1  2022       山东省
4336  4341                           政策数量      1  2022       湖南省
4400  4405                       地方政策政策数量      1  2022       湖南省
4486  4491         地方政策-湖南省工业和信息化厅   政策数量      1  2022       湖南省
4949  4954                           政策数量      2  2022       广东省
5013  5018                       地方政策政策数量      2  2022       广东省
5049  5054            地方政策-广东省人民政府办公厅政策数量      1  2022       广东省
5124  5129               地方政策-深圳市人民政府政策数量      1  2022       广东省
5393  5398                           政策数量      1  2022       福建省
5411  5416                       地方政策政策数量      1  2022       福建省
5430  5435            地方政策-福建省工业和信息化厅政策数量      1  2022       福建省
5554  5559                           政策数量      3  2022       四川省
5640  5645                       地方政策政策数量      3  2022       四川省
5739  5744               地方政策-四川省人民政府政策数量      1  2022       四川省
5781  5786            地方政策-成都市经济和信息化局政策数量      1  2022       四川省
5800  5805            地方政策-四川省人民政府办公厅政策数量      1  2022       四川省
5875  5880                           政策数量      1  2022  新疆维吾尔自治区
5893  5898                       地方政策政策数量      1  2022  新疆维吾尔自治区
5915  5920           地方政策-新疆维吾尔自治区科技厅政策数量      1  2022  新疆维吾尔自治区
6602  6607                           政策数量      1  2022       陕西省
6636  6641                       地方政策政策数量      1  2022       陕西省
6663  6668  地方政策-陕西省淘汰落后产能工作协调领导小组办公室政策数量      1  2022       陕西省
6887  6892                           政策数量      1  2022       上海市
6929  6935                       地方政策政策数量      1  2022       上海市
6964  6971          地方政策-上海市经济和信息化委员会政策数量      1  2022       上海市
7391  7399                           政策数量      1  2022   广西壮族自治区
7412  7420                       地方政策政策数量      1  2022   广西壮族自治区
7436  7444        地方政策-广西壮族自治区人民政府办公厅政策数量      1  2022   广西壮族自治区
7532  7540                           政策数量      1  2022       辽宁省
7545  7553                       地方政策政策数量      1  2022       辽宁省
7574  7582               地方政策-辽宁省人民政府政策数量      1  2022       辽宁省
7718  7726                           政策数量      1  2022       河北省
7760  7768                       地方政策政策数量      1  2022       河北省
7787  7795            地方政策-河北省人民政府办公厅政策数量      1  2022       河北省

```

### 23. tool · `+54.0s`（距上一条 +2.0s）

**↳ `pwsh` 返回**

```text
(1129, 8)
['化学原料和化学制品制造业；非金属矿物制品业；橡胶和塑料制品业；金属制品业；金属冶炼和压延加工业；化学纤维制造业；石油加工、炼焦和核燃料加工业；造纸和纸制品业；木材加工和木、竹、藤、棕、草制品业', '科学研究和技术服务业', '教育', '信息传输、软件和信息技术服务业；互联网和相关服务；半导体业；通信传输设备业；科学研究和技术服务业', '科学研究和技术服务业', '房地产业；建筑业；交通运输、仓储和邮政业；商业电气机械和器材制造业；信息传输、软件和信息技术服务业；金融业；科学研究和技术服务业', '化学原料和化学制品制造业；石油加工、炼焦和核燃料加工业；非金属矿物制品业；金属冶炼和压延加工业；电力、热力、燃气及水生产和供应业；交通运输、仓储和邮政业；建筑业；农、林、牧、渔业；造纸和纸制品业；印刷和记录媒介复制业；家具制造业；橡胶和塑料制品业；通用设备制造业；专用设备制造业；汽车制造业；铁路、船舶、航空航天和其他运输设备制造业；电气机械和器材制造业；计算机、通信和其他电子设备制造业；仪器仪表制造业；其他制造业；废弃资源综合利用业；木材加工和木、竹、藤、棕、草制品业；水利、环境和公共设施管理业；卫生和社会工作；教育；金融业；批发和零售业；住宿和餐饮业；房地产业；租赁和商务服务业；科学研究和技术服务业；文化、体育和娱乐业；居民服务、修理和其他服务业；互联网和相关服务；电信、广播电视和卫星传输服务；信息传输、软件和信息技术服务业；开采辅助活动；综合', '电力、热力、燃气及水生产和供应业', '信息传输、软件和信息技术服务业', '信息传输、软件和信息技术服务业', '农、林、牧、渔业', '化学原料和化学制品制造业；专用设备制造业；通用设备制造业；汽车制造业；半导体业；通信传输设备业；非金属矿物制品业；橡胶和塑料制品业；金属制品业；铁路、船舶、航空航天和其他运输设备制造业；仪器仪表制造业；其他制造业；化学纤维制造业；石油加工、炼焦和核燃料加工业；废弃资源综合利用业', '科学研究和技术服务业', '电力、热力、燃气及水生产和供应业；汽车制造业；交通运输、仓储和邮政业；化学原料和化学制品制造业；专用设备制造业；通用设备制造业', '消费电子及电气业；汽车制造业；纺织鞋服业；专用设备制造业；通用设备制造业；通信传输设备业；半导体业；其他制造业', '信息传输、软件和信息技术服务业', '金融业', '信息传输、软件和信息技术服务业；互联网和相关服务；通信传输设备业；电信、广播电视和卫星传输服务', '电力、热力、燃气及水生产和供应业；消费电子及电气业；通用设备制造业；专用设备制造业', '电力、热力、燃气及水生产和供应业；科学研究和技术服务业']
textile rows 21
province
NaN         7
四川省         3
广东省         2
福建省         1
上海市         1
辽宁省         1
广西壮族自治区     1
山东省         1
湖南省         1
陕西省         1
河北省         1
新疆维吾尔自治区    1
                                                     title publishDate  province                                                                                                                                                                                                                                                                                                                                                                                  industry
14                  广东省人民政府办公厅关于印发广东省进一步 促进工业经济平稳增长若干措施的通知    5/9/2022       广东省                                                                                                                                                                                                                                                                                                                                   消费电子及电气业；汽车制造业；纺织鞋服业；专用设备制造业；通用设备制造业；通信传输设备业；半导体业；其他制造业
21                      福建省工业和信息化厅关于公布2022年福建省制造业创新中心名单的通知   31/8/2022       福建省                                                                                                                                                                                                                                                                                                                                                                        纺织鞋服业；化学原料和化学制品制造业
74   上海市经济和信息化委员会关于印发 《上海市制造业创新中心建设工程实施方案 （2022-2025年）》的通知    2/8/2022       上海市                                                                                                                                                                               信息传输、软件和信息技术服务业；医药制造业；汽车制造业；专用设备制造业；通用设备制造业；铁路、船舶、航空航天和其他运输设备制造业；仪器仪表制造业；化学原料和化学制品制造业；非金属矿物制品业；金属冶炼和压延加工业；金属制品业；橡胶和塑料制品业；化学纤维制造业；纺织鞋服业；家具制造业；造纸和纸制品业；文教、工美、体育和娱乐用品制造业；石油加工、炼焦和核燃料加工业；电力、热力、燃气及水生产和供应业；其他制造业
115                     四川省人民政府关于印发《四川省“十四五”节能减排综合工作方案》的通知   21/7/2022       四川省                                                                                      电力、热力、燃气及水生产和供应业；金属冶炼和压延加工业；非金属矿物制品业；石油加工、炼焦和核燃料加工业；化学原料和化学制品制造业；化学纤维制造业；造纸和纸制品业；纺织鞋服业；家具制造业；橡胶和塑料制品业；汽车制造业；铁路、船舶、航空航天和其他运输设备制造业；通用设备制造业；专用设备制造业；电气机械和器材制造业；仪器仪表制造业；其他制造业；废弃资源综合利用业；采矿业；建筑业；交通运输、仓储和邮政业；信息传输、软件和信息技术服务业；水利、环境和公共设施管理业；农、林、牧、渔业；住宿和餐饮业；科学研究和技术服务业；教育；卫生和社会工作；文化、体育和娱乐业；公共管理、社会保障和社会组织
117                                  关于印发《减污降碳协同增效实施方案》的通知   13/6/2022       NaN                                                                                                                                                                                                         电力、热力、燃气及水生产和供应业；金属冶炼和压延加工业；非金属矿物制品业；石油加工、炼焦和核燃料加工业；交通运输、仓储和邮政业；建筑业；农、林、牧、渔业；化学原料和化学制品制造业；汽车制造业；采矿业；造纸和纸制品业；橡胶和塑料制品业；化学纤维制造业；纺织鞋服业；家具制造业；文教、工美、体育和娱乐用品制造业；废弃资源综合利用业；水利、环境和公共设施管理业
139    工业和信息化部 人力资源社会保障部 生态环境部 商务部 市场监管总局关于推动轻工业高质量发展的指导意见   17/6/2022       NaN                                                                                                                                                                                                                                                                                                                        造纸和纸制品业；家具制造业；文教、工美、体育和娱乐用品制造业；食品饮料业；橡胶和塑料制品业；非金属矿物制品业；纺织鞋服业；其他制造业
149                         工业和信息化部办公厅关于开展2022“三品”全国行活动的通知    4/7/2022       NaN                                                                                                                                                                                                                                                                                                                                                         批发和零售业；家具制造业；纺织鞋服业；食品饮料业；消费电子及电气业
152                     深圳市人民政府关于发展壮大战略性新兴产业集群和培育发展未来产业的意见    6/6/2022       广东省                                                                                                                                                            信息传输、软件和信息技术服务业；专用设备制造业；通信传输设备业；半导体业；汽车制造业；仪器仪表制造业；科学研究和技术服务业；医药制造业；化学原料和化学制品制造业；互联网和相关服务；电力、热力、燃气及水生产和供应业；铁路、船舶、航空航天和其他运输设备制造业；通用设备制造业；金属制品业；非金属矿物制品业；文教、工美、体育和娱乐用品制造业；家具制造业；纺织鞋服业；批发和零售业；文化、体育和娱乐业；租赁和商务服务业；水利、环境和公共设施管理业；综合
155              五部门关于印发数字化助力消费品工业“三品”行动方案 （2022－2025年）的通知    2/7/2022       NaN                                                                                                                                                                                                                                                                                                          纺织鞋服业；食品饮料业；医药制造业；消费电子及电气业；家具制造业；文教、工美、体育和娱乐用品制造业；造纸和纸制品业；化学纤维制造业；橡胶和塑料制品业；其他制造业
160                      辽宁省人民政府关于印发辽宁省 “十四五”节能减排综合工作方案的通知    6/7/2022       辽宁省                                                                                                         电力、热力、燃气及水生产和供应业；金属冶炼和压延加工业；非金属矿物制品业；石油加工、炼焦和核燃料加工业；交通运输、仓储和邮政业；化学原料和化学制品制造业；化学纤维制造业；造纸和纸制品业；纺织鞋服业；橡胶和塑料制品业；家具制造业；文教、工美、体育和娱乐用品制造业；印刷和记录媒介复制业；医药制造业；通用设备制造业；专用设备制造业；汽车制造业；铁路、船舶、航空航天和其他运输设备制造业；电气机械和器材制造业；计算机、通信和其他电子设备制造业；仪器仪表制造业；其他制造业；废弃资源综合利用业；采矿业；建筑业；水利、环境和公共设施管理业；农、林、牧、渔业
252                                     成都市“十四五”制造业高质量发展规划    9/5/2022       四川省                                                                                                                                         信息传输、软件和信息技术服务业；互联网和相关服务；通信传输设备业；半导体业；专用设备制造业；通用设备制造业；仪器仪表制造业；汽车制造业；铁路、船舶、航空航天和其他运输设备制造业；医药制造业；化学原料和化学制品制造业；食品饮料业；消费电子及电气业；商业电气机械和器材制造业；非金属矿物制品业；金属制品业；金属冶炼和压延加工业；纺织鞋服业；家具制造业；造纸和纸制品业；印刷和记录媒介复制业；文教、工美、体育和娱乐用品制造业；橡胶和塑料制品业；其他制造业；电力、热力、燃气及水生产和供应业
262                             广西壮族自治区人民政府办公厅关于印发强龙头壮产业行动    2/7/2022   广西壮族自治区                                                                                                                                                                          汽车制造业；专用设备制造业；通用设备制造业；信息传输、软件和信息技术服务业；金属冶炼和压延加工业；化学原料和化学制品制造业；家具制造业；纺织鞋服业；医药制造业；非金属矿物制品业；橡胶和塑料制品业；金属制品业；铁路、船舶、航空航天和其他运输设备制造业；仪器仪表制造业；造纸和纸制品业；文教、工美、体育和娱乐用品制造业；化学纤维制造业；石油加工、炼焦和核燃料加工业；废弃资源综合利用业；木材加工和木、竹、藤、棕、草制品业
273                       关于印发《山东省新旧动能转换重大产业攻关项目管理实施细则》的通知   14/6/2022       山东省  医药制造业；化学原料和化学制品制造业；信息传输、软件和信息技术服务业；专用设备制造业；金融业；批发和零售业；互联网和相关服务；汽车制造业；电力、热力、燃气及水生产和供应业；纺织鞋服业；交通运输、仓储和邮政业；通用设备制造业；半导体业；通信传输设备业；非金属矿物制品业；橡胶和塑料制品业；金属制品业；铁路、船舶、航空航天和其他运输设备制造业；水利、环境和公共设施管理业；金属冶炼和压延加工业；科学研究和技术服务业；仪器仪表制造业；文化、体育和娱乐业；农、林、牧、渔业；卫生和社会工作；造纸和纸制品业；住宿和餐饮业；家具制造业；印刷和记录媒介复制业；文教、工美、体育和娱乐用品制造业；电信、广播电视和卫星传输服务；化学纤维制造业；开采辅助活动；石油加工、炼焦和核燃料加工业；废弃资源综合利用业；木材加工和木、竹、藤、棕、草制品业；居民服务、修理和其他服务业
275                             关于印发《湖南省智能制造标杆示范行动实施方案》的通知   16/6/2022       湖南省                                                                                                                                                                                                                                                        专用设备制造业；通用设备制造业；汽车制造业；铁路、船舶、航空航天和其他运输设备制造业；仪器仪表制造业；金属制品业；化学原料和化学制品制造业；医药制造业；食品饮料业；纺织鞋服业；非金属矿物制品业；金属冶炼和压延加工业；橡胶和塑料制品业；造纸和纸制品业；其他制造业
308                              国务院办公厅关于印发  新污染物治理行动方案的通知   24/5/2022       NaN                                                                                                                                                                                                                                                                                                                 化学原料和化学制品制造业；医药制造业；纺织鞋服业；橡胶和塑料制品业；农、林、牧、渔业；石油加工、炼焦和核燃料加工业；化学纤维制造业；造纸和纸制品业
325                              关于2022年陕西省落后产能退出涉及企业名单的公告   19/9/2022       陕西省                                                                                                                                                                                                                                                                                                        电力、热力、燃气及水生产和供应业；采矿业；金属冶炼和压延加工业；非金属矿物制品业；化学原料和化学制品制造业；造纸和纸制品业；纺织鞋服业；橡胶和塑料制品业；其他制造业
340                                两部委关于产业用纺织品行业高质量发展的指导意见   21/4/2022       NaN                                                                                                                                                                                                                                  纺织鞋服业；化学纤维制造业；专用设备制造业；医药制造业；交通运输、仓储和邮政业；铁路、船舶、航空航天和其他运输设备制造业；水利、环境和公共设施管理业；建筑业；科学研究和技术服务业；农、林、牧、渔业；卫生和社会工作；电力、热力、燃气及水生产和供应业；采矿业；石油加工、炼焦和核燃料加工业；废弃资源综合利用业
362                     工业和信息化部办公厅关于开展2022年工业废水循环利用试点工作的通知  13/10/2022       NaN                                                                                                                                                                                                                                                                                          化学原料和化学制品制造业；造纸和纸制品业；纺织鞋服业；医药制造业；石油加工、炼焦和核燃料加工业；化学纤维制造业；金属冶炼和压延加工业；非金属矿物制品业；采矿业；电力、热力、燃气及水生产和供应业
374                           四川省人民政府办公厅  关于承接制造业有序转移的实施意见   23/9/2022       四川省                                                                                                                                                    医药制造业；化学原料和化学制品制造业；信息传输、软件和信息技术服务业；专用设备制造业；消费电子及电气业；商业电气机械和器材制造业；食品饮料业；互联网和相关服务；汽车制造业；电力、热力、燃气及水生产和供应业；采矿业；纺织鞋服业；通用设备制造业；半导体业；通信传输设备业；非金属矿物制品业；橡胶和塑料制品业；金属制品业；铁路、船舶、航空航天和其他运输设备制造业；金属冶炼和压延加工业；仪器仪表制造业；化学纤维制造业；石油加工、炼焦和核燃料加工业；废弃资源综合利用业
408                    河北省人民政府办公厅印发关于推进规模以上工业企业培育工作若干措施的通知  19/10/2022       河北省                                                                                                                             工业制造业；专用设备制造业；通用设备制造业；汽车制造业；电气机械和器材制造业；非金属矿物制品业；金属制品业；铁路、船舶、航空航天和其他运输设备制造业；仪器仪表制造业；造纸和纸制品业；家具制造业；印刷和记录媒介复制业；文教、工美、体育和娱乐用品制造业；化学纤维制造业；石油加工、炼焦和核燃料加工业；废弃资源综合利用业；木材加工和木、竹、藤、棕、草制品业；医药制造业；化学原料和化学制品制造业；橡胶和塑料制品业；金属冶炼和压延加工业；食品饮料业；纺织鞋服业；其他制造业；采矿业；电力、热力、燃气及水生产和供应业
540                      关于印发《新疆维吾尔自治区技术创新中心建设工作指引（试行）》的通知  26/12/2022  新疆维吾尔自治区                                                                                                                                                                                      医药制造业；化学原料和化学制品制造业；信息传输、软件和信息技术服务业；专用设备制造业；汽车制造业；采矿业；纺织鞋服业；通用设备制造业；半导体业；通信传输设备业；非金属矿物制品业；橡胶和塑料制品业；金属制品业；铁路、船舶、航空航天和其他运输设备制造业；金属冶炼和压延加工业；科学研究和技术服务业；仪器仪表制造业；农、林、牧、渔业；化学纤维制造业；石油加工、炼焦和核燃料加工业；废弃资源综合利用业

```

### 24. assistant · `+62.0s`（距上一条 +8.0s）

<details><summary>思考</summary>

```markdown
We now have two candidate definitions of policy-covered provinces for 纺织鞋服业:
1. Policy_release_status rows with industry=纺织鞋服业 and province non-null → provinces: 山东省, 湖南省, 广东省, 福建省, 四川省, 新疆维吾尔自治区, 陕西省, 上海市, 广西壮族自治区, 辽宁省, 河北省 (11 provinces).
2. Policy_resource provinces for textile-related policies: 四川省, 广东省, 福建省, 上海市, 辽宁省, 广西壮族自治区, 山东省, 湖南省, 陕西省, 河北省, 新疆维吾尔自治区 (same 11; 7 NaN). Identical set! Great — consistent. So 11 provinces.

Note some policies have province NaN (national). Cities include 深圳市 (Guangdong), 成都市 (Sichuan) mapping fine.

Now financial data. Fields: 研发投入占比 (%, 2753 rows), 公司市值 (公司市值, units various: 千万元, 万元, 十万元, 亿元, 百万元), 净利润金额 (2755 rows). The task says P/E = 公司市值 (100 million yuan) ÷ 净利润金额 (100 million yuan). So we must convert units to 亿元. But task also says prerequisite: net profit amount strictly > 0, and both R&D ratio and company market cap fields have data records. Hmm "净利润金额" is the field explicitly. Use 净利润金额.

Note: "both R&D investment ratio and company market cap fields have data records" - means non-null in those fields.

Now need to map to companies in 纺织鞋服业 in 2022 from company_profile. bmCode. Note company_operation_status may be in different unit per row. And there could be duplicate rows per bmCode? Let's check.

Also R&D ratio is in %, median in %. Fine.

Need to handle: industry filter from company_profile where industry == '纺织鞋服业'. 188 companies. But company_operation_status covers 2753 rows for R&D — likely 2700+ companies across all industries. Actually 7295 companies in profile 2022, but operation_status only 1012 unique target names and 353k rows. Number of companies covered? Let's check distinct bmCode. Might be only some. Hmm 353438 rows / 1012 targets ≈ 349 companies. That seems small. Wait maybe not every company has every target. Let's check distinct bmCode count.

Also there might be isDelete flags in company_profile. Need to consider isDelete? Probably filter isDelete=0. Let's check values.

Let me also check company_core: has year, bmCode, hasRun... probably not needed.

Let's load operation status and compute. Also check duplicate (bmCode,targetName) pairs.

Key considerations for unit conversion: value * unit multiplier to 亿元:
- 元: 1e-8
- 十万元: 1e-7 (10万 = 1e5 yuan → 1e5/1e8 = 1e-3 亿元) wait: 1 亿元 = 1e8 元. 十万元 = 1e5 元 = 1e-3 亿元.
- 百万元 = 1e6 元 = 1e-2 亿元
- 千万元 = 1e7 元 = 1e-1 亿元
- 万元 = 1e4 元 = 1e-4 亿元
- 亿元 = 1

Let's inspect actual data for these fields: how many non-null, distributions. Perhaps the unit is inconsistent within the same company across fields? Need care: market cap in 亿元 vs net profit in 万元.

Check whether value is numeric and units reliable. Let's compute.
```

</details>

**`pwsh`**

```powershell
python -c "
import pandas as pd
op=pd.read_csv('database/enterprise/company_operation_status.csv', usecols=['year','bmCode','targetName','targetUnit','value'])
print('year',op['year'].unique())
print('distinct bmCode',op['bmCode'].nunique())
print('rows',len(op))
for t in ['研发投入占比','公司市值','净利润金额']:
    s=op[op['targetName']==t]
    print('==',t,'rows',len(s),'bm',s['bmCode'].nunique(),'null',s['value'].isna().sum())
    print('dups', s.duplicated(['bmCode']).sum())
    print(s['targetUnit'].value_counts(dropna=False).to_string())
    print(s['value'].describe().to_string())
"
```

**`pwsh`**

```powershell
python -c "
import pandas as pd
p=pd.read_csv('database/enterprise/company_profile.csv', usecols=['year','bmCode','bmCompanyName','industry','province','isDelete','companyStatusType','country','isResult'])
print('year',p['year'].unique())
print(p['isDelete'].value_counts(dropna=False))
print(p['companyStatusType'].value_counts(dropna=False).head())
print(p['country'].value_counts(dropna=False).head())
print(p['isResult'].value_counts(dropna=False).head())
t=p[p['industry']=='纺织鞋服业']
print('textile companies',len(t),'distinct bm',t['bmCode'].nunique())
print(t['province'].value_counts(dropna=False).to_string())
"
```

### 25. tool · `+65.0s`（距上一条 +3.0s）

**↳ `pwsh` 返回**

```text
year [2022]
distinct bmCode 7005
rows 353438
== 研发投入占比 rows 2753 bm 2753 null 538
dups 0
targetUnit
%    2753
count     2215.000000
mean        27.230795
std        444.071188
min          0.000000
25%          2.550000
50%          4.460000
75%          7.600000
max      15273.800000
== 公司市值 rows 2700 bm 2700 null 2
dups 0
targetUnit
亿元     573
十万元    570
百万元    534
万元     527
千万元    496
count    2.698000e+03
mean     5.686294e+05
std      7.075753e+06
min      2.100000e-01
25%      2.500000e+02
50%      4.100000e+03
75%      6.800000e+04
max      2.929500e+08
== 净利润金额 rows 2755 bm 2755 null 0
dups 0
targetUnit
千万元    581
百万元    558
万元     540
元      538
十万元    538
count    2.755000e+03
mean     3.483353e+08
std      7.723792e+09
min     -1.329143e+10
25%     -7.620886e+00
50%      1.827902e+02
75%      1.409238e+04
max      3.610380e+11

```

### 26. tool · `+67.0s`（距上一条 +2.0s）

**↳ `pwsh` 返回**

```text
year [2022]
isDelete
0    7295
Name: count, dtype: int64
companyStatusType
0    7265
1      30
Name: count, dtype: int64
country
中国      6509
中国香港     345
英国        59
新加坡       57
日本        55
Name: count, dtype: int64
isResult
1    7115
0     180
Name: count, dtype: int64
textile companies 188 distinct bm 188
province
浙江省                42
广东省                33
香港特别行政区            19
福建省                17
江苏省                16
上海市                13
山东省                11
北京市                 7
安徽省                 5
河南省                 2
湖南省                 2
江西省                 2
四川省                 2
Zurich              2
NaN                 2
Tokyo               2
海南省                 1
宁夏回族自治区             1
河北省                 1
新疆维吾尔自治区            1
湖北省                 1
辽宁省                 1
Ontario             1
England             1
New South Wales     1
Bavaria             1
California          1

```

### 27. assistant · `+75.0s`（距上一条 +8.0s）

<details><summary>思考</summary>

```markdown
Great. 7005 bmCodes in operation status. 2755 with 净利润金额. Only ~2755 companies have these fields.

Interesting: net profit "元" unit but values are huge like 3.6e11 → 3.6e11 yuan = 3610 亿元 plausible for ICBC. Median 182 in raw units — mixing units. Must convert.

Wait, there's a concern: unit assignment may be per-company and values might actually be scaled differently. E.g., net profit 455160 in 十万元 = 455160*1e5 = 4.55e10 yuan = 455亿元. plausible.

Market cap in 亿元 573, 十万元 570, etc. Seems each company randomly assigned unit, values accordingly. Convert to 亿元.

R&D ratio in %, with a max 15273.8 — outlier. Median of all valid.

Now valid enterprise definition: net profit strictly > 0 (after conversion, sign unchanged), R&D ratio non-null, market cap non-null. And industry = 纺织鞋服业 (all industries benchmark? "first use all valid enterprises in the industry as the benchmark population" — the industry = textile/footwear/apparel). Yes industry population.

Then median R&D ratio and median P/E ratio computed over all valid textile enterprises (regardless of province). Then subset in policy-covered provinces, filter R&D > median and P/E < median.

Question: Should valid include R&D ratio > 0? No, just data present. "both R&D investment ratio and company market cap fields have data records".

Potential ambiguity: "net profit amount" field = 净利润金额. Good.

Also note R&D ratio field might be 研发投入占比 vs 研发费用占比. We'll use 研发投入占比 as phrase "R&D investment ratio".

Also "company market cap" = 公司市值.

Now industry determination: profile industry field '纺织鞋服业'. Also there's secondIndustry etc. Let's check if industry consistent. Could also include 化学纤维制造业? The industry name "纺织鞋服业" matches "textile, footwear and apparel". Use that.

Policy-covered provinces: 11 provinces from policy_release_status with industry=纺织鞋服业 and province non-null. But should we include Hong Kong etc.? Policy provinces are mainland. Fine.

Note: company_profile province values include '香港特别行政区'; not policy covered.

Let's compute, and also compute variants to sanity-check (e.g., using policy_resource province set, same 11).

Let's also verify unit interpretation using a known company to cross-check net profit and market cap. Maybe check company with 亿元 unit. But better: check reasonableness of P/E distribution after conversion. If conversion wrong, P/E wildly off. Let's compute P/E stats.

Also need to be careful: 研发投入占比 may have negative or weird values; median robust.

Let's write script.
```

</details>

**`pwsh`**

```powershell
python -c "
import pandas as pd, numpy as np
op=pd.read_csv('database/enterprise/company_operation_status.csv', usecols=['bmCode','targetName','targetUnit','value'])
prof=pd.read_csv('database/enterprise/company_profile.csv', usecols=['bmCode','bmCompanyName','industry','province'])
pol=pd.read_csv('database/policy/policy_release_status.csv', usecols=['industry','province'])
provs=set(pol.loc[(pol['industry']=='纺织鞋服业')&(pol['province'].notna()),'province'].unique())
print('policy provinces',sorted(provs))

mult={'元':1e-8,'十万元':1e-3,'百万元':1e-2,'千万元':1e-1,'万元':1e-4,'亿元':1.0}
res={}
for t in ['研发投入占比','公司市值','净利润金额']:
    s=op[op['targetName']==t].copy()
    s['v']=pd.to_numeric(s['value'],errors='coerce')
    if t!='研发投入占比':
        s['v']=s['v']*s['targetUnit'].map(mult)
    res[t]=s.set_index('bmCode')['v']
df=pd.DataFrame(res)
print('counts per field', df.notna().sum().to_dict(), len(df))
m=prof[prof['industry']=='纺织鞋服业'].set_index('bmCode')
d=m.join(df,how='inner')
print('textile companies joined',len(d), 'with any metrics', d.notna().any(axis=1).sum())
valid=d[(d['净利润金额']>0)&d['研发投入占比'].notna()&d['公司市值'].notna()].copy()
print('valid textile',len(valid))
print(valid[['研发投入占比','公司市值','净利润金额']].describe().to_string())
valid['PE']=valid['公司市值']/valid['净利润金额']
print('PE stats'); print(valid['PE'].describe().to_string())
print('PE neg or inf', (valid['PE']<=0).sum(), np.isinf(valid['PE']).sum())
med_r=valid['研发投入占比'].median(); med_pe=valid['PE'].median()
print('median R&D',med_r,'median PE',med_pe)
sub=valid[valid['province'].isin(provs)]
print('in policy provinces',len(sub))
f=sub[(sub['研发投入占比']>med_r)&(sub['PE']<med_pe)]
print('FINAL',len(f))
print(f[['bmCompanyName','province','研发投入占比','公司市值','净利润金额','PE']].sort_values('PE').to_string())
"
```

### 28. tool · `+78.0s`（距上一条 +3.0s）

**↳ `pwsh` 返回**

```text
policy provinces ['上海市', '四川省', '山东省', '广东省', '广西壮族自治区', '新疆维吾尔自治区', '河北省', '湖南省', '福建省', '辽宁省', '陕西省']
counts per field {'研发投入占比': 2215, '公司市值': 2698, '净利润金额': 2755} 5341
textile companies joined 142 with any metrics 142
valid textile 9
         研发投入占比        公司市值     净利润金额
count  9.000000    9.000000  9.000000
mean   3.023333   49.850000  2.799702
std    1.214259   57.419966  3.842863
min    0.900000    4.650000  0.165724
25%    2.540000   28.000000  0.347373
50%    2.800000   30.000000  0.726587
75%    3.790000   50.000000  2.615867
max    5.260000  198.000000  9.737651
PE stats
count      9.000000
mean      63.036850
std       93.668272
min        5.340097
25%       11.468471
50%       21.703973
75%       68.564155
max      301.706186
PE neg or inf 0 0
median R&D 2.8 median PE 21.70397278692753
in policy provinces 4
FINAL 2
       bmCompanyName province  研发投入占比   公司市值     净利润金额        PE
bmCode                                                          
370638      丽邦悦锦品牌公司      山东省    3.96  52.00  9.737651  5.340097
913349      罗安绣悦服装公司      四川省    3.79   4.65  0.530002  8.773544

```

### 29. assistant · `+85.0s`（距上一条 +7.0s）

<details><summary>思考</summary>

```markdown
Only 9 valid textile companies out of 188. That seems suspiciously low. 142 joined with any metrics; but valid with all three and net profit > 0 = 9. Hmm, that seems low but possible if the operation data covers random subset of companies and units.

Wait, only 2755 companies have 净利润金额 out of 7005. And 142 of 188 textile have some metrics. But valid only 9? Let's check overlap: how many have R&D non-null and market cap non-null and net profit in textile. Perhaps R&D 2215, market cap 2698, net profit 2755; intersection in textile should be maybe ~40 not 9. Let's check.

Hmm, actually maybe the issue is that metric rows are very sparse because each company has only one or a few of 1012 targets. Intersection of three specific fields could indeed be small: 2215/7005≈32%, 2698≈39%, 2755≈39% → product ≈ 4.8% → 7005*0.048≈336 companies total, and textile 188/7295=2.6% → ~9. That matches! So 9 valid textile companies is plausible.

But the numbers 2.8% median R&D and 21.7 PE plausible.

But wait — maybe the operation_status table only includes companies with certain data and the intended fields might be different, e.g., use company_operation_yearly_status which has 1353 target names and 669k rows, including '研发支出...' but not '研发投入占比'. Hmm, yearly has 市值 and 净利润 but R&D only 研发支出 (balance sheet), not ratio.

Actually which table is "company_operation_status" vs "company_operation_status_detail" vs "yearly"? All 2022? yearly might be multi-year but no year column (odd). Let's check the composition: company_operation_status likely the annual summary for 2022 (year column all 2022), detail is quarterly, yearly is... no year? Let's check number of unique bmCodes and whether values differ.

The key metrics 研发投入占比, 公司市值, 净利润金额 are the exact field names in the task? The task's English may come from these fields: "R&D investment ratio" = 研发投入占比, "company market cap" = 公司市值, "net profit amount" = 净利润金额. Strong match. Good.

However, only 9 valid textile enterprises from a single status table is small but plausible. Let's double check there might be multiple rows per bmCode across company_operation_status? Already dups 0.

But hold on: Are the metric values assigned per company randomly with units? Let me sanity check with a real company name, e.g., check R&D ratio and market cap units for known companies. The names look synthetic ("丽邦悦锦品牌公司", "罗安绣悦服装公司")! So this dataset is synthetic/anonymized. Then values might be randomly generated with units. Fine.

Wait but company names in profile: "丽邦悦锦品牌公司" - synthetic. So indeed data is synthetic but structured.

Now important: unit conversion. Since data is synthetic, the "value" may already be in a normalized unit and the unit label randomly assigned? Let's check: For market cap, values range 0.21 to 2.9e8 with units: 亿元 (573 rows) values likely up to thousands, 十万元 rows values in tens of thousands etc. Let's check stats by unit to ensure consistency (e.g., converted medians consistent across unit groups). If synthetic generation assigned unit and scaled value accordingly, converted values should be coherent. Let's check median converted value by unit group.

If not coherent (e.g., all raw values drawn from same distribution regardless of unit), then unit conversion would be wrong and we'd need to treat raw values as consistent. Let's test.
```

</details>

**`pwsh`**

```powershell
python -c "
import pandas as pd, numpy as np
op=pd.read_csv('database/enterprise/company_operation_status.csv', usecols=['bmCode','targetName','targetUnit','value'])
mult={'元':1e-8,'十万元':1e-3,'百万元':1e-2,'千万元':1e-1,'万元':1e-4,'亿元':1.0}
for t in ['公司市值','净利润金额']:
    s=op[op['targetName']==t].copy()
    s['v']=pd.to_numeric(s['value'],errors='coerce')
    s['yi']=s['v']*s['targetUnit'].map(mult)
    print('=====',t)
    print(s.groupby('targetUnit').agg(n=('v','size'),raw_med=('v','median'),raw_min=('v','min'),raw_max=('v','max'),yi_med=('yi','median'),yi_min=('yi','min'),yi_max=('yi','max')).to_string())
"
```

### 30. tool · `+88.0s`（距上一条 +3.0s）

**↳ `pwsh` 返回**

```text
===== 公司市值
              n   raw_med  raw_min      raw_max  yi_med  yi_min   yi_max
targetUnit                                                              
万元          527  550000.0  2000.00  292950000.0    55.0    0.20  29295.0
亿元          573      49.0     0.21       5008.0    49.0    0.21   5008.0
十万元         570   45500.0   240.00    7090000.0    45.5    0.24   7090.0
千万元         496     470.0     2.90     137190.0    47.0    0.29  13719.0
百万元         534    4300.0    10.00     993000.0    43.0    0.10   9930.0
===== 净利润金额
              n       raw_med       raw_min       raw_max    yi_med      yi_min       yi_max
targetUnit                                                                                  
万元          540  9.121717e+03 -2.020637e+06  1.416770e+07  0.912172 -202.063716  1416.770454
元           538  1.021970e+08 -1.329143e+10  3.610380e+11  1.021970 -132.914259  3610.380000
十万元         538  9.045197e+02 -3.371605e+05  2.375040e+06  0.904520 -337.160523  2375.040444
千万元         581  9.108539e+00 -1.564980e+03  3.231661e+04  0.910854 -156.498032  3231.660614
百万元         558  7.824889e+01 -1.577922e+04  2.172384e+05  0.782489 -157.792186  2172.384459

```

### 31. assistant · `+95.0s`（距上一条 +7.0s）

<details><summary>思考</summary>

```markdown
Conversion is coherent — medians across unit groups align (~45-55 亿元 market cap, ~0.8-1.0 亿元 net profit). Good, units are meaningful and conversion required.

Now, 9 valid textile enterprises → answer 2. But let's double-check industry matching and whether company_profile subsets (as/eu/na/oc) matter. There are separate profile files (Asia, Europe, North America, Oceania) maybe duplicate splits. company_profile.csv has all 7295. Fine.

However, wait: maybe the "valid enterprise" population should be all enterprises in the textile industry across the whole profile but the operation status covers only 2022 (fine).

But should we use "研发投入占比" from company_operation_status only, or could the field be "研发投入占比" in the detail/yearly too? Only status has it.

Let me double check potential double definitions: 公司总市值 and 市值 exist. Task says "company market cap" → 公司市值. The formula states 公司市值 (100 million yuan). Good.

Let me check the 9 valid companies and 4 in policy provinces to ensure names/industry plausible, and check whether some have province NaN.

Also check whether there might be a larger valid set if industry filter uses secondIndustry or if '纺织鞋服业' includes '化学纤维制造业'. The task explicitly says textile, footwear and apparel industry — 纺织鞋服业 is exact. 188 total.

But 9 valid out of 188 seems small. Let's verify intersection counts in textile: R&D 2215 companies overall (32%). In textile, how many have each field? Let's see: 142 joined with any metric, but only 9 have all three with net profit>0. Let's break down.

Actually let's count: how many textile companies have 研发投入占比 non-null? maybe ~60. Market cap ~55. Net profit ~58. Triple intersection ~9 plausible (0.32*0.39*0.39*188≈9).

Hmm, but then median computed over 9 is intended? The task says use all valid enterprises in the industry as benchmark population. Yes.

Let me check if maybe "valid" shouldn't require net profit > 0 for median benchmark? The task: "The prerequisite for screening valid enterprises is: net profit amount strictly greater than zero, and both R&D investment ratio and company market cap fields have data records. On this basis, first use all valid enterprises in the industry as the benchmark population..." So yes valid includes all three conditions.

Let me print the 9 companies and 4 subset for validation, and also check alternative interpretations quickly:
- Median computed only over textile valid (9). 
- If instead benchmark were all industries → different. But task says industry.

Let me print details.
```

</details>

**`pwsh`**

```powershell
python -c "
import pandas as pd, numpy as np
op=pd.read_csv('database/enterprise/company_operation_status.csv', usecols=['bmCode','targetName','targetUnit','value'])
prof=pd.read_csv('database/enterprise/company_profile.csv', usecols=['bmCode','bmCompanyName','industry','secondIndustry','province','exchange','companyType'])
mult={'元':1e-8,'十万元':1e-3,'百万元':1e-2,'千万元':1e-1,'万元':1e-4,'亿元':1.0}
res={}
for t in ['研发投入占比','公司市值','净利润金额']:
    s=op[op['targetName']==t].copy(); s['v']=pd.to_numeric(s['value'],errors='coerce')
    if t!='研发投入占比': s['v']=s['v']*s['targetUnit'].map(mult)
    res[t]=s.set_index('bmCode')['v']
df=pd.DataFrame(res)
m=prof[prof['industry']=='纺织鞋服业'].set_index('bmCode')
d=m.join(df,how='left')
print('textile',len(d))
print('has R&D',d['研发投入占比'].notna().sum(),'has mcap',d['公司市值'].notna().sum(),'has NP',d['净利润金额'].notna().sum())
print('NP>0',(d['净利润金额']>0).sum())
print('triple',(d['研发投入占比'].notna()&d['公司市值'].notna()&(d['净利润金额']>0)).sum())
valid=d[d['研发投入占比'].notna()&d['公司市值'].notna()&(d['净利润金额']>0)].copy()
valid['PE']=valid['公司市值']/valid['净利润金额']
print(valid[['bmCompanyName','province','exchange','研发投入占比','公司市值','净利润金额','PE']].to_string())
"
```

### 32. tool · `+98.0s`（距上一条 +3.0s）

**↳ `pwsh` 返回**

```text
textile 188
has R&D 56 has mcap 63 has NP 78
NP>0 50
triple 9
       bmCompanyName province exchange  研发投入占比    公司市值     净利润金额          PE
bmCode                                                                      
370638      丽邦悦锦品牌公司      山东省      深交所    3.96   52.00  9.737651    5.340097
488010      安步尚尚品牌公司      浙江省      深交所    2.80   38.00  0.726587   52.299334
783891      安步纺纺纺织公司      福建省      港交所    2.38  198.00  9.122754   21.703973
913349      罗安绣悦服装公司      四川省      港交所    3.79    4.65  0.530002    8.773544
922975      海潮纺尚服装公司      江苏省      深交所    5.26   20.00  0.291698   68.564155
125418      特越盛雅服饰公司      北京市      深交所    0.90   28.00  1.659665   16.870872
472363      安步盛织品牌公司      河南省      上交所    2.87   28.00  0.347373   80.605021
392652      罗安盛纺纺织公司      上海市      上交所    2.54   50.00  0.165724  301.706186
672714      海潮尚纺纺织公司      浙江省      上交所    2.71   30.00  2.615867   11.468471

```

### 33. assistant · `+104.0s`（距上一条 +6.0s）

<details><summary>思考</summary>

```markdown
9 valid. Median R&D = 2.8 (the 5th value: sorted 0.90,2.38,2.54,2.71,2.80,2.87,3.79,3.96,5.26 → 2.80). Median PE: sorted 5.34,8.77,11.47,16.87,21.70,52.30,68.56,80.61,301.71 → 21.703973 (company 783891 福建省). 

Policy provinces subset: 山东省 (370638), 四川省 (913349) → both pass. 上海市 (392652): R&D 2.54 < 2.8 fails. 福建省 (783891): PE 21.703973 equals median exactly (it IS the median) → not strictly lower → fails. So 2.

But note: if PE median is the median of 9, one company equals it exactly. "lower than industry median" strict → excludes. Good. Count = 2.

However, this is sensitive: the median PE is that company's own value — the median equals a data point. Answer 2.

But wait — should we consider that Hong Kong-listed companies? Policy provinces don't include HK. Fine.

Now, concern: Is province for policy coverage defined by the set of provinces appearing in policy data, or by policy_resource where policy explicitly is textile-related AND province? Both give same 11. Note 深圳市 maps to 广东省, 成都市 to 四川省 — already included.

But what if policy coverage is defined at industry level in regional_industry_status? Hmm, "scope was limited to provinces covered by textile, footwear and apparel industry-related policies" — this is policy-based, so policy_release_status / policy_resource. We used it. Good.

Yet could the intended policy province set be broader: e.g., provinces with any policy in policy_resource whose industry list contains 纺织鞋服业. That's exactly the 11. Good.

Let me also double check if the relevant field might be "公司总市值" rather than "公司市值". There are 4 market cap fields: 公司市值 (2700), 公司总市值 (?), 市值 (1359), 市值(年度...). Their overlap may differ. Task says "company market cap fields" and formula "company market cap (100 million yuan)" — 公司市值 literally "company market cap". 公司总市值 = total market cap. If we used 公司总市值, results could differ. Let's check counts for 公司总市值 and how many textile companies have it. Task Chinese likely: "公司市值" exactly. But check.

Also net profit could be 净利润额, 净利润金额, 净利润总额. "net profit amount" maps to 净利润金额 or 净利润额. The task says 净利润金额 probably. Let's test sensitivity: compute with 公司总市值 and 净利润额 variants to see if answer changes. Though we should choose best match. Let's inspect these alternative fields' units and coverage.
```

</details>

**`pwsh`**

```powershell
python -c "
import pandas as pd
op=pd.read_csv('database/enterprise/company_operation_status.csv', usecols=['bmCode','targetName','targetUnit','value'])
for t in ['公司市值','公司总市值','市值','市值(年度:取年末最后交易日所在月)','净利润金额','净利润额','净利润总额','净利润','研发投入占比','研发费用占比']:
    s=op[op['targetName']==t]
    print(t,'rows',len(s),'bm',s['bmCode'].nunique(),'null',s['value'].isna().sum(),'units',dict(s['targetUnit'].value_counts()))
"
```

### 34. tool · `+107.0s`（距上一条 +3.0s）

**↳ `pwsh` 返回**

```text
公司市值 rows 2700 bm 2700 null 2 units {'亿元': np.int64(573), '十万元': np.int64(570), '百万元': np.int64(534), '万元': np.int64(527), '千万元': np.int64(496)}
公司总市值 rows 1378 bm 1378 null 1 units {'百万元': np.int64(300), '十万元': np.int64(285), '万元': np.int64(281), '千万元': np.int64(257), '亿元': np.int64(255)}
市值 rows 1359 bm 1359 null 6 units {'百万元': np.int64(292), '万元': np.int64(281), '亿元': np.int64(273), '千万元': np.int64(263), '十万元': np.int64(250)}
市值(年度:取年末最后交易日所在月) rows 110 bm 110 null 0 units {'元': np.int64(110)}
净利润金额 rows 2755 bm 2755 null 0 units {'千万元': np.int64(581), '百万元': np.int64(558), '万元': np.int64(540), '元': np.int64(538), '十万元': np.int64(538)}
净利润额 rows 1061 bm 1061 null 0 units {'千万元': np.int64(224), '万元': np.int64(219), '十万元': np.int64(211), '元': np.int64(207), '百万元': np.int64(200)}
净利润总额 rows 1044 bm 1044 null 0 units {'百万元': np.int64(224), '万元': np.int64(215), '十万元': np.int64(211), '千万元': np.int64(207), '元': np.int64(187)}
净利润 rows 1027 bm 1027 null 0 units {'十万元': np.int64(212), '万元': np.int64(212), '百万元': np.int64(207), '元': np.int64(201), '千万元': np.int64(195)}
研发投入占比 rows 2753 bm 2753 null 538 units {'%': np.int64(2753)}
研发费用占比 rows 1402 bm 1402 null 255 units {'%': np.int64(1402)}

```

### 35. assistant · `+111.0s`（距上一条 +4.0s）

<details><summary>思考</summary>

```markdown
The main fields (公司市值 2700, 净利润金额 2755, 研发投入占比 2753) all have ~2700-2755 and form a coherent set — clearly the primary canonical fields. Good. Alternatives have ~1000-1400, subsets.

Now let's double-check potential nuance: "R&D investment ratio field has data records" — but 538 nulls in 研发投入占比 mean the row exists with NaN value. Those count as no data. Fine.

Also should we require market cap > 0? Not specified; non-null only. All 9 have positive market cap anyway.

Let's test sensitivity if net profit field 净利润额 used instead (maybe task's phrase "net profit amount" = 净利润额). Valid textile count then might differ. Let's compute to see if answer differs. Also 公司总市值. This informs confidence. But the correct field mapping likely 净利润金额 since it's paired with 公司市值 (2755/2700 similar sets). Note 净利润金额 name literally "net profit amount". 

Let me just test variants for robustness.
```

</details>

**`pwsh`**

```powershell
python -c "
import pandas as pd, numpy as np, itertools
op=pd.read_csv('database/enterprise/company_operation_status.csv', usecols=['bmCode','targetName','targetUnit','value'])
prof=pd.read_csv('database/enterprise/company_profile.csv', usecols=['bmCode','industry','province'])
prof=prof[prof['industry']=='纺织鞋服业']
pol=pd.read_csv('database/policy/policy_release_status.csv', usecols=['industry','province'])
provs=set(pol.loc[(pol['industry']=='纺织鞋服业')&(pol['province'].notna()),'province'].unique())
mult={'元':1e-8,'十万元':1e-3,'百万元':1e-2,'千万元':1e-1,'万元':1e-4,'亿元':1.0}
def series(t,conv=True):
    s=op[op['targetName']==t].copy(); s['v']=pd.to_numeric(s['value'],errors='coerce')
    if conv: s['v']=s['v']*s['targetUnit'].map(mult)
    return s.set_index('bmCode')['v']
for rd in ['研发投入占比','研发费用占比']:
  for mc in ['公司市值','公司总市值','市值']:
    for npf in ['净利润金额','净利润额','净利润总额','净利润']:
        df=pd.DataFrame({rd:series(rd),mc:series(mc),npf:series(npf)})
        d=prof.set_index('bmCode').join(df,how='inner')
        v=d[d[rd].notna()&d[mc].notna()&(d[npf]>0)].copy()
        if len(v)==0: print(rd,mc,npf,0,'-'); continue
        v['PE']=v[mc]/v[npf]
        mr=v[rd].median(); mp=v['PE'].median()
        f=v[v['province'].isin(provs)&(v[rd]>mr)&(v['PE']<mp)]
        print(rd,mc,npf,'nvalid',len(v),'ans',len(f),'medR',round(mr,3),'medPE',round(mp,3))
"
```

### 36. tool · `+114.0s`（距上一条 +3.0s）

**↳ `pwsh` 返回**

```text
研发投入占比 公司市值 净利润金额 0 -
研发投入占比 公司市值 净利润额 0 -
研发投入占比 公司市值 净利润总额 0 -
研发投入占比 公司市值 净利润 0 -
研发投入占比 公司总市值 净利润金额 0 -
研发投入占比 公司总市值 净利润额 0 -
研发投入占比 公司总市值 净利润总额 0 -
研发投入占比 公司总市值 净利润 0 -
研发投入占比 市值 净利润金额 0 -
研发投入占比 市值 净利润额 0 -
研发投入占比 市值 净利润总额 0 -
研发投入占比 市值 净利润 0 -
研发费用占比 公司市值 净利润金额 0 -
研发费用占比 公司市值 净利润额 0 -
研发费用占比 公司市值 净利润总额 0 -
研发费用占比 公司市值 净利润 0 -
研发费用占比 公司总市值 净利润金额 0 -
研发费用占比 公司总市值 净利润额 0 -
研发费用占比 公司总市值 净利润总额 0 -
研发费用占比 公司总市值 净利润 0 -
研发费用占比 市值 净利润金额 0 -
研发费用占比 市值 净利润额 0 -
研发费用占比 市值 净利润总额 0 -
研发费用占比 市值 净利润 0 -

```

### 37. assistant · `+120.0s`（距上一条 +6.0s）

<details><summary>思考</summary>

```markdown
My join went wrong: prof filtered to textile then set_index; inner join with df... result 0? Because I joined prof.set_index('bmCode') with df where df index is bmCode but maybe df built from dict of Series works. Hmm it printed 0 for all. Earlier it worked with prof[m...].set_index then d=m.join(df,how='inner'). Here I reassigned prof = filtered and then join inner. Should work. Unless index dtype mismatch? Earlier worked. Wait: in this script I named variable npf and df; join with how='inner' on prof... maybe column name collision? df has columns 研发投入占比, 公司市值, 净利润金额. prof has industry, province. Join by index. Hmm.

Oh! The issue: `d=prof.set_index('bmCode').join(df,how='inner')` - df index from set_index('bmCode') of Series... Series name set. Should be fine.

Unless `npf` variable shadows numpy? No, np imported.

Wait, but "series(t)" uses op, fine. Let me debug. Maybe the issue is that in the loop, `df` DataFrame construction with dict of Series having different indexes aligns fine.

Hmm, maybe the problem is that `prof.set_index('bmCode')` and df index are int vs something. Earlier prof bmCode int64 and op bmCode int64. Same.

Oh wait — maybe `v[v['province'].isin(provs)...]` yields 0 but nvalid should still print. It printed nvalid 0, so d is empty. Why?

Could `op` be consumed? No.

Let me debug quickly.
```

</details>

**`pwsh`**

```powershell
python -c "
import pandas as pd
op=pd.read_csv('database/enterprise/company_operation_status.csv', usecols=['bmCode','targetName','targetUnit','value'])
prof=pd.read_csv('database/enterprise/company_profile.csv', usecols=['bmCode','industry','province'])
prof=prof[prof['industry']=='纺织鞋服业']
print(len(prof), prof['bmCode'].dtype)
s=op[op['targetName']=='研发投入占比'].set_index('bmCode')['value']
print(len(s), s.index.dtype)
d=prof.set_index('bmCode').join(s,how='inner')
print('joined',len(d))
print(prof.head(3).to_string())
print(s.head(3))
"
```

### 38. tool · `+122.0s`（距上一条 +2.0s）

**↳ `pwsh` 返回**

```text
188 int64
2753 int64
joined 81
     bmCode industry province
105  252245    纺织鞋服业      江苏省
275  370638    纺织鞋服业      山东省
356  219855    纺织鞋服业      安徽省
bmCode
707889     NaN
593565    0.12
558779    3.71
Name: value, dtype: float64

```

### 39. assistant · `+126.0s`（距上一条 +4.0s）

<details><summary>思考</summary>

```markdown
Join works. So why loop gave 0? Ah: in loop, `df` variable name — I used `df=pd.DataFrame({rd:series(rd),mc:series(mc),npf:series(npf)})`. Then `d=prof.set_index('bmCode').join(df,how='inner')`. Should be 81. Then valid filter.

Hmm unless variable `mc` or npf issue. Actually wait, I see: `for npf in [...]` and then inside I use `npf` as dict key — fine.

Oh! The bug: `prof=prof[prof['industry']=='纺织鞋服业']` done once, then in loop `d=prof.set_index(...)`. Fine.

But maybe `series()` with conv=True maps targetUnit; for 研发投入占比, conv=True multiplies by mult[targetUnit] where unit is '%' → NaN! Because I passed conv default True for all fields. Yes! For R&D ratio, unit '%' not in mult, so all NaN. Hence 0. Fix.

Let's rerun sensitivity.
```

</details>

**`pwsh`**

```powershell
python -c "
import pandas as pd, numpy as np
op=pd.read_csv('database/enterprise/company_operation_status.csv', usecols=['bmCode','targetName','targetUnit','value'])
prof=pd.read_csv('database/enterprise/company_profile.csv', usecols=['bmCode','industry','province'])
prof=prof[prof['industry']=='纺织鞋服业']
pol=pd.read_csv('database/policy/policy_release_status.csv', usecols=['industry','province'])
provs=set(pol.loc[(pol['industry']=='纺织鞋服业')&(pol['province'].notna()),'province'].unique())
mult={'元':1e-8,'十万元':1e-3,'百万元':1e-2,'千万元':1e-1,'万元':1e-4,'亿元':1.0}
def series(t,conv=True):
    s=op[op['targetName']==t].copy(); s['v']=pd.to_numeric(s['value'],errors='coerce')
    if conv: s['v']=s['v']*s['targetUnit'].map(mult)
    return s.set_index('bmCode')['v']
for rd in ['研发投入占比','研发费用占比']:
  for mc in ['公司市值','公司总市值','市值']:
    for npf in ['净利润金额','净利润额','净利润总额','净利润']:
        df=pd.DataFrame({rd:series(rd,False),mc:series(mc),npf:series(npf)})
        d=prof.set_index('bmCode').join(df,how='inner')
        v=d[d[rd].notna()&d[mc].notna()&(d[npf]>0)].copy()
        v['PE']=v[mc]/v[npf]
        mr=v[rd].median(); mp=v['PE'].median()
        f=v[v['province'].isin(provs)&(v[rd]>mr)&(v['PE']<mp)]
        print(rd,mc,npf,'nvalid',len(v),'ans',len(f),'medR',round(mr,3),'medPE',round(mp,3))
"
```

### 40. tool · `+130.0s`（距上一条 +4.0s）

**↳ `pwsh` 返回**

```text
研发投入占比 公司市值 净利润金额 nvalid 9 ans 2 medR 2.8 medPE 21.704
研发投入占比 公司市值 净利润额 nvalid 0 ans 0 medR nan medPE nan
研发投入占比 公司市值 净利润总额 nvalid 2 ans 0 medR 1.955 medPE 41.426
研发投入占比 公司市值 净利润 nvalid 2 ans 0 medR 4.575 medPE 608.948
研发投入占比 公司总市值 净利润金额 nvalid 2 ans 0 medR 4.42 medPE 27.068
研发投入占比 公司总市值 净利润额 nvalid 2 ans 0 medR 4.36 medPE 16.52
研发投入占比 公司总市值 净利润总额 nvalid 2 ans 0 medR 3.01 medPE 37.363
研发投入占比 公司总市值 净利润 nvalid 1 ans 0 medR 3.25 medPE 22.343
研发投入占比 市值 净利润金额 nvalid 1 ans 0 medR 3.04 medPE 36.111
研发投入占比 市值 净利润额 nvalid 0 ans 0 medR nan medPE nan
研发投入占比 市值 净利润总额 nvalid 1 ans 0 medR 3.52 medPE 3.577
研发投入占比 市值 净利润 nvalid 0 ans 0 medR nan medPE nan
研发费用占比 公司市值 净利润金额 nvalid 4 ans 1 medR 2.75 medPE 27.613
研发费用占比 公司市值 净利润额 nvalid 0 ans 0 medR nan medPE nan
研发费用占比 公司市值 净利润总额 nvalid 0 ans 0 medR nan medPE nan
研发费用占比 公司市值 净利润 nvalid 1 ans 0 medR 1.99 medPE 17.015
研发费用占比 公司总市值 净利润金额 nvalid 2 ans 0 medR 4.035 medPE 17.454
研发费用占比 公司总市值 净利润额 nvalid 0 ans 0 medR nan medPE nan
研发费用占比 公司总市值 净利润总额 nvalid 1 ans 0 medR 2.13 medPE 86.298
研发费用占比 公司总市值 净利润 nvalid 1 ans 0 medR 2.43 medPE 6.856
研发费用占比 市值 净利润金额 nvalid 1 ans 0 medR 1.67 medPE 4.424
研发费用占比 市值 净利润额 nvalid 1 ans 0 medR 4.52 medPE 31.231
研发费用占比 市值 净利润总额 nvalid 0 ans 0 medR nan medPE nan
研发费用占比 市值 净利润 nvalid 1 ans 0 medR 4.44 medPE 34.075

```

### 41. assistant · `+136.0s`（距上一条 +6.0s）

<details><summary>思考</summary>

```markdown
Primary field combination yields 9 valid, answer 2. Reasonable.

But wait, is the textile company count only 188 and triple intersection only 9? That's low but the data is sparse by design. Let me sanity-check that the company_operation_status table's 7005 bmCodes include all profile companies, and the metric rows are scattered. 研发投入占比 2753, 公司市值 2700, 净利润金额 2755 — these are large sets, triple intersection across all industries should be ~7005*(0.39^3)≈415. In textile 188*(0.39^3)≈11, and with net profit>0 ~9. Consistent.

Now, one more consideration: The median P/E ratio computed as median of individual P/E values vs. median market cap / median net profit. Task says "calculate the median R&D investment ratio and the median P/E ratio respectively" — median of P/E ratios. We did that. 

Let me double-check that the answer holds if median PE were computed only among valid enterprises that are in policy provinces? No, benchmark is all valid industry enterprises.

Also "from the subset of valid enterprises located in policy-covered provinces, filter enterprises whose R&D investment ratio is higher than the industry median and whose P/E ratio is lower than the industry median." Yes.

Result 2.

Let me verify precise strictness: median PE = 21.703973 (company 783891 in 福建省). It fails strict lower. If using >= there'd be 3. Task says lower → strict.

Also R&D median = 2.80, company 488010 (浙江) equals 2.8 but Zhejiang not policy-covered anyway.

Also maybe policy provinces should include 浙江省? Policy_release_status textile rows had no 浙江省. policy_resource textile has no Zhejiang either. But check: textile industry policies might include city-level e.g., 宁波? Let's verify policy_resource industry contains 纺织 for other provinces by also checking policy_resource where industry exactly "纺织鞋服业" and city. We got 21 rows and 11 provinces. But wait policy_resource has industry lists; there may be policies where industry is "制造业" broad, or "工业制造业" including textile implicitly but not tagged. The task says "textile, footwear and apparel industry-related policies" — using tagged 纺织鞋服业 is right.

However, an alternative source for policy coverage: regional_industry_status could indicate provinces where industry policies exist per industry. Let's check regional_industry_status for industry '纺织鞋服业' targetName related to policy. Hmm, policy scope might be derived from policy dataset only. But let's inspect regional_industry_status targets to see if there's something like 政策数量 per province/industry. It has province, industryId, year, industry, targetName, value. Could contain "政策数量" per province for textile, which would define covered provinces more broadly (including provinces with policy count 0?).

Let's inspect unique targetNames in regional_industry_status and rows for textile.
```

</details>

**`pwsh`**

```powershell
python -c "
import pandas as pd
r=pd.read_csv('database/industry/regional_industry_status.csv', usecols=['province','industry','targetName','value','year'])
print(r['targetName'].value_counts().head(30).to_string())
t=r[r['industry']=='纺织鞋服业']
print('textile rows',len(t))
print(t['targetName'].value_counts().to_string())
print(t.drop_duplicates('province')[['province','targetName','value']].to_string())
"
```

### 42. tool · `+139.0s`（距上一条 +3.0s）

**↳ `pwsh` 返回**

```text
targetName
企业总数            1530
总资产合计            720
雇员总数合计           720
雇员总数均值           720
雇员总数最大值          720
雇员总数最小值          720
雇员总数中位数          720
资产负债率均值          720
资产负债率最大值         720
资产负债率最小值         720
资产负债率中位数         720
营业收入同比增减幅均值      720
营业收入同比增减幅最大值     720
营业收入同比增减幅最小值     720
营业收入同比增减幅中位数     720
营业利润同比增减幅均值      720
营业利润同比增减幅最大值     720
营业利润同比增减幅最小值     720
营业利润同比增减幅中位数     720
净利润同比增减幅均值       720
净利润同比增减幅最大值      720
净利润同比增减幅最小值      720
净利润同比增减幅中位数      720
研发投入同比增减幅均值      720
研发投入同比增减幅最大值     720
研发投入同比增减幅最小值     720
研发投入同比增减幅中位数     720
研发投入占比均值         720
研发投入占比最大值        720
研发投入占比最小值        720
textile rows 3710
targetName
企业总数                    34
纺织鞋服业-民营企业企业数量          18
总资产合计                   16
雇员总数合计                  16
雇员总数均值                  16
雇员总数最大值                 16
雇员总数最小值                 16
雇员总数中位数                 16
资产负债率均值                 16
资产负债率最大值                16
资产负债率最小值                16
资产负债率中位数                16
营业收入同比增减幅均值             16
营业收入同比增减幅最大值            16
营业收入同比增减幅最小值            16
营业收入同比增减幅中位数            16
营业利润同比增减幅均值             16
营业利润同比增减幅最大值            16
营业利润同比增减幅最小值            16
营业利润同比增减幅中位数            16
净利润同比增减幅均值              16
净利润同比增减幅最大值             16
净利润同比增减幅最小值             16
净利润同比增减幅中位数             16
研发投入同比增减幅均值             16
研发投入同比增减幅最大值            16
研发投入同比增减幅最小值            16
研发投入同比增减幅中位数            16
研发投入占比均值                16
研发投入占比最大值               16
研发投入占比最小值               16
研发投入占比中位数               16
研发投入占比增减幅均值             16
研发投入占比增减幅最大值            16
研发投入占比增减幅最小值            16
研发投入占比增减幅中位数            16
资本化研发投入合计               16
资本化研发投入均值               16
资本化研发投入最大值              16
资本化研发投入最小值              16
资本化研发投入中位数              16
资本化研发投入同比增减幅均值          16
资本化研发投入同比增减幅最大值         16
资本化研发投入同比增减幅最小值         16
资本化研发投入同比增减幅中位数         16
研发人员数量合计                16
研发人员数量均值                16
研发人员数量最大值               16
研发人员数量最小值               16
研发人员数量中位数               16
研发人员同比增减幅均值             16
研发人员同比增减幅最大值            16
研发人员同比增减幅最小值            16
研发人员同比增减幅中位数            16
雇员同比增减幅均值               16
雇员同比增减幅最大值              16
雇员同比增减幅最小值              16
雇员同比增减幅中位数              16
政府奖励资金、补贴合计             16
政府奖励资金、补贴均值             16
政府奖励资金、补贴最大值            16
政府奖励资金、补贴最小值            16
政府奖励资金、补贴中位数            16
累计中国专利申请数合计             16
累计中国专利申请数均值             16
累计中国专利申请数最大值            16
累计中国专利申请数最小值            16
累计中国专利申请数中位数            16
累计PCT专利申请数合计            16
累计PCT专利申请数均值            16
累计PCT专利申请数最大值           16
累计PCT专利申请数最小值           16
累计PCT专利申请数中位数           16
累计中国发明专利授权数合计           16
累计中国发明专利授权数均值           16
累计中国发明专利授权数最大值          16
累计中国发明专利授权数最小值          16
累计中国发明专利授权数中位数          16
累计中国发明专利失效数合计           15
累计中国发明专利失效数均值           15
累计中国发明专利失效数最大值          15
累计中国发明专利失效数最小值          15
累计中国发明专利失效数中位数          15
累计PCT发明专利失效数合计          15
累计PCT发明专利失效数均值          15
累计PCT发明专利失效数最大值         15
累计PCT发明专利失效数最小值         15
累计PCT发明专利失效数中位数         15
年度中国专利申请数合计             15
年度中国专利申请数均值             15
年度中国专利申请数最大值            15
年度中国专利申请数最小值            15
年度中国专利申请数中位数            15
年度PCT专利申请数合计            15
年度PCT专利申请数均值            15
年度PCT专利申请数最大值           15
年度PCT专利申请数最小值           15
年度PCT专利申请数中位数           15
年度中国发明专利申请数合计           15
年度中国发明专利申请数均值           15
年度中国发明专利申请数最大值          15
年度中国发明专利申请数最小值          15
年度中国发明专利申请数中位数          15
年度PCT发明专利申请数合计          15
年度PCT发明专利申请数均值          15
年度PCT发明专利申请数最大值         15
年度PCT发明专利申请数最小值         15
年度PCT发明专利申请数中位数         15
年度中国专利授权数合计             15
年度中国专利授权数均值             15
年度中国专利授权数最大值            15
年度中国专利授权数最小值            15
年度中国专利授权数中位数            15
年度中国发明专利授权数合计           15
年度中国发明专利授权数均值           15
年度中国发明专利授权数最大值          15
年度中国发明专利授权数最小值          15
年度中国发明专利授权数中位数          15
研发人员占比均值                15
研发人员占比最大值               15
研发人员占比最小值               15
研发人员占比中位数               15
国家科技进步奖合计               15
国家科技进步奖均值               15
国家科技进步奖最大值              15
国家科技进步奖最小值              15
国家科技进步奖中位数              15
国家技术发明奖合计               15
国家技术发明奖均值               15
国家技术发明奖最大值              15
国家技术发明奖最小值              15
国家技术发明奖中位数              15
省/部级科技进步奖合计             15
省/部级科技进步奖均值             15
省/部级科技进步奖最大值            15
省/部级科技进步奖最小值            15
省/部级科技进步奖中位数            15
省/部级技术发明奖合计             15
省/部级技术发明奖均值             15
省/部级技术发明奖最大值            15
省/部级技术发明奖最小值            15
省/部级技术发明奖中位数            15
国际行业奖项合计                15
国际行业奖项均值                15
国际行业奖项最大值               15
国际行业奖项最小值               15
国际行业奖项中位数               15
国家自然科学奖合计               15
国家自然科学奖均值               15
国家自然科学奖最大值              15
国家自然科学奖最小值              15
国家自然科学奖中位数              15
省/部级自然科学奖合计             15
省/部级自然科学奖均值             15
省/部级自然科学奖最大值            15
省/部级自然科学奖最小值            15
省/部级自然科学奖中位数            15
省/部级科学技术奖合计             15
省/部级科学技术奖均值             15
省/部级科学技术奖最大值            15
省/部级科学技术奖最小值            15
省/部级科学技术奖中位数            15
省级企业科技创新奖合计             15
省级企业科技创新奖均值             15
省级企业科技创新奖最大值            15
省级企业科技创新奖最小值            15
省级企业科技创新奖中位数            15
总负债合计                   15
累计所有专利被引用数合计            15
累计所有专利被引用数均值            15
累计所有专利被引用数最大值           15
累计所有专利被引用数最小值           15
累计所有专利被引用数中位数           15
累计核心专利被引次数合计            15
累计核心专利被引次数均值            15
累计核心专利被引次数最大值           15
累计核心专利被引次数最小值           15
累计核心专利被引次数中位数           15
累计中国发明专利申请数合计           15
累计中国发明专利申请数均值           15
累计中国发明专利申请数最大值          15
累计中国发明专利申请数最小值          15
累计中国发明专利申请数中位数          15
累计PCT发明专利申请数合计          15
累计PCT发明专利申请数均值          15
累计PCT发明专利申请数最大值         15
累计PCT发明专利申请数最小值         15
累计PCT发明专利申请数中位数         15
参与起草国家标准合计              15
参与起草国家标准均值              15
参与起草国家标准最大值             15
参与起草国家标准最小值             15
参与起草国家标准中位数             15
参与起草行业标准合计              15
参与起草行业标准均值              15
参与起草行业标准最大值             15
参与起草行业标准最小值             15
参与起草行业标准中位数             15
纺织鞋服业-深交所企业数量           13
纺织鞋服业-上交所企业数量           13
纺织鞋服业-民营企业-深交所企业数量      12
纺织鞋服业-港交所企业数量           11
纺织鞋服业-民营企业-上交所企业数量      11
总资产中位数                  11
纺织鞋服业-民营企业-港交所企业数量      10
研发投入金额中位数               10
纺织鞋服业-地方国有企业企业数量         9
总负债均值                    9
市场价值均值                   9
营业收入金额合计                 8
营业收入金额均值                 8
营业利润金额均值                 8
营业利润金额最小值                8
公司市值最大值                  8
营业利润金额最大值                8
公司市值中位数                  8
纺织鞋服业-外资企业企业数量           7
净利润金额最大值                 7
研发投入金额合计                 7
总资产最小值                   7
公司市值合计                   7
营业利润总额中位数                7
研发投入金额最大值                6
营业利润金额中位数                6
公司市值最小值                  6
资产合计最大值                  6
净利润金额最小值                 6
研发支出金额均值                 6
营业利润总额合计                 6
净利润金额中位数                 6
营业利润总额最大值                6
营业收入金额中位数                6
总负债中位数                   6
净利润金额均值                  6
纺织鞋服业-外资企业-港交所企业数量       5
纺织鞋服业-地方国有企业-上交所企业数量     5
资产总额均值                   5
总资产最大值                   5
净利润合计                    5
营业收入金额最大值                5
营业收入金额最小值                5
经营利润金额合计                 5
营收额中位数                   5
净利润金额合计                  5
资产总额最小值                  4
净利金额最小值                  4
研发投入金额最小值                4
市场价值中位数                  4
总负债金额最大值                 4
总负债最小值                   4
负债总额中位数                  4
营业收入最小值                  4
研发投入最小值                  4
公司总市值合计                  4
市场价值最小值                  4
负债合计最大值                  4
研发投入合计                   4
研发费用金额均值                 4
市值最小值                    4
营收金额最大值                  4
营业收入总额最小值                4
市值最大值                    4
研发投入总额最小值                4
总资产金额均值                  4
净利润额中位数                  4
市值合计                     4
纺织鞋服业-中央国有企业企业数量         3
纺织鞋服业-外资企业-上交所企业数量       3
纺织鞋服业-地方国有企业-深交所企业数量     3
净利金额均值                   3
研发投入金额均值                 3
研发费用金额中位数                3
营收金额合计                   3
研发投入总额最大值                3
营业利润均值                   3
营业利润总额最小值                3
公司市值均值                   3
负债总额度最大值                 3
负债总额度最小值                 3
总资产均值                    3
资产总额度中位数                 3
净利润总额均值                  3
净利润总额最大值                 3
营业利润总额均值                 3
营业利润最小值                  3
负债总额最小值                  3
净利润总额最小值                 3
营收额均值                    3
营收额最大值                   3
研发支出金额最大值                3
营业利润金额合计                 3
净利润最大值                   3
研发费用金额最大值                3
净利润最小值                   3
总负债金额最小值                 3
资产合计均值                   3
净利润额合计                   3
营收额合计                    3
纺织鞋服业-外资企业-深交所企业数量       2
纺织鞋服业-地方国有企业-港交所企业数量     2
纺织鞋服业-集体企业企业数量           2
纺织鞋服业-中央国有企业-港交所企业数量     2
资产合计中位数                  2
净利金额中位数                  2
营业收入中位数                  2
市值均值                     2
资产合计最小值                  2
净利润总额合计                  2
净利润均值                    2
净利润中位数                   2
营收金额中位数                  2
负债合计均值                   2
负债合计中位数                  2
营业收入合计                   2
营业收入均值                   2
研发费用金额最小值                2
营业利润合计                   2
市值中位数                    2
市场价值最大值                  2
净利润额均值                   2
公司总市值最大值                 2
负债合计最小值                  2
总负债金额中位数                 2
资产总额最大值                  2
净利润总额中位数                 2
营收金额均值                   2
营业利润中位数                  2
负债总额最大值                  2
资产总额度最小值                 2
营收金额最小值                  2
研发投入总额合计                 2
研发支出金额中位数                2
公司总市值均值                  2
公司总市值最小值                 2
总资产金额最大值                 2
净利润额最大值                  2
经营利润金额最小值                2
负债总额均值                   2
营业收入总额最大值                2
研发投入均值                   2
经营利润金额均值                 2
研发支出金额最小值                2
公司总市值中位数                 2
研发支出金额合计                 2
总负债最大值                   2
营业收入最大值                  2
纺织鞋服业-中央国有企业-上交所企业数量     1
纺织鞋服业-北交所企业数量            1
纺织鞋服业-民营企业-北交所企业数量       1
纺织鞋服业-集体企业-上交所企业数量       1
纺织鞋服业-集体企业-深交所企业数量       1
研发费用金额合计                 1
营业利润最大值                  1
市场价值合计                   1
负债总额度中位数                 1
资产总额度均值                  1
资产总额度最大值                 1
经营利润金额中位数                1
负债总额度均值                  1
研发投入总额均值                 1
净利金额合计                   1
研发投入最大值                  1
经营利润金额最大值                1
总资产金额最小值                 1
总负债金额均值                  1
营收额最小值                   1
营业收入总额中位数                1
营业收入总额均值                 1
净利金额最大值                  1
研发投入中位数                  1
      province targetName  value
267        广东省       企业总数   33.0
850        北京市       企业总数    7.0
1257       吉林省       企业总数    0.0
1542       江苏省       企业总数   16.0
1955       辽宁省       企业总数    1.0
2299       上海市       企业总数   13.0
2707       安徽省       企业总数    5.0
3050       四川省       企业总数    2.0
3419       浙江省       企业总数   42.0
3820       湖南省       企业总数    2.0
4086       河北省       企业总数    1.0
4280  新疆维吾尔自治区       企业总数    1.0
4492   香港特别行政区       企业总数   19.0
4894       山东省       企业总数   11.0
5228       河南省       企业总数    2.0
5439       山西省       企业总数    0.0
5621       江西省       企业总数    2.0
5773       青海省       企业总数    0.0
5890       海南省       企业总数    1.0
6105       湖北省       企业总数    1.0
6307    内蒙古自治区       企业总数    0.0
6484       重庆市       企业总数    0.0
6695       陕西省       企业总数    0.0
6984       福建省       企业总数   17.0
7264   广西壮族自治区       企业总数    0.0
7452       天津市       企业总数    0.0
7637       云南省       企业总数    0.0
7785       甘肃省       企业总数    0.0
7880   宁夏回族自治区       企业总数    1.0
8025       贵州省       企业总数    0.0
8168      黑龙江省       企业总数    0.0
8297     西藏自治区       企业总数    0.0
8363   澳门特别行政区       企业总数    0.0
8424       台湾省       企业总数    0.0

```

### 43. assistant · `+145.0s`（距上一条 +6.0s）

<details><summary>思考</summary>

```markdown
Regional industry status has no policy count target. So policy coverage comes from policy_release_status. Good.

Interesting: regional data shows provinces with textile enterprises, but no policy dimension.

One more thought: Perhaps policy coverage should include provinces from policy_resource with industry tagged "纺织鞋服业" including national policies (province NaN) → those national policies apply to all provinces? The task says "provinces covered by textile, footwear and apparel industry-related policies". Hmm. This is ambiguous: national policies (province NaN) might cover all provinces, making all provinces covered → answer would be 4 (all valid in any province? let's check: all 9 valid, filter → 山东省, 四川省 pass; 浙江省 488010 fails R&D; 福建省 equals PE median fails; 江苏省 fails both; 北京市 fails PE; 河南省 fails PE; 上海市 fails PE; 浙江省 672714 fails R&D. So 5 companies pass R&D>2.8 and PE<21.704: let's compute: 
- 370638 山东 3.96, 5.34 ✓
- 913349 四川 3.79, 8.77 ✓
- 783891 福建 2.38 <2.8 ✗ (R&D fails!)
Wait 2.38 < 2.8, so 福建 fails R&D regardless. Earlier I said PE equals median; both fail actually.
- 392652 上海 2.54 <2.8 fails R&D.
- 672714 浙江 2.71 fails R&D.
- 488010 浙江 2.80 equals median, fails strict.
So only 2 pass both among all 9 regardless of province! Because the only ones with R&D>2.8: 370638 (3.96), 913349 (3.79), 922975 (5.26, Jiangsu, PE 68.6), 472363 (2.87, Henan, PE 80.6). Among these PE<21.704: 370638 and 913349 only. So actually province doesn't matter! Answer = 2 either way. 

So regardless of policy-province interpretation (even all provinces), answer is 2. That's robust.

Let me confirm: Companies with R&D > 2.8: 370638 3.96, 913349 3.79, 922975 5.26, 472363 2.87. Yes 4. Their PEs: 5.34, 8.77, 68.56, 80.61. Only 2 below 21.704. Both in policy provinces (山东, 四川). So answer 2 robustly.

Thus answer: 2.

Double check exact median PE: with 9 values, median = 21.703973... which is company 783891's PE, but it fails R&D anyway. So answer robust to median computation method? If median PE computed as median of valid in province subset (4 companies: 370638 5.34, 913349 8.77, 392652 301.7, 783891 21.7) median = (8.77+21.70)/2=15.24 → then PE<15.24 gives 370638, 913349 → still 2. Robust.

Answer 2.
```

</details>

2
