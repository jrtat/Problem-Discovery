# v0.1 vs v0.2（同 21 题）

- v0.1: 0/21 = 0.0000；用时合计 895.5 分钟；轮数合计 109；输入 token 3,214,615；输出 token 58,940
- v0.2: 5/21 = 0.2381；用时合计 667.2 分钟；轮数合计 244；输入 token 13,305,724；输出 token 284,319

## error_code 分布

| error_code | v0.1 | v0.2 |
|---|---:|---:|
| （PASS） | 0 | 5 |
| column_count_mismatch | 7 | 4 |
| missing_prediction | 2 | 0 |
| relation_mismatch | 6 | 6 |
| row_count_mismatch | 2 | 3 |
| type_normalization_failed | 4 | 3 |

## 逐题对比

| task | v0.1 | v0.2 | 用时 v0.1→v0.2 (s) | 轮数 v0.1→v0.2 |
|---|---|---|---|---|
| task_35 | type_normalization_failed | type_normalization_failed | 4028.7 → 616.4 | 6.0 → 15 |
| task_58 | relation_mismatch | PASS | 1148.2 → 1380.5 | 24.0 → 11 |
| task_103 | relation_mismatch | relation_mismatch | 1095.9 → 363.2 | 6.0 → 7 |
| task_129 | row_count_mismatch | row_count_mismatch | 4455.3 → 2282.6 | nan → 45 |
| task_168 | type_normalization_failed | PASS | 7689.3 → 4652.0 | 5.0 → 7 |
| task_182 | column_count_mismatch | column_count_mismatch | 2205.3 → 2463.8 | nan → 10 |
| task_196 | relation_mismatch | relation_mismatch | 125.5 → 101.7 | 5.0 → 9 |
| task_200 | column_count_mismatch | relation_mismatch | 7728.5 → 6546.5 | 6.0 → 8 |
| task_208 | column_count_mismatch | column_count_mismatch | 2921.5 → 1692.4 | 4.0 → 7 |
| task_257 | relation_mismatch | relation_mismatch | 163.3 → 836.4 | 5.0 → 9 |
| task_259 | relation_mismatch | relation_mismatch | 1335.8 → 474.8 | 7.0 → 12 |
| task_279 | missing_prediction | PASS | 3570.4 → 3155.0 | 2.0 → 15 |
| task_300 | missing_prediction | row_count_mismatch | 5334.6 → 2165.2 | 0.0 → 8 |
| task_322 | column_count_mismatch | column_count_mismatch | 1405.6 → 470.3 | nan → 10 |
| task_328 | column_count_mismatch | PASS | 1552.2 → 3253.9 | 8.0 → 8 |
| task_378 | relation_mismatch | relation_mismatch | 870.3 → 407.2 | nan → 11 |
| task_380 | row_count_mismatch | row_count_mismatch | 1308.8 → 1320.3 | 8.0 → 11 |
| task_382 | column_count_mismatch | column_count_mismatch | 503.3 → 641.4 | 5.0 → 6 |
| task_389 | type_normalization_failed | type_normalization_failed | 3596.8 → 3978.0 | 5.0 → 11 |
| task_391 | column_count_mismatch | PASS | 248.6 → 154.1 | 6.0 → 6 |
| task_402 | type_normalization_failed | type_normalization_failed | 2439.7 → 3077.6 | 7.0 → 18 |
