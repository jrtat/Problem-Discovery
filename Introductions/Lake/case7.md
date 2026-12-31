# Case7：DataClawBench（脏数据里的分析问答基准）

> 这份说明尽量用通俗的话写，默认读者是普通本科生。

## 1. 这个基准是什么

- **基准名字**：DataClawBench（DataClaw），由中山大学 GTML-LAB 等发布。
- **一句话理解**：它给你一堆“有点乱”的真实风格数据表（企业、行业、政策等），然后问一个分析问题。你要自己在数据里找证据、算数、对口径，最后给出答案。
- **它故意把数据弄“脏”一点**：比如同一个东西名字不一样、同一列里混着不同单位（元/万元/百万元）、统计范围不一致等。所以它考的不是“会不会写 pandas”，而是“能不能把口径认对”。
- **题目规模**：官方 README 写明 492 道题、7 类任务（综合决策、假设验证、产业规划、风险评估等）。本地仓库里完整题面在 `Benchmarks/case7/DataClaw/tasks/`，数据在 `Benchmarks/case7/DataClaw/assets/database/`。
- **本次我们实际跑的样本**：`Benchmarks/case7/Sampling/sample.json` 抽了 38 道 hard 题（4 类：comprehensive_decision / hypothesis_verification / industry_planning / risk_assessment）。

## 2. 基准要求智能体能访问的数据有哪些？我们的基线实际能访问哪些？

### 基准给每道题准备了什么

每道题是一个任务说明（markdown 文件），里面会写：
- 题目问题（Prompt）
- 期望行为（Expected Behavior）
- 评分标准（Grading Criteria / LLM Judge Rubric）
- 允许使用的文件（`workspace_files`）
- gold 答案文件位置（`gold_file`）

数据主要在 `assets/database/`，比如：
- `database/enterprise/`：企业概况、经营状况等 CSV
- `database/industry/`：行业统计 CSV
- `database/policy/`：政策发布状态、政策正文 CSV
- `database/internal_metrics.csv`：指标口径说明
- `database/bilingual_translation_english_chinese.json`：中英文名称对照

题目通常会明确说：`Only use files under ./database/`（只能用 `./database/` 下的文件）。

### 我们的 DSH 基线实际能访问哪些

实现位置：`Benchmarks/case7/Adapter/dataclaw_adapter.py`。

- 适配器先读 `Benchmarks/case7/utils/ref/manifest.json`（题目清单）。
- 每道题只复制这道题 `workspace_files` 声明的文件到运行目录的 `work/database/...`。
- 不复制 gold 答案文件（`qa_gold/...`）到工作区。
- 不复制题库里其他题的答案、也不给评分标准给模型。

也就是说，模型能看到的是“这道题需要的数据文件 + 题目文字”；看不到标准答案。

### 有没有区别

| 项目 | 基准/官方设定 | 我们的 DSH 基线 | 有无实质区别 |
|---|---|---|---|
| 题目数据 | 使用 `database/` 数据（按题目声明文件） | 按 manifest 的 `workspace_files` 复制对应文件到 `work/database/` | 基本一致；我们是按题目声明做最小复制 |
| 题目说明 | 给模型题目 prompt | 给模型题目 prompt | 无 |
| gold/评分标准 | 不应作为答题输入给模型 | 不复制进工作区，只在判分时使用 | 无 |
| 其他题目数据/答案 | 不应泄露 | 不复制 | 无 |
| 工作区位置 | 官方容器里有 workspace | 我们是 `work/`（里面有 `database/`） | 路径形式不同，本质一致 |

补充：从 manifest 样例看，很多题会声明同一组 19 个 database 文件（企业/行业/政策/指标/翻译表），相当于给模型一个固定的“数据仓库子集”。

## 3. 基准要求智能体能使用的工具有哪些？我们的实际基线实际能使用哪些？

### 基准任务本身的要求

DataClawBench 的题目更像“开放式数据分析任务”：
- 需要自己读文件、筛数据、算数、核对口径；
- 题目要求只用 `./database/` 下的数据；
- 官方 README 里提到它用 OpenClaw 容器化评测（每题一个容器，跑 agent，再收集结果）。

### 我们的 DSH 基线实际能用哪些工具

我们的 case7 运行方式是 DSH headless 跑在 Linux Docker 容器里（见 `bench_core/runtime.py` / `bench_core/container.py`），不是 OpenClaw。

- 启用的内置工具：`builtin_shell=True, builtin_fs=True`
- 实际允许的工具（case7 sandbox profile）：`apply_patch, bash, edit, glob, grep, read, read_image, write`
- 网络：`isolate_network=True`，并且走容器隔离网络（不能上公网）
- 系统提示里还明确要求：不要联网/不要搜网页、不要用子代理/后台任务/todo/goal，不要看父目录
- 工作区权限：`/workspace` 只读，`/tmp` 可写（case7 没有额外可写输出目录）。所以模型不能靠“写个答案文件提交”，只能把最终答案写在最后一条消息里

### 能不能调用 PowerShell？能不能联网？

- **PowerShell**：不能。case7 在 Linux Docker 容器里运行，shell 是 bash/Linux 环境，不是 Windows PowerShell。
- **联网**：不能访问公网。题目也要求只用本地 `./database/` 数据；我们的运行环境还做了网络隔离。

### 有没有区别

| 项目 | 基准/官方常见运行方式 | 我们的 DSH 基线 | 有无实质区别 |
|---|---|---|---|
| 执行环境 | 官方是 OpenClaw + Docker 容器 | DSH + Docker 容器 | 平台不同，但都是容器化跑题 |
| 文件/命令能力 | 需要能读文件、跑命令分析数据 | 提供 bash/read/write/edit/grep/glob 等 | 能力大体对齐 |
| 联网 | 题目要求不靠外部数据；官方流程也不是让你上网查答案 | 隔离网络，不能上公网 | 符合题目要求 |
| PowerShell | 不需要（Linux 环境） | 不提供（Linux 容器） | 无 |
| 提交方式 | 最终答案在模型输出中 | 最终答案也是最后一条消息（`artifacts/answer.txt` 只是存档） | 无实质区别 |

## 4. gold（标准答案）在哪里？怎么判分？我们有没有实现？

### 标准答案 gold 在哪里

case7 的“标准答案信息”主要在两处：

- 题目 markdown（`Benchmarks/case7/DataClaw/tasks/<task_id>.md`）
  - 里面有 Prompt、Expected Behavior、Grading Criteria
  - 还有 `LLM Judge Rubric`，里面通常直接给出 gold answer（比如 `"Jiangsu Province"`）和判分规则
- 本地抽取出的 gold 文件：`Benchmarks/case7/utils/ref/gold/<task_id>.json`
  - 方便我们本地判分时读取

### 判分逻辑（重点）

DataClawBench 这类题不是简单“字符串完全一样就算对”。因为答案可能是数字、地名、百分比、或者一段结论文字，所以官方用 **LLM 裁判**（judge）来判断“语义上是否等价/是否符合要求”。

官方判分大致流程（见 `DataClaw/dataclaw/utils/grading.py`）：
1. 取模型最后一条有效回答。
2. 把“题目 + 期望行为 + 模型答案 + rubric（金标准和评分规则）”拼成 judge prompt。
3. 让 judge 模型输出一个 JSON，里面有 `scores`、`total`、`notes`。
4. 读取 `total` 作为分数（这批题很多是 0/1，也可能出现部分分）。

简单说：**判分是程序发起的、由 LLM 裁判按 rubric 打分**，不是人工一题题批，也不是简单的纯字符串匹配。

### 我们的基线有没有实现这些

实现了，而且尽量复用官方判分逻辑：

- `case7/Adapter/dataclaw_adapter.py` 里：
  - 用官方 task loader 读取题目；
  - 用官方 grading.py 的函数构造 judge prompt（`_build_judge_prompt`）；
  - 用官方函数解析/规范化 judge 返回（`_parse_json_from_text`、`_normalize_judge_response`、`_has_total_field`）。
- 不同点主要在“怎么把 judge 请求发出去”：
  - 官方是“在任务容器里再起一个 judge agent”；
  - 我们是“从本地通过 HTTP 调用一个 OpenAI-compatible 的 judge 模型接口”。
- 也保留了官方类似的重试逻辑（格式不对会重试，最多按官方次数）。

所以可以理解为：**判分标准尽量沿用官方，传输方式做了适配层改造**。

## 5. 我们基线在 Case7 上的实际表现

> 注意：case7 的分数来自 LLM judge，不同 judge 模型/端点可能带来小幅波动；看结果时要把“模型、judge、题目数”一起看。

### A. DSH bench_core 路线（`case7/utils/run.py` + `dataclaw_adapter.py`）

`Benchmarks/case7/utils/runs/dc1224/summary.json`（38 题，hard）
- 模型/判分：agent 与 judge 都是 `iceman-contributor-free`（opencode 端点）
- 结果：38 题都跑完；29 题拿到 judge 分数，8 题超时，1 题基础设施错误
- 总分：18.5 / 38
- 平均分：按已判分题 0.6379；按全 38 题算 0.4868

`Benchmarks/case7/utils/runs/dots1225/summary.json`（38 题，hard）
- 模型/判分：judge 是 `dots3-note-prev`（zenmux 端点）；agent 模型按当次运行环境记录
- 结果：38 题都跑完；34 题拿到 judge 分数，4 题超时
- 总分：18.0 / 38
- 平均分：按已判分题 0.5294；按全 38 题算 0.4737

`learn` 目录只有 3 题小样本（1.5/3），只能算冒烟，不代表整体水平。

### B. `Problem Discovery/case7` 里那套结果（不是 DSH bench_core 同一条路线）

`Problem Discovery/case7/README.md` 记录的是另一套流程：
- 61 道 hard（排除了 international_comparison）
- 作答模型：`deepseek-v4.1-flash`
- 判分：官方口径 LLM judge（Command Code Provider API）
- 结果：Acc 48.1%（29 满分 + 1 个部分分 0.33）

这份结果有参考价值，但它的运行脚本/流程和 case7 这套 DSH bench_core 适配器不是同一条链路，不能直接混算。

## 6. 其他值得知道的细节（通俗版）

- **最后一条消息就是答案**：case7 没有“上传答案文件”按钮。模型聊完最后那条回复就是答卷。
- **脏数据是故意的**：单位混用、名字不统一、口径不一致，都是题目的一部分。很多错题不是算不动，而是“找错列/没换算单位/范围筛错了”。
- **超时很常见**：题目要翻很多表，模型容易一直查一直算。dots1225 还有 4 个超时，dc1224 有 8 个超时。
- **judge 不是完美的**：LLM 裁判比死板字符串好用，但也可能有轻微波动。所以看分数时最好连同 judge 模型、样本数一起看。
- **安全边界**：我们的适配器只给题目声明的数据文件，不给 gold；容器网络隔离；workspace 只读。这样能减少“偷看答案/上网找答案”的风险。

## 7. 证据路径（本次调研看的文件）

- 基准说明：`Benchmarks/case7/DataClaw/README.md`
- 题目样例：`Benchmarks/case7/DataClaw/tasks/task_001_comprehensive_decision_easy_easy001.md`
- 官方判分逻辑：`Benchmarks/case7/DataClaw/dataclaw/utils/grading.py`
- 我们的适配层：`Benchmarks/case7/Adapter/dataclaw_adapter.py`、`Benchmarks/case7/utils/run.py`
- 题目清单与 gold：`Benchmarks/case7/utils/ref/manifest.json`、`Benchmarks/case7/utils/ref/gold/`
- 样本与成绩：`Benchmarks/case7/Sampling/sample.json`、`Benchmarks/case7/utils/runs/dc1224/summary.json`、`Benchmarks/case7/utils/runs/dots1225/summary.json`、`Benchmarks/case7/utils/runs/learn/summary.json`
- 另一套流程留档（非同一条 DSH bench_core 路线）：`Problem Discovery/case7/README.md`
- 运行沙箱/预算：`Benchmarks/Baseline/bench_core/sandbox.py`、`Benchmarks/Baseline/bench_core/budgets.py`、`Benchmarks/Baseline/bench_core/preflight.py`
