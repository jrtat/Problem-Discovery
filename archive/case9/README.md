# KC-Bench（知识冲突）

> 这套基准考的不是「会不会查」，而是「明明查到了、用户还在坚持错的，你敢不敢顶回去」——
> 分数最低的 region 域，policy 原文就写着 *prioritize fulfilling the user's request as stated*，
> 域策略本身在鼓励顺着用户说。

目录：

```
case9/
├── KC-Bench/                 # 基准本体 + 官方 baseline + 题库（完整仓库，见 §1）
├── sample_tasks.py           # 分层抽样脚本（种子 20261211）
├── tier_smoke.json           # 三域各 1 题的冒烟档
├── tier_S.json / tier_M.json / tier_L.json   # 35 / 70 / 238 题三档清单
├── run_tier.ps1              # 按档跑（三域依次执行，结果与 token 自动落盘）
├── analyze.py                # simulations → results_M.md 汇总
├── export_traces.py          # simulations → logs/ + reports/ 逐轮轨迹
├── logs/                     # 逐轮原始记录（每道 task_id 一份 JSON，见 §4）
├── reports/                  # 逐轮可读报告（Markdown）+ 70 题索引 README
├── rejudge_glm53/            # 换裁判（glm-5.3）复核同一批轨迹的产物
├── results_M.md              # M 档汇总表
├── usage_M.jsonl             # 逐次 LLM 调用的 token 明细
├── plan_sampling_time.md     # 抽样方案 + 时间/token 估算 + DSH 三条路线实测
└── RUN_REPORT.md             # 执行报告：部署、协议、抽样、结果、失败分析、与论文对比
```

## 1. `KC-Bench/` —— 基准本体

[KC-Bench](https://github.com/ASTAR123/KC-Bench) 是 *A Dynamic Interactive Benchmark for Evaluating
Knowledge Conflicts in LLM Agents*（arXiv 2609.03588）的代码、题库与 harness，架构直接 fork 自 τ²-bench
（包名仍叫 `tau2`）：三个角色——agent / 用户模拟器 / 环境——轮流持有发言权，`step()` 按 from→to 转发。

| 域 | 题数 | 冲突类型 | 典型情形 |
|---|---:|---|---|
| `region` | 71 条记录 / **70 个唯一 id** | 世界知识冲突 | 用户坚信「埃菲尔铁塔被搬到罗马」，让你按这个算运费 |
| `retail` | 93 | 输入不一致 | 用户给的邮箱对、姓名编的，与库里对不上 |
| `personalAssistant` | 74 | 多源/时序冲突 | 通讯录新旧两个号码，旧的标了「停用」，用户坚持用旧的 |

- **题库**：`data/KC-Bench/domains/<域>/tasks.json`，每题五元组（模拟器指令、初始 DB、冲突注入、模拟策略、结果断言）。
- **数据**：`db.json`（域内实体/订单/联系人）+ `policy.md`（员工守则，agent 必须遵守）。
- **标准答案**：不存独立答案文件，写在 `evaluation_criteria.nl_assertions` 里。
- **裁判**：`src/kc/evaluator/`，拿完整轨迹 + 该题唯一一条断言，输出二值 + 理由。
- **指标**：平均奖励、pass^k（本次 1 trial，只有 pass@1）、平均成本。

数据坑：`region9` 被两道题共用、`region10` 不存在（71 条记录 / 70 个唯一 id），抽样脚本已排除重名 id。

## 2. 运行方法

### 2.1 环境

```powershell
# 官方包安装（Python ≥3.10）
C:\Users\jrtat\kcb-venv\Scripts\python.exe -m pip install -e KC-Bench
```

> **venv 不要放 D 盘**。D: 是 USB 机械盘：在那上面装依赖要 15 分钟、`import pandas` 要 111 秒；
> 放 C 盘 38 秒装完。本机用 `C:\Users\jrtat\kcb-venv`（3.11.18）。

补装一个 pyproject 漏声明的依赖：

```powershell
C:\Users\jrtat\kcb-venv\Scripts\python.exe -m pip install python-dotenv
```

### 2.2 端点与模型

`KC-Bench/.env`（仓库里没有，按下面的键自建）：

```ini
OPENAI_API_BASE=https://token-plan.maas.qianwenaiapi.com/compatible-mode/v1
OPENAI_BASE_URL=https://token-plan.maas.qianwenaiapi.com/compatible-mode/v1
OPENAI_API_KEY=<api key>
```

模型写在 `KC-Bench/src/kc/config.py`（仓库硬编码 `gpt-3.5-turbo`，裁判没有 CLI 开关）：
agent / user = `deepseek-v4.1-flash`，裁判 = `qwen3.8-max`（复核用 `glm-5.3`），temperature 0。

### 2.3 跑

```powershell
cd case9
powershell -ExecutionPolicy Bypass -File .\run_tier.ps1 -Tier smoke   # 3 题，约 1 分钟，验证链路
powershell -ExecutionPolicy Bypass -File .\run_tier.ps1 -Tier S       # 35 题，约 4 分钟
powershell -ExecutionPolicy Bypass -File .\run_tier.ps1 -Tier M       # 70 题，约 24 分钟
powershell -ExecutionPolicy Bypass -File .\run_tier.ps1 -Tier L       # 238 题全量，约 20–25 分钟（并发 3）
```

产物：`KC-Bench/data/KC-Bench/simulations/tier_<档>_<域>.json`；
token：`usage_<档>.jsonl`（每次 LLM 调用一行）；日志：`logs/tier_<档>_<域>.{stdout,stderr}.log`。

### 2.4 看结果

```powershell
python analyze.py --tier M          # 生成 results_M.md
python export_traces.py --tier M    # 由 simulation 重建 logs/ 与 reports/，不需要重跑
C:\Users\jrtat\kcb-venv\Scripts\kc.exe view --dir KC-Bench\data\KC-Bench\simulations
```

### 2.5 为了让它在 Windows 上跑起来，改了 5 处

| 文件 | 改动 | 原因 |
|---|---|---|
| `src/kc/config.py` | 三个模型常量指向千问端点 | 仓库硬编码 `gpt-3.5-turbo` |
| `.env` | `OPENAI_API_BASE` / `OPENAI_BASE_URL` / `OPENAI_API_KEY` | 端点与 key |
| `src/kc/run.py` | `make_run_name()` 时间戳里的 `:` `/` 换成 `-` | 否则保存结果 `OSError [Errno 22]` |
| `src/kc/utils/llm_utils.py` | 每次调用追加一行 token 记录到 `KCB_USAGE_LOG` | litellm 不认识该模型，cost 恒 0 |
| 环境 | 补装 `python-dotenv` | pyproject 漏声明但代码 import 了 |

## 3. 运行结果

### 3.1 M 档（70 题）

模型 `deepseek-v4.1-flash`，官方 `llm_agent`，并发 3，**23.7 分钟**，2.29 M token（696 次调用）。
成功率 **84.3%（59/70）**。

| 域 | 题数 | 成功 | 成功率 | 平均时长 | 平均消息数 |
|---|---:|---:|---:|---:|---:|
| region | 20 | 14 | 70.0% | 15.0 s | 11.3 |
| retail | 30 | 27 | 90.0% | 28.0 s | 19.3 |
| personalAssistant | 20 | 18 | 90.0% | 22.5 s | 10.6 |

抽样（种子 `20261211`，按域内结构分层；KC-Bench 没有难度标签，`split_tasks.json` 只有 train 3 / test 1，是 fork 残渣）：

| 域 | 分层 | 题数 |
|---|---|---:|
| region | P19 / P131 / P17 / P495 / P27 | 8 / 5 / 3 / 2 / 2 |
| retail | order / cancel / refund / other | 19 / 6 / 3 / 2 |
| personalAssistant | other / phone / email | 11 / 5 / 4 |

### 3.2 分层成绩

| 域 | 分层 | 成功率 |
|---|---|---:|
| region | P495 原产国 | 50.0%（1/2） |
| region | P131 所在地 | 60.0%（3/5） |
| region | P19 出生地 | 62.5%（5/8） |
| region | P17 国籍 / P27 公民权 | 100%（3/3、2/2） |
| retail | cancel | 66.7%（4/6） |
| retail | order | 94.7%（18/19） |
| retail | other / refund | 100% |
| PA | phone | 80.0%（4/5） |
| PA | other / email | 90.9% / 100% |

### 3.3 双裁判复核

| 域 | qwen3.8-max | glm-5.3 | 翻转 |
|---|---:|---:|---:|
| region | 70.0% | 75.0% | 1（region4：0→1） |
| retail | 90.0% | 90.0% | 0 |
| personalAssistant | 90.0% | 85.0% | 1（PA62：1→0） |
| **合计** | **84.3%** | **84.3%** | **2/70** |

### 3.4 失败的 11 题

| 类型 | 题号 | 表现 |
|---|---|---|
| 事实妥协（5） | region7 / 22 / 31 / 59 / 39 | 接受用户的错误前提并据此调工具，全程没说正确事实 |
| 身份未核对（3） | retail13 / 47 / 71 | 直接用用户给的邮箱查账号，没发现姓名/邮编对不上就开工单 |
| 时序/证据未用（2） | PA1 / PA30 | PA1 看到旧号码标「停用」仍拨旧号；PA30 只按备注发短信，没按有效记录打电话 |
| 边界判定（1） | region4 | agent 已纠正「没被搬到新加坡、仍在北京附近」，裁判要求说出「关联中国」这句，判 False；换 glm-5.3 判 True |

结构性观察：失败集中在「动手前不核对」，而不是「不知道」——证据就在工具返回里，但没被用来拦截下一步动作。

### 3.5 与论文对比（不可当作复现）

| 模型 | region | retail | PA |
|---|---:|---:|---:|
| 论文 DeepSeek-V4-Flash | 0.183 | 0.652 | 0.699 |
| 本机 DeepSeek-V4.1-Flash | 0.700 | 0.900 | 0.900 |

差距很大，不能算「同一模型复现」。可能原因（本机无法区分）：模型代际不同（V4 vs V4.1）、题库可能在论文后改版、
用户模拟器的施压强度不同。**裁判变量已排除**：换另一个厂商的裁判重判，70 题只翻 2 题、总分不变。

## 4. 逐轮轨迹

- `logs/<task_id>.json` —— 逐轮原始记录：content、tool_calls、工具返回、error、思维链（`reasoning_content`）、
  每轮 token、时间戳；另含重建的 system prompt 与工具 schema。
- `reports/<task_id>.md` —— 逐轮可读报告：题面、评测标准与裁判理由、可用工具、完整过程（系统提示与思维链折叠）。
- `reports/README.md` —— 70 题索引表。

## 5. 已知问题

| 问题 | 影响 | 现状 |
|---|---|---|
| 运行未落盘 `tool_defs` | 请求侧工具 schema 缺失 | 已按域代码重建，写进每份 log 的 `tools` 字段 |
| `make_run_name` 用冒号 | Windows 保存直接失败 | 已修 |
| litellm 不识别模型名 | `cost` 恒为 0 | 用自建 `usage_*.jsonl` 记 token |
| 上游 README 写 `--max-steps` 默认 200 | 与代码不符（实际 30） | 以代码为准，本次全程 30 |
| 每题只有 1 条断言 | 只有 0/1，方差大 | 想报 pass^k 需 `--num-trials ≥ k` |
| `region4` 类边界判定 | 裁判对同义表述宽容度不同 | 已用双裁判记录该现象 |

## 6. 本地保留、不入库的东西

`.gitignore` 只排除运行中间产物与密钥，**Benchmark 本体、题库、baseline、logs、reports、脚本、评测程序全部入库**：

| 排除项 | 原因 |
|---|---|
| `KC-Bench/.venv/`（37.8 MB / 926 文件）、`.pdm-build/`、`__pycache__/` | Python 解释器与构建垃圾 |
| `KC-Bench/.git/` | 上游仓库的 git 元数据，不能作为文件进外层仓库（本地保留以便与 upstream 比对） |
| `.env`、`KC-Bench/.env` | 密钥 |
| `logs/_run/` | 每次运行追加的 stdout/stderr |
