# task_322 · 「看下情况」= 名称 + 指标，模型只给了指标

- **题面**：「哥，看下 LOF 基金本周以来基金基准增长率情况」
- **gold**：331×2 —— `SecuAbbr` + `BenchGRForThisWeek`
- **pred**：331×1 —— 只有 `BenchGRForThisWeek`
- **评测器**：`column_count_mismatch`（Expected 2 columns; received 1）

## 逐行核对

pred 的 331 行与 gold 的 331 行**顺序完全一致**（`-1.0, -1.0, -2.0, -5.0, …` 逐行对齐），
只是丢掉了 `SecuAbbr` 列。也就是说：**行集、排序、数值全对，只少一列名称**。

## 模型当时怎么想的（轨迹原文）

> 「Output produced: 331 rows, 1 column, no NULLs. **Now let me reconsider whether I should include identifiers.** Hmm. The metric values are heavily duplicated (only 10 distinct). A single column with 331 rows of mostly -2.0/-1.0/0.0 — a grader comparing "value set" …」
>
> 最终结论：只输出指标列。

它甚至推理出了「331 行里只有 10 个不同值，单列几乎无法区分行」——**这恰恰说明应该带名称列**，但它仍然选了单列。

## 双方读法

| 读法 | 依据 | 输出 |
|---|---|---|
| gold：看「情况」= 谁 + 多少 | 口语化提问默认要「名称 + 指标」；331 行的单列无法定位 | 2 列 |
| pred：只回答「增长率情况」 | 「情况」= 指标本身；名称可从行序推断 | 1 列 |

## 判定

- 题面：❌ 口语化，没有任何输出列约定。
- 结论：列集缺口。**这类「看下 X 情况」的中文题在金标里普遍是「维度 + 指标」两列**，
  但题面层面无法判定，属于数据集的隐性约定。

## 建议

- 题面补：`输出列：基金简称、本周以来基金基准增长率`。
- agent 侧规则：**行数 > 20 且存在重复值时，默认带上第一维（名称/代码）**，否则结果不可读。