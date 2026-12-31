# DataClawBench（DSH）

> 这个基准的数据是**故意不干净**的：同一实体多种名字、同一列混五种货币单位、统计范围与舍入不一致。所以它考的其实是「能不能在脏数据里把口径认对」，而不是「会不会写 pandas」。

目录：

```
case7/
├── bench/                          # 运行台
│   ├── DataClaw-main/              # 仓库快照（288 MB，含 9 个 Git LFS 实体）
│   │   ├── tasks/                  # 492 份题面 md（原始，未过滤）
│   │   └── assets/database/        # 数据本体（47.9 MB CSV + 约 200 MB LFS 实体）
│   ├── tasks/manifest.json         # 61 题清单（id/category/prompt/workspace_files/gold_file）
│   ├── tasks/raw/<id>.md           # 61 份题面副本
│   ├── gold/<id>.json              # 61 份金标（answer/steps/milestone/guidelines）
│   ├── patch/                      # profile 覆盖层：模型、人设、禁用工具
│   ├── tools/                      # 全部脚本，见 §4
│   ├── output/<id>/answer.txt      # 模型最终答案（官方判分的输入）
│   ├── output/<id>/run.json        # 运行事实：耗时、退出码、金标（不含判分）
│   ├── output/<id>/official_score.json # 官方口径判分结果（judge 分数 + 判词）
│   ├── reports/                    # RESULTS.md、summary.md、summary.csv、task-list.md
│   ├── state/run-meta.json         # 每次作答调用的模型/端点/并行参数
│   └── logs/*.stderr.txt           # 61 份 headless stderr（只留错误证据）
├── logs/<id>.json                  # 每轮真实输入输出（61 份，24.2 MB）
├── reports/<id>.md                 # 渲染后的逐题轨迹（61 份，23.2 MB，与 logs 一一对应）
├── HANDOFF.md                      # 执行手册：踩过的 12 个坑、体检项、开跑前要确认的事
└── README.md                       # 本文
```

## 1. `bench/DataClaw-main/` —— 基准本体

[DataClawBench](https://github.com/GTML-LAB-sysu/DataClaw)（中山大学 GTML-LAB × 南方周末，2026-05，MIT）。

- 492 道题、7 类（企业-行业 226、三者联动 76、综合决策 70、国际对比 39、假设验证 29、产业规划 28、风险评估 24），难度 easy 131 / medium 286 / hard 75。
- 3 个域（企业 / 产业 / 政策）、17 个数据源 + `internal_metrics.csv`（企业内部口径知识库），约 206 万条真实记录，主要 2022 年。
- 每题一个 markdown：元信息（id/category/grading_type/timeout_seconds/gold_file/workspace_files）+ `## Prompt` + `## Grading Criteria` + `## LLM Judge Rubric`。

**本轮取 hard 且 category != international_comparison，共 61 道：**

| 类别 | 题数 |
|---|---|
| comprehensive_decision | 19 |
| hypothesis_verification | 15 |
| industry_planning | 14 |
| risk_assessment | 13 |

剔掉的 14 道 `international_comparison` 要联网找海外年报（UMC、理想、台积电等本地库没有）。61 题的题面都写着 `Only use files under ./database/`。`assets/database/` 已随仓库上传（288 MB），不需要另外下载。但要注意：**其中 9 个企业 CSV 由 Git LFS 跟踪**（上游仓库的 `.gitattributes` 就是这么定的），clone 前先装 `git-lfs` 并 `git lfs pull`，否则拿到的是指针文件。

### 1.1 评测口径

官方四指标：

| 指标 | 含义 |
|---|---|
| Acc | 准确率，LLM judge 做语义比对，多子问题取均值 |
| EE | 效率，参考轨迹步数 ÷ 实际步数，只算做对的题 |
| GPR | 做错题的里程碑命中率 |
| TPE | 命中里程碑按 γ^(t−N) 衰减，γ=0.9，只算做错的题 |

**本项目只做 Acc。** EE / GPR / TPE 依赖 OpenClaw 的步数定义，DSH 的步数口径不同。

## 2. 运行方法

### 2.1 环境

- Windows，Node v26.14.0，Python 3.14.6（pandas 3.0.3、requests、pyyaml）。
- DSH（DeepSeek Harness）0.2.3-alpha.4，`--profile headless` 首次使用会自动初始化。
- 端点：千问 TokenPlan（`QWEN_TOKENPLAN_API_KEY`）。另有两家备选见 `patch/` 与 `HANDOFF.md` §4.1。

### 2.2 每题怎么跑

两步，作答与判分完全分开：

1. **作答**：新建 `tmp/<task_id>/`，只拷该题 manifest 声明的 19 个文件 → 起一次 `dsh --profile headless --json`，cwd 即该目录 → 收 final 消息存 `answer.txt`，运行事实存 `run.json` → 删工作区。**这一步不判分。**
2. **判分**：`grade_official.py` 读 `answer.txt`，用 benchmark 自己的评分标准打分，写 `official_score.json`。

```powershell
# 1) 作答
$env:QWEN_TOKENPLAN_API_KEY='<key>'
python bench\tools\run_dsh.py --patch qwen.patch.yml --parallel 3 --timeout 1200 --resume

# 2) 判分（官方口径）
$env:COMMANDCODE_API_KEY='<key>'
python bench\tools\grade_official.py --parallel 3

python bench\tools\summarize.py       # reports/summary.md + summary.csv
python bench\tools\report_final.py    # reports/RESULTS.md
python bench\tools\export_rounds.py   # logs/ + reports/（本目录那两份）
```

### 2.2.1 判分口径：直接复刻官方判分器

`grade_official.py` 不发明任何标准，它把 `dataclaw/utils/grading.py` 的判分链路原样搬出来：

| 环节 | 官方 | 本仓库 |
|---|---|---|
| 题面分节 | `TaskLoader._parse_sections` | 同名函数，逐字复制 |
| 评分要点 | `- [ ]` 清单抽取 | `extract_grading_criteria`，逐字复制 |
| 提示词 | `_build_judge_prompt(task_prompt, expected_behavior, final_text, rubric)` | 同名字符串模板，逐字复制 |
| 输出 | `{"scores":…,"total":…,"notes":…}`，取 `total` | 同 |
| 重试 | 5 次；格式失败追加纠正后缀 | 同（`MAX_ATTEMPTS=5`、`FORMAT_RETRY_SUFFIX`） |
| 超时 | `JUDGE_TIMEOUT_SECONDS=180` | 同 |
| 被评对象 | `_final_assistant_text(transcript)` | `output/<id>/answer.txt`（同一条 final 消息） |

唯一差别是执行位置：官方在题目容器里 `docker exec … openclaw agents add judge` 起一个 judge agent，这里在宿主直接发 HTTP。送进去的题面、评分要点、答案、提示词一字不差。

61 道题的 `## LLM Judge Rubric` 全部是单条 Criterion、权重 100%、要求「模型答案与金标语义等价」，所以官方判分对这批题就是二值/部分分语义比对，没有多维度加权。

### 2.3 实验设置

| 项 | 值 |
|---|---|
| 作答模型 | `deepseek-v4.1-flash` |
| 判分方式 | 官方 LLM judge（`grade_official.py` 复刻官方提示词） |
| 判分模型 | `deepseek/deepseek-v4.1-flash`（Command Code Provider API） |
| Harness | DSH 0.2.3-alpha.4，`--profile headless --json` |
| 沙箱 | 每题 `workspace-write`，工作区即 `tmp/<task_id>` |
| 工具面 | shell(pwsh) + 文件读写 + glob/grep；禁用 web、subagent、jobs、workflow、todo、goal、skill、ask-user |
| 运行参数 | 并行 3，单题上限 1200 秒 |

**外层会话必须是 danger-full-access**：DSH CLI 每次启动要重写 `~\.dsh\profiles\headless\cordis.yml`，外层沙箱若是 workspace-write 会直接 `EPERM`，单题 8 秒返回空答案（2026-12-10 实测）。这与题目沙箱是两层：外层放宽不会让模型读到金标，金标始终在 `bench/gold`，不进任何题目录。

## 3. 结果

**61 题全部完成，官方判分 Acc 48.1%（29 道满分 + 1 道部分分 0.33）。**

| 类别 | 正确 / 总数 | Acc |
|---|---|---|
| comprehensive_decision | 9 / 19 | 47.4% |
| industry_planning | 9 / 14 | 64.3% |
| risk_assessment | 8 / 13 | 61.5% |
| hypothesis_verification | 3 / 15 | 20.0% |

> Acc 取每题 `total` 的均值，所以含部分分：`task_378` 三问对了一问，记 0.33。

- 平均耗时 370 秒/题（最长 800 秒），无超时、无空答案。
- 2476 次工具调用，2117 轮带推理（`reasoning_content`）。
- 2737 条消息合计 16.9 M 字符。
- 判分开销：61 次 judge 调用，输入 34,697 token、输出 14,462 token。

## 4. 复现须知

- **目录 ACL**：工作区父目录需要 `JRTAT\<用户>:(OI)(CI)F`，否则沙箱 `grantWrite` 失败，**每一次 shell 调用都报 `SetNamedSecurityInfoW failed (Win32 5)`**，而模型会改用 read/grep 手算——上一轮 26 题就是这么废掉的，全部作废重跑。开跑前务必冒烟 1 题，确认 `log` 里 `grantWrite` 出现 0 次、`pwsh` 调用成功。
- **每题工作区** `tmp/<task_id>` 约 239 MB，61 题合计 14.2 GB，跑完记得删（已 `.gitignore` 排除）。
- **换模型 / 换 patch / 换数据后**必须清空 `output`、`logs`、`log`、`report`、`state` 再跑，否则新旧结果会混在一起。
- 更细的执行手册（12 个坑、三项体检、开跑前要确认的事）见 `HANDOFF.md`。
