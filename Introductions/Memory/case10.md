# Case10：SMMBench（多源多模态记忆问答基准）

> 这份说明尽量用通俗的话写，默认读者是普通本科生。

## 1. 这个基准是什么

- **基准名字**：SMMBench（A Benchmark for Source-Distributed Multimodal Agent Memory）。
- **一句话理解**：它把很多“聊天记录 + 图片 + 文档线索”混在一起，问你一个问题。你要自己去翻记录、看图、把分散在不同来源里的证据拼起来，再回答。
- **它难在哪里**：题目往往不是一眼就能看到答案。证据可能分散在多个来源里（比如群聊、私聊、图片说明），中间还可能夹着过时或错误的信息。
- **题目类型**（官方数据里常见）：
  - `Single_Hop_QA`：找一条关键证据就能答。
  - `Multi_Hop_QA`：要把多条证据串起来。
  - `Conflict_Resolution_QA`：要识别哪条是更新/正确的信息，别被旧信息带偏。
  - `Preference_QA`：根据聊天里透露的偏好和当前场景做判断。
  - `Function_Call`：不直接答事实，而是输出“下一步该调什么工具、参数是什么”的 JSON 计划。
  - `Other`：其他类型（数量较少）。

本地基准位置：`Benchmarks/case10/SMMBench/`（`Dataset/Samples/` 放题目和语料，`Dataset/Images/` 放图片，`evaluation/` 放官方评测代码）。

## 2. 基准要求智能体能访问的数据有哪些？我们的基线实际能访问哪些？有没有区别？

### 基准给每道题准备了什么

SMMBench 按 `cluster` 组织数据。一个 cluster 可以理解成“一套相关的聊天环境”，里面通常有：

- `QA_sample.json`：这个 cluster 的题目（问题、选项、答案、证据标注、题型等）。
- 若干对话日志 JSON：如 `group_chat_*.json`、`user_assistant_conversation_*.json`。
- 图片文件：对话或题目里引用到的图片（在 `Dataset/Images/` 目录）。

题目里经常会引用类似 `Fig. xxxx`、`Doc. xxxx`、`Table. xxxx` 这样的编号，意思是让你去对应来源里找证据。

### 我们的 DSH 基线实际能访问哪些

我们的适配器（`case10/Adapter/smmbench_adapter.py`）会为当前题准备一个工作目录：

- `work/data/`：复制该 cluster 的对话日志 JSON（不复制 `QA_sample.json` 作为可作弊答案来源）。
- `work/images/`：复制这题相关/该 cluster 引用到的图片（按适配器收集规则）。
- `work/QUESTION.md`：题面、选项、答题格式说明。
- `work/out/`：预建目录（但这类题最终不是靠上传文件判分）。

也就是说，模型能看到的是“这道题的题面 + 对应 cluster 语料 + 相关图片”；不会被直接喂入标准答案。

### 有没有区别

| 项目 | 基准/官方数据组织 | 我们的 DSH 基线 | 有无实质区别 |
|---|---|---|---|
| 题目 | `QA_sample.json` 中的问题/选项 | 写入 `QUESTION.md` 给模型看 | 形式不同，内容一致 |
| 语料 | cluster 下的群聊/私聊 JSON | 复制到 `work/data/` | 一致 |
| 图片 | `Dataset/Images/` 中被引用图片 | 复制相关图片到 `work/images/` | 一致（按题目/语料引用收集） |
| 标准答案 | 在 `QA_sample.json` 里 | 不作为答题输入给模型，只用于判分 | 一致（防作弊） |
| 访问方式 | 官方可有多种 memory/RAG 方案 | 我们让 DSH 直接读原始文件/图片做检索 | **方法不同**，但数据来源是同一套 |

## 3. 基准要求智能体能使用的工具有哪些？我们的实际基线实际能使用哪些？有没有区别？

### 基准“要求”的能力

SMMBench 本身考的是多模态记忆/检索能力，不强制规定你必须用某一种 agent 框架。官方仓库里有不同 baseline（memory/RAG/long-context 等）实现方式各不一样。

但从题目形式看，模型通常需要具备这些能力：
- 读文本日志（JSON 对话）；
- 看图片；
- 在多来源里检索证据；
- 对 Function_Call 题输出结构化 JSON 计划。

### 我们的 DSH 基线实际能用哪些

我们的 case10 适配器给 DSH 的配置是：

- 启用：`builtin_shell=True, builtin_fs=True`
- 额外工具：`read_image`
- 网络：`isolate_network=True`（隔离网络）
- 实际常用工具：`bash`、`grep`、`read`、`glob`、`edit/write`、`read_image` 等（以 sandbox/profile 实际允许为准）

典型做法是：先 `grep` 找图号/关键词，再 `read` 看对话上下文，再 `read_image` 看图片，最后回答。

### 能不能调用 PowerShell？能不能联网？

- **PowerShell**：不能。我们的基线在 Linux Docker 容器里跑，shell 是 bash，不是 Windows PowerShell。
- **联网**：不能。适配器设置了网络隔离，模型不能上网查答案。

### Function_Call 题要特别说明

Function_Call 题里会给“候选工具列表”，但那是**题目里让模型写计划用的工具名字**，不是 DSH 真的注册了这些外部工具。  
也就是说，模型要输出 JSON 调用计划（比如该调哪个工具、传什么参数），**不是**真的去执行 PubMed 搜索、真的去生成 Excel。

### 有没有区别

| 项目 | 基准官方思路 | 我们的 DSH 基线 | 有无实质区别 |
|---|---|---|---|
| 读日志/检索 | 可以自己实现 | 用 bash/grep/read/glob 等直接检索原始文件 | 实现方式不同，目标一致 |
| 看图 | 需要多模态能力 | 用 `read_image` 看图 | 一致 |
| 联网 | 不应依赖外网查题答案 | 网络隔离，不能上公网 | 一致 |
| PowerShell | 不需要 | 不提供（Linux bash） | 无 |
| Function_Call 执行 | 评测看计划是否正确 | 只输出 JSON 计划，不执行候选外部工具 | 与题目判分方式一致 |

## 4. gold（标准答案）在哪里？怎么判分？我们有没有实现这些？

### 标准答案 gold 在哪里

标准答案在每个 cluster 的 `QA_sample.json` 里，每条题目记录包含：
- `question`：题目
- `multi_choice_QA`：选项和正确选项索引（选择题）
- `answer`：答案（不同题型结构不同）
- `category`：题型
- 证据相关字段（如 `evidence` / `evidence_assignment` 等）

### 判分逻辑

这类题主要是**程序判分**（用官方 evaluation 代码的思路）：

1. **普通多选题**（Single/Multi/Conflict/Preference/Other 中的选择题）
   - 用官方 `check_answer_match_multiple_choice`。
   - 基本思路是把标准答案文本和模型回复做归一化后比较（忽略大小写/首尾空格等），并允许一定的包含关系匹配。
   - 所以模型回复里带一点解释，通常不一定致命；但正确选项内容必须对上。

2. **Function_Call 题**
   - 用官方 `evaluate_function_call_response`。
   - 会从回复里提取 JSON 调用计划，做规范化（工具名大小写、参数默认值等）后比较。
   - 重点看“该调什么工具、参数对不对、步骤是否匹配”，不是看自然语言写得漂亮。

3. **分数**
   - 每题通常是对/错（1/0）式的通过判定；没有“过程分”。

### 我们的基线有没有实现这些

实现了：

- 适配器读取题目并准备工作区。
- 运行后拿模型最终回复作为提交内容。
- 按题型调用对应的官方判分逻辑（多选题/Function_Call 分开处理）。
- 保存原始回答、判分结果和轨迹，便于复盘。

需要说明的是：我们这条链路是“DSH 直接读原始语料+图片”的适配方式，不是官方仓库里的某个 memory/RAG baseline 原样复现；但**判分标准**按官方 checker 对齐。

## 5. 我们基线在 Case10 上的实际表现

Case10 已有正式适配与批量评测链路（`smmbench_adapter.py` + `utils/run.py` + 官方评测函数）。

- 已有实测结果，按题型（Single_Hop / Multi_Hop / Conflict_Resolution / Preference / Function_Call / Other）可分别统计。
- 具体通过数、样本数、超时数和错误分布，以 `Benchmarks/case10/utils/runs/*/summary.json` 及对应 `result.json` / 轨迹文件为准。
- 这份文档只做基准和接入方式的总体说明，不在这里写某一次运行的成绩。

## 6. 其他值得知道的细节（通俗版）

- **“多模态”不只是看图**：很多题要先从聊天日志里定位图号/文档号，再决定看哪张图。
- **冲突题很容易翻车**：旧证据可能写得更像真的，模型要能判断“哪条更新”。
- **Function_Call 题看结构化准确性**：不是写作文，JSON 计划里的工具名和参数要对。
- **我们这条基线偏“现场翻资料”**：不是先把所有东西灌进专门记忆库，而是直接在工作区里搜索和读图。

## 7. 证据路径（本次调研看的文件）

- 基准说明：`Benchmarks/case10/SMMBench/README.md`、`Problem Discovery/case10/README.md`
- 数据与题目：`Benchmarks/case10/SMMBench/Dataset/Samples/*/QA_sample.json`、`Benchmarks/case10/SMMBench/Dataset/Images/`
- 官方评测：`Benchmarks/case10/SMMBench/evaluation/utils.py`（及同目录评测代码）
- 我们的适配层：`Benchmarks/case10/Adapter/smmbench_adapter.py`、`Benchmarks/case10/utils/run.py`
- 样本与结果：`Benchmarks/case10/Sampling/sample.json`、`Benchmarks/case10/utils/runs/*/summary.json`、对应 run 目录下的 `result.json` / 轨迹文件
- 学习笔记：`Benchmarks/temp/Learning/07-smmbench-case10.md`
