# task_389 · 50 行数值全对，日期是英文句子、金额带千分位

- **题面**：「In the balance sheet data of other depository corporations, according to the screening threshold defined in the video, list the end dates along with the corresponding claims on government and claims on central bank amounts for all qualifying records, ordered by time. If the central-bank claim amount is not disclosed for a qualifying record, leave that amount blank.」
- **gold**：50×3，`EndDate` = `2005-06-30 00:00:00`，金额 `1723780`、`1914570`
- **pred**：50×3，`enddate` = `close of the second quarter of 2005`，金额 `1,723,780`、`1,914,570`
- **评测器**：`type_normalization_failed`

## 逐列核对（本次重算）

| 列 | gold | pred | 一致情况 |
|---|---|---|---|
| 第 2 列 `ClaimsOnGovernment` | 纯数值 | 带千分位 | 50/50 数值相等 |
| 第 3 列 `ClaimsOnCentralBank` | 纯数值 | 带千分位 | 50/50 数值相等 |
| 第 3 列空值位置 | 35,36,37,39,40,41,42,43 | 同左 | 完全一致 |
| 第 1 列 `EndDate` | ISO 时间戳 | 英文季度/日期短语 | 语义等价，格式不同 |

也就是说：**这题在「取哪些行、取哪些值、空值怎么留」上全对**，唯一差别是「日期用英文写、数字带逗号」。

## 模型为什么这么写

轨迹（11 轮）里它专门核对了筛选阈值、空值位置（明确列出 8 条空值记录的 record 编号），
并把 `enddate` 当作**文本字段**直接输出——源表里这一列的值就是 `close of the second quarter of 2005` 这类英文描述，
模型没有理由改写。题面只说「list the end dates」，没规定格式。

## 判定

- 题面：❌ 没有格式要求；源数据本身就是英文日期短语。
- gold：要求 `YYYY-MM-DD HH:MM:SS` 与纯数值。
- 结论：**纯格式缺口**。这是本批「最冤」的一题：50×3 全对，判 0。

## 建议

- 通用规则：日期解析 + 统一格式化；数值去千分位、去百分号、去单位。
- 若 benchmark 希望保留源写法，应在题面注明「按源文档原样输出」。