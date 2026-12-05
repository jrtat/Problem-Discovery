# task_378 · 「多少家公司提交了申报」：公司数 vs 申报记录数

- **题面**：「According to the industry sector scope defined in the video, how many companies in that sector have submitted A-share IPO declaration filings?」
- **gold**：1×1 —— `1`
- **pred**：1×1 —— `90`
- **评测器**：`relation_mismatch`

## 模型为什么是 90

轨迹（11 轮）最后一轮的原话：

> 「The output is 90 (single row, single column). **Now, before finalizing, let me revisit the "companies vs filings" decision one final time.** The output currently is 90 = total filing records for 银行业.」

它把「行业范围」取成银行业，然后数了该行业下的**全部申报记录**（90 条）。

## 两种可能的差异来源

1. **计数单位**：题面问 `how many companies`，gold 按**公司去重**；pred 按**申报记录**计数。
2. **行业范围**：视频定义的 sector 可能比「银行业」更窄（gold = 1 意味着该范围内只有 1 家公司），
   pred 的 90 可能是「整个银行业的申报条数」。

两者都指向同一个事实：**题面 + 视频给出的「行业范围」和「计数单位」不足以唯一确定答案**，
而这两个信息恰好是本题的全部内容。

## 判定

- 题面：⚠️ `companies` 字面偏向「按公司去重」，但 `filings` 又暗示「申报」这一事件；行业范围只在视频里。
- gold：1（按公司去重 + 更窄的行业范围）。
- 结论：语义/口径缺口。模型在最后一轮**明确纠结过这一点**，说明它不是没意识到，而是无法判定。

## 建议

- 题面补：`在该行业范围内，按公司去重统计提交过 A 股 IPO 申报的公司数量`，并把行业写进文本。
- agent 侧：`how many companies` → 默认 `COUNT(DISTINCT company)`，不要 `COUNT(*)`。