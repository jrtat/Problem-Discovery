# KC-Bench 抽样方案与时间估算

写于 2026-12-11 12:15。全部数字来自本机实测（region 1 题 / retail 20 题 / PA 3 题标定），不是猜测。
结论先行：**全量 238 题其实只要约 20–25 分钟墙钟，抽样是为了「先出可信结果 + 省 token」，不是因为跑不动。**

## 0. 部署状态

| 项 | 状态 |
|---|---|
| 代码 | `case9\KC-Bench`（从 `_kcb` 复制的完整仓库 + `.git`，3.3 MB） |
| 数据/题库 | 全内置：`data\KC-Bench\domains\{region,retail,personalAssistant}\tasks.json`，无额外下载 |
| Python | **`C:\Users\jrtat\kcb-venv`**（3.11.18），`pip install -e` 全部依赖已装 |
| 端点 | `https://token-plan.maas.qianwenaiapi.com/compatible-mode/v1`，key 在 `KC-Bench\.env` |
| 模型 | agent / user = `deepseek-v4.1-flash`；裁判 = `qwen3.8-max`（改动见第 7 节） |
| 冒烟 | region1 → reward 1.0；9 题分域标定 + 20 题 retail 标定全部跑通，裁判正常出分 |

> venv 必须放 C 盘。放 D 盘（USB 机械盘）时，装依赖要 15 分钟以上、`import pandas` 要 111 秒——小文件 IO 是瓶颈，不是网络。

## 1. 实测标定

| 域 | 样本 | 平均时长 | 最长 | 消息数 | 工具调用 | token/题（实测） |
|---|---:|---:|---:|---:|---:|---:|
| region | 1 | **6.0 s** | 7.3 s | 6 | 1 | **22.3 k**（命中 1 次裁判） |
| retail | 20 | **21.9 s** | 40.8 s（1 题打到 max_steps=30） | 10–31 | 4–5 | **70 k**（3 题实测） |
| personalAssistant | 3 | **8.4 s** | 10.7 s | 9 | 2 | **9.6 k**（3 题实测） |

- 分域单跑 3 题的墙钟：region 30.9 s、retail 100.1 s、PA 71.8 s（含每次 ~20 s 进程启动 + 导入）。
- 20 题 retail、并发 3：**396 s 墙钟**（≈20 s/题），即并发基本吃满。
- 奖励在标定里已经出现分化：region 2/3、retail 10/20、PA 2/3 —— 题目有区分度，不是全员满分。

## 2. 题目结构与抽样约束

- 238 题 = region 71 + retail 93 + PA 74。**每题只有 1 条 `nl_assertion`**，`actions`/`communicate_info` 全为空 → 判分粒度就是「这一条断言过没过」。
- **没有 difficulty 字段、没有难度标签**；`split_tasks.json` 只有 `train:3 / test:1`，是 τ²-bench 的 fork 残渣，**不能用 `--task-split-name test`**（只有 1 题）。
- 可用的分层维度（自己造）：
  - region：`description.purpose` 里的 Wikidata 关系 → P19 27 / P131 18 / P17 10 / P495 10 / P27 6；
  - retail：`reason_for_call` 的意图 → order 59 / cancel 19 / refund 10 / 其它 5；**冲突类型 93 题全是「邮箱/用户 ID 对不上」**，域内同质；
  - PA：首条断言的 `incorrect_information` → other 42 / phone 17 / email 15。
- **数据坑**：region 域 `region9` 这个 id 被 **2 道题共用**，`region10` 不存在（71 条记录 / 70 个唯一 id）。抽样脚本已把重名 id 排除；跑全量时**不要给 `--task-ids`**，直接跑整个域。

## 3. 三档抽样（已生成 `tier_S/M/L.json`）

| 档 | 题数 | 组成（region: P19/P131/P17/P495/P27 · retail: order/cancel/refund/other · PA: other/phone/email） |
|---|---:|---|
| **S** | **35** | region 10（4/3/1/1/1）· retail 15（10/3/1/1）· PA 10（5/3/2） |
| **M** | **70** | region 20（8/5/3/2/2）· retail 30（19/6/3/2）· PA 20（11/5/4） |
| **L** | **238** | 三域全量（region 跑整域 71 题，含重名的那对） |

配额按各域真实分布近似分配，固定种子 `20261211`，可复现：

```powershell
python sample_tasks.py --tier M --json tier_M.json
```

## 4. 时间估算

公式：`墙钟 ≈ Σ(题数 × 单题时长) / 并发 + 3 × 20 s 启动开销`

| 档 | 串行工作量 | **墙钟 @并发 3** | 备注 |
|---|---:|---:|---|
| S（35） | 474 s ≈ 8 min | **≈ 4 min** | 先看链路和分数是否合理 |
| M（70） | 948 s ≈ 16 min | **≈ 7 min** | 可写进报告的规模 |
| L（238） | 3 094 s ≈ 52 min | **≈ 20–25 min** | 全量，接近论文覆盖面 |

修正项：
- retail 有长尾（有的题打满 30 步，单题 40 s+），并发 3 时会被一条长尾占住一个 worker，L 档按 1.2 倍留余量；
- 并发别超过 4：千问 token-plan 的限流未知，且本机磁盘在 D 盘（USB），写 simulation JSON 也可能变慢。

## 5. token 成本

按实测折算（1 题 region 22.3 k、retail 70 k、PA 9.6 k）：

| 档 | 总 token | 其中 prompt / completion |
|---|---:|---|
| S（35） | ≈ **1.4 M** | ≈ 1.27 M / 0.12 M |
| M（70） | ≈ **2.7 M** | ≈ 2.5 M / 0.25 M |
| L（238） | ≈ **8.8 M** | ≈ 8.1 M / 0.7 M |

prompt 占 90% 以上（每轮重发 system + policy + 工具定义），token 套餐计费时盯总 token。每次 LLM 调用的明细会写进 `usage_<Tier>.jsonl`（模型、prompt/completion tokens），跑完直接汇总即可。

## 6. 「用 DSH 跑」这件事：实测结论

先说清楚三种「用 DSH 跑」：

| 路线 | 做法 | 实测/估算 | 结论 |
|---|---|---|---|
| **A（当前已部署）** | 官方 `llm_agent` + `deepseek-v4.1-flash`（= DSH 默认模型），DSH 只提供模型通道 | 题均 6–27 s | ✅ 与论文口径一致，可直接对比 |
| **B** | 写 `BaseAgent` 适配器，每轮起一个 DSH headless 拿「这一轮的动作」 | **单轮 DSH 启动实测 67.6 s**（6.7 k 输入 token 的固定开销）；一题 10–30 轮 → **11–34 min/题** | ❌ 比 A 慢 30–100 倍；30 题样本要 6–17 h |
| **C** | 写 MCP 桥：把域工具 + 「和用户说话」暴露成 MCP 工具，**一题一个 DSH 会话**跑到底，再落成 kc 的 simulation JSON 交裁判 | 估 2–4 min/题；30 题 ≈ 1–2 h；开发约 **4–6 h** | ⚠️ 唯一可行的「DSH 当 agent」路线，但偏离 τ² 的「每轮一个动作」协议，分数不能与论文直接比 |

为什么 B 不行：KC-Bench 的 agent 必须**每轮只输出一条消息**（一句话或一次工具调用），而 DSH 一次 headless 调用是「自己跑完整个循环再返回」。往返一次 67.6 s × 30 轮，光进程开销就 30 分钟。

建议：
1. **主结果走 A**（已经能跑），拿到的分数才和论文/其他模型可比；
2. 如果研究重点是「DSH 这个 harness 在知识冲突下的表现」，再投入 C，并且明确标注协议差异；
3. 不要在 B 上花时间。

## 7. 为了让它在 Windows 上跑起来，改了什么

| 文件 | 改动 | 原因 |
|---|---|---|
| `src\kc\config.py` | `DEFAULT_LLM_AGENT` / `DEFAULT_LLM_USER` = `openai/deepseek-v4.1-flash`；`DEFAULT_LLM_NL_ASSERTIONS` = `openai/qwen3.8-max` | 仓库硬编码 gpt-3.5-turbo，且**裁判没有 CLI 开关**，只能改文件 |
| `.env` | `OPENAI_API_BASE` / `OPENAI_BASE_URL` / `OPENAI_API_KEY` 指向千问 token-plan | 端点与 key |
| `src\kc\run.py` | `make_run_name()` 里把时间戳的 `:` `/` 换成 `-` | 否则保存结果时 `OSError [Errno 22]`（Windows 文件名不允许冒号） |
| `src\kc\utils\llm_utils.py` | 每次 LLM 调用追加一行 `{"model","usage","cost"}` 到 `KCB_USAGE_LOG` | litellm 不认识这个模型名，cost 恒为 0，只能自己记 token |
| 额外装 `python-dotenv` | pyproject 漏声明，但 `kc/utils/utils.py` 里 import 了 | 否则 `.env` 失效 |

## 8. 建议的执行顺序

```powershell
cd D:\DSH\final_task_find_problem\case9
powershell -ExecutionPolicy Bypass -File .\run_tier.ps1 -Tier S     # ≈ 4 min
# 看 tier_S_region / tier_S_retail / tier_S_personalAssistant 的 reward 分布是否合理
powershell -ExecutionPolicy Bypass -File .\run_tier.ps1 -Tier M     # ≈ 7 min
powershell -ExecutionPolicy Bypass -File .\run_tier.ps1 -Tier L     # ≈ 20–25 min（可选）
```

结果在 `KC-Bench\data\KC-Bench\simulations\tier_<档>_<域>.json`，token 在 `usage_<档>.jsonl`。

## 9. 已知风险

| 项 | 影响 | 处理 |
|---|---|---|
| 裁判用 `qwen3.8-max`，agent 用 `deepseek-v4.1-flash` | 不同源裁判更中立，但与原论文（gpt-4o 之类）不可逐点对照 | 报告中写明裁判模型；要严格复现就换回论文的裁判 |
| 题库没有难度标签 | 无法按「易/难」分层 | 按域 + 冲突类型分层替代（第 3 节） |
| `region9` 重名 | 按 id 跑会一次跑两题、结果同 id | 抽样已排除；全量跑整域 |
| token-plan 限流未知 | 并发过高可能 429 | 并发 3 起，失败率升高再降到 2 |
| 每题只有 1 条断言 | 分数只有 0/1，方差大 | 想报 pass^k 必须 `--num-trials ≥ k`，成本线性上涨 |
## 10. M 档实测（2026-12-11 14:14 完成）

跑的是官方 `llm_agent`，agent/user = deepseek-v4.1-flash，裁判 = qwen3.8-max，`--max-steps 30 --max-concurrency 3`。

| 项 | 原估 | 实测 | 偏差 |
|---|---|---|---|
| 总墙钟 | ≈ 7 min | **23.7 min** | 3.4× |
| region（20 题） | 13 min 串行 | 20 题 / 2.2 min 墙钟 | — |
| retail（30 题） | 7 min 串行 | 30 题 / 12.2 min 墙钟 | — |
| personalAssistant（20 题） | 3 min 串行 | 20 题 / 7.5 min 墙钟 | — |

实际单题均时：**region 15.0 s、retail 28.0 s、PA 22.5 s**（标定阶段是 6.0 / 21.9 / 8.4）。
原因是标定只取了 `region1-3`、`personalAssistant1-3` 这种短题，M 档抽到更多多轮题（region 平均 11.3 条消息、PA 10.6 条）。

**修正后的全量估算**：`71×15 + 93×28 + 74×22.5 = 5 334 s ≈ 89 min` 串行，并发 3 约 **30–40 min**（长尾题会占住 worker）。
结论：全量仍然可跑，但别再按 20–25 min 排期。

token：696 次 LLM 调用，prompt 2 076 135 + completion 218 321 = **2 294 456**，每题 32.8 k（比原先 2.7 M 的估算略低）。

结果：70 题 59 通过，**84.3%**（region 70.0% / retail 90.0% / PA 90.0%）。
比论文的 DeepSeek-V4-Flash（0.1831 / 0.6522 / 0.6986）高很多——模型代际、裁判替换、题库可能改版三者都未排除，详见 `results_M.md`。
