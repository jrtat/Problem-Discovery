# Case1：DataSpace

## 1. 基准是什么？

基准名称：DataSpace（HKUSTDial/DataSpace），论文为 arXiv:2608.03451。

该基准的定位是“Benchmarking Data Agents for Verifiable Analytics over Heterogeneous Workspaces”。

任务形式：每题给一个自然语言问题和一个任务本地 workspace（`context/`），智能体需要自己发现/整合证据，最终交一张可核验的关系表。

公开答案范围：410 道题的输入都公开；但只公开 60 道代表题的参考答案和冻结评测配置，其余 350 道参考答案保留用于官方完整评测。

本地基准目录：`Benchmarks/case1/DataSpace/`（官方仓库副本）；发布包：`Benchmarks/case1/DataSpace/release/DataSpace-Benchmark/`。

## 2. 基准要求智能体能访问的数据有哪些？我们的基线实际能访问哪些？

### 基准/官方发布包暴露给任务的数据

每题输入目录结构（以 `release/DataSpace-Benchmark/input/task_1/` 为例）：

```text
input/task_N/
  task.json        # 题目元信息，至少含 task_id、question
  context/         # 该题唯一工作区数据
    csv/ json/ db/ doc/ video/ ...  # 按题目不同，可能出现部分或全部模态
```

`context/` 内可含 CSV、JSON、SQLite（如 `db/sub_db.sqlite`）、Markdown/PDF 文档、视频（如 `video/briefing.mp4`）等。

### 官方 baseline（DataSpace-Agent / harness）实际给智能体的访问面

DataSpace-Agent 系统提示明确：`Solve the user's analytical question using only the files under /workspace. The workspace is read-only. ... Store scripts, intermediate files, rendered PDF pages, extracted video frames, and the final answer under /output.`

官方 harness 的任务 prompt（`baseline/src/dataspace_baselines/core/prompt.py`）也明确：`All task input artifacts are located under: {workspace_path}`；`Solve the task using only those artifacts. Internet access is unavailable.`；最终答案写 `prediction.csv`。

Docker sandbox（`baseline/src/dataspace_agent/sandbox.py`）实际挂载：任务 context 只读挂到 `/workspace`，输出目录可写挂到 `/output`；容器 `--network none --read-only --cap-drop ALL --security-opt no-new-privileges`，无 API 凭证挂载。

### 我们的 DSH 基线实际能访问哪些

实现位置：
- `Benchmarks/case1/Adapter/dataspace_adapter.py`、
- `Benchmarks/case1/utils/run.py`、`Benchmarks/Baseline/bench_core/runtime.py`、
- `Benchmarks/Baseline/bench_core/container.py`、
- `Benchmarks/Baseline/bench_core/sandbox.py`。

准备运行环境时，适配器（负责把 benchmark 接到我们基线上的那层代码）会把该题的官方输入数据 release/DataSpace-Benchmark/input/task_N/context/ 复制到运行目录里的 work/context/。复制出来的是普通文件/文件夹，不带快捷方式或链接。适配器会在 work/ 里新建 TASK.md（题目说明，内容沿用官方 prompt，只把路径改成本地的 context/ 和 predictions/prediction.csv），并新建一个空的 work/predictions/ 文件夹，用来放答案。不会把标准答案 output/task_N/gold.csv、评分配置 evaluation/configs/task_N.json、其他题目的数据，或 release 里的其他目录复制进来。真正跑题时，只有这个 work/ 目录会被挂载进容器（可以理解成：给智能体单独开一个隔离的小运行环境），容器里看到的路径是 /workspace。按 case1 的沙箱规则：/workspace 里的原始文件只能读不能改；只有 /workspace/predictions/ 可以写入；/tmp 也可以临时写文件；DSH 自己的配置/home 也按受控方式提供；容器整体不能随便改系统文件。TASK.md 里也明确写了限制：Never read files outside the current directory; do not use the network.（适配器加的说明）以及 Solve the task using only those artifacts. Internet access is unavailable.（官方合同原文）。

### 区别（数据访问面）

| 维度 | 基准/官方 baseline | 我们的 DSH 基线 | 是否有实质区别 |
|---|---|---|---|
| 题目输入 | `task.json` question + `context/` | 同样只给该题 context + TASK.md（题面） | 无实质区别 |
| gold / config | 不给 agent；仅评测端使用 | 不给 agent；仅评测端使用 | 无 |
| 可写输出位置 | 官方 `/output/prediction.csv` | 本地 `/workspace/predictions/prediction.csv` | 路径不同，但都是“只提交一个 CSV 预测文件” |
| 工作目录可写性 | `/workspace` 只读，`/output` 可写 | `/workspace` 只读，`/workspace/predictions/` 与 `/tmp` 可写 | 基本一致；我们额外给 `/tmp` 暂存脚本/中间文件 |
| 跨题/宿主文件 | 不可见 | 不可见（只挂当前题 workdir；不挂 gold/其他题/宿主凭证） | 无 |

## 3. 基准要求智能体能使用的工具有哪些？我们的实际基线实际能使用哪些？

### 基准任务合同（对提交的要求）

官方 DataSpace README：agent 应“write one prediction per task: `predictions/task_N/prediction.csv`”。

官方 relation prompt（baseline `core/prompt.py`，也是我们 adapter 复用的合同）要求：
- 只能用给定 artifacts；`Internet access is unavailable`；`Package installation is unavailable`。
- 预装通用数据处理工具见 `/opt/dataspace/TOOLS.md`。
- 必须写完整矩形 UTF-8 CSV 到精确路径 `prediction.csv`；header-only CSV 仅在空结果时合法。
- 不能用散文回答替代 CSV；结束前要验证文件存在、文件名精确、CSV 可读且矩形、内容完整。

### 官方 DataSpace-Agent（受控 baseline）的工具

`baseline/src/dataspace_agent/tools.py` 暴露且仅暴露 3 个工具：
1. `bash(command, timeout)`：在隔离容器里执行 shell 命令；workspace 只读，脚本/中间文件/预测写 `/output`。
2. `view_image(path)`：查看一张 agent 选定/渲染出的图片（需先用 bash 从 PDF/视频抽取到 `/output`）；工具不做 OCR/检索/语义分析。
3. `submit_answer(path)`：提交 `/output` 下的矩形 CSV 作为最终答案并结束运行；不返回评测反馈。

官方 controlled comparison 还有统一约束：
- 同一模型、同一任务输入、同一输出合同、同一 wall-clock limit、同一 Data Workbench Runtime；
- native harnesses 禁网/禁搜索（按 harness 不同用 sandbox、web search off 等方式）。

### 我们的 DSH 基线实际能使用哪些

我们用 run_oneshot 启动 DSH 的命令行无界面模式（headless），在 Docker 容器里跑一题。启动命令大致是 dsh --profile headless --patch ... --json <题面>。这题给模型的工具由两部分配置决定（TaskSpec 和 case1 sandbox profile）。简单说就是：
- 允许用 shell 和文件读写，但只能用白名单里的 8 个工具：apply_patch, bash, edit, glob, grep, read, read_image, write。
- 没有官方的 submit_answer 工具；提交方式是按要求把最终 CSV 写到 predictions/prediction.csv。
运行环境是跑在 Linux Docker 容器里（镜像是在共享 DSH sandbox 镜像基础上，为 DataSpace 补装依赖后做出来的）。所以容器里能用 bash/python 这类 Linux 命令，不能用 PowerShell（因为不是 Windows 环境）。网络限制上，isolate_network=True 表示容器不能上公网。容器在 Docker 内部网络里，只能通过一个专门的中转（relay sidecar）连接宿主机上的模型接口，去调用模型；不能随便访问外网。模型的真实 key 不会放进容器，容器里只有这一轮临时用的 token。文件和权限限制上 /workspace（题目工作目录）里的原始文件只读；只有 /workspace/predictions/ 能写答案，/tmp 能放临时文件。容器整体文件系统也是只读的，并且去掉了多余系统权限（--cap-drop ALL、no-new-privileges），还限制了资源（最多 512 个进程、6GB 内存、4 个 CPU，普通用户 1000:1000 运行）。case1 的 Dockerfile 在共享 sandbox 基础上补装了额外的依赖，包括：
- 处理 PDF/图片/OCR/视频常用的工具和 Python 包，如 ffmpeg/ffprobe、poppler-utils、tesseract、sqlite3、jq、ripgrep、file
- 以及 opencv-python-headless、pillow、pymupdf、pdfplumber、pytesseract 等
目的是让题目里那些文件能被正常处理。

### 区别（工具/环境）

| 维度 | 基准官方 controlled baseline | 我们的 DSH 基线 | 是否有实质区别 |
|---|---|---|---|
| 工具接口 | 固定 3 工具：`bash/view_image/submit_answer` | DSH 内置 8 工具：`apply_patch/bash/edit/glob/grep/read/read_image/write` | 有。接口不同；我们没有 submit_answer，有更多文件编辑/检索工具 |
| 提交机制 | 必须调用 `submit_answer(/output/prediction.csv)` | 必须写出 `predictions/prediction.csv`（适配器只收这个精确文件） | 机制不同，但都要求精确 CSV 文件 |
| 命令环境 | Linux bash（容器） | Linux bash（容器） | 无 |
| PowerShell | 不提供（Linux 容器） | 不提供（Linux 容器） | 无 |
| 联网 | 不可用（官方 sandbox `--network none`；native harness 也禁 web/search） | 不可用（Docker internal network + 仅模型 relay sidecar） | 都不能上公网；实现细节不同 |
| 包安装 | 不可用 | 无显式装包通道；容器 root 只读且能力受限（实际不可随意安装） | 基本一致 |
| 图像查看 | `view_image` 工具（读 agent 选定图片） | `read_image` 工具 | 等价能力，名称/接口不同 |
| 预装能力 | Data Workbench Runtime 1.0（见上） | DSH sandbox + DataSpace 媒体/文档依赖（见上） | 大体对齐；不是同一个镜像构建来源 |

## 4. gold 在哪里？判分逻辑是什么？我们的基线有没有实现？

### gold / 配置位置

公开参考 gold：`Benchmarks/case1/DataSpace/release/DataSpace-Benchmark/output/task_N/gold.csv`（仅公开 60 题有）。

冻结评测配置：`Benchmarks/case1/DataSpace/release/DataSpace-Benchmark/evaluation/configs/task_N.json`。

官方评测器：`Benchmarks/case1/DataSpace/evaluation/evaluate.py`（README 标注 “official DataSpace evaluator … uses only the Python standard library”）。

本次 case1 采样池说明（`Benchmarks/case1/Sampling/sample.json`）：从 audit 的 60 个 eligible_ids（与公开参考集一致）分层抽 57 题；不是 410 全量，也不是无 gold 的 hidden 集。

### 判分逻辑（按官方 evaluator 代码）

由程序判分（evaluate.py），不是大模型打分。

程序看哪些东西：
--prediction-root：模型交上来的答案目录（里面是 task_N/prediction.csv）
--gold-root：标准答案目录（里面是 task_N/gold.csv）
--config-root：每题的判分配置目录（里面是 task_N.json）

怎么判：要评哪些题，由 config-root 里的 task_*.json 决定。多交了别的题不会加分，也不计入成绩（会记成 unscored_prediction_tasks）。

总分指标是 Task Accuracy（任务正确率）= 做对的题数 / 实际评测的题数。每题只有 0 分或 1 分（score 0/1，passed true/false），没有过程分。

一题算“对”，要满足什么： 程序会尝试把“你交的表的列”和“标准答案表的列”一一对应起来；只要存在一种对应方式，让两张表完全一致，这题就算对。
- 列名、列顺序不重要：表头叫什么、列先后怎么排都没关系，只要内容能对应上。
- 行顺序看配置：order_sensitive=true 时，行的顺序必须一样；false 时，行顺序无所谓，但每一行出现的次数要一样。
- 行数、列数必须完全一致：多一行/少一行/多一列/少一列都会判错。
- 单元格按“这一列是什么类型”来比（类型写在 config 里）：
  - 文本：会先做简单规范化（统一 Unicode 形式、去掉首尾空格、统一换行）；空字符串当空值。
  - 数字：能识别空值、千分位、科学计数法；可以按配置比较整数、小数位数或有效数字；有的题还允许百分号和单位换算。
  - 日期：接受 YYYY-MM-DD 或午夜时间；带时区的会先转成 UTC 再比。
  - 日期时间：按 ISO 时间比；带时区的先转 UTC。
  - 布尔值：1/true/yes/y/是 算真，0/false/no/n/否 算假。
  - 空值：非文本列里，""、null、none、nan、nat、<na> 这类都当空值。

常见错误类型：
- missing_prediction：没交预测文件
- invalid_prediction_csv：CSV 格式不合法
- column_count_mismatch：列数不对
- row_count_mismatch：行数不对
- type_normalization_failed：某个值按配置的类型没法解析
- relation_mismatch：表能读，但内容对不上

格式限制：CSV 必须是 UTF-8（可带 BOM），格式要规范，而且必须是“矩形表”（每行列数一样）。

有大小限制：文件不超过 20MB，最多 100000 行、64 列，单个单元格最多 2MB 字符。

什么情况会直接让整次评测中止（fatal）：
- 如果标准答案或 config 本身有问题，评测器会直接报错停止。
- 但如果只是某一题的预测文件缺失或格式坏，一般只会让那一题判 0，不会拖垮整批评测。

### 我们的基线有没有实现这些判分

我们的基线**直接调用官方 evaluator**：`DataSpaceAdapter.grade()`（`Benchmarks/case1/Adapter/dataspace_adapter.py`）调用：
- `python evaluation/evaluate.py --prediction-root <...> --gold-root <release/output> --config-root <release/evaluation/configs> --output <evaluation_summary.json>`
然后从 summary 中抽取该 `task_id` 的结果，记录 `score/status/detail`。交付物收集也按官方合同：
- `collect()` 只接受 `work/predictions/prediction.csv` 这个精确文件，复制到评测期望的 `predictions_root/task_N/prediction.csv`；
- 聊天最终文本只存 `answer.txt` 备查，**不转换成预测 CSV**。
因此判分标准与官方一致：二值任务分、程序判表、无过程分。我们没有额外引入 LLM 评分或过程分。
