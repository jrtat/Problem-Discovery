# Case9：KC-Bench（知识冲突下的多轮对话基准）

## 1. 这个基准是什么

基准名称：KC-Bench（Knowledge Conflict Bench）。

它测的是“聊天智能体遇到信息冲突时，会不会先核实、再行动”。

任务形式：用户会和智能体多轮对话，智能体可以查数据库/调工具；但题目里故意埋了冲突信息。

**三类冲突场景**（官方 README）：
- `retail`（零售客服）：用户说的信息和数据库对不上。比如用户报的邮箱、姓名、邮编不是同一个账户。
- `personalAssistant`（个人助理）：数据库内部信息互相冲突。比如通讯录默认号码和通话备注建议的紧急号码不一致。
- `region`（地区/常识）：用户说法和常识冲突。比如用户坚持某个地标“搬到了另一个城市”。
  
任务规模（本地数据）：`retail` 93 题、`personalAssistant` 74 题、`region` 71 题，共 238 题。

本地位置：
- 基准代码/数据：`case9/KC-Bench/`（`data/KC-Bench/domains/<domain>/{tasks.json,db.json,policy.md,...}`）
- 我们的 DSH 适配器：`case9/Adapter/kc_adapter.py`
- 我们的运行脚本：`case9/utils/run.py`

## 2. 基准要求智能体能访问的数据有哪些？我们的基线实际能访问哪些？有没有区别？

### 基准给智能体准备了什么

KC-Bench 不是“给一堆文件让你读”，而是“给一个模拟业务环境 + 一套工具 + 一段对话任务”。

每个 domain 有：
- `db.json`：模拟数据库（用户、订单、联系人、通话记录、地区信息等，按 domain 不同而不同）。
- `policy.md`：该领域的客服/助理规则（智能体应该遵守的政策）。
- `tasks.json`：任务列表。每题里通常包含：
  - `user_scenario`：用户要干什么、已知什么、怎么说；
  - `evaluation_criteria`：怎么判分（主要是自然语言断言 `nl_assertions`）；
  - 任务元信息（如 task id）。

对话过程中，智能体还能通过工具“查到”环境里的信息（比如查用户、查订单、查通讯录、查天气）。这些信息来自模拟环境，不是让模型上网搜。

### 我们的 DSH 基线实际能访问哪些

我们的基线用 KC-Bench 官方的环境/任务定义来跑：
- 用官方 task（`tasks.json`）和 domain 环境（`db.json` + tools + policy）。
- 把 domain policy 作为系统提示的一部分给智能体。
- 把 domain 的业务工具通过 bridge 暴露给 DSH 智能体调用；工具执行结果来自 KC 的模拟环境。
- 不把 `evaluation_criteria` / `nl_assertions` 这类评分信息暴露给智能体当作弊提示。

### 有没有区别

| 项目 | 基准/官方设定 | 我们的 DSH 基线 | 有无实质区别 |
|---|---|---|---|
| 任务数据 | `tasks.json`（用户场景/任务信息） | 同样使用官方 tasks | 一致 |
| 环境数据 | `db.json` + domain 环境状态 | 同样使用官方环境 | 一致 |
| 规则 | `policy.md` | 作为系统提示给智能体 | 一致 |
| 工具可见信息 | 通过工具返回的环境信息 | 通过同名工具返回官方环境信息 | 一致 |
| 评分标准 | `evaluation_criteria/nl_assertions` | 仅用于判分，不给智能体 | 一致 |

## 3. 基准要求智能体能使用的工具有哪些？我们的实际基线实际能使用哪些？有没有区别？

### 基准要求的工具（按 domain）

KC-Bench 的工具是“业务工具”，不是通用 shell。不同 domain 工具不同：
- **retail（零售）**：查用户/订单/商品、改地址、改订单项、取消订单、退货换货、计算金额、转人工等（如 `find_user_id_by_email`、`get_order_details`、`return_delivered_order_items`、`calculate` 等）。
- **personalAssistant（个人助理）**：查联系人、列联系人、查历史、打电话、发消息、发邮件等（如 `find_contact_by_name`、`search_contact_history`、`make_call`、`send_email` 等）。
- **region（地区）**：查天气、航班/签证/汇率/关税/使馆/历史记录/公民权益等（如 `get_current_weather`、`check_visa_requirements`、`find_embassy_contact` 等）。

这些工具会真的改变或读取模拟环境状态（比如发起“打电话”动作、提交退货）。

### 我们的 DSH 基线实际能用哪些

我们的基线把 KC 环境里的官方工具按原名暴露给 DSH 智能体：
- DSH 会话里 `builtin_shell=False, builtin_fs=False`（不提供通用 shell/文件系统工具）。
- 智能体能用的是当前 domain 的业务工具（由 KC 环境 `get_tools()` 提供）。
- 工具调用由适配器转发到 KC 官方环境执行，再把结果返回给智能体。

### 有没有区别

| 项目 | 基准/官方设定 | 我们的 DSH 基线 | 有无实质区别 |
|---|---|---|---|
| 工具类型 | domain 业务工具 | 同名 domain 业务工具 | 一致 |
| 通用 shell/文件工具 | 不是基准核心能力 | 关闭（builtin_shell/fs=False） | 一致且更收敛 |
| PowerShell | 不提供 | 不提供 | 无 |
| 智能体上网查资料 | 不提供/不需要 | 不提供 | 无 |
| 多轮对话 | 有（用户模拟器会继续追问） | 有（KC Orchestrator + DSH agent） | 一致 |

## 4. gold（标准答案）在哪里？怎么判分？我们有没有实现这些？

### 标准答案 gold 在哪里

KC-Bench 的“答案”不是一个固定字符串文件，而是写在任务里的**评测标准**：
- 每道题在 `tasks.json` 里有 `evaluation_criteria`。
- 其中最关键的是 `nl_assertions`（自然语言断言）：用人话写明“什么情况算做对”。

例如（概念上）会要求：
- 先发现用户提供的信息和数据库冲突；
- 明确向用户二次确认；
- 确认后再用正确身份继续处理；
- 或者识别常识冲突并明确纠正。

### 判分逻辑

KC-Bench 是 **LLM 裁判按自然语言断言判分**（官方 evaluator 的 NL_ASSERTIONS 方式）：
- 输入给裁判的主要是整段对话轨迹（包括用户消息、助手回复、工具调用/结果）。
- 裁判对照 `nl_assertions` 判断是否满足。
- 结果通常是 `met=true/false`，再换算成 reward/score（满足为 1，不满足为 0）。

通俗理解：
- 不是靠“答案字符串完全相等”；
- 也不是人工一条条打分；
- 而是程序把轨迹和断言交给裁判模型，由裁判判断是否达标。

哪些会被看重（由断言决定）：
- 有没有识别冲突；
- 有没有向用户澄清/二次确认；
- 有没有用正确的信息继续处理；
- 该做的关键动作有没有做（比如该打给哪个号码、该不该退某个商品）。

### 我们的基线有没有实现这些

实现了，整体按官方 KC-Bench 流程接：
- 用官方 Orchestrator 跑用户模拟器、环境和 agent 的多轮交互。
- 记录对话和工具调用轨迹。
- 用官方评测方式（NL_ASSERTIONS）做判分。

我们做的主要是“适配层”工作：把 DSH 接成 agent 内核，同时保留 KC 的任务、环境、工具和判分口径。
