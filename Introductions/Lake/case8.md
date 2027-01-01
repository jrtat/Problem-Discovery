# Case8：OntologyBench（企业数据湖本体基准）

> 这份说明尽量用通俗的话写，默认读者是普通本科生。  
> 按你的要求：这个基准有 L1-L3 三层，本次**只调研前两层（L1、L2）**；L3 我们没做，所以这里只简单说明它是什么，不写 L3 的实测表现。  
> 2027-01-01 补记：L1（T1）的适配已补齐（此前只有 L2 的正式适配），并补做了一次单 unit 的 smoke 实跑；详见第 5 节。

## 1. 这个基准是什么

- **基准名字**：OntologyBench（HKUST-KnowComp/OntologyBench）。
- **一句话理解**：它想测“智能体能不能理解企业里的各种数据表，并把它们整理成可用的知识结构（本体 ontology）”，以及“有了/没有这个结构时，回答数据问题的效果怎么样”。
- **“本体（ontology）”通俗解释**：可以把它理解成一份“数据说明书 + 关系地图”。它不只是列出有哪些表，还会说明每个字段什么意思、表和表怎么关联、实体之间是什么关系。

官方把任务分成三层（对应你说的 L1-L3）：

| 层 | 官方名字 | 通俗理解 | 本次是否调研 |
|---|---|---|---|
| L1 | T1：From-Scratch Ontology Construction | 只看数据湖，从零搭一套本体 | 已调研；2027-01-01 补齐适配并做单 unit smoke |
| L2 | T2：Downstream Task Utilization | 基于数据湖回答下游分析问题（可带/不带本体） | 已调研并适配，已有批量实测 |
| L3 | T3：Feedback-Driven Ontology Repair | 根据答题反馈去修本体 | 本次不调研（我们没做） |

本地数据/代码位置：
- 基准代码：`Benchmarks/case8/OntologyBench/`
- 基准数据：`Benchmarks/case8/OntologyBench-Data/`
- 数据湖：`Benchmarks/case8/eob-lake/`
- 我们的 DSH 适配器：`Benchmarks/case8/Adapter/ontology_adapter.py`（T1/T2 共用）
- 我们的运行脚本：`Benchmarks/case8/utils/run.py`（T2 默认；T1 用 `--stage t1`）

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

### 我们的 DSH 基线实际能访问哪些？有没有区别

**L1（T1，本体构建）**

- 基准要求能看到：该 unit 的 `./lake/`（只读）和 `./guide/`（格式说明、示例、校验脚本）；只能往 `./out/` 写结果。
- 我们的基线现在用 `prepare_t1` 按官方 `eob_t1.methods.agent_cli.prepare_workdir` 的同样思路准备工作区：只读的 `lake/`、官方 `guide/` 的固定子集（README、check_eob.py、examples、Ossie 校验器）、空的 `out/`，以及由官方 `t1_build.md` 填好 `{unit}` 的 `TASK.md`；不提供 gold 本体、题目清单、评测配置或其他 unit 的答案。
- 这是 2027-01-01 才补上的：修复前 `Adapter`/`run.py` 里只有 T2 的正式链路，L1 只有一份旧的 `t1_smoke` 产物，没有当前适配器的 T1 入口，也没有 T1 的正式评分记录（见第 5 节）。

**L2（T2，下游问答）**

- 基准要求能看到：该 unit 的 `./lake/`（只读）、`./tasks.json`（题目清单）、`./TASK.md`（答题说明）；`./out/` 用来写答案；还可以按实验条件选择是否提供 `./ontology/`（none / gold / pred）。
- 我们的基线实际提供：对应 unit 的 `work/lake/`（只读）、`work/tasks.json`（只含题目，不含答案）、`work/TASK.md`、空的 `work/out/`；是否提供 ontology 由运行条件决定。
- 我们不会把 `questions.jsonl` 里的标准答案、gold 本体、评分器内部配置或其他 unit 的答案放进工作区。

**有没有区别（L1/L2）**

| 项目 | 基准/官方要求（L1/L2） | 我们的 DSH 基线 | 有无实质区别 |
|---|---|---|---|
| L1 输入 | 只读 `lake/` + `guide/` | 提供 `lake/` + `guide/`（`prepare_t1`） | 一致 |
| L1 输出 | `out/{unit}.semantic_model.yaml`、`ontology.yaml`、`mapping.yaml` | 输出到 `out/`，目标也是这 3 个 YAML | 一致 |
| L2 输入 | 只读 `lake/` + `tasks.json` + `TASK.md`（可选 ontology） | 同样给 `lake/` + `tasks.json` + `TASK.md`，ontology 按条件提供 | 一致 |
| L2 本体条件 | 可选 none/gold/pred | 按实验条件选择 | 一致 |
| gold 答案 / 参考本体 | 不能当作弊输入给模型 | 不复制给模型 | 一致 |
| 输出位置 | 写 `out/` | 写 `work/out/` | 只是路径前缀不同，本质一致 |

## 3. 基准要求智能体能使用的工具有哪些？我们的实际基线实际能使用哪些？

### L1（T1，本体构建）工具/约束

- 可以用 Python（pandas、pyarrow、duckdb、openpyxl 等）和文件工具检查数据。
- **不能联网**、不能下载、不能装包。
- 只能读 `./lake/` 和 `./guide/`，只能写 `./out/`。
- 做完要自己跑 4 个校验命令并修到通过：
  - `python guide/ossie/validation/validate.py out/{unit}.semantic_model.yaml`
  - `python guide/ossie/validation/validate.py --schema guide/ossie/ontology/ontology.json out/{unit}.ontology.yaml`
  - `python guide/ossie/validation/validate.py --schema guide/ossie/ontology/mapping.json out/{unit}.mapping.yaml`
  - `python guide/check_eob.py out {unit}`

### L2（T2，下游问答）工具/约束

- 可以用 Python 和常见数据处理库（pandas、pyarrow、duckdb、sqlite3、csv、json、openpyxl 等）去读 lake、算答案。
- 需要按要求把每题答案写成 `out/<qid>.json`（表格题还要 CSV）。
- 不要求上网；题目本身是“看本地数据湖答题”。

### 我们的 DSH 基线实际能用哪些

我们的基线在 Linux Docker 容器里运行 DSH（headless），L1/L2 都按“本地分析 + 文件读写 + 结果落盘”的方式接入；T2 是默认入口，T1 用 `--stage t1`，两者共用同一套 `case8_ontology_readonly_v1` 沙箱配置。
- 启用能力：`builtin_shell=True, builtin_fs=True`。
- 允许工具：`apply_patch, bash, edit, glob, grep, read, read_image, write`。
- 网络：`isolate_network=True`，容器网络隔离，不能上公网。
- 文件权限：输入数据只读；`out/` 和 `/tmp` 可写；根文件系统只读。
- 资源限制：`pids_limit=512, memory=8g, cpus=4`。

### 有没有区别

| 项目 | 基准要求（L1/L2） | 我们的 DSH 基线 | 有无实质区别 |
|---|---|---|---|
| Python/文件分析 | L1/L2 都允许 | 允许（bash + Python + 文件工具） | 一致 |
| 联网 | L1 明确禁止；L2 不需要 | 禁止（隔离网络） | 一致 |
| PowerShell | 不需要（官方更接近 Linux/容器） | 不提供（Linux 容器） | 无 |
| L1 读写范围 | 只读 `lake/`+`guide/`，只写 `out/` | 按同样原则做隔离（输入只读、out/tmp 可写） | 原则一致 |
| L2 读写范围 | 读 `lake/`+题目文件，写 `out/` | 读 `work/lake/`+`tasks.json`+`TASK.md`，写 `work/out/` | 一致 |
| L1 校验命令 | 必须跑 4 个校验并修到通过 | `collect_t1` 会跑这 4 条官方校验，把结果记到 `result.json` 的 `validation`；2027-01-01 的 smoke 通过（`valid=true`） | 一致（已实现） |
| 是否给本体辅助 | L2 可 none/gold/pred | 按实验条件选择 | 一致 |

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

L1 不是看“答题数字对不对”，而是看“本体搭得对不对、好不好用”。官方评分主要有两块：
- **结构/可执行检查**：本体要能通过格式校验（ossie validate、EOB check）。如果结构坏了，后面分数也没意义。
- **11 指标客观评分**：按官方 scorer，对 S（semantic model，5 项）、M（mapping，3 项）、O（ontology，3 项）等做列锚定式客观比较。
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

**L1（T1）**：objective 评分已实现（2027-01-01 补齐）：
- `collect_t1` 会跑上面 4 条官方校验，把结果记在 `t1_validation.json` / `result.json`。
- `grade_t1` 调官方 `eob_t1.score` 的 `score` / `build_layers` / `score_layers` / `parsecheck`，再按官方 `score_report_11metrics.extract_metrics` 的公式汇总出 S（semantic model，5 项）、M（mapping，3 项）、O（ontology，3 项）和 `objective = (S + M + O) / 3`；原始指标存 `t1_score.json`。
- subjective v2 主观评分没有接进这个适配器（它是官方另一个独立脚本，需要 judge API）；本次 smoke 只报 objective。

**L2（T2）**：实现了，而且是接官方评测器：
- `ontology_adapter.py` 会把模型产出的 `out/*` 收集成官方 evaluator 认识的目录结构。
- 然后调用官方 `eob_t2.evaluate.evaluate_runs` 打分。
- 我们额外记录了 sandbox 审计（`audit_clean/audit_status`），但**不影响官方题目分数**。

## 5. 2027-01-01 核查与修复记录（T1）

### 5.1 修复前：只有 L2 的正式适配，L1 只有旧 smoke 产物

- `Benchmarks/case8/Adapter/ontology_adapter.py` 里只有 T2 的 `prepare` / `spec` / `collect` / `grade`，没有 T1 的 prepare/spec/collect/grade。
- `Benchmarks/case8/utils/run.py` 只有 T2 的命令行（`--qid`、`--ontology`、`--dataset`、`--unit`），没有 `--stage t1` 这样的入口。
- `utils/tests/test_dsh_t1_bridge.py` 仍在 `from dsh_t1 import ...`，但 `Adapter/` 下没有 `dsh_t1.py`（旧的 T1 bridge 已经不在了），pytest 在收集阶段就报 `ModuleNotFoundError: No module named 'dsh_t1'`。
- 唯一还和 T1 有关的现行物是 `Benchmarks/case8/utils/runs/t1_smoke/fdabench-superstore/`（2026-12-16 的旧 smoke）：`work/out` 里有 3 个 YAML，4 项校验全过（3 项 Ossie 都是 `PASSED`，`check_eob` 是 `superstore: 11 EOB blocks, 0 errors`）。但它不是现在 adapter/runner 产生的，也没有 T1 的 11 指标评分记录。

所以：**确实只有 L2 有正式适配层；L1 只有一次旧 smoke 产物。** 原报告里「L1（T1）：实现了」的说法已改正。

### 5.2 这次补了什么

只改适配层（`Benchmarks/case8/Adapter`、`Benchmarks/case8/utils`）；官方 benchmark 本体、数据、题面、金标、评分器没动。

| 文件 | 改动 |
|---|---|
| `Adapter/ontology_adapter.py` | 新增 `t1_units()`、`prepare_t1()`、`t1_spec()`、`collect_t1()`、`_validate_t1()`、`grade_t1()`：准备 T1 工作区 → 运行 → 收 3 个 YAML → 跑官方 4 项校验 → 调官方 11 指标 objective 评分 |
| `utils/run.py` | 新增 `--stage t1`（默认仍是 t2）和 `--list-t1-units`；`run_one_t1` 走 `prepare_t1 → run_oneshot → collect_t1 → grade_t1`，写 `result.json` / `summary.json`（记录带 `tier: t1`） |
| `utils/tests/test_t1_adapter.py` | 新增 5 个离线测试（T1 工作区、spec、缺失输出、旧 smoke 的 4 项校验和评分） |
| `utils/tests/test_dsh_t1_bridge.py` | 删除：它 import 的 `dsh_t1` 已不存在，是死测试 |

### 5.3 怎么复现

```bash
python Benchmarks/case8/utils/run.py --list-t1-units
python Benchmarks/case8/utils/run.py --stage t1 --dataset fdabench --unit superstore --run-id t1_fix_0101 --timeout 3600
python -m pytest Benchmarks/case8/utils/tests -q
```

运行目录是 `Benchmarks/case8/utils/runs/t1_fix_0101/fdabench-superstore/`，看这几个文件：`result.json`、`t1_validation.json`、`t1_score.json`、`eob/` 下的 3 个 YAML，以及上层的 `summary.json`。

### 5.4 验证结果

- 离线测试：`7 passed`（原有 `test_usage_norm` 2 个 + 新增 5 个；死测试删除后不再有收集错误）。
- 用新入口实际跑了 1 个 unit：`fdabench/superstore`（`--stage t1`，model label `dots3-note-prev`，32 steps，773.55 s）：
  - `validation.valid = true`；Ossie 三项 `PASSED`；`check_eob = "superstore: 13 EOB blocks, 0 errors"`。
  - 官方 11 指标 objective = **0.5092**；S = 0.5757，M = 0.5073，O = 0.4447。
  - 这是单个 unit 的适配验证，不是 L1 全量批量成绩，不能当作基准分数代表。
- 用新的 `grade_t1` 给旧 `t1_smoke` 的 3 个 YAML 重新打分：objective = 0.6843（S = 0.8890，M = 0.5150，O = 0.6490），说明旧产物也能走通新的评分入口。旧 smoke 的 model label 是 `deepseek-v4.1-flash`，和这次的 `dots3-note-prev` 不同，两个数不能直接比较。
