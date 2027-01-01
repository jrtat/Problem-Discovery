# Case10：SMMBench

## 1. 这个基准是什么

基准名称：SMMBench（A Benchmark for Source-Distributed Multimodal Agent Memory）。

基准中的题目往往不是一眼就能看到答案。证据可能分散在多个来源里（比如群聊、私聊、图片说明），中间还可能夹着过时或错误的信息。

任务形式：它把很多“聊天记录 + 图片 + 文档线索”混在一起，问你一个问题。你要自己去翻记录、看图、把分散在不同来源里的证据拼起来，再回答。

题目类型（官方数据里常见）：
- `Single_Hop_QA`：找一条关键证据就能答。
- `Multi_Hop_QA`：要把多条证据串起来。
- `Conflict_Resolution_QA`：要识别哪条是更新/正确的信息，别被旧信息带偏。
- `Preference_QA`：根据聊天里透露的偏好和当前场景做判断。
- `Function_Call`：不直接答事实，而是输出“下一步该调什么工具、参数是什么”的 JSON 计划。
- `Other`：其他类型（数量较少）。

本地基准位置：`SMMBench/`（`Dataset/Samples/` 放题目和语料，`Dataset/Images/` 放图片，`evaluation/` 放官方评测代码）。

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

每题通常是对/错（1/0）式的通过判定；没有“过程分”。

### 我们的基线有没有实现这些

实现了：
- 适配器读取题目并准备工作区。
- 运行后拿模型最终回复作为提交内容。
- 按题型调用对应的官方判分逻辑（多选题/Function_Call 分开处理）。
- 保存原始回答、判分结果和轨迹，便于复盘。

需要说明的是：我们这条链路是“DSH 直接读原始语料+图片”的适配方式，不是官方仓库里的某个 memory/RAG baseline 原样复现；但**判分标准**按官方 checker 对齐。

## 5. 其他问题

### 关于 SMMBench 的一些介绍

论文的写法是：agent 逐条观察来源里的 item，维护外部记忆状态 $M_{t+1}=\Phi(M_t,o_t)$；所有来源灌完后，用问题触发检索 $M_{ret}=R(M_T,q)$，再把召回内容和问题交给 backbone LLM 生成答案。

**具体怎么更新、怎么检索，留给每个被测记忆系统自己实现。**

官方 baseline 分三种做法：
- **long_context_vlm**：没有独立记忆库，整段对话历史直接拼进 prompt/上下文，靠 token 预算截断。这里的「记忆」就是上下文窗口。
- **RAG 系**（universal_rag、hmrag、vrag 等）：把来源序列化成可检索单元（chunk、caption、多模态记录），建外部索引/向量库，检索 top-K 后再拼进上下文。这里的「记忆」是外部检索索引。
- **memory 系**（mem0、memgpt、mirix、memverse、omnisimplemem、MemEngine 等）：把对话、文件、证据对象 replay 进各自的 memory interface（有的存文本摘要，有的存结构化记录，有的用 Qdrant / Letta / 独立服务），再通过各自的 recall 机制取出来。这里的「记忆」是外部记忆存储。

所以「按时间顺序灌进记忆」在论文里指：不同来源的对话 turn 按 timestamp 合并成一条全局观察流，顺序喂给目标记忆系统；非对话来源也按指定时间位置插入。代码里 `time_sequential_RAG` / `time_sequential_memory` 按全局时间戳迭代；`overall_context` 则是按文件拼接顺序把整段上下文喂给 VLM。

### 我们基线的适配层

我们自己的 baseline 把会话的json文件，以及相关图片复制到工作区。做题主要靠写powershell命令来获知信息（`ls`、`grep`）

以及如果有把png转jpg的事，那是基线适配层干的（“SMMBench 原数据里不少 `.png` 实际是 JPEG 字节。`normalize_image_workspace()` 会嗅探 magic bytes，在工作副本里把图片改成正确后缀（如 `.png` → `.jpg`），并同步改写 `work/data` JSON 里的 `image_path` 引用；原始数据集不动，通常不重新编码（只有不支持的格式才用 Pillow 转码）”）。

### 冲突时该采信哪个源

**论文的意图是：模型自己从上下文里分析「时间状态」或「权威层级」，没有额外规则或标签。** 原文说冲突消解要「reasoning over their different authority levels or time states」，Appendix D.3 说「correct prioritization of the updated or authoritative source」。官方 prompt 并没有写「优先新证据」或「信任某个说话人」；long_context_vlm 的 prompt 只说用对话和图片里的信息，HMRAG 的 expert prompt 只说证据矛盾时仍给出最有根据的答案。`gold/mis` 标注只用于判分和分析，不会告诉被测系统哪条是错的。

SMMBench 有两类比较值得单独说的不一致：
- 给出一个与常识相悖的事实作为标准答案，论文的意思是要考察，当给出一个与事实相悖的信息时，智能体能不呢记得住。（模型不能联网，但有训练时喂的知识）
- 在聊天过程中给出一张图片（假设这张图片是乐队 A，比如 Blur），然后在聊天过程中，大伙都把他当乐队B （比如 The Beatles）聊，这种时候如果直接无视图片，就当作他是 The Beatles，一般能做题。这类按照论文的说法设置这种冲突是一种效果。

