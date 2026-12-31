# SMMBench（跨来源多模态记忆）

> 这个基准的难点不在「找到证据」，而在「把散在 3 个不同来源里的证据拼起来，还要顶住混在里面的过时证据」——
> 每题平均要 2.82 个来源、4.54 条证据，证据间隔平均 45 轮。
> 我们实测：能全库检索的 agent 拿到 0.892，而论文里把证据直接喂给模型（Golden Evidence）只有 0.747。

目录：

```
case10/
├── SMMBench-main/            # 官方仓库：评测 harness + 数据（数据集 1.28 GB 不入库，见 §1）
│   ├── evaluation/           # 评测入口、14 个 baseline agent、逐题判分
│   └── Dataset/              # Samples（61 cluster 的题+语料）+ Images（2,838 张图）
├── sample_plan.py            # 分层抽样，生成 runs/sample_*.json
├── manifests/                # 抽样清单 sample_pc20/pc50/pc100/full.json（每类 20/50/100/全量）
├── prep_cluster.py           # 建单题工作区（拷 sources/images，写 questions/*.md）
├── rebuild_workspaces.py     # 重建全部 61 个工作区 + 泄漏自检
├── run_dsh.py                # 逐题跑 DSH headless（--jobs/--retries/--skip-done/--patch）
├── cc.patch.yml              # 把 DSH profile 切到 Command Code GOAT 网关
├── vlm_ask.py                # 单图问答 CLI，给 agent 当「眼睛」
├── score.py / fc_eval.py     # 判分（MC 走官方 check_answer_match；Function_Call 逐字复刻官方）
├── stats.py                  # 逐题判分 + 分题型汇总
├── build_traces.py           # 会话记录 → logs/<qid>.json + reports/<qid>.md
├── gen_results.py            # 生成 analysis/RESULTS.md
├── stop_sessions.py          # 只杀本 case 的 headless 会话（别按进程名杀，见 §5）
├── fix_acl.py                # 给工作区补 WRITE_DAC/WRITE_OWNER（Windows 沙箱必需）
├── logs/                     # 逐轮原始记录：<qid>.json + <cluster>/<qid>.jsonl
├── reports/                  # 逐轮可读报告（Markdown，一题一份）
├── analysis/                 # RESULTS.md / FAILURES.md
└── results/                  # 运行汇总：dsh_M_cc.json（逐题结果）/ M_clean_stats.json（判分明细）
```

## 1. `SMMBench-main/` —— 基准本体

[SMMBench](https://github.com/FatCatCHC/SMMBench) 是 *A Benchmark for Source-Distributed Multimodal
Agent Memory*（arXiv 2605.15710，SJTU + OPPO，论文 CC BY 4.0；代码仓库**没有 LICENSE 文件**，
HF 数据集 `HuacanChai/SMMBench` 标 MIT）。

| 项 | 值 |
|---|---:|
| 题目 | 1,877 道 |
| cluster（一套多源环境） | 61 个，每 cluster 11–97 题（中位 24） |
| 来源 | 264 个（183 群聊 + 81 私聊），平均每个来源 831 轮、15 张图 |
| 每题平均 | 2.82 个来源 / 4.54 条证据（2.31 文本 + 0.95 图 + 1.24 文档） |
| 图片 | 1,752 次引用 / 1,101 张不重复（全库 2,838 张） |

五种题型 + 一个 `Other`：

| 类型 | 题数 | 考什么 |
|---|---:|---|
| `Single_Hop_QA` | 572 | 从多来源取一条证据、一步推理 |
| `Multi_Hop_QA` | 144 | 多条证据跨来源组合、多步推理 |
| `Conflict_Resolution_QA` | 371 | 环境里有旧/错证据，要识别更新的那条覆盖它 |
| `Preference_QA` | 581 | 从多来源隐式线索推断用户偏好 |
| `Function_Call` | 108 | 学工作流、记住多模态参数，产出精确工具调用 |
| `Other` | 101 | 多选题，但不参与论文的 5 类平均 |

题目结构：每 cluster 一份 `QA_sample.json`（`question` / `answer` / `multi_choice_QA` /
`evidence` / `mis_*` / `evidence_assignment`），语料是同目录的 `group_chat_*.json` 与
`user_assistant_conversation_*.json`；每个 turn 带 `timestamp` / `sender_name` / `content_type`，
`content_type = image` 的 turn 还带 `image_path` 与 `caption`（3947/3957 张图有 caption）。

**数据集不入库**（1.28 GB）。复现时取：

```powershell
$env:HTTPS_PROXY="http://127.0.0.1:7897"
python _dl_repo.py            # codeload 拉 1.06 GB tarball
python _extract.py --all-images   # 定向解包 Samples + evaluation + 2,838 张图（约 4 分钟）
```

## 2. 运行方法

### 2.1 环境

- 模型：`deepseek/deepseek-v4.1-flash`，走 **Command Code GOAT** 网关
  （`https://api.commandcode.ai/provider/v1`，OpenAI 兼容），`cc.patch.yml` 就是切换用的 profile 覆盖层。
- DSH：`C:\JRTAT\Application\DSH\deepseek-harness`，`--profile headless`。
- `DSH_HOME` 必须放在工作区内（`case10/dsh_home`）：CLI 启动会重写
  `profiles/<name>/cordis.yml`，沙箱里写 `~/.dsh` 会直接 EPERM。

### 2.2 建工作区

```powershell
python rebuild_workspaces.py        # 重建 61 个工作区，末尾自带泄漏自检（应为 files_with_gold=0）
python prep_cluster.py --cluster cluster_61   # 或只建一个
```

每个工作区给 agent 的是：`sources/*.json`（原始语料）、`images/`（该 cluster 引用到的图）、
`questions/<qid>.md`（题面+选项）、`tools/vlm_ask.py`。**工作区里不含任何答案**——
`prep_cluster.py` 只写 qid/分类/选项数，gold 由 `run_dsh.py` 在判分时从数据集读。

### 2.3 跑

```powershell
python run_dsh.py --manifest manifests/sample_pc50.json --jobs 8 --timeout 1500 `
    --patch cc.patch.yml --skip-done --out runs/dsh_M_cc.json
```

- `--jobs 8`：8 个并发 headless 会话；`--skip-done` 让中断后重发同一条命令即可续跑；
- 每题的结果先追加到 `runs/<out>.partial.jsonl`，再在收尾时汇总成 `<out>.json`（`runs/` 是本地运行目录，不入库）；
- `--fc`：Function_Call 题改走「输出 JSON 调用计划」协议（默认按题型自动切换）。

### 2.4 判分与轨迹

```powershell
python stats.py --manifest manifests/sample_pc50.json --run results/dsh_M_cc.json --out results/M_clean_stats.json
python build_traces.py --manifest manifests/sample_pc50.json   # 生成 logs/<qid>.json 与 reports/<qid>.md
python gen_results.py                                      # 生成 analysis/RESULTS.md
```

判分口径：多选题用官方 `check_answer_match_multiple_choice`；Function_Call 用官方
`evaluate_function_call_response`（`fc_eval.py` 里是逐字复制的实现，不依赖装不上的 openai/pandas）。

## 3. 运行结果

模型 `deepseek/deepseek-v4.1-flash`（Command Code GOAT），8 并发，M 档 **300 题**（每类 50），
墙钟 **3.7 小时**（14:17–17:57），单题中位 277 s、工具调用中位 33 次，
token input 19.6 M / output 5.5 M。

| 口径 | 分数 |
|---|---:|
| **论文口径（5 类不加权平均）** | **0.8920** |
| micro（含 `Other`） | 256/300 = 0.8533 |

| 题型 | n | 对 | acc | 中位秒 | 工具中位 |
|---|---:|---:|---:|---:|---:|
| Single_Hop_QA | 50 | 42 | 0.840 | 220 | 27 |
| Multi_Hop_QA | 50 | 42 | 0.840 | 263 | 23 |
| Conflict_Resolution_QA | 50 | 45 | 0.900 | 259 | 33 |
| Preference_QA | 50 | 50 | 1.000 | 239 | 33 |
| Function_Call | 50 | 44 | 0.880 | 241 | 36 |
| Other | 50 | 33 | 0.660 | 527 | 41 |

3 题撞 1,500 s 上限未作答（`cluster_25_011` / `cluster_53_010` / `cluster_47_012`），按错误计。

### 3.1 这个分数怎么读（重要）

**不能与论文主表横比。** 论文跑的是「按时间序喂语料 → 建记忆/检索 → 取回证据 → 单次 VLM 作答」，
最强基线 HMRAG 0.4933（Text+Caption），Golden Evidence 上界 0.7473。本实验是 **agentic search**：
agent 能对整份来源反复 grep/python、按需调 VLM 看图、自行组织证据链。

值得记的一条是：**0.8920 已经超过论文的 Golden Evidence 上界 0.7473** —— 让 agent 自己去翻，
比把证据直接喂给模型更有效。

### 3.2 失败的 44 题

| 类型 | 题数 | 表现 |
|---|---:|---|
| 物种/图像细粒度识别错 | 17（Other 主力） | 把大戟属认错品种、蝶类判错分布区，开花期/分布区跟着错 |
| 多跳证据没凑齐 | 8 | 只找到一跳，按常识补了另一跳，没去读第二张图 |
| 冲突消解选错边 | 5 | 采信了旧条目——旧的措辞更像百科口径，反而更可信 |
| Function_Call 参数错 | 6 | parkCode / 地名写错（官方判分容忍多预测，所以不是「多写」） |
| 超时 | 3 | 其中 `cluster_25_011` 跑了 85 步 97 次工具调用仍未收敛 |

置信度自评有区分度但会误报：`high` 准确率 0.888、`medium` 0.583，但**有 25 题「高置信度答错」**，
几乎全是模式一——**图认错了不会让人起疑**。

详见 [`analysis/RESULTS.md`](analysis/RESULTS.md) 与 [`analysis/FAILURES.md`](analysis/FAILURES.md)。

### 3.3 两次作废的批次（本地留档，`runs/_INVALID_*`，不入库）

| 批次 | 结果 | 作废原因 |
|---|---|---|
| 千问 Token Plan | 199/300 题 429 | 网关额度耗尽，只剩约 100 题真跑 |
| Command Code 首轮 | 96.4% | **工作区泄漏 gold**：`questions/<qid>.json` 里带答案，190/238 条轨迹读过 |

现行结果出自重建工作区后的第三个批次：泄漏自检 `files_with_gold=0`，
Function_Call 的函数名与参数在语料中逐字命中数为 0。

## 4. 逐轮轨迹

- `logs/<qid>.json` —— 规范化轨迹：逐轮 `user` / `assistant`（reasoning + tool-call 参数）/ `tool` 结果**全文**，
  另含每题的选择、gold、耗时、工具数、token。
- `logs/<cluster>/<qid>.jsonl` —— DSH 原始事件流（`tool_call` / `tool_result` / `thinking`）。
- `reports/<qid>.md` —— 人读版，case3 体例：元信息表 → 题目与选项（gold 打勾）→ 最终作答 →
  逐轮过程（长文本折叠，单条工具输出超过 4,000 字符截断并标注「完整见 logs」）。

## 5. 已知问题

| 问题 | 影响 | 现状 |
|---|---|---|
| Windows 沙箱 ACL | 每个工作区缺 `WRITE_DAC/WRITE_OWNER` → `windows-acl workspace grant failed`，工具调用全废但 agent 仍会「手算」作答 | `fix_acl.py` 给 61 个工作区补当前用户完全控制；`rebuild_workspaces.py` 后需重跑一次 |
| **不要按进程名杀 node** | DSH web 宿主自己也是 node（`node … bin.ts web`），`Get-Process node \| Stop-Process` 会把 GUI 一起杀掉，pnpm 报 `[ELIFECYCLE] exit code 4294967295` | 用 `stop_sessions.py`（只杀命令行含 `headless` 且在本 case 的会话） |
| `c.tools.view is not a function` | `dsh-skill-mcp-panel@2.4.0` 的 tool-filter 与 DSH 0.2.3-alpha.4 不匹配，插件自己 catch 后降级为「不限制工具」 | 仅是启动告警，不影响运行 |
| `tiktoken.encoding_for_model` 不认识 qwen 系名字 | 官方 `long_context_vlm` 在 `__init__` 就 KeyError | 本 case 不用官方 agent，见 `benchmark_survey.md` §6 的修补点 |
| 同一 cluster 的题共享语料 | 题与题之间不独立 | 抽样已按 cluster 摊开，报告里乘 √DEFF 读区间 |
| 单轮方差大 | 同一批题跑出过 2/5、4/5、5/5 | 论文跑 3 次取均值；本档 1 次，只报单点 |

## 6. 本地保留、不入库的东西

| 排除项 | 体积 | 原因 |
|---|---:|---|
| `SMMBench-main/Dataset/` | 1.28 GB | 数据集下载物（§1 有一行命令） |
| `work/` | 3.0 GB | 61 个工作区，每题语料与图片的副本，跑完即弃 |
| `dsh_home/` | 261 MB | DSH profile、会话持久化、凭据副本 |
| `_secrets/` | — | 密钥 |
| `logs/_pilot/`、`runs/_INVALID_*`、`runs/*.partial.jsonl`、`_acl_recovery/` | 小 | 早期 pilot 与作废批次、ACL 回滚脚本 |
