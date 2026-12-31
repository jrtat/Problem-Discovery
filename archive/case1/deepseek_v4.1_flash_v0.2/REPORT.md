# DataSpace 指定题集 · 逐题报告

- 运行目录：`run22ds_v02b`
- 官方 evaluator：task_accuracy = **5/21 = 0.2381**
- 用时合计：667.2 分钟；轮数合计 244

## 失败的题

| task | error_code | gold 形状 | pred 形状 | 首个不一致 | 用时(s) | 轮数 |
|---|---|---|---|---|---|---|
| task_103 | relation_mismatch | 23×2 | 23×2 | r1c1 gold='兔宝宝' pred='金信诺'; r1c2 gold='用于公司偿还银行贷款和补充流动资金' pred='用于信丰金信诺安泰诺高新技术有限公司年产168万平方 | 363.2 | 7 |
| task_129 | row_count_mismatch | 4×2 | 5×2 | shape 不一致 gold=(4, 2) pred=(5, 2) | 2282.6 | 45 |
| task_182 | column_count_mismatch | 12×2 | 12×3 | shape 不一致 gold=(12, 2) pred=(12, 3) | 2463.8 | 10 |
| task_196 | relation_mismatch | 47×1 | 47×1 | r1c1 gold='泰达效率' pred='泰达宏利效率优选混合型证券投资基金(LOF)'; r2c1 gold='大成恒生中小A' pred='华宝港股通恒生香港35指数证券投 | 101.7 | 9 |
| task_200 | relation_mismatch | 9×1 | 9×1 | r1c1 gold='浙江富润' pred='北京数码视讯科技股份有限公司'; r2c1 gold='江南高纤' pred='吉林亚泰(集团)股份有限公司'; r3c1 gold= | 6546.5 | 8 |
| task_208 | column_count_mismatch | 1×2 | 1×1 | shape 不一致 gold=(1, 2) pred=(1, 1) | 1692.4 | 7 |
| task_257 | relation_mismatch | 17×2 | 17×2 | r1c1 gold='天治中国制造2025' pred='中欧新蓝筹混合基金'; r1c2 gold='证券时报' pred='中国证券报'; r2c1 gold='工银瑞信文体产 | 836.4 | 9 |
| task_259 | relation_mismatch | 12962×2 | 12962×2 | r1c1 gold='国都多策略' pred='国都多策略混合'; r2c1 gold='国都量化' pred='国都量化精选混合'; r3c1 gold='国都驱动' pred= | 474.8 | 12 |
| task_300 | row_count_mismatch | 50×1 | 49×1 | shape 不一致 gold=(50, 1) pred=(49, 1) | 2165.2 | 8 |
| task_322 | column_count_mismatch | 331×2 | 331×1 | shape 不一致 gold=(331, 2) pred=(331, 1) | 470.3 | 10 |
| task_35 | type_normalization_failed | 3×3 | 3×3 | r1c1 gold='2004-01-31' pred='2004年1月31日'; r2c1 gold='2004-04-30' pred='2004年4月30日'; r3c1 g | 616.4 | 15 |
| task_378 | relation_mismatch | 1×1 | 1×1 | r1c1 gold='1' pred='90' | 407.2 | 11 |
| task_380 | row_count_mismatch | 1×1 | 4×1 | shape 不一致 gold=(1, 1) pred=(4, 1) | 1320.3 | 11 |
| task_382 | column_count_mismatch | 1×1 | 1×2 | shape 不一致 gold=(1, 1) pred=(1, 2) | 641.4 | 6 |
| task_389 | type_normalization_failed | 50×3 | 50×3 | r1c1 gold='2005-06-30 00:00:00' pred='close of the second quarter of 2005'; r1c2 gold='172 | 3978.0 | 11 |
| task_402 | type_normalization_failed | 1×3 | 1×3 | r1c2 gold='2021-09-30' pred='二零二一年九月三十日'; r1c3 gold='2.3388' pred='2.3388%' | 3077.6 | 18 |

## 通过 / 失败的题

| task | 结果 | error_code | 用时(s) | 轮数 | in_tok | out_tok |
|---|---|---|---|---|---|---|
| task_103 | FAIL | relation_mismatch | 363.2 | 7 | 256453 | 4710 |
| task_129 | FAIL | row_count_mismatch | 2282.6 | 45 | 5899798 | 67414 |
| task_182 | FAIL | column_count_mismatch | 2463.8 | 10 | 379231 | 17408 |
| task_196 | FAIL | relation_mismatch | 101.7 | 9 | 229994 | 2797 |
| task_200 | FAIL | relation_mismatch | 6546.5 | 8 | 213057 | 6504 |
| task_208 | FAIL | column_count_mismatch | 1692.4 | 7 | 166814 | 3954 |
| task_257 | FAIL | relation_mismatch | 836.4 | 9 | 228166 | 5104 |
| task_259 | FAIL | relation_mismatch | 474.8 | 12 | 342760 | 5636 |
| task_300 | FAIL | row_count_mismatch | 2165.2 | 8 | 368917 | 10712 |
| task_322 | FAIL | column_count_mismatch | 470.3 | 10 | 319405 | 10349 |
| task_35 | FAIL | type_normalization_failed | 616.4 | 15 | 454356 | 12542 |
| task_378 | FAIL | relation_mismatch | 407.2 | 11 | 523833 | 18647 |
| task_380 | FAIL | row_count_mismatch | 1320.3 | 11 | 258884 | 3366 |
| task_382 | FAIL | column_count_mismatch | 641.4 | 6 | 206624 | 3733 |
| task_389 | FAIL | type_normalization_failed | 3978.0 | 11 | 544849 | 17025 |
| task_402 | FAIL | type_normalization_failed | 3077.6 | 18 | 957755 | 19981 |
| task_168 | PASS | - | 4652.0 | 7 | 165507 | 4884 |
| task_279 | PASS | - | 3155.0 | 15 | 911601 | 37841 |
| task_328 | PASS | - | 3253.9 | 8 | 346611 | 11724 |
| task_391 | PASS | - | 154.1 | 6 | 137706 | 8876 |
| task_58 | PASS | - | 1380.5 | 11 | 393403 | 11112 |
