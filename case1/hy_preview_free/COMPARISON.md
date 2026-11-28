# 两次运行对比

- hy4-flash-free: **32/60 = 53.3%**
- deepseek-v4.1-flash: **29/60 = 48.3%**
- 差值：-3 题（-5.0%）

## 失败类型分布对比

| error_code | hy4-flash-free | deepseek-v4.1-flash |
|---|---|---|
| (pass) | 32 | 29 |
| column_count_mismatch | 6 | 9 |
| missing_prediction | 0 | 7 |
| relation_mismatch | 14 | 7 |
| row_count_mismatch | 6 | 4 |
| type_normalization_failed | 2 | 4 |

## 翻盘明细

**修好的（hy4-flash-free 错 → deepseek-v4.1-flash 对）：7 题**

| task | 之前 error_code | 用时(s) | 轮数 |
|---|---|---|---|
| task_123 | relation_mismatch | 1829 | nan |
| task_285 | relation_mismatch | 6030 | 5 |
| task_329 | column_count_mismatch | 223 | nan |
| task_337 | row_count_mismatch | 1921 | 5 |
| task_362 | relation_mismatch | 856 | 6 |
| task_371 | relation_mismatch | 1705 | 6 |
| task_409 | relation_mismatch | 1972 | 6 |

**退步的（hy4-flash-free 对 → deepseek-v4.1-flash 错）：10 题**

| task | 新 error_code | 用时(s) | 轮数 |
|---|---|---|---|
| task_102 | missing_prediction | 2330 | nan |
| task_111 | missing_prediction | 9731 | 1 |
| task_133 | column_count_mismatch | 701 | 5 |
| task_166 | relation_mismatch | 1674 | 10 |
| task_18 | row_count_mismatch | 5654 | nan |
| task_23 | missing_prediction | 2840 | 6 |
| task_24 | missing_prediction | 1318 | 3 |
| task_312 | missing_prediction | 880 | 0 |
| task_398 | row_count_mismatch | 1182 | 7 |
| task_48 | column_count_mismatch | 670 | 6 |

**两边都错的：21 题** — task_103, task_129, task_168, task_182, task_196, task_200, task_208, task_257, task_259, task_279, task_300, task_322, task_328, task_35, task_378, task_380, task_382, task_389, task_391, task_402, task_58

## 成本/效率对比

| 指标 | hy4-flash-free | deepseek-v4.1-flash |
|---|---|---|
| 总轮数 | 560 | 262 |
| 输入 token | 20,209,558 | 7,505,315 |
| 输出 token | 314,922 | 118,865 |
| 单题墙钟中位数(s) | 701 | 1613 |

## 公平口径补充

| 口径 | hy4-flash-free | deepseek-v4.1-flash |
|---|---|---|
| 官方 60 分母 | 32/60 = 53.3% | 29/60 = 48.3% |
| 只看 ds 有产出的 53 题 | 27/53 = 50.9% | 29/53 = 54.7% |

## 逐题胜负（ds 有产出的那批）

- 两边都对：22 题
- 只有 deepseek 对：7 题 — task_123, task_285, task_329, task_337, task_362, task_371, task_409
- 只有 hy 对：5 题 — task_133, task_166, task_18, task_398, task_48
- 都错：19 题

## deepseek 唯一丢分的那两题（补跑完的）

| task | 内容对不对 | 丢分原因 |
|---|---|---|
| task_389 | 3 列 50 行数值全对 | 日期写成 `close of the second quarter of 2005` / `September 30th, 2005` |
| task_402 | 简称、比例全对（`2.3388%` 也合法） | 日期写成中文数字 `二零二一年九月三十日` |

> 也就是说：这两题的**数据都对**，只因为日期写法被判 0；把日期统一写成 ISO，ds 会变成 31/60。
