# task_402 · 日期是中文数字、比例带百分号，值与行都对

- **题面**：「Among the 2021 stockholding records, which companies have a disclosed trust-company holding proportion? List the company abbreviation, reporting date, and proportion value from highest to lowest.」
- **gold**：1×3 —— `海亮股份 | 2021-09-30 | 2.3388`
- **pred**：1×3 —— `海亮股份 | 二零二一年九月三十日 | 2.3388%`
- **评测器**：`type_normalization_failed`

## 双方口径

| 列 | gold | pred | 差异 |
|---|---|---|---|
| 公司简称 | 海亮股份 | 海亮股份 | 一致 |
| 报告日期 | `2021-09-30`（date） | `二零二一年九月三十日` | 中文数字未解析 |
| 持股比例 | `2.3388`（number） | `2.3388%` | 百分号未剥离 |

## 模型为什么这么写

轨迹（18 轮，全批最长之一）显示它做了两件对的事：

1. 用视频里的配置确认口径：`enddate → Annual Batch Year: 2021`、指标 `trustcompaniesholdpropa`、排序 DESC、Top-N 10；
2. 核对数据后确认「2021 年只有 2 条记录，其中只有海亮股份披露了该字段」，并明确解释了丰元股份为空的原因。

它也发现 2021 年只有 1 条有效记录（题面说「records」却是单条），并在 thinking 里反复怀疑是不是口径错了——
**推理方向是对的，只是最终把源字段的中文日期和百分号原样搬进了结果**。

## 判定

- 题面：⚠️ 要求「reporting date」和「proportion value」，但没有规定日期格式、也没说百分数是否带 `%`。
- gold：日期为 `date` 类型、比例为纯数值。
- 结论：格式约定缺口。值层面 1/1 正确。

## 建议

- 通用规则：`YYYY-MM-DD` + 纯数值（百分数去 `%`，不等于除以 100——gold 保留 2.3388 而非 0.023388，这点也应在题面写明）。
- 中文数字日期（`二零二一年九月三十日`）需要专门的解析规则，建议在工具层提供 `parse_cn_date()`。