# Case8：OntologyBench（企业数据湖本体基准）

> 这份说明尽量用通俗的话写，默认读者是普通本科生。  
> 按你的要求：这个基准有 L1-L3 三层，本次**只调研前两层（L1、L2）**；L3 我们没做，所以这里只简单说明它是什么，不写 L3 的实测表现。

## 1. 这个基准是什么

- **基准名字**：OntologyBench（HKUST-KnowComp/OntologyBench）。
- **一句话理解**：它想测“智能体能不能理解企业里的各种数据表，并把它们整理成可用的知识结构（本体 ontology）”，以及“有了/没有这个结构时，回答数据问题的效果怎么样”。
- **“本体（ontology）”通俗解释**：可以把它理解成一份“数据说明书 + 关系地图”。它不只是列出有哪些表，还会说明每个字段什么意思、表和表怎么关联、实体之间是什么关系。

官方把任务分成三层（对应你说的 L1-L3）：

| 层 | 官方名字 | 通俗理解 | 本次是否调研 |
|---|---|---|---|
| L1 | T1：From-Scratch Ontology Construction | 只看数据湖，从零搭一套本体 | 调研（但我们本次没实跑） |
| L2 | T2：Downstream Task Utilization | 基于数据湖回答下游分析问题（可带/不带本体） | 调研，且我们实际跑的是这一层 |
| L3 | T3：Feedback-Driven Ontology Repair | 根据答题反馈去修本体 | 本次不调研（我们没做） |

本地数据/代码位置：
- 基准代码：`Benchmarks/case8/OntologyBench/`
- 基准数据：`Benchmarks/case8/OntologyBench-Data/`
- 数据湖：`Benchmarks/case8/eob-lake/`
- 我们的 DSH 适配器：`Benchmarks/case8/Adapter/ontology_adapter.py`
- 我们的运行脚本：`Benchmarks/case8/utils/run.py`

## 2. 基准要求智能体能访问的数据有哪些？我们的基线实际能访问哪些？

### L1（T1，本体构建）要求的数据

L1 的目标是“从零构建本体”。按官方 T1 prompt（`harness/prompts/t1_build.md`）：

- 智能体**只能看**：`./lake/`（只读数据湖）和 `./guide/`（格式说明/示例/校验工具）。
- 智能体**只能写**：`./out/`。
- 要产出 3 个文件：
  - `./out/{unit}.semantic_model.yaml`（表怎么读、字段是什么、表怎么 join）
  - `./out/{unit}.ontology.yaml`（概念/实体/关系）
  - `./out/{unit}.mapping.yaml`（字段怎么映射到概念/关系）
- 明确禁止：上网、下载安装包、看 `lake/` 和 `guide/` 以外的文件。

### L2（T2，下游问答）要求的数据

L2 的目标是“回答数据问题”。按官方 T2 runner 和我们的适配器：

- `./lake/`：该题所属 unit 的只读数据湖（CSV/Parquet/Excel 等，具体看题目）。
- `./tasks.json`：题目清单（只有 `id`、`question`、`answer_type`，没有标准答案）。
- `./TASK.md`：答题格式说明。
- `./out/`：模型写答案的地方。
- 可选：`./ontology/`（给模型看的本体视图）。这取决于运行条件：`none / gold / pred:<config>`。

### 我们的 DSH 基线实际能访问哪些（本次实际跑的是 L2）

我们本次实际跑的是 **L2（T2 下游问答）**，没有跑 L1（T1 构建本体），也没有跑 L3（T3 修复）。

**如果跑 L1（按官方要求）**，工作目录里应该是：
- `./lake/`：只读数据湖；
- `./guide/`：格式说明、示例和校验脚本（`guide/ossie/...`、`guide/check_eob.py`）；
- `./out/`：只写目录，用来放 3 个本体文件。

**我们实际跑 L2 时**，`ontology_adapter.py` 的做法是：
- 复制对应 `eob-lake/<dataset>/<unit>/` 到工作目录 `work/lake/`（只读）。
- 生成 `work/tasks.json`（只含题目，不含答案）。
- 生成 `work/TASK.md`（官方格式说明）。
- 创建空的 `work/out/` 给模型写答案。
- 本次运行 `ontology_status=none`，也就是**没有给模型本体文件**（没有 `ontology/` 这个辅助输入）。

模型看不到的内容（L1/L2 都一样重要）：
- `OntologyBench-Data/downstream/questions.jsonl` 里的标准答案（gold）；
- `OntologyBench-Data/gold-ontology/` 里的参考本体（除非实验条件明确给 gold 本体；本次 L2 是 none）；
- 评分器内部配置；
- 其他 unit/其他题目的答案。

### 有没有区别

| 项目 | 基准/官方要求（L1/L2） | 我们的 DSH 基线 | 有无实质区别 |
|---|---|---|---|
| L1 输入 | 只读 `lake/` + `guide/` | 有过 L1 smoke 跑通痕迹（`t1_smoke/fdabench-superstore`，产出 3 个 YAML 且 4 项校验通过），但当前没有整理成像 L2 那样的正式批量适配/成绩汇总 | **部分差异**：L1 能跑通 smoke，但正式链路不完整，本次未纳入实测汇报 |
| L1 输出 | `out/{unit}.semantic_model.yaml`、`ontology.yaml`、`mapping.yaml` | smoke 能产出这 3 个文件；本次没有批量实测结果 | **部分差异**：smoke 有，批量实测没有 |
| L2 输入 | 只读 `lake/` + `tasks.json` + `TASK.md`（可选 ontology） | 同样给 `lake/` + `tasks.json` + `TASK.md` | 一致 |
| L2 本体条件 | 可选 none/gold/pred | 本次是 `none`（不给本体） | 属于官方支持的一个条件，不是越权 |
| gold 答案 / 参考本体 | 不能当作弊输入给模型 | 不复制给模型（L2 本次也不给 ontology） | 一致 |
| 输出位置 | 写 `out/` | 写 `work/out/` | 只是路径前缀不同，本质一致 |

## 3. 基准要求智能体能使用的工具有哪些？我们的实际基线实际能使用哪些？

### L1（T1，本体构建）工具/约束

按 T1 prompt：
- 可以用 `python`（pandas、pyarrow、duckdb、openpyxl）或文件工具检查数据。
- **不能联网**、不能下载、不能装包。
- 只能读 `./lake/` 和 `./guide/`，只能写 `./out/`。
- 做完要自己跑 4 个校验命令并修到通过：
  - `python guide/ossie/validation/validate.py out/{unit}.semantic_model.yaml`
  - `python guide/ossie/validation/validate.py --schema guide/ossie/ontology/ontology.json out/{unit}.ontology.yaml`
  - `python guide/ossie/validation/validate.py --schema guide/ossie/ontology/mapping.json out/{unit}.mapping.yaml`
  - `python guide/check_eob.py out {unit}`

### L2（T2，下游问答）工具/约束

按 T2 的 TASK/adapter：
- 可以用 Python 和常见数据处理库（pandas、pyarrow、duckdb、sqlite3、csv、json、openpyxl 等）去读 lake、算答案。
- 需要按要求把每题答案写成 `out/<qid>.json`（表格题还要 CSV）。
- 不要求上网；题目本身是“看本地数据湖答题”。

### 我们的 DSH 基线实际能用哪些

我们本次实际跑的是 **L2**。L1 也有过 smoke 跑通痕迹（`t1_smoke/fdabench-superstore`，产出了 3 个本体 YAML 并通过 4 项校验），但当前仓库里正式保留、可批量跑的适配层是 T2 的 `ontology_adapter.py`；L1 没有整理成同样完整的批量 runner/成绩汇总链路。

L2 实际配置：
- 运行方式：DSH headless，在 Linux Docker 容器里跑。
- 启用能力：`builtin_shell=True, builtin_fs=True`。
- 允许工具（case8 sandbox profile）：`apply_patch, bash, edit, glob, grep, read, read_image, write`。
- 网络：`isolate_network=True`，容器网络隔离，不能上公网。
- 文件权限：`work/lake/` 只读；`work/out/` 可写；`/tmp` 可写；根文件系统只读。
- 资源限制：`pids_limit=512, memory=8g, cpus=4`。

### 能不能调用 PowerShell？能不能联网？

- **PowerShell**：不能。L1/L2 的官方环境都不是 Windows PowerShell 场景；我们的 case8 运行在 Linux Docker 容器里，shell 是 bash/Linux 环境。
- **联网**：不能。L1 官方明确禁止联网/下载/装包；L2 也不需要联网。我们的运行环境对 L2 做了网络隔离，实际也不能上公网。

### 有没有区别

| 项目 | 基准要求（L1/L2） | 我们的 DSH 基线 | 有无实质区别 |
|---|---|---|---|
| Python/文件分析 | L1/L2 都允许 | 允许（bash + Python + 文件工具） | 一致 |
| 联网 | L1 明确禁止；L2 不需要 | 禁止（隔离网络） | 一致 |
| PowerShell | 不需要（官方更接近 Linux/容器） | 不提供（Linux 容器） | 无 |
| L1 读写范围 | 只读 `lake/`+`guide/`，只写 `out/` | L1 未实跑；若按现有 sandbox 思路可做到只读输入+可写 out/tmp | 原则可对齐，但**未实跑验证** |
| L2 读写范围 | 读 `lake/`+题目文件，写 `out/` | 读 `work/lake/`+`tasks.json`+`TASK.md`，写 `work/out/` | 一致 |
| L1 校验命令 | 必须跑 4 个校验并修到通过 | 本次没跑 L1 | 本次未覆盖 |
| 是否给本体辅助 | L2 可 none/gold/pred | 本次 L2 为 none | 是官方条件之一 |

## 4. gold（标准答案）在哪里？怎么判分？我们有没有实现？

### 标准答案 gold 在哪里

**L1（T1，本体构建）**
- 参考本体（gold ontology）在：`Benchmarks/case8/OntologyBench-Data/gold-ontology/`
- 评测相关元数据在：`Benchmarks/case8/OntologyBench-Data/evaluation/`（如 `gold_to_lake.jsonl`、`scoring_exclusions.json`、`subjective_v2_slice.jsonl`）

**L2（T2，下游问答）**
- 标准答案在：`Benchmarks/case8/OntologyBench-Data/downstream/questions.jsonl`
  - 每条题目有 `qid/question/answer_type/gt` 等字段。
  - 有些题还有修正后的参考答案信息（例如 `gt_variants` / `is_corrected`），评测器会按官方规则处理。

### 判分逻辑（L1/L2）

#### L1（T1，本体构建）怎么判

L1 不是看“答题数字对不对”，而是看“本体搭得对不对、好不好用”。官方 README/脚本说明的判分主要有两块：

- **结构/可执行检查**：本体要能通过格式校验（ossie validate、EOB check）。如果结构坏了，后面分数也没意义。
- **11 指标客观评分**：按官方 `score_t1.py` / scorer，对 S（semantic model，5 项）、M（mapping，3 项）、O（ontology，3 项）等做列锚定式客观比较。
- **subjective v2 主观评分**：在固定 slice 上做分层主观评测（由 judge 模型按 rubric 打分，属于评测流程的一部分）。

这层更像“评设计图质量”，不是简单对答案。

#### L2（T2，下游问答）怎么判

L2 是程序自动判（官方 `eob_t2.evaluate.evaluate_runs`）：

- 模型要给每题写 `out/<qid>.json`。
- 表格题还要给 `out/<qid>.csv`，并在 JSON 里写 `csv_file`。
- 评测器按 `answer_type` 比较：
  - `numeric_exact` / `numeric_approximate`：按数值规则/容差比对；
  - `scalar` / `string_*`：按字符串/标量规则比对；
  - `list_*`：按列表匹配规则（如 F1/重合）；
  - `table`：按表格内容匹配（行/列/值的规则匹配）。
- 每题有分数（`score`）和是否通过（`passed`）；一个 unit 的分数是该 unit 内题目分数的平均值。
- 这是**程序判分**，不是让 LLM 给最终题目对错拍脑袋。

### 我们的基线有没有实现这些

**L1（T1）**：我们有 L1 smoke 跑通痕迹（`utils/runs/t1_smoke/fdabench-superstore/`，2026-12-16，`deepseek-v4.1-flash`，产出 3 个 YAML，4 项校验 PASSED），但没有整理成像 L2 那样的正式批量适配/评分汇总链路；本次没有 L1 批量实测成绩。

**L2（T2）**：实现了，而且是接官方评测器：

- `ontology_adapter.py` 会把模型产出的 `out/*` 收集成官方 evaluator 认识的目录结构。
- 然后调用官方 `eob_t2.evaluate.evaluate_runs` 打分。
- 我们额外记录了 sandbox 审计（`audit_clean/audit_status`），但**不影响官方题目分数**。

**L3（T3）**：按你的要求本次不调研/不汇报。

## 5. 我们基线在 Case8 上的实际表现

### L1（T1，本体构建）

- 本次**没有批量实测成绩**（只有 smoke 痕迹）。
- 现状：`utils/runs/t1_smoke/fdabench-superstore/` 显示 L1 曾跑通过一次 smoke（3 个本体 YAML 产出，ossie validate + check_eob 通过）；但当前正式保留的批量适配层是 `ontology_adapter.py`（T2 协议），L1 没有整理成同样完整的 runner/成绩汇总链路。
- 所以这里**不报 L1 批量成绩**，也不能拿 L2 成绩代替。

### L2（T2，下游问答，ontology=none）实测：`dots1225`

来源：`Benchmarks/case8/utils/runs/dots1225/summary.json`

- 运行标签：`dots-studio/dots3-note-prev`
- 样本：262 题（85 个 unit）
- 本体条件：`ontology=none`（没给本体辅助）
- 完成情况：262/262 有记录
- 判分情况：232 题有分数，30 题记为 model_error（未得到有效分数），0 超时，0 基础设施错误
- 总分：184.0 / 262
- 平均分：按已判分题 0.7931；按全 262 题算 0.7023

按数据集看（按题目数统计）：

| 数据集 | 题数 | 有分数题数 | 总分 | 按全题平均 |
|---|---:|---:|---:|---:|
| bi-bench | 83 | 82 | 63.0 | 0.7590 |
| fdabench | 102 | 102 | 81.0 | 0.7941 |
| kramabench | 77 | 48 | 40.0 | 0.5195 |

说明：kramabench 的 29 个 model_error 拉低了“按全题平均”；但它在“有分数的题”里平均分是 0.8333（40/48），说明能判到分的题里正确率不低。

### L3（T3，修复本体）

- 按你的要求，本次不调研/不报成绩。

## 6. 其他值得知道的细节（通俗版）

- **L1 和 L2 是两种完全不同的题型**：L1 是“搭数据说明书/地图”（产出本体 YAML）；L2 是“看数据回答问题”（产出答案 JSON/CSV）。所以不能互相代替。
- **我们这次只做了 L2**：虽然 L1 也调研了，但没有实跑、没有成绩。这点要和 L2 分开看。
- **unit 不是“一题”**：一个 unit 是一组共享同一套数据湖的题，里面可能有 1 题，也可能有很多题。L2 评测时，unit 分数常常是里面多道题的平均分。
- **答案文件名很重要（L2）**：L2 必须写 `out/<qid>.json`；表格题还要配 `out/<qid>.csv`。文件名或格式不对，程序就没法判。
- **本体文件结构很重要（L1）**：L1 要交 3 个 YAML，而且要过官方校验；不是随便写个说明文档就算数。
- **“没给本体”不等于“题目做不了”**：这次 L2 是 `ontology=none`，模型直接读原始数据湖答题。基准的更完整玩法还包括给 gold/pred 本体（L2）和修本体（L3）。
- **程序判分，不是人工拍分**：L2 是按答案类型自动比对；L1 是按本体结构/指标打分。这样比较稳定，也方便复现。

## 7. 证据路径（本次调研看的文件）

- 基准说明：`Benchmarks/case8/OntologyBench/README.md`
- L1（T1）要求：`Benchmarks/case8/OntologyBench/harness/prompts/t1_build.md`、`Benchmarks/case8/OntologyBench/harness/scripts/score_t1.py`
- L2（T2）数据与评分：`Benchmarks/case8/OntologyBench-Data/downstream/questions.jsonl`、`Benchmarks/case8/OntologyBench/harness/eob_t2/*`（通过 adapter 调用）
- 我们的适配层：`Benchmarks/case8/Adapter/ontology_adapter.py`、`Benchmarks/case8/utils/run.py`、`Benchmarks/case8/utils/sandbox.Dockerfile`
- 样本与成绩（L2）：`Benchmarks/case8/Sampling/sample.json`、`Benchmarks/case8/utils/runs/dots1225/summary.json`、`Benchmarks/case8/utils/runs/dots1225/bi-bench-101102807/result.json`
- 学习笔记：`Benchmarks/temp/Learning/05-ontologybench-case8.md`
