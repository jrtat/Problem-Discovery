# DataSpace 公开 60 题 · 逐题报告

- 运行目录：`run60ds-merged`
- 官方 evaluator：task_accuracy = **29/60 = 0.4833**
- 用时合计：2683.5 分钟；轮数合计 262

## 失败的题

| task | error_code | gold 形状 | pred 形状 | 首个不一致 | 用时(s) | 轮数 |
|---|---|---|---|---|---|---|
| task_102 | missing_prediction | 1×1 | 0×0 | - | 2329.8 | - |
| task_103 | relation_mismatch | 23×2 | 23×2 | r1c1 gold='兔宝宝' pred='金信诺'; r1c2 gold='用于公司偿还银行贷款和补充流动资金' pred='用于信丰金信诺安泰诺高新技术有限公司年产168万平方 | 1095.9 | 6.0 |
| task_111 | missing_prediction | 1×2 | 0×0 | - | 9731.4 | 1.0 |
| task_129 | row_count_mismatch | 4×2 | 5×2 | shape 不一致 gold=(4, 2) pred=(5, 2) | 4455.3 | - |
| task_133 | column_count_mismatch | 1×1 | 1×2 | shape 不一致 gold=(1, 1) pred=(1, 2) | 700.7 | 5.0 |
| task_166 | relation_mismatch | 1×1 | 1×1 | r1c1 gold='3' pred='22' | 1674.1 | 10.0 |
| task_168 | type_normalization_failed | 30×1 | 30×1 | r1c1 gold='1473950' pred='1,473,950元'; r2c1 gold='1678320' pred='1,678,320元'; r3c1 gold='1 | 7689.3 | 5.0 |
| task_18 | row_count_mismatch | 3×2 | 4×2 | shape 不一致 gold=(3, 2) pred=(4, 2) | 5654.4 | - |
| task_182 | column_count_mismatch | 12×2 | 12×3 | shape 不一致 gold=(12, 2) pred=(12, 3) | 2205.3 | - |
| task_196 | relation_mismatch | 47×1 | 47×1 | r1c1 gold='泰达效率' pred='泰达宏利效率优选混合型证券投资基金(LOF)'; r2c1 gold='大成恒生中小A' pred='大成恒生综合中小型股指数证券投资 | 125.5 | 5.0 |
| task_200 | column_count_mismatch | 9×1 | 9×2 | shape 不一致 gold=(9, 1) pred=(9, 2) | 7728.5 | 6.0 |
| task_208 | column_count_mismatch | 1×2 | 1×1 | shape 不一致 gold=(1, 2) pred=(1, 1) | 2921.5 | 4.0 |
| task_23 | missing_prediction | 2×2 | 0×0 | - | 2840.2 | 6.0 |
| task_24 | missing_prediction | 1×1 | 0×0 | - | 1317.9 | 3.0 |
| task_257 | relation_mismatch | 17×2 | 17×2 | r2c1 gold='工银瑞信文体产业股票' pred='景顺长城鼎益混合（LOF）'; r2c2 gold='证券时报' pred='中国证券报'; r3c1 gold='银河行 | 163.3 | 5.0 |
| task_259 | relation_mismatch | 12962×2 | 12962×2 | r1c1 gold='国都多策略' pred='国都多策略混合'; r2c1 gold='国都量化' pred='国都量化精选混合'; r3c1 gold='国都驱动' pred= | 1335.8 | 7.0 |
| task_279 | missing_prediction | 1×2 | 0×0 | - | 3570.4 | 2.0 |
| task_300 | missing_prediction | 50×1 | 0×0 | - | 5334.6 | 0.0 |
| task_312 | missing_prediction | 242×3 | 0×0 | - | 880.5 | 0.0 |
| task_322 | column_count_mismatch | 331×2 | 331×1 | shape 不一致 gold=(331, 2) pred=(331, 1) | 1405.6 | - |
| task_328 | column_count_mismatch | 4×3 | 4×2 | shape 不一致 gold=(4, 3) pred=(4, 2) | 1552.2 | 8.0 |
| task_35 | type_normalization_failed | 3×3 | 3×3 | r1c1 gold='2004-01-31' pred='2004年1月31日'; r2c1 gold='2004-04-30' pred='2004年4月30日'; r3c1 g | 4028.7 | 6.0 |
| task_378 | relation_mismatch | 1×1 | 1×1 | r1c1 gold='1' pred='90' | 870.3 | - |
| task_380 | row_count_mismatch | 1×1 | 4×1 | shape 不一致 gold=(1, 1) pred=(4, 1) | 1308.8 | 8.0 |
| task_382 | column_count_mismatch | 1×1 | 1×2 | shape 不一致 gold=(1, 1) pred=(1, 2) | 503.3 | 5.0 |
| task_389 | type_normalization_failed | 50×3 | 50×3 | r1c1 gold='2005-06-30 00:00:00' pred='close of the second quarter of 2005'; r1c2 gold='172 | 3596.8 | 5.0 |
| task_391 | column_count_mismatch | 1×5 | 1×4 | shape 不一致 gold=(1, 5) pred=(1, 4) | 248.6 | 6.0 |
| task_398 | row_count_mismatch | 18×2 | 13×2 | shape 不一致 gold=(18, 2) pred=(13, 2) | 1182.1 | 7.0 |
| task_402 | type_normalization_failed | 1×3 | 1×3 | r1c2 gold='2021-09-30' pred='二零二一年九月三十日'; r1c3 gold='2.3388' pred='2.3388%' | 2439.7 | 7.0 |
| task_48 | column_count_mismatch | 3×1 | 3×3 | shape 不一致 gold=(3, 1) pred=(3, 3) | 670.4 | 6.0 |
| task_58 | relation_mismatch | 50×6 | 50×6 | r5c6 gold='690.90' pred='690.9'; r9c4 gold='707.00' pred='707.0'; r17c1 gold='上海市' pred='青 | 1148.2 | 24.0 |

## 通过 / 失败的题

| task | 结果 | error_code | 用时(s) | 轮数 | in_tok | out_tok |
|---|---|---|---|---|---|---|
| task_102 | FAIL | missing_prediction | 2329.8 | - | - | - |
| task_103 | FAIL | relation_mismatch | 1095.9 | 6.0 | 210109.0 | 1869.0 |
| task_111 | FAIL | missing_prediction | 9731.4 | 1.0 | 38919.0 | 628.0 |
| task_129 | FAIL | row_count_mismatch | 4455.3 | - | - | - |
| task_133 | FAIL | column_count_mismatch | 700.7 | 5.0 | 116518.0 | 1354.0 |
| task_166 | FAIL | relation_mismatch | 1674.1 | 10.0 | 324422.0 | 6528.0 |
| task_168 | FAIL | type_normalization_failed | 7689.3 | 5.0 | 101983.0 | 1174.0 |
| task_18 | FAIL | row_count_mismatch | 5654.4 | - | - | - |
| task_182 | FAIL | column_count_mismatch | 2205.3 | - | - | - |
| task_196 | FAIL | relation_mismatch | 125.5 | 5.0 | 114989.0 | 1532.0 |
| task_200 | FAIL | column_count_mismatch | 7728.5 | 6.0 | 130675.0 | 3136.0 |
| task_208 | FAIL | column_count_mismatch | 2921.5 | 4.0 | 77427.0 | 2745.0 |
| task_23 | FAIL | missing_prediction | 2840.2 | 6.0 | 194023.0 | 2235.0 |
| task_24 | FAIL | missing_prediction | 1317.9 | 3.0 | 99461.0 | 451.0 |
| task_257 | FAIL | relation_mismatch | 163.3 | 5.0 | 119228.0 | 1410.0 |
| task_259 | FAIL | relation_mismatch | 1335.8 | 7.0 | 151929.0 | 2809.0 |
| task_279 | FAIL | missing_prediction | 3570.4 | 2.0 | 67018.0 | 419.0 |
| task_300 | FAIL | missing_prediction | 5334.6 | 0.0 | 0.0 | 0.0 |
| task_312 | FAIL | missing_prediction | 880.5 | 0.0 | 0.0 | 0.0 |
| task_322 | FAIL | column_count_mismatch | 1405.6 | - | - | - |
| task_328 | FAIL | column_count_mismatch | 1552.2 | 8.0 | 312386.0 | 7959.0 |
| task_35 | FAIL | type_normalization_failed | 4028.7 | 6.0 | 133611.0 | 2440.0 |
| task_378 | FAIL | relation_mismatch | 870.3 | - | - | - |
| task_380 | FAIL | row_count_mismatch | 1308.8 | 8.0 | 168542.0 | 2213.0 |
| task_382 | FAIL | column_count_mismatch | 503.3 | 5.0 | 165298.0 | 1896.0 |
| task_389 | FAIL | type_normalization_failed | 3596.8 | 5.0 | 202835.0 | 10188.0 |
| task_391 | FAIL | column_count_mismatch | 248.6 | 6.0 | 116198.0 | 2788.0 |
| task_398 | FAIL | row_count_mismatch | 1182.1 | 7.0 | 303756.0 | 3356.0 |
| task_402 | FAIL | type_normalization_failed | 2439.7 | 7.0 | 284663.0 | 3562.0 |
| task_48 | FAIL | column_count_mismatch | 670.4 | 6.0 | 150282.0 | 2447.0 |
| task_58 | FAIL | relation_mismatch | 1148.2 | 24.0 | 857724.0 | 12800.0 |
| task_10 | PASS | - | 424.6 | 7.0 | 156860.0 | 2319.0 |
| task_123 | PASS | - | 1828.8 | - | - | - |
| task_127 | PASS | - | 387.0 | 5.0 | 67556.0 | 864.0 |
| task_128 | PASS | - | 11799.3 | 7.0 | 269086.0 | 3040.0 |
| task_140 | PASS | - | 94.5 | 4.0 | 80885.0 | 836.0 |
| task_159 | PASS | - | 404.2 | - | - | - |
| task_184 | PASS | - | 1721.1 | 6.0 | 213310.0 | 1589.0 |
| task_199 | PASS | - | 6049.8 | - | - | - |
| task_215 | PASS | - | 2682.2 | - | - | - |
| task_263 | PASS | - | 1757.4 | - | - | - |
| task_264 | PASS | - | 289.8 | 7.0 | 193160.0 | 5663.0 |
| task_267 | PASS | - | 7545.9 | 4.0 | 83315.0 | 953.0 |
| task_269 | PASS | - | 8184.8 | - | - | - |
| task_285 | PASS | - | 6030.2 | 5.0 | 144619.0 | 1037.0 |
| task_298 | PASS | - | 6760.3 | - | - | - |
| task_326 | PASS | - | 6769.9 | 6.0 | 144875.0 | 1342.0 |
| task_329 | PASS | - | 223.0 | - | - | - |
| task_33 | PASS | - | 6431.8 | - | - | - |
| task_336 | PASS | - | 1075.3 | 7.0 | 204650.0 | 3429.0 |
| task_337 | PASS | - | 1921.1 | 5.0 | 115944.0 | 839.0 |
| task_361 | PASS | - | 971.8 | 6.0 | 215191.0 | 2365.0 |
| task_362 | PASS | - | 856.3 | 6.0 | 196408.0 | 2031.0 |
| task_371 | PASS | - | 1705.3 | 6.0 | 131304.0 | 1770.0 |
| task_409 | PASS | - | 1972.1 | 6.0 | 83997.0 | 1980.0 |
| task_43 | PASS | - | 179.3 | 8.0 | 228000.0 | 3371.0 |
| task_44 | PASS | - | 896.1 | - | - | - |
| task_85 | PASS | - | 487.9 | 7.0 | 303246.0 | 6534.0 |
| task_86 | PASS | - | 298.2 | 6.0 | 125946.0 | 1345.0 |
| task_87 | PASS | - | 553.3 | 7.0 | 104967.0 | 1619.0 |