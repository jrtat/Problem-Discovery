# Case12：AgenticDataBench（数据分析产出文件基准）

> 这份说明尽量用通俗的话写，默认读者是普通本科生。

## 1. 这个基准是什么

- **基准名字**：AgenticDataBench。
- **一句话理解**：它给你一份真实数据和一个数据分析任务，要求你像数据分析师一样写代码、算结果，并把答案保存成指定文件（CSV/JSON/TXT/图片等），最后由官方评测器按文件内容打分。
- **题目长什么样**：比如“算某个指标并输出 `output.csv`”“训练/比较模型并输出 `output.json`”“画图并输出 `output.png`”。题目来自多个真实业务领域（金融、农业、电商、交通、医疗等）。
- **规模**：官方公开 DevSet 有 246 题；另外还有 98 题私有 TestSet 不公开。本地能跑的是公开 DevSet。
- **本地位置**：
  - 基准代码/题目：`Benchmarks/case12/AgenticDataBench/testbed/`
  - 题目清单：`testbed/tasks/dev.jsonl`
  - 我们的适配器：`Benchmarks/case12/Adapter/agenticdata_adapter.py`
  - 运行脚本：`Benchmarks/case12/utils/run.py`

## 2. 基准要求智能体能访问的数据有哪些？我们的基线实际能访问哪些？有没有区别？

### 基准给每道题准备了什么

每道题通常包括：

- 题目描述（自然语言任务要求）。
- 输入数据（放在 `testbed/datasets/<domain>/...`，不同题可能属于不同领域目录）。
- 期望输出文件名（题目里会要求写成什么文件）。
- gold 标准结果和判分规则（在 `testbed/gold/`、`dev.jsonl`、评测代码里；这些是判分用的，不该当作弊输入）。

### 我们的 DSH 基线实际能访问哪些

我们的适配器会按题目准备工作区：

- 读取该题的题面（`question`）并生成任务提示。
- 把该题对应的 domain 数据目录复制进工作区（按官方 testbed 的数据组织方式）。
- 如果题目需要画图并按官方 plotting helper 处理，会把官方 `image.py` helper 复制进工作区（用于生成评测需要的图像 sidecar）。
- **不会复制** gold、评测器内部答案文件、`dev.jsonl` 里的判分元数据到工作区。

### 有没有区别

| 项目 | 基准/官方设定 | 我们的 DSH 基线 | 有无实质区别 |
|---|---|---|---|
| 题面 | 任务描述 | 使用题目原始 question | 一致 |
| 输入数据 | 对应 domain 数据目录 | 复制对应 domain 数据目录到工作区 | 一致 |
| 输出要求 | 指定文件名 | 按题目要求写到工作区根目录 | 一致 |
| gold/判分元数据 | 仅评测端使用 | 不放进工作区 | 一致（防泄漏） |
| 画图辅助脚本 | 官方 image helper 机制 | 需要时复制官方 `image.py` | 一致 |

补充：官方 DevSet 的题目和 gold 本来就是公开的；适配器不主动提供这些内容，但如果容器能联网，模型理论上可能自己去网上搜到公开资料。这是运行环境层面的限制，不是我们主动喂答案。

## 3. 基准要求智能体能使用的工具有哪些？我们的实际基线实际能使用哪些？有没有区别？

### 基准期望的能力

AgenticDataBench 期待的是“数据智能体”能自己动手完成分析：

- 读数据文件（CSV/JSON/Parquet/SQLite/Excel/图片等，视题目而定）；
- 写代码处理数据（Python 很常见）；
- 计算统计量、做建模、生成图表；
- 把结果保存成指定文件。

官方也提供过不同 harness（如 DA-Agent/Smolagents/Claude Code/Codex）跑法，说明它不绑定唯一框架。

### 我们的 DSH 基线实际能用哪些

- 启用：`builtin_shell=True, builtin_fs=True`（DSH 内置 shell + 文件工具）。
- 运行环境：Linux Docker 容器（专用派生镜像，带 pandas/numpy/scipy/matplotlib/sklearn 等常见数据科学依赖）。
- 没有注册额外的题目专用 bridge 工具；模型主要靠通用 shell/文件能力自己完成任务。
- 结果交付方式：把题目要求的文件写到工作区根目录。

### 能不能调用 PowerShell？能不能联网？

- **PowerShell**：不能。运行环境是 Linux 容器，使用的是 bash/Linux shell，不是 Windows PowerShell。
- **联网**：容器默认没有专门做断网处理（官方 harness 也允许安装依赖等联网行为）。但题目本身不要求模型上网查答案；如果要做更严格的“防泄漏基线”，需要额外断网并预装依赖。

### 有没有区别

| 项目 | 基准/官方常见做法 | 我们的 DSH 基线 | 有无实质区别 |
|---|---|---|---|
| 通用编程分析能力 | 需要 | 提供 shell + 文件工具 | 一致 |
| Python/数据科学库 | 需要 | 容器里预装常用库 | 一致方向 |
| PowerShell | 不需要（Linux 环境） | 不提供（Linux 容器） | 无 |
| 联网 | 官方不强制断网 | 默认也不强制断网（有泄漏风险说明） | 基本一致，但都应在报告中注明 |
| 提交方式 | 写指定输出文件 | 写指定输出文件 | 一致 |

## 4. gold（标准答案）在哪里？怎么判分？我们有没有实现这些？

### 标准答案 gold 在哪里

- 题目定义：`Benchmarks/case12/AgenticDataBench/testbed/tasks/dev.jsonl`
- gold 文件：`Benchmarks/case12/AgenticDataBench/testbed/gold/<task_id>/...`
- 官方判分器：`Benchmarks/case12/AgenticDataBench/testbed/evaluate.py`

### 判分逻辑

这是**程序判分**，不是人工看你代码写得好不好，也不是 LLM 打印象分。

流程大致是：

1. 适配器把模型产出的指定文件收集到评测目录。
2. 按题目要求写一个最小 `result.json`（让官方 evaluator 能读取）。
3. 调官方 `evaluate.py` 对单题评分。
4. evaluator 按题目的 `eval_func` 选择比较方式。

官方覆盖的比较类型包括（DevSet 可见的几类）：
- `compare_csv`：按列/主键等比较表格；
- `compare_json` / `compare_json_normalized`：按 JSON 字段和值比较；
- `compare_text`：文本归一化后比较；
- `compare_image`：图片相关比较（可能配合 sidecar）；
- `compare_model` / `compare_predictions` / `compare_sqlite` 等：对应特定任务类型。

关键特点：
- **按文件判分**：没生成要求文件，通常就没分或低分。
- **分数可以是 0~1**：不一定只有全对/全错。
- **没有过程分**：代码写得再辛苦，只要输出文件不对，分数也不会因为“思路像”而给很多；反过来文件对了就按规则给分。

### 我们的基线有没有实现这些

实现了，且尽量复用官方判分：

- `collect()` 只收题目声明的交付文件（以及图片任务需要的 sidecar）。
- `write_result_json()` 生成官方 evaluator 需要的最小结果结构。
- `grade()` 调官方 `testbed/evaluate.py`，读取官方分数和细节。

我们没有重写判分规则；这样能避免“自己判一套、官方另一套”。

## 5. 我们基线在 Case12 上的实际表现

Case12 已有正式适配与批量评测链路（`agenticdata_adapter.py` + `utils/run.py` + 官方 `evaluate.py`）。

- 公开 DevSet 有 246 题，可按 domain_group 分领域统计。
- 已有实测结果；具体分数、通过/部分得分情况、超时和错误分布，以 `Benchmarks/case12/utils/runs/*/summary.json` 及对应 `result.json` / `eval_root/` / `eval_results/` 为准。
- 这份文档只做基准和接入方式的总体说明，不在这里写某一次运行的成绩。

## 6. 其他值得知道的细节（通俗版）

- **公开 DevSet 不等于私有 TestSet**：本地结果只能说明公开 DevSet 上的表现，不能冒充官方完整榜单。
- **这类题很吃工程细节**：文件名错、列名错、格式错、少一个输出文件，都可能直接丢分。
- **大数据文件会拖慢运行**：有些 domain 数据很大，准备工作区和计算都要时间/内存。
- **联网风险要单独说明**：公开 DevSet 本来公开，若容器不做断网，严格意义上存在“模型上网查资料”的风险；要做严格基线应断网并预装依赖。
- **我们的适配层原则**：不改 benchmark 本体、不改官方 evaluator，只在适配层做接入、沙箱和运行记录。

## 7. 证据路径（本次调研看的文件）

- 基准说明：`Benchmarks/case12/README.md`、`Benchmarks/case12/AgenticDataBench/README.md`
- 题目/金标/评测器：`Benchmarks/case12/AgenticDataBench/testbed/tasks/dev.jsonl`、`Benchmarks/case12/AgenticDataBench/testbed/gold/`、`Benchmarks/case12/AgenticDataBench/testbed/evaluate.py`
- 数据部署：`Benchmarks/case12/utils/prepare_data.py`、`Benchmarks/case12/AgenticDataBench/testbed/datasets/`
- 我们的适配层：`Benchmarks/case12/Adapter/agenticdata_adapter.py`、`Benchmarks/case12/utils/run.py`、`Benchmarks/case12/utils/sandbox.Dockerfile`
- 样本与结果：`Benchmarks/case12/Sampling/sample.json`、`Benchmarks/case12/utils/runs/*/summary.json`、对应 run 目录下的 `result.json` / `eval_root/`
- 学习笔记：`Benchmarks/temp/Learning/03-agenticdatabench-case12.md`
