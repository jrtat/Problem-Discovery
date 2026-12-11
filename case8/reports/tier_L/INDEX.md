# 轨迹索引（Tier L（16 单元 / 198 题））

每份 `reports/<组>/<key>.md` 是逐轮轨迹，`logs/<组>/<key>.json` 是同名完整记录（`messages` 里保留每轮的 system / user / assistant（含 reasoning 与工具参数）/ tool 返回）。

L 档：16 个 T1 单元（含 RelBench 的 rel-f1，仅 T1）+ 15 个 T2 单元 × 3 条件 = 61 次运行。T2 结果：none 86.6 / gold 92.1（p=0.011）/ pred 87.6（p=0.546）。

## T1 本体构造（16 份）

| 单元 | 报告 | 轮数 | 工具调用 | 用时(min) |
|---|---|---:|---:|---:|
| bi-bench/101102807 | [md](reports/build/bi-bench-101102807.md) | 44 | 53 | 6.2 |
| bi-bench/120119190 | [md](reports/build/bi-bench-120119190.md) | 85 | 91 | 12.4 |
| bi-bench/151159190 | [md](reports/build/bi-bench-151159190.md) | 83 | 89 | 10.6 |
| bi-bench/280113507 | [md](reports/build/bi-bench-280113507.md) | 87 | 95 | 14.9 |
| fdabench/app_store | [md](reports/build/fdabench-app_store.md) | 48 | 54 | 11.1 |
| fdabench/movielens | [md](reports/build/fdabench-movielens.md) | 29 | 36 | 7.6 |
| fdabench/professional_basketball | [md](reports/build/fdabench-professional_basketball.md) | 122 | 128 | 20.1 |
| fdabench/superstore | [md](reports/build/fdabench-superstore.md) | 36 | 48 | 9.0 |
| fdabench/world_development_indicators | [md](reports/build/fdabench-world_development_indicators.md) | 120 | 132 | 43.4 |
| kramabench/archeology | [md](reports/build/kramabench-archeology.md) | 88 | 115 | 16.3 |
| kramabench/astronomy | [md](reports/build/kramabench-astronomy.md) | 130 | 135 | 25.2 |
| kramabench/biomedical | [md](reports/build/kramabench-biomedical.md) | 134 | 155 | 70.1 |
| kramabench/environment | [md](reports/build/kramabench-environment.md) | 47 | 56 | 12.6 |
| kramabench/legal | [md](reports/build/kramabench-legal.md) | 235 | 234 | 31.2 |
| kramabench/wildfire | [md](reports/build/kramabench-wildfire.md) | 106 | 119 | 19.0 |
| relbench/rel-f1 | [md](reports/build/relbench-rel-f1.md) | 62 | 81 | 13.3 |

## T2 · 无本体（15 份）

| 单元 | 报告 | 轮数 | 工具调用 | 通过 | 用时(min) |
|---|---|---:|---:|---:|---:|
| bi-bench/101102807 | [md](reports/none/bi-bench-101102807__none.md) | 12 | 14 | 1/1 | 3.3 |
| bi-bench/120119190 | [md](reports/none/bi-bench-120119190__none.md) | 16 | 21 | 1/2 | 10.0 |
| bi-bench/151159190 | [md](reports/none/bi-bench-151159190__none.md) | 19 | 23 | 3/3 | 4.6 |
| bi-bench/280113507 | [md](reports/none/bi-bench-280113507__none.md) | 13 | 14 | 4/4 | 2.5 |
| fdabench/app_store | [md](reports/none/fdabench-app_store__none.md) | 72 | 72 | 9/12 | 24.2 |
| fdabench/movielens | [md](reports/none/fdabench-movielens__none.md) | 28 | 29 | 13/13 | 18.4 |
| fdabench/professional_basketball | [md](reports/none/fdabench-professional_basketball__none.md) | 43 | 43 | 15/19 | 12.8 |
| fdabench/superstore | [md](reports/none/fdabench-superstore__none.md) | 44 | 44 | 16/19 | 13.4 |
| fdabench/world_development_indicators | [md](reports/none/fdabench-world_development_indicators__none.md) | 34 | 35 | 23/26 | 9.0 |
| kramabench/archeology | [md](reports/none/kramabench-archeology__none.md) | 71 | 73 | 7/11 | 34.3 |
| kramabench/astronomy | [md](reports/none/kramabench-astronomy__none.md) | 132 | 134 | 9/11 | 29.3 |
| kramabench/biomedical | [md](reports/none/kramabench-biomedical__none.md) | 41 | 45 | 8/9 | 28.4 |
| kramabench/environment | [md](reports/none/kramabench-environment__none.md) | 67 | 70 | 18/19 | 19.3 |
| kramabench/legal | [md](reports/none/kramabench-legal__none.md) | 105 | 107 | 27/30 | 30.1 |
| kramabench/wildfire | [md](reports/none/kramabench-wildfire__none.md) | 113 | 115 | 17/19 | 44.0 |

## T2 · 金标本体（15 份）

| 单元 | 报告 | 轮数 | 工具调用 | 通过 | 用时(min) |
|---|---|---:|---:|---:|---:|
| bi-bench/101102807 | [md](reports/gold/bi-bench-101102807__gold.md) | 23 | 28 | 1/1 | 3.2 |
| bi-bench/120119190 | [md](reports/gold/bi-bench-120119190__gold.md) | 49 | 58 | 1/2 | 15.1 |
| bi-bench/151159190 | [md](reports/gold/bi-bench-151159190__gold.md) | 25 | 26 | 3/3 | 5.9 |
| bi-bench/280113507 | [md](reports/gold/bi-bench-280113507__gold.md) | 22 | 25 | 4/4 | 6.6 |
| fdabench/app_store | [md](reports/gold/fdabench-app_store__gold.md) | 33 | 39 | 10/12 | 14.0 |
| fdabench/movielens | [md](reports/gold/fdabench-movielens__gold.md) | 17 | 20 | 12/13 | 5.6 |
| fdabench/professional_basketball | [md](reports/gold/fdabench-professional_basketball__gold.md) | 35 | 39 | 14/19 | 17.8 |
| fdabench/superstore | [md](reports/gold/fdabench-superstore__gold.md) | 47 | 48 | 19/19 | 17.5 |
| fdabench/world_development_indicators | [md](reports/gold/fdabench-world_development_indicators__gold.md) | 30 | 32 | 23/26 | 12.2 |
| kramabench/archeology | [md](reports/gold/kramabench-archeology__gold.md) | 57 | 59 | 11/11 | 15.4 |
| kramabench/astronomy | [md](reports/gold/kramabench-astronomy__gold.md) | 187 | 190 | 9/11 | 35.3 |
| kramabench/biomedical | [md](reports/gold/kramabench-biomedical__gold.md) | 57 | 58 | 8/9 | 25.3 |
| kramabench/environment | [md](reports/gold/kramabench-environment__gold.md) | 58 | 62 | 19/19 | 13.9 |
| kramabench/legal | [md](reports/gold/kramabench-legal__gold.md) | 52 | 55 | 30/30 | 16.3 |
| kramabench/wildfire | [md](reports/gold/kramabench-wildfire__gold.md) | 96 | 99 | 17/19 | 39.7 |

## T2 · 自建本体（15 份）

| 单元 | 报告 | 轮数 | 工具调用 | 通过 | 用时(min) |
|---|---|---:|---:|---:|---:|
| bi-bench/101102807 | [md](reports/pred/bi-bench-101102807__pred_dsh-deepseek.md) | 11 | 13 | 1/1 | 2.7 |
| bi-bench/120119190 | [md](reports/pred/bi-bench-120119190__pred_dsh-deepseek.md) | 17 | 17 | 1/2 | 2.2 |
| bi-bench/151159190 | [md](reports/pred/bi-bench-151159190__pred_dsh-deepseek.md) | 27 | 27 | 3/3 | 7.1 |
| bi-bench/280113507 | [md](reports/pred/bi-bench-280113507__pred_dsh-deepseek.md) | 17 | 19 | 4/4 | 5.8 |
| fdabench/app_store | [md](reports/pred/fdabench-app_store__pred_dsh-deepseek.md) | 22 | 24 | 9/12 | 7.5 |
| fdabench/movielens | [md](reports/pred/fdabench-movielens__pred_dsh-deepseek.md) | 30 | 31 | 12/13 | 11.2 |
| fdabench/professional_basketball | [md](reports/pred/fdabench-professional_basketball__pred_dsh-deepseek.md) | 115 | 117 | 15/19 | 37.0 |
| fdabench/superstore | [md](reports/pred/fdabench-superstore__pred_dsh-deepseek.md) | 27 | 30 | 15/19 | 12.1 |
| fdabench/world_development_indicators | [md](reports/pred/fdabench-world_development_indicators__pred_dsh-deepseek.md) | 37 | 37 | 23/26 | 7.5 |
| kramabench/archeology | [md](reports/pred/kramabench-archeology__pred_dsh-deepseek.md) | 33 | 36 | 9/11 | 17.6 |
| kramabench/astronomy | [md](reports/pred/kramabench-astronomy__pred_dsh-deepseek.md) | 156 | 167 | 10/11 | 53.9 |
| kramabench/biomedical | [md](reports/pred/kramabench-biomedical__pred_dsh-deepseek.md) | 65 | 67 | 7/9 | 26.5 |
| kramabench/environment | [md](reports/pred/kramabench-environment__pred_dsh-deepseek.md) | 62 | 62 | 18/19 | 10.5 |
| kramabench/legal | [md](reports/pred/kramabench-legal__pred_dsh-deepseek.md) | 87 | 88 | 29/30 | 30.0 |
| kramabench/wildfire | [md](reports/pred/kramabench-wildfire__pred_dsh-deepseek.md) | 86 | 86 | 17/19 | 41.8 |

共 61 份轨迹。
