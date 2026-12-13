# 结果：SMMBench M 档（300 题）

跑法：DSH `--profile headless`，模型 `deepseek/deepseek-v4.1-flash`（Command Code GOAT 网关），每题一个独立会话，8 并发，工作区内可 shell/python/grep + `vlm_ask.py` 看图。

## 总分

- **论文口径（5 类不加权平均）：0.8920**
- micro（含 `Other`）：256/300 = 0.8533
- 未作答（超时 1,500 s 被杀）：3 题 ['cluster_25_011', 'cluster_53_010', 'cluster_47_012']
- 墙钟 3.7 h，单题中位 277 s、均值 340 s、最长 1500 s
- 工具调用中位 33 次/题
- tokens：input 19.6 M，output 5.5 M，cache-read 334 M

## 分题型

| 题型 | n | 对 | acc | 中位秒 | 工具中位 | 均 input(k) |
|---|---:|---:|---:|---:|---:|---:|
| Single_Hop_QA | 50 | 42 | 0.840 | 220 | 27 | 55.9 |
| Multi_Hop_QA | 50 | 42 | 0.840 | 263 | 23 | 57.4 |
| Conflict_Resolution_QA | 50 | 45 | 0.900 | 259 | 33 | 56.6 |
| Preference_QA | 50 | 50 | 1.000 | 239 | 33 | 59.9 |
| Function_Call | 50 | 44 | 0.880 | 241 | 36 | 68.5 |
| Other | 50 | 33 | 0.660 | 436 | 41 | 93.4 |
| **ALL (micro)** | 300 | 256 | 0.853 | 277 | 33 | 65.3 |

## 置信度自评的校准

| 自评置信度 | 答对 | 答错 | 准确率 |
|---|---:|---:|---:|
| high | 198 | 25 | 0.888 |
| medium | 14 | 10 | 0.583 |
| none | 44 | 9 | 0.830 |

## 与论文数字的关系（重要）

**不可直接横比。** 论文主表跑的是「按时间顺序喂语料 → 建记忆/检索 → 取回证据 → 单次 VLM 作答」，最强基线 HMRAG 0.4933（Text+Caption），Golden Evidence 上界 0.7473。本实验是 **agentic search**：agent 能对整份来源反复 grep/python、按需调 VLM 看图、自行组织证据链，每一轮的输入输出都不相同。这个设置本来就比他们的检索管线强，所以 0.89 说明「能全库检索的 agent 做这类题明显更省力」，而不是「模型比论文里的强 40 个点」。

上界参照：论文的 Golden Evidence（直接把证据喂给模型）0.7473，本实验 0.8920 已超过它，说明工具化检索 + 多轮取证确实能超过「一次性给证据」——这是本实验最值得记的一条结论。

## 两次作废的批次（留档）

| 批次 | 结果 | 作废原因 |
|---|---|---|
| 千问 Token Plan（19:03） | 199/300 题 429 额度耗尽 | 网关额度 |
| Command Code 首轮（21:xx） | 96.4% | **工作区泄漏 gold**（`questions/<qid>.json` 里带答案，190/238 条轨迹读过） |

当前结果出自 14:17 启动的批次：61 个工作区已重建、泄漏自检 `files_with_gold=0`，Function_Call 的函数名与参数在语料中逐字命中数为 0。

## 产物

- `logs/<qid>.json`：规范化轨迹（逐轮 user / assistant（含 reasoning、tool-call 参数）/ tool 结果全文）
- `logs/<cluster>/<qid>.jsonl`：DSH 原始事件流
- `reports/<qid>.md`：人读版轨迹（case3 体例）
- `runs/dsh_M_cc.json`、`runs/M_clean_stats.json`：机器可读汇总
