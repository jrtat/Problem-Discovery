# DataClawBench × DSH baseline 交接文档

> 写于 2026-12-08。这是给**下一个会话**看的执行手册：读完它，你应该能在额度恢复后，不重复本轮踩过的坑，把 61 道离线 hard 题跑出一条可信的 DSH baseline。
>
> 工作区：`D:\DSH\final_task_find_problem\case7`

---

## 1. 总述

### 1.1 这个 benchmark 是什么

**DataClawBench**，中山大学 GTML-LAB × 南方周末，2026-05 发布，MIT，[仓库](https://github.com/GTML-LAB-sysu/DataClaw)。

- 492 道题、7 类（企业-行业 226、三者联动 76、综合决策 70、国际对比 39、假设验证 29、产业规划 28、风险评估 24），难度 easy 131 / medium 286 / hard 75。
- 3 个域（企业 / 产业 / 政策）、17 个数据源 + `internal_metrics.csv`（企业内部口径知识库），约 206 万条真实记录，主要 2022 年。
- 数据是**故意不干净的**：同一实体不同名字/语言、同一列混五种货币单位、统计范围与舍入不一致、缺失值与命名歧义都在。
- 每题一个 markdown：元信息（id/category/grading_type/timeout_seconds/gold_file/workspace_files）+ `## Prompt` + `## Grading Criteria` + `## LLM Judge Rubric`。

### 1.2 评测口径

官方四指标：

| 指标 | 含义 |
|---|---|
| Acc | 准确率，LLM judge 做语义比对，多子问题取均值 |
| EE | 效率，参考轨迹步数 ÷ 实际步数，只算做对的题 |
| GPR | 做错题的里程碑命中率 |
| TPE | 命中里程碑按 γ^(t−N) 衰减，γ=0.9，只算做错的题 |

**本项目只做 Acc**。EE/GPR/TPE 依赖 OpenClaw 的步数定义，DSH 的步数口径不同，硬套没有意义。要做对比实验时再单独设计。

### 1.3 我们的目标

用 **DSH（DeepSeek Harness）当 baseline**，跑通 **61 道不需要联网的 hard 题**。

hard 共 75 道，其中 14 道 `international_comparison` 要联网找海外年报（UMC、理想、台积电等本地库没有），已剔除；剩下 61 道题面都写着 `Only use files under ./database/`，类别分布：

| 类别 | 题数 |
|---|---|
| comprehensive_decision | 19 |
| hypothesis_verification | 15 |
| industry_planning | 14 |
| risk_assessment | 13 |

**注意**：本轮的 26 题成绩已作废（原因见第 5 节坑 #2），必须重跑。相关 `output/logs/log/report` 与旧 `summary/RESULTS` 已于 2026-12-08 21:40 清空，现在是干净起点。

---

## 2. 数据源：本地部署了什么、在哪、干什么

全部落在 `case7\bench\` 下。

```
case7\
├─ HANDOFF.md                     ← 本文
├─ bench\
│  ├─ DataClaw-main\              ← 仓库快照 288MB（从 codeload tarball 解压）
│  │  ├─ tasks\                   ← 492 份题面 md（原始，未过滤）
│  │  ├─ assets\database\         ← 数据本体，47.9MB CSV + 9 个 LFS 实体约 200MB
│  │  │  ├─ enterprise\           ← 企业三张主表 + 分地区表（LFS 实体在这里）
│  │  │  ├─ industry\             ← 产业国家级/地区级、当年/明细/年度
│  │  │  ├─ policy\               ← 政策发布状态、政策资源
│  │  │  ├─ bilingual_translation_english_chinese.json
│  │  │  └─ internal_metrics.csv  ← 企业内部口径定义（25 条，中英各一份）
│  │  └─ assets\qa_gold\          ← 金标答案原文件
│  ├─ tasks\
│  │  ├─ manifest.json            ← **61 题清单**（id/category/prompt/workspace_files/gold_file）
│  │  └─ raw\<task_id>.md         ← 61 份题面副本
│  ├─ gold\<task_id>.json         ← 61 份金标副本（answer/steps/milestone/guidelines）
│  ├─ patch\
│  │  ├─ qwen.patch.yml           ← 千问 TokenPlan + deepseek-v4.1-flash-1017
│  │  ├─ ark.patch.yml            ← 方舟 Agent Plan + 同一个模型
│  │  └─ go.patch.yml             ← OpenCode Go 版（旧，额度月级重置）
│  ├─ tools\                      ← 全部脚本，见第 3.2 节
│  ├─ output\<task_id>\answer.txt      ← 模型最终答案（判分输入）
│  ├─ output\<task_id>\run.json        ← 运行事实：耗时/退出码/金标（不含判分）
│  ├─ output\<task_id>\official_score.json ← 官方口径判分（score/total + 判词）
│  ├─ logs\<task_id>.jsonl        ← `--json` 原始事件流（机器读）
│  ├─ logs\<task_id>.stderr.txt   ← headless 的 stderr
│  ├─ log\<task_id>.md            ← **人读轨迹**：题目 + 每轮思考/工具调用/结果 + 最终答案
│  ├─ report\<task_id>.md         ← **人读总结**：步数、触达文件、答案 vs 金标、报错
│  ├─ reports\{task-list,summary,RESULTS}.md
│  ├─ state\progress.json         ← 进度（只从 run.json 重建，别让它累计脏数据）
│  ├─ state\run-meta.json         ← 每次作答调用追加一条：模型/端点/patch/并行/超时
│  └─ acl-repair\                 ← 上次 ACL 诊断的报告与回滚脚本
└─ tmp\<task_id>\database\        ← 每题工作区（19 个文件，跑完可删；全量约 14 GB）
```

### 2.1 每份数据的用途

| 路径 | 用途 | 注意事项 |
|---|---|---|
| `DataClaw-main\assets\database` | 每题数据源。`prepare_workspace()` 按 manifest 的 `workspace_files` 只拷该题需要的 19 个文件到 `tmp\<id>\database` | **9 个企业 CSV 是 Git LFS 实体**，tarball 里只有 133 字节指针，必须 `fetch_lfs.py` 补齐 |
| `tasks\manifest.json` | 唯一可信的题目清单 | 由 `build_manifest.py` 从 492 份题面过滤生成（hard 且非 international_comparison） |
| `gold\<task_id>.json` | 判分对照 | **绝不能让 agent 读到**，只放在 bench\gold，不进工作区 |
| `patch\*.yml` | headless profile 的覆盖层：模型、人设、禁用工具 | 一次只能用一个 |
| `tmp\<task_id>` | agent 的 cwd | 跑完立刻删，否则一块题就是几百 MB |

---

## 3. Baseline：脚本、流程、并行度

### 3.1 前置条件

- DSH CLI（不走 PATH，直接 node 调）：
  `node C:\JRTAT\Application\DSH\deepseek-harness\apps\cli\lib\bin.js --profile headless ...`
- headless profile 首次使用会自动初始化到 `C:\Users\jrtat\.dsh\profiles\headless`。
- Python 3.14（Anaconda base），需要 `pandas`、`requests`、`pyyaml`，已装。
- 代理：本机 Clash `127.0.0.1:7897`。**直连 GitHub 只有 0.02 MB/s**，下载必须走代理。

### 3.2 脚本清单

| 脚本 | 作用 | 何时用 |
|---|---|---|
| `tools\fetch_repo.py` | 走代理下仓库 tarball（~24 MB） | 数据丢了/换机器时 |
| `tools\fetch_lfs.py` | 用 `media.githubusercontent.com` 拉 9 个 LFS 实体（~200 MB） | **必做**，否则企业表是空壳 |
| `tools\build_manifest.py` | 扫 `tasks\*.md`，过滤出 hard 非国际对比，生成 `manifest.json`，拷题面与金标 | 重建清单时 |
| `tools\report_tasks.py` | 生成 `reports\task-list.md`（61 题名单 + 金标类型分布） | 交接/核对 |
| `tools\run_dsh.py` | **主运行器**：建工作区 → 调 headless → 收 final → 写 answer.txt + run.json（**不判分**） | 跑题 |
| `tools\make_transcript.py` | 把 `logs\*.jsonl` 渲染成 `log\<id>.md` 与 `report\<id>.md` | 跑完自动调用，也可单独跑 |
| `tools\summarize.py` | 汇总成 `reports\summary.md` + `summary.csv` | 每轮结束 |
| `tools\grade_official.py` | **判分器**：复刻官方 `_build_judge_prompt`，给 `answer.txt` 打分，写 `official_score.json` |
| `tools\report_final.py` | 从 `official_score.json` + `run.json` 生成 `reports\RESULTS.md`（**全部数字与结论由数据生成，无手写段落**） | 交付时 |
| `tools\list_rerun.py` | 筛出"空答案 / 开场白 / 超时"的题，写 `state\rerun.json` | 额度中断后 |
| `tools\clear_rerun.py` | 删掉被筛出的脏结果，让 `--resume` 重跑 | 配合上一个 |
| `tools\probe_*.py` | 端点/模型可用性与 tool calling 探测 | 换端点前 |

### 3.3 标准流程

**第 0 步：体检（每次开工必做）**

```powershell
# 1) LFS 实体是否在位（不该再有 133 字节的指针）
python -c "import os;b=r'D:\DSH\final_task_find_problem\case7\bench\DataClaw-main\assets\database';print([f for r,_,fs in os.walk(b) for f in fs if os.path.getsize(os.path.join(r,f))<400])"

# 2) 工作区 ACL 是否可继承（应看到 JRTAT\jrtat:(I)(OI)(CI)(F)）
icacls 'D:\DSH\final_task_find_problem\case7\tmp'

# 3) 清单是否为 61 题
python -c "import json;m=json.load(open(r'D:\DSH\final_task_find_problem\case7\bench\tasks\manifest.json',encoding='utf-8'));print(m['task_count'])"
```

**第 1 步：冒烟 1 题（不是走过场，必须验证 python 跑通）**

```powershell
$env:ARK_PLAN_API_KEY='<key>'
python bench\tools\run_dsh.py --task task_013_comprehensive_decision_hard_hard007 --patch ark.patch.yml --timeout 1200 `
```

冒烟会写 `output\<task_id>\run.json` 和 `answer.txt`，而 `--resume` 会把有 `run.json` 的题当成“已完成”跳过。冒烟之后要么接着判分（`grade_official.py --task <id>`），要么删掉 `bench\output\<task_id>` 再全量跑。

跑完立刻看三处：

```powershell
# 必须有 final 事件、答案非空
Get-Content bench\logs\<task_id>.jsonl | Select-String '"type":"final"'
# 不能出现 grantWrite / SetNamedSecurityInfoW
Select-String -Path bench\logs\<task_id>.jsonl -Pattern 'grantWrite|SetNamedSecurityInfoW'
# 必须真的跑过 shell（不是只靠 read/grep 手算）：应有 pwsh 工具的成功结果
Select-String -Path bench\logs\<task_id>.jsonl -Pattern '"type": *"tool_result"' | Select-Object -First 5
```

出现 `grantWrite` 就**停下来修环境**，不要继续跑（第 5 节坑 #2）。`pwsh` 调用为 0 次或全部失败，说明 shell 没通，答案再对也不能用（上一轮就是这么废掉 26 题的）。

2026-12-10 的冒烟基线（可当参照）：task_013 用时 341 秒，工具调用 35 次（pwsh×33 + glob×2）全部成功，0 次 `grantWrite`，答案 `0.59` 命中金标，`run.json` 判定路径 `json`。

**第 2 步：全量 61 题**

```powershell
python bench\tools\run_dsh.py --patch ark.patch.yml --parallel 3 --timeout 1200 --resume `
```

- `--resume` 跳过已有 `run.json` 的题；
- 跑完自动刷新 `bench\log` 与 `bench\report`；
- 中断后重新执行同一条命令即可续跑。

**第 3 步：汇总与复核**

```powershell
python bench\tools\summarize.py     # reports\summary.md + summary.csv
python bench\tools\report_final.py  # reports\RESULTS.md
```

人工抽检 5–8 题，翻 `bench\log\<id>.md` 看它到底读没读对表、算没算对，再看 `report\<id>.md` 的答案对照。

### 3.4 并行度、超时、耗时

| 项 | 建议值 | 说明 |
|---|---|---|
| 并行 | **3**（最多 4） | D 盘是 USB 外接机械盘，88 MB/s 上限；3 路同时拷 19 个文件已经吃满 IO |
| 单题超时 | 1200 秒 | 官方 `timeout_seconds` 就是 1200；实测 hard 题 100–1200 秒，超时即判 0 |
| 预计时长 | 61 题 ÷ 3 路 × 平均 300–500 秒 ≈ **2–3 小时** | 首轮实测平均 320 秒 |

### 3.5 log / report 规范（本轮的明确要求）

每道题必须留下两份人读材料：

- `bench\log\<task_id>.md`：题目原文 + 逐轮思考/工具调用/工具结果 + 最终答案，**原样保留，不许只留结论**；
- `bench\report\<task_id>.md`：一页纸总结——步数、工具分布、触及的数据文件、答案 vs 金标、判定路径、判词、环境报错。

两份文件由 `make_transcript.py` 从 `logs\<id>.jsonl` 自动生成，`run_dsh.py` 跑完会自动调用。**不要手写**，否则格式会飘。

---

## 4. 配置项

### 4.1 模型

作答模型固定 **`deepseek-v4.1-flash-1017`**（与 OpenCode 侧 canonical id 对齐）。三家端点都验证过支持 tool calling：

| 端点 | base_url | 环境变量 | 额度特征 |
|---|---|---|---|
| 千问 TokenPlan | `https://token-plan.maas.qianwenaiapi.com/compatible-mode/v1` | `QWEN_TOKENPLAN_API_KEY` | 套餐制；2026-12-10 新 key 实测普通/tool calling/流式全通 |
| 方舟 Agent Plan | `https://ark.cn-beijing.volces.com/api/plan/v3` | `ARK_PLAN_API_KEY` | **5 小时滚动窗口**，按窗口算 |
| OpenCode Go | `https://opencode.ai/inference/go/openai/v1` | `OPENCODE_API_KEY` | 月度额度，需 `x-opencode-session` 头 |

切换只需换 patch 与 key，不改代码。

### 4.2 判分：只走官方口径

**`run_dsh.py` 不再判分**，它只负责把 `answer.txt` 跑出来。判分由独立脚本 `grade_official.py` 完成，而且不发明任何标准——它把 `dataclaw/utils/grading.py` 的判分链路原样搬过来：

| 环节 | 官方 | 本项目 |
|---|---|---|
| 题面分节 | `TaskLoader._parse_sections` | 逐字复制 |
| 评分要点 | `_extract_grading_criteria`（`- [ ]` 清单） | 逐字复制 |
| 提示词 | `_build_judge_prompt(task, expected, answer, rubric)` | 逐字复制 |
| 输出 | `{"scores":…,"total":…,"notes":…}`，取 `total` | 同 |
| 重试 | 5 次，格式失败追加纠正后缀 | 同 |
| 超时 | 180 秒 | 同 |

唯一差别是执行位置：官方在容器里 `openclaw agents add judge`，这里宿主直接发 HTTP。

- **被评对象**：`output/<id>/answer.txt`，即 DSH 的 final 消息，与官方 `_final_assistant_text()` 取的是同一条。
- **judge 模型**：本仓库用 `deepseek/deepseek-v4.1-flash`（Command Code Provider API，`COMMANDCODE_API_KEY`）。官方默认写的是 `openrouter/anthropic/claude-opus-4.5`，论文用的是 GLM-5；换模型只影响判分严格度的细微差异，提示词与流程不变。
- **成本参考**：61 题 = 61 次调用，输入 34,697 token、输出 14,462 token。
- **动手前先报型号、用量、单价**，得到同意再跑。

```powershell
$env:COMMANDCODE_API_KEY='<key>'
python bench\tools\grade_official.py --parallel 3
```

输出 `output/<id>/official_score.json`：`score`（即 `total`）、`scores`、`notes`（判词）、`judge_model`、`usage`。

### 4.3 profile patch 做了什么

`bench\patch\ark.patch.yml`（千问版同构）：

- 模型路由：自定义 provider + `api: openai-completions` + `compat.thinkingFormat: deepseek`（这两家的推理文本都在 `reasoning_content`）；
- 人设：数据执行器，只允许 `./database/`，禁网络，要求 pandas、一次脚本算完、最终消息只给答案；
- **禁用的工具行**：`web / tool-web / web-search-deepseek / web-deepseek-api / web-fetch-http`、`user-questions`、`jobs / tool-jobs`、`subagent / subagent-spawn-in-process / subagent-fork-in-process / tool-subagent*`、`workflow-ptc / tool-workflow`、`tool-todo`、`tool-goal`、`tool-skill`。

保留：`tool-pwsh`（Windows 下的 shell）、`tool-fs`、`tool-fs-search`、`compaction-basic`。

为什么禁：实测不禁的话模型会把题派给子代理，130 次调用全耗在 `list_agents / job_output` 上，900 秒跑不完一道题。

### 4.4 沙箱权限与 ACL（最重要的一条）

- 每题的工作区 `tmp\<task_id>` 就是沙箱的 `workspaceRoot`，默认 `workspace-write`，**不需要也不应该给 full access**（full 会放开读全盘，gold 就在旁边）。
- Windows 上沙箱要给工作区**加 ACE**，需要目录带 `WRITE_DAC` + `WRITE_OWNER`。缺任何一个，**每一次 shell 调用都会失败**：

  ```
  Error: SetNamedSecurityInfoW failed (Win32 5): grantWrite(<工作区>)
  ```

- 修复（两条都要）：

  ```powershell
  # 1) 让父目录的完全控制可继承
  icacls 'D:\DSH\final_task_find_problem\case7' /grant 'JRTAT\jrtat:(OI)(CI)F'
  icacls 'D:\DSH\final_task_find_problem\case7\tmp' /grant 'JRTAT\jrtat:(OI)(CI)F'
  # 2) run_dsh.py 每题建目录后再补一次（已内置，见 prepare_workspace）
  ```

  验证：新建一个目录后 `icacls <新目录>` 应出现 `JRTAT\jrtat:(I)(OI)(CI)(F)`。

- 诊断工具：`diagnose-windows-sandbox-acl` skill 里有一键修复脚本，能连带祖先目录一起修。

- **外层会话必须是 danger-full-access**：`run_dsh.py` 启动的 DSH CLI 每次都要重写 `C:\Users\jrtat\.dsh\profiles\headless\cordis.yml`；会话若是 workspace-write，工作区外写入直接 `EPERM`，CLI 起不来，单题 8 秒就返回空答案（2026-12-10 实测）。注意这与题目沙箱是两层：题目沙箱始终是每题 `tmp\<task_id>` 的 workspace-write，外层 full access 不会让模型读到 gold。

### 4.5 Docker

本轮**没有用 Docker**。官方 `dataclaw_ubuntu_v0.1.0.tar`（1.12 GiB）只是给 OpenClaw 容器用的，改用宿主直跑后不需要。

若哪天真要起容器：当前会话文件策略是 `danger-full-access`，沙箱下的 `docker` 命令会因为 `npipe:////./pipe/dockerDesktopLinuxEngine` 无权限而失败；要执行 docker 必须让会话处在 full access（本机已具备）。

### 4.6 数据污染防护

- 金标在 HF/GitHub 公开，OpenViking 记忆里也有（`viking://user/jrtat/memories/entities/评测基准/dataclawbench.md` 里连 task_071 的答案都写着）。所以：
  - patch 里必须禁 web；
  - headless 不挂 OpenViking，天然没有记忆注入；
  - `bench\gold` 放在工作区之外，题面只允许 `./database/`；
  - 跑完抽查 `log\<id>.md`，看有没有越界读。

---

## 5. 踩过的坑（按损失排序）

| # | 现象 | 根因 | 怎么避免 |
|---|---|---|---|
| 1 | 15+ 题答 "No relevant data found" | codeload tarball 不含 LFS 实体，9 个企业 CSV 是 133 字节指针 | 开工先跑 `fetch_lfs.py`，再校验文件 <400 字节的为 0 |
| 2 | 26 题全部"完成"但一道都没跑过 python | 新建的 `tmp\<task_id>` 缺 `WRITE_OWNER`，沙箱 `grantWrite` 失败，**shell 从第一次调用就坏** | 第 3.3 节第 0/1 步体检；看到 `grantWrite` 立刻停 |
| 3 | 跑一半大量 20–40 秒的空答案 | 端点额度耗尽（OpenCode 月度 / 千问套餐 / 方舟 5 小时窗口）都是 429，快速失败 | 每次启动前确认额度；`list_rerun.py` 筛脏数据、`clear_rerun.py` 清、`--resume` 续跑 |
| 4 | 3 题跑了 2360 秒还杀不掉 | `subprocess.run(timeout)` 只杀 node 父进程，pwsh/python 子进程还攥着管道 | 已改成 `Popen` + `taskkill /F /T`（杀整棵进程树） |
| 5 | 单题 900 秒超时、130 次调用 | 模型把任务派给子代理 | patch 里禁 subagent/jobs/workflow |
| 6 | `progress.json` 里 61 条有 36 条空答案 | 每次 run 结束追加合并，中断时留下脏记录 | 只从 `run.json` 重建（`summarize` 思路），别信任历史累计 |
| 7 | 成绩被污染还差点交出去 | 切模型时没清旧 output | 换模型/换数据/换 patch，**先清空 output+logs+state 再跑** |
| 8 | 一次判分调用用了贵模型没报备 | 判分器默认值里写死了贵模型 | 判分已从 run 脚本剥离成独立的 `grade_official.py`，跑之前必须显式给模型；动手前先报型号/用量/单价 |
| 9 | tmp 目录涨到 14.5 GB | 每题拷 19 个文件（含 20MB 级 CSV） | 跑完 `Remove-Item tmp\* -Recurse -Force` |
| 10 | 模型版本对不齐 | 千问同时有 `deepseek-v4.1-flash` 与 `-1017`，方舟返回 `deepseek-v4-1-flash-261017` | 统一锁 `deepseek-v4.1-flash-1017`，别用无后缀的 |
| 11 | 跑完 61 题生成的 RESULTS.md 里仍写着"26 题 / 未跑 35 题" | `report_final.py` 把结论和未跑原因写死成模板，只有数字是变量 | 2026-12-08 已改成全量从 `official_score.json` 生成；`score.json` + `run-meta.json` 生成；以后再改报告只改这个脚本 |
| 12 | `bench\log`、`bench\report` 一直是空的，`run_dsh.py` 还打印"transcripts refreshed" | `make_transcript.py --all` 用 `p.name`（带 `.jsonl` 后缀）当题号，查 `logs\<id>.jsonl` 时变成 `<id>.jsonl.jsonl`，全部跳过；`run_dsh.py` 又没检查返回码 | 2026-12-10 改成 `p.stem` 并检查返回码。若发现两份人读材料缺失，先单独跑 `make_transcript.py --all` 看输出 |

---

## 6. 当前状态

（2026-12-12 00:20 更新，**61 题全量跑完 + 官方口径判分完成**）

- 结果：**61/61 完成，官方判分 Acc 48.1%**（29 道满分 + `task_378` 部分分 0.33）。分类别：comprehensive_decision 9/19（47.4%）、hypothesis_verification 3/15（20.0%）、industry_planning 9/14（64.3%）、risk_assessment 8/13（61.5%）。
- 判分：**官方口径**，`grade_official.py` 逐字复刻 `_build_judge_prompt`，judge 模型 `deepseek/deepseek-v4.1-flash`，61 次调用共 34,697 输入 / 14,462 输出 token。旧的自写判分器（确定性比对 + `glm-5.3` 兜底）**已整体删除**，连同它产出的 `score.json`。
- 产物：`bench\output\<id>\official_score.json` 61 份（+ `run.json` 61 份）、`bench\logs` 61 组、`bench\log` 61 份、`bench\report` 61 份、`reports\summary.md` + `summary.csv` + `RESULTS.md`（全部由脚本生成）。
- 质量：`grantWrite` 0 次；超时 0；空答案 0；`pwsh` 真实执行（每题 16–71 次工具调用，平均 41）。机械失败 2 次，已重跑：task_384、task_411 被端点内容过滤 `PI_AI_ERROR` 杀掉，重跑后都给出正常答案（都算错，但不再是空答案/开场白）。
- 判分（旧口径，已被 2026-12-11 的官方判分取代）：7 道走 judge（`glm-5.3`），4 对 2 错 1 失败（task_019 的 judge 返回只有 `{"`，解析不了；该题答案 `166.33` 缺金标要求的 `"Large"` 标签，判 0 不算冤）。
- 环境（2026-12-10 复检）：Node **v26.14.0**（C:\JRTAT\Environment\Nodejs），CLI 0.2.3-alpha.4 正常；Python 3.14.6 + pandas 3.0.3 / requests 2.34.2 / pyyaml 6.0.3；ACL 继承正常。
- 额度：千问 TokenPlan 新 key 跑满 61 题 + 2 次冒烟 + 2 次重跑，**没有出现 429**。
- 清理：`tmp\` 61 个题目录（14.2 GB）已删；`bench\acl-repair\` 与 `bench\patch\probe.patch.yml` 保留。
- 数据：仓库 + LFS 实体 + 61 题清单 + 61 份金标均在位（<400 字节文件 0 个）。
- 脚本：`run_dsh.py`（多端点、续跑、进程树超时、ACL 兜底、run-meta、judge 宽松解析）、`make_transcript.py`、`summarize.py`、`report_final.py`（数据驱动）。

---

## 7. 新会话开工清单

0. 先问用户第 8 节那几项（端点、key、judge、工作区路径是否还是原样、额度）。
1. 读本文，确认工作区路径与目标（61 道离线 hard）。
2. 跑第 3.3 节的"第 0 步体检"三项，任意一项不过先修。
3. 清空上一轮的产物——**2026-12-08 已执行过一次**，若本次还没跑过可以跳到第 4 步：

   ```powershell
   Remove-Item bench\output\*, bench\logs\*, bench\log\*, bench\report\* -Recurse -Force -ErrorAction SilentlyContinue
   Remove-Item bench\state\progress.json, bench\state\rerun.json, bench\state\run-meta.json -Force -ErrorAction SilentlyContinue
   ```

   换模型、换 patch、换数据后必须重做这一步（坑 #7）。

4. 确认额度可用（先 `probe_ark.py` 或 `probe_iceman.py` 打一发最小请求）。
5. 冒烟 1 题，**确认 `logs\<id>.jsonl` 里没有 `grantWrite`、有 `final`、答案非空，且答案来自 python 脚本而不是纯手算**。
6. `--parallel 3 --timeout 1200 --resume` 全量作答，然后把判分单独跑一遍：`grade_official.py --parallel 3`。
7. 跑完 `summarize.py` + `report_final.py`，抽检 5–8 题的 `log`/`report`。
8. 交付：`reports\RESULTS.md`（数据生成，含完成度、分类别 Acc、失败清单、限制）+ `bench\log`、`bench\report` 全量。

**验收标准**：61 份 `official_score.json`（+ 61 份 `run.json`）；`grantWrite` 出现次数为 0；每道题都有 `log` 与 `report`；`RESULTS.md` 的数字与 `official_score.json` 对得上；抽检判分与人工一致。

---

## 8. 开跑前需要用户提供的信息

每次开跑前把下面几项问清楚，缺一项就别启动：

| # | 要问的 | 为什么 |
|---|---|---|
| 1 | 用哪个端点（方舟 / 千问 / OpenCode），对应的 key 注入到哪个环境变量 | `run_dsh.py` 只认 `QWEN_TOKENPLAN_API_KEY` / `ARK_PLAN_API_KEY` / `OPENCODE_API_KEY`，开跑前会检查 |
| 2 | judge 用不用、用哪个模型、哪个 key | 不开会把判不出的题记 0；用错模型会多花钱 |
| 3 | 额度：套餐余量 / 5 小时窗口何时重置 | 上一轮就是跑到一半 429，26 题卡死 |
| 4 | 工作区路径是否还是 `D:\DSH\final_task_find_problem\case7`；D 盘是否还是那块 USB 盘 | 换盘/换机后 manifest 里的绝对路径会失效（见 §2 的 `database_dir`） |
| 5 | 环境有没有变：DSH 版本、CLI 路径、`.dsh\profiles\headless` 是否还在 | CLI 路径写死在 `run_dsh.py` 顶部 |
| 6 | 这次跑全量 61 题还是先跑子集；并行度是否仍为 3 | 会影响耗时（2–3 小时）与中断风险 |
| 7 | 跑的过程中能否不关机 / 不休眠 | 每次调用都是外接机械盘上的 19 个文件，中断只会留下可 `--resume` 的半成品 |

不需要用户提供：题面、金标、数据本体（都在 `bench\` 下）。key 可以是环境里已有的，也可以临时发过来、由当次进程注入（不写进任何文件）；用完按用户习惯作废。
