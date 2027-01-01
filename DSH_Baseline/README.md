
# 运行成果阅读

## 三层结构

```

Benchmarks/
├─ caseN/utils/
│  ├─ run.py                    # 该 case 的运行入口
│  └─ runs/
│     ├─ <run_id_A>/            # 第 1 层：一次批量运行（run-id）
│     │  ├─ summary.json        # 批量汇总
│     │  ├─ _records/           # 每道题的计分记录（sha1(task_id).json）
│     │  ├─ <task_id_1>/        # 第 2 层：一道题的运行目录
│     │  │  ├─ work/            # 第 3 层：运行现场
│     │  │  ├─ home/            # 隔离的 DSH_HOME
│     │  │  ├─ logs/            # 事件流与 stderr
│     │  │  ├─ artifacts/       # 对话、结果、patch 等导出物
│     │  │  └─ result.json      # 该题的结果汇总
│     │  └─ <task_id_2>/
│     └─ <run_id_B>/            # 另一次批量，结构相同
└─ Baseline/bench_core/         # 共享的运行时与计分代码

```

**第 1 层 `runs/<run-id>/`**
- 名字来自 `run.py --run-id`，默认常是 `pilot`。
- 名字是人为起的实验标签，用来区分批次。

**第 2 层 `<task-id>/`**
- 每个任务目录的命名由该 case 的适配器决定，不是统一的。

**第 3 层 `work/`**
- 由共享的运行时 `bench_core/runtime.py` 产出的固定布局。

## 第一层

`Baseline/bench_core/scoring.py` 是**唯一负责“记账格式和计算”的模块**，它负责规范化、聚合、落盘。而原始分数、耗时、错误、模型名这些**值**来自各 case 的 `run.py` 和适配器。`summary.json` 与 `_records/` 是共享的 `scoring.py` 定义的。

### _records

`_records/<sha1(task_id)>.json`：每个 `task_id` 一条记录，内容有
- `task_id`：题目唯一标识。
- `status`：运行结果分类（`ok`|`timeout`|`infra_error`|`model_error`|`skipped`）。
- `score`：该题分数，只有 `status == "ok"` 时允许是数值。
- `graded`：是否已判分，恒等于 `status == "ok"`。
- `error`：错误描述（正常完成或得分为 0 时为 `null`）。
- `error_kind`：`infrastructure`|`agent_error`|`missing_grade`|`runner_exception`。
- `duration_s`：该任务运行耗时（秒），来自 `RunOutcome.duration_s`。
- `timeout_s`：这次运行使用的超时预算（秒），如 `3600.0`。
- `timeout_source`：预算来源，默认来自预算 registry（`"registry_default"`）。
- `model`：被测的 agent 模型标签，如 `dots-studio/dots3-note-prev`。
- `judge_model`：若该 case 用 LLM 判分，记录判分模型；没有则 `null`。
- `user_model`：若该 case 用模型模拟用户（case9），记录其模型；没有则 `null`。
- `groups`：一个二元组列表（俗称字典），每个二元组表示任务在某维度上的分组。
- `environment`：这次运行的环境快照。
等。写入是原子 upsert，记录"最新一次有效尝试"。

运行的环境快照来自`Benchmarks/Baseline/bench_core/preflight.py` 的 `check(case)` 函数，其在启动前做的一次本机环境自检。主要包含：
- `case`：自检针对的 bench 编号。
- `python`：当前**跑这个 `run.py` 的 Python 解释器**的主版本号（例如 `"3.14.6"`）。
- `executable`：解释器可执行文件的绝对路径。
- `required_modules`：该 case 需要检查的 Python 模块列表，每个模块一个小对象。
- `checked_at`：做这项检查的本地时间戳。
- `credential_env`：用来取模型服务 key 的**环境变量名**。
- `credential_present`：**布尔值**，表示当前环境或 DSH 凭证存储里有没有这个 key。
- `problems`：自检发现的问题清单，字符串数组。
- `ok`：`problems` 为空则 `true`，否则 `false`。

### summary.json

`summary.json` 顶层分两大块：**`_aggregate()` 计算出来的统计字段**，和 **runner 通过 `extra` 塞进去的批次元信息**。含
- `schema_version`：常量 `2`（`SCHEMA_VERSION`）
- `n_total`：应有题数。
- `n_observed`：`_records` 里读到的有效记录数。
- `n_pending`：还没完成的题数。
- `n_graded`：`status == "ok"` 的条数，即有数值分数的已判分题。
- `n_timeout`：`status == "timeout"` 的条数。
- `n_infra_error`：`status == "infra_error"` 的条数。
- `n_model_error`：`status == "model_error"` 的条数。
- `n_skipped`：`status == "skipped"` 的条数。
- `n_attempted`：实际发起过尝试的题数。
- `sum_score`：只把 `status == "ok"` 的记录的 `score` 相加，保留 10 位小数。
- `mean_over_graded`：`sum_score / n_graded`；分母为 0 时是 `null`。
- `mean_over_attempted_zero`：`sum_score / n_attempted`；分母为 0 时 `null`。
- `mean_over_total_zero`：`sum_score / n_total`；`n_total` 为 0 时 `null`。
还有 
- `completion`：没传 `expected_total` 为 `unknown`，否则为 `complete` | `partial`。
- `records`：重建那一刻所有记录的数组（`read_records` 读到的）
- `by_group`：按记录里的 `groups` 各维度分组的小结。
等；

## 第二层

```
run.py 启动前：Adapter.prepare → work/
              render_task_patch → artifacts/patch.yml
启动 dsh（cwd=work/，DSH_HOME=home/，--json）
   ├─ home/sessions/.../session.v4.jsonl.zstd  持久会话日志（权威原始记录）
   ├─ logs/events.jsonl                        stdout 事件流（投影）
   └─ logs/stderr.log                          进程 stderr
运行结束，runtime 做归一化和导出：
   ├─ artifacts/outcome.json          ← 对 stdout 事件的归一化
   ├─ artifacts/conversation.json     ← 从 home 持久日志解析出的可读对话
   ├─ artifacts/answer.txt            ← 写 final_text
   └─ result.json                     ← run.py 汇总运行信息 + Adapter 判分
```

### work

`work/` 是题目提供给模型的工作区。`run.py` 先调用 `Adapter.prepare(task, tdir / "work")`**清空并重建**这个目录，只拷入该题允许的文件，再生成题目说明。它也是启动 DSH 时的 `cwd`；容器模式下会挂到 `/workspace`。

### home

`home/` 是一次运行专用的 `DSH_HOME`。运行环境把 `DSH_HOME` 指向这里，所以模型配置和会话状态都隔离在每个任务目录内。

`home/profiles/headless/` 中有以下文件：
- `cordis.yml`：headless 模式的 profile 根配置。
- `cordis.patch.yml`： 给用户自己留的补丁层。
- `package.json`：声明这个 profile 的名字和组成。它挂了两个包，
	- `@deepseek-ai/dsh-base`（用基础包）
	- `@deepseek-ai/dsh-headless`（用 headless 模式）
- `pnpm-workspace.yaml` pnpm 的工作区配置，记录依赖安装方式。

`home/sessions/<一串长名字>/session-<uuid>/session.v4.jsonl.zstd` 是**整个运行最原始的底账**。那串很长的目录名是从这道题的 `work/` 路径编码出来的，里面以 `session-<uuid>` 建会话目录，`session.v4.jsonl.zstd` 是 zstd 压缩的**逐行事件日志**。解压后能看到模型每一次回复、思考、工具调用、工具结果，还记着 `logs/events.jsonl` 里没有的底层重试信息。它压缩着不能直接当文本打开，需要先解压。

`home/storages/session_projcache/sessions/session-<uuid>.json` 是DSH 给这个会话维护的一份“状态缓存”，存当前进行到第几步、系统提示分了几段、用了多少 token、上下文压力等。它不是另一份对话记录，一般只在想了解运行时内部状态时才看。

`home/attachments/`（不一定有）模型如果看过图片或工具生成了图片附件，这里会按内容哈希存一份原始文件，例如 `attachments/v1/objects/...`，旁边还有 `tmp/`。没有图片交互的题就没有它。

### logs

`logs/events.jsonl` 存放 DSH 以 `--json` 启动后往标准输出打印的事件流，一行一条 JSON。里面按时间记录：
- `session`：会话开始。
- `status`：每步开始结束。
- `thinking`：模型的思考。
- `tool_call`：发出的工具调用。
- `tool_result`：对应返回。
- `final`：最后结束。
类比来说就用powershell时，显示在窗口上的输出。

`logs/stderr.log` 存放进程的报错和警告原文。

### artifacts

`artifacts/patch.yml` 启动前就写好的“本次配置快照”。它告诉 DSH 用哪个模型、系统提示是什么、工作目录在哪、关闭了哪些内置工具、通过 `insert` 挂上哪个工具桥及地址。它是纯配置，不因运行成败而改变，想复现或核对这次按什么配置跑就看它。里面只写 API key 的环境变量名，密钥本身不在里面。

`artifacts/conversation.json` 是从 `home/` 那份**压缩会话日志**整理出来的可读对话。顶层有会话 id、消息总数、模型调用次数、 token 统计；`messages` 是把整段过程排成一条条 `system`、`user`、`assistant`、`tool` 消息，助手消息里包含思考和它发起的工具调用，工具消息对应返回结果。**它是复盘“模型一步步怎么想的”最顺手的文件**。

`artifacts/outcome.json` 是运行结果摘要：会话 id、最终文本、结束原因、退出码、步数、耗时、是否超时、错误、工具调用列表、token 用量。`tool_calls` 里每一项有工具名、参数、返回文字和状态；注意返回的只是文字，图片是否给到模型要看 `conversation.json`。

`artifacts/answer.txt` 把 `outcome.json` 里的 `final_text` 原样存成文本（模型的最后一次输出）。部分基线模型最后不会直接说答案（答案是用 Benchmark 提供的工具提交的），所以真正的提交答案要去看 `result.json`，别只看这个文件。

除了以上共享的几个文件，各 case 还会加自己的附件。

### result.json

`result.json` 把一次运行的可判分信息汇总成一份机器可读记录。它放在任务目录最外层，是 `run.py` 跑完后写的，专门给判分和汇总用。它把散在别处的关键信息汇总到一份里，字段由适配器决定，各 case 略有不同。主要包含以下方面：

题目是谁：
- `task_id`
- `bench`
- `name`
- `year`
- `category`
- `ground_truth_mode` 
等。

怎么跑的：
- `model`
- `timeout_s`
- `timeout_source`
- `environment`（启动前检查环境是否正常的快照）、
- `sandbox`（跑在宿主机还是容器）。

用了什么工具：
- `tools` 列出暴露给模型的工具名，
- `bridge_tool_count` 是工具桥提供的数量。

跑得怎么样：
- `status`（运行器这边是否正常完成）、
- `session_id`、
- `exit_code`、
- `run_error`、
- `timed_out`、
- `steps`、
- `duration_s`（运行耗时）、
- `wall_s`（外围总耗时）、
- `usage`（token 用量）。

做了哪些工具调用：
- `tool_calls`，和 `outcome.json` 里那份一样，带参数和返回。

交了什么、得分如何：
- `submissions` 是模型提交的答案；
- `grade` 里有 `score`、`status`、`solved`、`submitted_answer` 和 `detail`。
- `final_text` 是同一次运行的最终纯文本，这次为空。

其它：
- `evidence`、`image_offload` 等附加信息。
