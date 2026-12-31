# Case12：AgenticDataBench

## 1. 这个基准是什么

基准名称：AgenticDataBench。

它给你一份真实数据和一个数据分析任务，要求你像数据分析师一样写代码、算结果，并把答案保存成指定文件（CSV/JSON/TXT/图片等），最后由官方评测器按文件内容打分。

任务形式：比如“算某个指标并输出 `output.csv`”“训练/比较模型并输出 `output.json`”“画图并输出 `output.png`”。题目来自多个真实业务领域（金融、农业、电商、交通、医疗等）。

题目规模：官方公开 DevSet 有 246 题；另外还有 98 题私有 TestSet 不公开。本地能跑的是公开 DevSet。

本地位置：
- 基准代码/题目：`AgenticDataBench/testbed/`
- 题目清单：`testbed/tasks/dev.jsonl`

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

启用：`builtin_shell=True, builtin_fs=True`（DSH 内置 shell + 文件工具）。

运行环境：Linux Docker 容器（专用派生镜像，带 pandas/numpy/scipy/matplotlib/sklearn 等常见数据科学依赖）。

没有注册额外的题目专用 bridge 工具；模型主要靠通用 shell/文件能力自己完成任务。

结果交付方式：把题目要求的文件写到工作区根目录。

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

题目定义：`Benchmarks/case12/AgenticDataBench/testbed/tasks/dev.jsonl`

gold 文件：`Benchmarks/case12/AgenticDataBench/testbed/gold/<task_id>/...`

官方判分器：`Benchmarks/case12/AgenticDataBench/testbed/evaluate.py`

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
