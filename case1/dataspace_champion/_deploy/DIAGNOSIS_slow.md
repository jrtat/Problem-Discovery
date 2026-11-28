# 为什么 deepseek 那一轮跑得这么慢？（诊断结论）

统计口径：`runs/run60ds[123]/temp/logs/task_*/timing.json`（112 条记录，含重跑）与各分片 `loguru_run.log`。

## 一、时间花在哪：`doc_prepare` 吃掉 78%

| 阶段 | 次数 | 总秒 | 中位 | 最大 | 占比 |
|---|---:|---:|---:|---:|---:|
| **doc_prepare** | 112 | 239,114 | 880 | 10,650 | **77.9%** |
| agent_run | 178 | 43,270 | 169 | 897 | 14.1% |
| video_result | 48 | 7,547 | 125 | 473 | 2.5% |
| video | 112 | 6,360 | 0 | 221 | 2.1% |
| table_relevance | 112 | 5,165 | 36 | 235 | 1.7% |
| doc_relevance | 112 | 3,986 | 23 | 359 | 1.3% |

所以**不是 agent 推理慢**，而是文档结构化（PDF → 宽表）慢。对比 hy 那一轮：doc_prepare 合计 5.2h，ds 是 33.2h（同一批 36 题的统计）。

## 二、根因：`fanout` 管线的调用量被放大了 11.6 倍

`doc_tools/fanout_struct.py` 的流程是：

1. `planner`（最多 2 次尝试）给出 schema：`|universe|=N sections=M` ← 这里的 universe 是"记录宇宙"的行数，不是列数；
2. `asyncio.gather` 并发跑每个 section（每个 section 最多 2 次尝试）；
3. 每个**输出列**再走 `gen_transform`，而 `gen_transform` 里是：

```python
for rnd in range(max_rounds):   # max_rounds 默认 5
    ... 让模型改一轮，直到输出不再变化
```

实测（同一批 36 题）：

| 指标 | deepseek-v4.1-flash | hy4-flash-free | 倍数 |
|---|---:|---:|---:|
| 触发 fanout 列变换的题数 | 39 | **6** | 6.5× |
| 规划的**列总数** | 589 | 51 | **11.5×** |
| 每题列数（中位 / 最大） | 10 / 42 | 6 / 25 | — |
| `gen_transform` 调用总数 | 2,953 | 255 | **11.6×** |
| round 0 / 1 / 2 / 3 / 4 分布 | 592 / 591 / 591 / 590 / 589 | 51 / 51 / 51 / 51 / 51 | — |
| section 校验失败（`FAIL on attempt`） | 89 | 3 | 30× |
| `record_universe` 行数校验失败 | 78 | 2 | 39× |
| 单次调用均摊耗时（doc_prepare / 调用行） | 中位 24.3s | 中位 22.3s | ≈1× |

三个关键事实：

1. **每列固定跑满 5 轮**：两边的 round 分布都是"每轮次数相同"，说明 `max_rounds=5` 这个循环**几乎从不提前收敛**
   （判断收敛要靠"输出不再变化"，而模型每轮都会改一点），每个输出列稳定花 5 次 LLM 调用。
2. **真正拉开差距的是列数**：同一份 doc，ds 的 planner 给出 36 列（task_111），hy 只给 6 列；
   而 `gen_transform` 的探针（`_PROBE_TIMEOUT_SEC=10s`）几乎每轮都 `timed_out=1`，
   于是"换一轮再试"变成常态 —— 列数 × 5 轮 × 重试，成本直接乘起来。
   典型现场：`[fanout] gen_transform: col='enddate' round 3 unusable (SyntaxError: closing parenthesis ')' ...)`
   —— 模型生成的 transform 代码本身跑不通/超时，5 轮全废。
3. **反讽的是，结构化更"努力"并没有换来更准**：task_111 在 hy 那轮（6 列）PASS，在 ds 这轮（36 列、烧了 8,442s）反而
   attempt 全失败、连 `prediction.csv` 都没写出来。要求的 schema 越宽，单列出错概率越高，越容易被行数校验整段打回。

再叠加：3 分片 × 4 并发 = 12 个 task 同时抢同一个网关，每个 task 内部 `fanout` 又是串行/半并行的，单题的墙钟就被拖到 2–3 小时（最慢 task_128 = 11,799s ≈ 3.3 小时）。

## 三、所以是"出问题"了吗？

不是崩溃、不是卡死、也不是网络挂起：

- 日志里始终在推进（`planner OK` / `section ok` / `gen_transform` 一轮接一轮）；
- 每 5 秒左右就有新日志，没有长时间静默；
- 失败都是**校验不通过后重试**，属于设计内的兜底。

真正的问题是**成本模型 × 模型行为的耦合**：

1. 管线设计上，`doc_prepare` 的调用量 ≈ 列数 × 5 轮，对"宽表 PDF"天然很贵；
2. deepseek-v4.1-flash 的 planner 倾向于吐出**更宽的 schema**，且数字校验通过率更低 → 触发更多重试；
3. 单题没有总时长预算（没有 deadline），只有 `max_rounds`/`attempt` 这类局部上限，所以慢题可以无限拖；
4. 12 并发共享一个网关，互相拖慢（hy 那轮单题中位 674s，ds 1,406s）。

## 四、可选的提速手段（如果要复跑）

| 做法 | 效果 | 代价 |
|---|---|---|
| 降 `PARALLEL`／少分片 | 单题更快，但总吞吐未必提高 | 整轮更久 |
| 把 `max_rounds` 从 5 调到 2 | `doc_prepare` 直接砍到 ~40% | 要改 `fanout_struct.py`，与已跑的 56 题口径不一致 |
| 只跑 `--only-tasks` 里必须的题 | 立竿见影 | 覆盖不全 |
| 换回 hy4-flash-free 的 planner、ds 只做 solver | 需要改 `set_models` 注入 | 实验性质，非官方口径 |

本次 4 题续跑保持原配置（`deepseek-v4.1-flash` + 默认管线），以保证与已完成的 56 题可比。
