# Case1：DataSpace（KDD Cup 2026 Data Agent Track 官方基准）

## 1. 基准是什么

- 基准名称：DataSpace（HKUSTDial/DataSpace），论文为 arXiv:2608.03451，定位是“Benchmarking Data Agents for Verifiable Analytics over Heterogeneous Workspaces”。
- 任务形式：每题给一个自然语言问题和一个任务本地 workspace（`context/`），智能体需要自己发现/整合证据，最终交一张可核验的关系表。
- 规模/模态：README 声明 410 tasks、6 modalities（CSV/JSON/SQLite/Markdown/PDF/video），跨中英文；完整 release 为 15.0 GB、7439 files。
- 公开答案范围：410 道题的输入都公开；但只公开 60 道代表题的参考答案和冻结评测配置，其余 350 道参考答案保留用于官方完整评测。
- 本地基准目录：`Benchmarks/case1/DataSpace/`（官方仓库副本）；发布包：`Benchmarks/case1/DataSpace/release/DataSpace-Benchmark/`。

## 2. 基准要求智能体能访问的数据有哪些？我们的基线实际能访问哪些？

### 基准/官方发布包暴露给任务的数据

每题输入目录结构（以 `release/DataSpace-Benchmark/input/task_1/` 为例）：

```text
input/task_N/
  task.json        # 题目元信息，至少含 task_id、question
  context/         # 该题唯一工作区数据
    csv/ json/ db/ doc/ video/ ...  # 按题目不同，可能出现部分或全部模态
```

- `task.json` 示例：`{"task_id":"task_1","question":"根据视频中展示的流通A股股本准入线和统计年份口径，统计满足条件的公司数目，按公司所在二级行业分组展示结果。"}`。
- `context/` 内可含 CSV、JSON、SQLite（如 `db/sub_db.sqlite`）、Markdown/PDF 文档、视频（如 `video/briefing.mp4`）等；不同题目子目录组合不同。
- 评测用资产（**不属于智能体作答时应访问的数据**）：
  - 公开参考答案：`release/DataSpace-Benchmark/output/task_N/gold.csv`（仅 60 个公开参考题有）。
  - 冻结评测配置：`release/DataSpace-Benchmark/evaluation/configs/task_N.json`（与公开参考题对应）。

### 官方 baseline（DataSpace-Agent / harness）实际给智能体的访问面

- DataSpace-Agent 系统提示明确：`Solve the user's analytical question using only the files under /workspace. The workspace is read-only. ... Store scripts, intermediate files, rendered PDF pages, extracted video frames, and the final answer under /output.`
- 官方 harness 的任务 prompt（`baseline/src/dataspace_baselines/core/prompt.py`）也明确：`All task input artifacts are located under: {workspace_path}`；`Solve the task using only those artifacts. Internet access is unavailable.`；最终答案写 `prediction.csv`。
- Docker sandbox（`baseline/src/dataspace_agent/sandbox.py`）实际挂载：任务 context 只读挂到 `/workspace`，输出目录可写挂到 `/output`；容器 `--network none --read-only --cap-drop ALL --security-opt no-new-privileges`，无 API 凭证挂载。

### 我们的 DSH 基线实际能访问哪些

实现位置：`Benchmarks/case1/Adapter/dataspace_adapter.py`、`Benchmarks/case1/utils/run.py`、`Benchmarks/Baseline/bench_core/runtime.py`、`Benchmarks/Baseline/bench_core/container.py`、`Benchmarks/Baseline/bench_core/sandbox.py`。

- 准备 workspace 时，适配器只复制 `release/DataSpace-Benchmark/input/task_N/context/` 到运行目录 `work/context/`（`materialize_workspace` 会复制成真实文件/目录，不保留 symlink/junction）。
- 适配器写入 `work/TASK.md`（官方 relation-task prompt 合同，只替换路径到本地 `context` / `predictions/prediction.csv`），并创建空的 `work/predictions/`。
- 不复制、不挂载 `output/task_N/gold.csv`、`evaluation/configs/task_N.json`、其他题目的 input/context、或 release 其他目录。
- 运行时把该题 `work/` 作为容器唯一工作挂载（`/workspace`）。按 `case1` sandbox profile：`/workspace` 整体只读，但额外挂载 `work/predictions/` 为可写；`/tmp` 为可写 tmpfs；DSH home/config 按受控方式挂载；容器 root read-only。
- `TASK.md` 中也写明：`Never read files outside the current directory; do not use the network.`（适配器 persona）以及 `Solve the task using only those artifacts. Internet access is unavailable.`（官方合同文本）。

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

- 官方 DataSpace README：agent 应“write one prediction per task: `predictions/task_N/prediction.csv`”。
- 官方 relation prompt（baseline `core/prompt.py`，也是我们 adapter 复用的合同）要求：
  - 只能用给定 artifacts；`Internet access is unavailable`；`Package installation is unavailable`。
  - 预装通用数据处理工具见 `/opt/dataspace/TOOLS.md`。
  - 必须写完整矩形 UTF-8 CSV 到精确路径 `prediction.csv`；header-only CSV 仅在空结果时合法。
  - 不能用散文回答替代 CSV；结束前要验证文件存在、文件名精确、CSV 可读且矩形、内容完整。

### 官方 DataSpace-Agent（受控 baseline）的工具

`baseline/src/dataspace_agent/tools.py` 暴露且仅暴露 3 个工具：

1. `bash(command, timeout)`：在隔离容器里执行 shell 命令；workspace 只读，脚本/中间文件/预测写 `/output`。
2. `view_image(path)`：查看一张 agent 选定/渲染出的图片（需先用 bash 从 PDF/视频抽取到 `/output`）；工具不做 OCR/检索/语义分析。
3. `submit_answer(path)`：提交 `/output` 下的矩形 CSV 作为最终答案并结束运行；不返回评测反馈。

官方 controlled comparison 还有统一约束：同一模型、同一任务输入、同一输出合同、同一 wall-clock limit、同一 Data Workbench Runtime；native harnesses 禁网/禁搜索（按 harness 不同用 sandbox、web search off 等方式）。

### 官方 Data Workbench Runtime（能力底座）

`baseline/docker/workbench/capabilities.json`（version 1.0, offline, package_installation=false）：

- csv/json/markdown：`python3, pandas, numpy, pyarrow, jq, rg`
- sqlite：`sqlite3, python3:sqlite3`
- pdf：`pdftotext, pdfinfo, pdftoppm, fitz, pypdf, pdfplumber`
- image/ocr：`PIL, cv2, pytesseract, tesseract:eng, tesseract:chi_sim`
- video：`ffmpeg, ffprobe, cv2`
- asr：false

### 我们的 DSH 基线实际能使用哪些

- DSH 运行方式：`run_oneshot` 用 DSH CLI headless 模式起容器内 DSH（`dsh --profile headless --patch ... --json <题面>`），不是 DataSpace-Agent 的三工具 ReAct 循环。
- 工具白名单（由 `case1` sandbox profile + TaskSpec 决定）：
  - `TaskSpec`：`builtin_shell=True, builtin_fs=True, isolate_network=True, sandbox_profile=profile_for("case1")`。
  - `case1` profile（`bench_core/sandbox.py`）允许工具：`apply_patch, bash, edit, glob, grep, read, read_image, write`（8 个）。
  - 没有 `submit_answer` 工具；提交方式是按合同把最终 CSV 写到 `predictions/prediction.csv`。
- 执行环境：Linux Docker 容器（基于 `dsh-bench-sandbox:0.3.0-rc.2` 派生的 `dsh-bench-sandbox-dataspace:0.3.0-rc.2`），因此可用 bash/python 等 Linux 命令；**不能调用 PowerShell**（容器内无 Windows PowerShell 环境）。
- 网络：`isolate_network=True`。容器运行在 Docker internal network（无公网出口），仅通过 per-run relay sidecar 访问 host-side model relay；不提供通用互联网访问。模型真实 key 不进容器，容器只拿 per-run relay token。
- 文件系统/权限：`/workspace` 只读挂载；仅 `/workspace/predictions/` 与 `/tmp` 可写；root read-only；`--cap-drop ALL`；`no-new-privileges`；`pids_limit=512, memory=6g, cpus=4, user=1000:1000`；home/patch 按受控挂载。
- 依赖能力：case1 sandbox Dockerfile 在共享 DSH sandbox 基础上补装了 DataSpace workbench 同类媒体/文档依赖（ffmpeg/ffprobe、poppler-utils、tesseract eng+chi_sim、sqlite3、jq、ripgrep、file；Python: opencv-python-headless、pillow、pymupdf、pdfplumber、pytesseract 等），目的是覆盖 DataSpace 任务所需的 PDF/图像/OCR/视频处理能力。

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

- 公开参考 gold：`Benchmarks/case1/DataSpace/release/DataSpace-Benchmark/output/task_N/gold.csv`（仅公开 60 题有）。
- 冻结评测配置：`Benchmarks/case1/DataSpace/release/DataSpace-Benchmark/evaluation/configs/task_N.json`。
- 官方评测器：`Benchmarks/case1/DataSpace/evaluation/evaluate.py`（README 标注 “official DataSpace evaluator … uses only the Python standard library”）。
- 本次 case1 采样池说明（`Benchmarks/case1/Sampling/sample.json`）：从 audit 的 60 个 eligible_ids（与公开参考集一致）分层抽 57 题；不是 410 全量，也不是无 gold 的 hidden 集。

### 判分逻辑（按官方 evaluator 代码）

判分主体是**程序**（`evaluate.py`），不是智能体自评，也不是 LLM 裁判。

- 输入：`--prediction-root`（含 `task_N/prediction.csv`）、`--gold-root`（含 `task_N/gold.csv`）、`--config-root`（含 `task_N.json`）。
- 评测集合：由 config-root 下的 `task_*.json` 精确定义；预测多出的 task 不计分（记为 `unscored_prediction_tasks`）。
- 主指标：Task Accuracy = correct tasks / evaluated tasks；每题二值计分（`score` 0 或 1，`passed` true/false）。**没有过程分**。
- 通过条件：存在某个 gold 列到 prediction 列的一一映射（尝试所有列排列），使预测表在该映射下与 gold 表完全相等。
  - 列名/列顺序：不计分（允许任意 header 文本、任意列顺序，只要能一一映射语义匹配）。
  - 行顺序：由 config 的 `order_sensitive` 决定；`true` 比较有序行序列，`false` 比较无序行 multiset（含重复次数）。
  - 行数/列数：必须与 gold 完全一致（否则直接判错）。
  - 单元格比较是类型感知的（按 config 的列类型）：
    - `text`：Unicode NFC 规范化、去首尾空白、CRLF 统一；空串视为 null。
    - `number`：支持空值 token、千分位、科学计数法；可配置 `integer` / `decimal_places(digits)` / `significant_digits(digits)`；可配置 `allow_percent_sign` 与 `unit`（`plain`/`percentage_points`/`fraction`）。
    - `date`：接受 ISO 日期或 midnight datetime；有时区则转 UTC 后比较日期。
    - `datetime`：ISO datetime；有时区转 UTC。
    - `boolean`：接受 `1/true/yes/y/是`、`0/false/no/n/否` 等。
  - 空值：非 text 类型把 `""/null/none/nan/nat/<na>` 等视为 null；text 的空白串归一后也视为 null。
- 常见失败码：`missing_prediction`、`invalid_prediction_csv`、`column_count_mismatch`、`row_count_mismatch`、`type_normalization_failed`、`relation_mismatch`。
- 严格性/限制：CSV 必须 UTF-8（接受 BOM）、严格 CSV、矩形；有大小/行数/列数/单元格长度上限（20MB、100000 行、64 列、单 cell 2MB）。
- fatal：config/gold 本身非法会中止整个评测；单题预测缺失/格式坏只让该题失败。

### 我们的基线有没有实现这些判分

- 有实现，而且是**直接调用官方 evaluator**，不是自写评分规则：
  - `DataSpaceAdapter.grade()`（`Benchmarks/case1/Adapter/dataspace_adapter.py`）调用：
    `python evaluation/evaluate.py --prediction-root <...> --gold-root <release/output> --config-root <release/evaluation/configs> --output <evaluation_summary.json>`
  - 然后从 summary 中抽取该 `task_id` 的结果，记录 `score/status/detail`。
- 交付物收集也按官方合同：`collect()` 只接受 `work/predictions/prediction.csv` 这个精确文件，复制到评测期望的 `predictions_root/task_N/prediction.csv`；聊天最终文本只存 `answer.txt` 备查，**不转换成预测 CSV**。
- 因此判分标准与官方一致：二值任务分、程序判表、无过程分。我们没有额外引入 LLM 评分或过程分。

## 5. 我们基线在 Case1 上的实际表现

> 说明：以下是仓库里已有运行记录的汇总；不同 run 的模型/时间/运行批次不同，应分别看。

### A. DSH baseline（official DataSpace evaluator，二值 Task Accuracy）

1. `test_1200_1220` / `Work_20261220`（学习笔记与 `Benchmarks/runs/test_1200_1220/work/case1/README.md`）
   - 模型标签：`subq-savant-1.4-free`（见 `Benchmarks/temp/Learning/01-dataspace-case1.md`）
   - 样本：57 题（`FINAL_SAMPLE` 的 case1 final_ids）
   - 结果：57/57 完成，32 满分、25 零分，平均分 0.5614（=32/57）
   - 原始运行目录：`Benchmarks/case1/utils/runs/Work_20261220/<task_id>/`

2. `dots_1225`（`Benchmarks/runs/dots_1225/work/case1/DATASPACE_STATUS.md`）
   - 样本：同 57 题
   - 结果：57/57 有 result.json 且终态；24 满分、0 部分、33 零分；2 个 timeout（task_312、task_398），1 个 `dsh exited with code 1`（task_402，仍被评为 0 分）
   - 平均分（已打分/全题）：0.421053（=24/57）
   - 平均耗时 400.2s，最大 1807.4s
   - 按域（抽样元数据，仅参考）：宏观 6/9=0.667；基金 5/16=0.3125；股票 4/14=0.2857；临床 1/5=0.2；未标注 8/13=0.6154

### B. `hy_flash_free`（Problem Discovery 内另一套运行记录，非同一计分口径）

- 位置：`Problem Discovery/case1/hy_flash_free/predictions/scores_summary.json`
- 记录：60 tasks scored，mean_score 0.6628，mean_recall 0.6689，missing_predictions 空。
- **注意**：该 summary 的公式是列签名召回/额外列惩罚（`per_task_score = max(0, recall - lambda_extra * (extra_cols / pred_cols))`，`lambda_extra=0.1`），不是 DataSpace 官方二值 Task Accuracy；且覆盖 60 题口径与上面 57 题样本也不同。不能与 A 直接横比。

## 6. 其他值得注意的信息

- **“基线”语义要分层**：DataSpace 官方 baseline 包含 DataSpace-Agent（3 工具受控基线）和多 harness 对比（smolagents/Codex/Claude Code/Grok Build 等）；我们这里的“基线”是 DSH 适配器运行链（`case1/utils/run.py` + `Adapter/dataspace_adapter.py` + `bench_core`），不是官方 DataSpace-Agent。
- **提交合同一致性是关键**：适配器刻意不把聊天文本合成 CSV（`collect()` 只收精确 `predictions/prediction.csv`），避免“聊天里答对但没落盘 CSV”被误判或反向误给分；这与官方“prose response ... does not count as submission”一致。
- **沙箱/防泄露**：case1 明确是 local-file 只读 sandbox profile；workspace 只复制当前题 context；不挂 gold/config/其他题；模型 key 不进容器；网络无公网出口。bench_core 还会做 post-run audit（工具调用/写入策略审计），但 audit 不改变官方 benchmark 分数。
- **能力栈对齐**：我们没有用官方 `dataspace-workbench:1.0` 镜像直接跑 DSH（该镜像无 DSH/Node），而是从 DSH sandbox 派生镜像补齐 DataSpace 所需媒体/文档工具；这属于适配层环境对齐。
- **样本与公开答案**：当前 DSH 评测用 57 题样本来自 60 个公开参考题池（有 gold/config，可本地官方判分）；不是 350 道 hidden 官方赛题。
- **超时/错误**：dots1225 中存在超时（1800s）和一次 dsh exit code 1；这类情况仍按评测/运行记录落盘，未得分按 0 或错误状态记录。

## 7. 证据路径（本次调研读取）

- 基准说明：`Benchmarks/case1/DataSpace/README.md`
- 评测说明与实现：`Benchmarks/case1/DataSpace/evaluation/README.md`、`Benchmarks/case1/DataSpace/evaluation/evaluate.py`、`Benchmarks/case1/DataSpace/evaluation/schema/task_config.schema.json`
- 官方 baseline：`Benchmarks/case1/DataSpace/baseline/README.md`、`Benchmarks/case1/DataSpace/baseline/src/dataspace_agent/agent.py`、`tools.py`、`sandbox.py`、`baseline/src/dataspace_baselines/core/prompt.py`、`baseline/docker/workbench/capabilities.json`
- 我们的适配层：`Benchmarks/case1/Adapter/dataspace_adapter.py`、`Benchmarks/case1/utils/run.py`、`Benchmarks/case1/utils/sandbox.Dockerfile`
- 我们的运行内核：`Benchmarks/Baseline/bench_core/runtime.py`、`container.py`、`sandbox.py`、`Benchmarks/Baseline/README.md`
- 样本与成绩：`Benchmarks/case1/Sampling/sample.json`、`Benchmarks/runs/dots_1225/work/case1/DATASPACE_STATUS.md`、`Benchmarks/runs/test_1200_1220/work/case1/README.md`、`Benchmarks/temp/Learning/01-dataspace-case1.md`、`Problem Discovery/case1/hy_flash_free/predictions/scores_summary.json`
