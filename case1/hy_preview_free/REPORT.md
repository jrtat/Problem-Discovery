# DataSpace 公开 60 题 · 逐题报告

- 运行目录：`run60s-merged`
- 官方 evaluator：task_accuracy = **32/60 = 0.5333**
- 用时合计：944.9 分钟；轮数合计 560

## 失败的题

| task | error_code | gold 形状 | pred 形状 | 首个不一致 | 用时(s) | 轮数 |
|---|---|---|---|---|---|---|
| task_103 | relation_mismatch | 23×2 | 23×2 | r1c1 gold='兔宝宝' pred='金信诺'; r1c2 gold='用于公司偿还银行贷款和补充流动资金' pred='用于信丰金信诺安泰诺高新技术有限公司年产168万平方 | 957.9 | 6 |
| task_123 | relation_mismatch | 1×1 | 1×1 | r1c1 gold='4' pred='2' | 1002.6 | 17 |
| task_129 | row_count_mismatch | 4×2 | 5×2 | shape 不一致 gold=(4, 2) pred=(5, 2) | 2840.2 | 27 |
| task_168 | type_normalization_failed | 30×1 | 30×1 | r1c1 gold='1473950' pred='1,473,950元'; r2c1 gold='1678320' pred='1,678,320元'; r3c1 gold='1 | 208.2 | 6 |
| task_182 | relation_mismatch | 12×2 | 12×2 | r1c1 gold='招商富时中国A' pred='招商富时中国A-H50指数型证券投资基金(LOF)A类'; r1c2 gold='追求对标的指数的有效跟踪，力争年跟踪误差不超过 | 619.4 | 11 |
| task_196 | relation_mismatch | 47×1 | 47×1 | r1c1 gold='泰达效率' pred='南方瑞合三年定期开放混合型发起式证券投资基金(LOF)'; r2c1 gold='大成恒生中小A' pred='中欧汇选一年封闭运作混 | 249.9 | 6 |
| task_200 | column_count_mismatch | 9×1 | 9×2 | shape 不一致 gold=(9, 1) pred=(9, 2) | 889.9 | 7 |
| task_208 | column_count_mismatch | 1×2 | 1×1 | shape 不一致 gold=(1, 2) pred=(1, 1) | 210.3 | 7 |
| task_257 | relation_mismatch | 17×2 | 17×2 | r1c1 gold='天治中国制造2025' pred='大成景安短融债券基金'; r2c1 gold='工银瑞信文体产业股票' pred='信达澳银新能源产业股票基金'; r3c | 709.3 | 7 |
| task_259 | relation_mismatch | 12962×2 | 12962×2 | r1c1 gold='国都多策略' pred='国都多策略混合'; r2c1 gold='国都量化' pred='国都量化精选混合'; r3c1 gold='国都驱动' pred= | 604.1 | 6 |
| task_279 | relation_mismatch | 1×2 | 1×2 | r1c1 gold='博时可转债ETF' pred='工银四季'; r1c2 gold='邓欣雨' pred='何秀红' | 2341.7 | 10 |
| task_285 | relation_mismatch | 1×1 | 1×1 | r1c1 gold='42' pred='0' | 1557.8 | 21 |
| task_300 | row_count_mismatch | 50×1 | 49×1 | shape 不一致 gold=(50, 1) pred=(49, 1) | 3431.7 | 8 |
| task_322 | column_count_mismatch | 331×2 | 331×1 | shape 不一致 gold=(331, 2) pred=(331, 1) | 271.2 | 9 |
| task_328 | row_count_mismatch | 4×3 | 0×3 | shape 不一致 gold=(4, 3) pred=(0, 3) | 1419.5 | 16 |
| task_329 | column_count_mismatch | 1×1 | 1×2 | shape 不一致 gold=(1, 1) pred=(1, 2) | 114.7 | 7 |
| task_337 | row_count_mismatch | 1×1 | 4×1 | shape 不一致 gold=(1, 1) pred=(4, 1) | 389.9 | 9 |
| task_35 | type_normalization_failed | 3×3 | 3×3 | r1c1 gold='2004-01-31' pred='2004年1月31日'; r1c2 gold='7015331.0' pred='7,015,331.0'; r1c3 g | 308.4 | 8 |
| task_362 | relation_mismatch | 306×1 | 306×1 | r1c1 gold='博时主题' pred='融通巨潮100指数证券投资基金(LOF)A/B类'; r2c1 gold='南方积配' pred='银华内需精选混合型证券投资基金(L | 1366.2 | 7 |
| task_371 | relation_mismatch | 12962×2 | 12962×2 | r1c1 gold='国都多策略' pred='国都多策略混合'; r2c1 gold='国都量化' pred='国都量化精选混合'; r3c1 gold='国都驱动' pred= | 842.8 | 5 |
| task_378 | relation_mismatch | 1×1 | 1×1 | r1c1 gold='1' pred='90' | 914.1 | 8 |
| task_380 | row_count_mismatch | 1×1 | 4×1 | shape 不一致 gold=(1, 1) pred=(4, 1) | 618.2 | 7 |
| task_382 | column_count_mismatch | 1×1 | 1×2 | shape 不一致 gold=(1, 1) pred=(1, 2) | 1208.1 | 7 |
| task_389 | row_count_mismatch | 50×3 | 107×3 | shape 不一致 gold=(50, 3) pred=(107, 3) | 1265.9 | 11 |
| task_391 | column_count_mismatch | 1×5 | 1×4 | shape 不一致 gold=(1, 5) pred=(1, 4) | 119.0 | 5 |
| task_402 | relation_mismatch | 1×3 | 1×3 | r1c3 gold='2.3388' pred='0.023388' | 1926.7 | 47 |
| task_409 | relation_mismatch | 1×1 | 1×1 | r1c1 gold='3' pred='7' | 674.4 | 15 |
| task_58 | relation_mismatch | 50×6 | 50×6 | r5c6 gold='690.90' pred='690.9'; r9c4 gold='707.00' pred='707.0'; r17c1 gold='上海市' pred='青 | 985.8 | 9 |

## 通过 / 失败的题

| task | 结果 | error_code | 用时(s) | 轮数 | in_tok | out_tok |
|---|---|---|---|---|---|---|
| task_103 | FAIL | relation_mismatch | 957.9 | 6 | 251736 | 3562 |
| task_123 | FAIL | relation_mismatch | 1002.6 | 17 | 802492 | 10996 |
| task_129 | FAIL | row_count_mismatch | 2840.2 | 27 | 1177481 | 17666 |
| task_168 | FAIL | type_normalization_failed | 208.2 | 6 | 123387 | 1355 |
| task_182 | FAIL | relation_mismatch | 619.4 | 11 | 359065 | 7588 |
| task_196 | FAIL | relation_mismatch | 249.9 | 6 | 134213 | 1536 |
| task_200 | FAIL | column_count_mismatch | 889.9 | 7 | 147751 | 3689 |
| task_208 | FAIL | column_count_mismatch | 210.3 | 7 | 155096 | 2407 |
| task_257 | FAIL | relation_mismatch | 709.3 | 7 | 153633 | 1509 |
| task_259 | FAIL | relation_mismatch | 604.1 | 6 | 123572 | 2043 |
| task_279 | FAIL | relation_mismatch | 2341.7 | 10 | 465480 | 12213 |
| task_285 | FAIL | relation_mismatch | 1557.8 | 21 | 590582 | 9970 |
| task_300 | FAIL | row_count_mismatch | 3431.7 | 8 | 368439 | 4213 |
| task_322 | FAIL | column_count_mismatch | 271.2 | 9 | 254484 | 2397 |
| task_328 | FAIL | row_count_mismatch | 1419.5 | 16 | 793569 | 20031 |
| task_329 | FAIL | column_count_mismatch | 114.7 | 7 | 99995 | 1883 |
| task_337 | FAIL | row_count_mismatch | 389.9 | 9 | 264406 | 7403 |
| task_35 | FAIL | type_normalization_failed | 308.4 | 8 | 169551 | 3060 |
| task_362 | FAIL | relation_mismatch | 1366.2 | 7 | 159836 | 4319 |
| task_371 | FAIL | relation_mismatch | 842.8 | 5 | 97815 | 2178 |
| task_378 | FAIL | relation_mismatch | 914.1 | 8 | 345953 | 5723 |
| task_380 | FAIL | row_count_mismatch | 618.2 | 7 | 141268 | 3139 |
| task_382 | FAIL | column_count_mismatch | 1208.1 | 7 | 265032 | 3925 |
| task_389 | FAIL | row_count_mismatch | 1265.9 | 11 | 511246 | 10381 |
| task_391 | FAIL | column_count_mismatch | 119.0 | 5 | 90416 | 1584 |
| task_402 | FAIL | relation_mismatch | 1926.7 | 47 | 2959672 | 28950 |
| task_409 | FAIL | relation_mismatch | 674.4 | 15 | 278301 | 7875 |
| task_58 | FAIL | relation_mismatch | 985.8 | 9 | 263829 | 8399 |
| task_10 | PASS | - | 626.8 | 8 | 190633 | 3813 |
| task_102 | PASS | - | 932.8 | 6 | 298153 | 12461 |
| task_111 | PASS | - | 2619.1 | 19 | 1267962 | 24894 |
| task_127 | PASS | - | 327.7 | 7 | 81738 | 1268 |
| task_128 | PASS | - | 599.8 | 7 | 283097 | 1856 |
| task_133 | PASS | - | 685.3 | 6 | 161363 | 875 |
| task_140 | PASS | - | 1071.4 | 4 | 80460 | 596 |
| task_159 | PASS | - | 314.7 | 7 | 206115 | 2191 |
| task_166 | PASS | - | 1132.6 | 9 | 227977 | 3301 |
| task_18 | PASS | - | 1473.2 | 6 | 164687 | 3348 |
| task_184 | PASS | - | 1046.3 | 6 | 244287 | 2607 |
| task_199 | PASS | - | 1619.7 | 6 | 254292 | 1382 |
| task_215 | PASS | - | 2838.1 | 8 | 394257 | 7401 |
| task_23 | PASS | - | 541.9 | 17 | 622237 | 5599 |
| task_24 | PASS | - | 361.0 | 6 | 213749 | 2136 |
| task_263 | PASS | - | 530.7 | 7 | 269194 | 1186 |
| task_264 | PASS | - | 665.5 | 6 | 99088 | 1022 |
| task_267 | PASS | - | 707.0 | 4 | 76624 | 510 |
| task_269 | PASS | - | 1178.3 | 5 | 96263 | 737 |
| task_298 | PASS | - | 528.5 | 8 | 333839 | 3284 |
| task_312 | PASS | - | 614.1 | 6 | 191329 | 1896 |
| task_326 | PASS | - | 765.7 | 5 | 92429 | 1070 |
| task_33 | PASS | - | 2576.2 | 23 | 787524 | 9453 |
| task_336 | PASS | - | 525.0 | 5 | 160588 | 3687 |
| task_361 | PASS | - | 977.2 | 8 | 319694 | 4515 |
| task_398 | PASS | - | 1163.9 | 12 | 609142 | 7941 |
| task_43 | PASS | - | 119.8 | 8 | 220242 | 3423 |
| task_44 | PASS | - | 340.4 | 6 | 80028 | 2674 |
| task_48 | PASS | - | 377.7 | 6 | 163864 | 2296 |
| task_85 | PASS | - | 695.7 | 6 | 238563 | 3846 |
| task_86 | PASS | - | 363.0 | 7 | 143328 | 1865 |
| task_87 | PASS | - | 326.6 | 7 | 88512 | 1795 |