# 轨迹索引（Tier M（10 单元 / 156 题））

每份 `reports/<组>/<key>.md` 是逐轮轨迹，`logs/<组>/<key>.json` 是同名完整记录（`messages` 里保留每轮的 system / user / assistant（含 reasoning 与工具参数）/ tool 返回）。

M 档：10 个 T1 单元 + 10 个 T2 单元 × 3 条件 = 40 次运行。其中 6 个单元与 S 档是同一批运行（本目录给出完整 10 单元视图），其余 4 个为 M 档新增。T2 结果：none 81.1 / gold 91.5 / pred 83.5。

## T1 本体构造（10 份）

| 单元 | 报告 | 轮数 | 工具调用 | 用时(min) |
|---|---|---:|---:|---:|
| bi-bench/101102807 | [md](reports/build/bi-bench-101102807.md) | 34 | 40 | 6.9 |
| bi-bench/151159190 | [md](reports/build/bi-bench-151159190.md) | 70 | 75 | 12.6 |
| fdabench/professional_basketball | [md](reports/build/fdabench-professional_basketball.md) | 64 | 82 | 17.3 |
| fdabench/superstore | [md](reports/build/fdabench-superstore.md) | 39 | 48 | 9.0 |
| fdabench/world_development_indicators | [md](reports/build/fdabench-world_development_indicators.md) | 83 | 88 | 11.7 |
| kramabench/archeology | [md](reports/build/kramabench-archeology.md) | 39 | 54 | 14.7 |
| kramabench/biomedical | [md](reports/build/kramabench-biomedical.md) | 105 | 121 | 46.1 |
| kramabench/environment | [md](reports/build/kramabench-environment.md) | 124 | 135 | 22.8 |
| kramabench/legal | [md](reports/build/kramabench-legal.md) | 236 | 248 | 34.0 |
| kramabench/wildfire | [md](reports/build/kramabench-wildfire.md) | 155 | 167 | 27.2 |

## T2 · 无本体（10 份）

| 单元 | 报告 | 轮数 | 工具调用 | 通过 | 用时(min) |
|---|---|---:|---:|---:|---:|
| bi-bench/101102807 | [md](reports/none/bi-bench-101102807__none.md) | 14 | 16 | 1/1 | 1.8 |
| bi-bench/151159190 | [md](reports/none/bi-bench-151159190__none.md) | 29 | 30 | 3/3 | 3.2 |
| fdabench/professional_basketball | [md](reports/none/fdabench-professional_basketball__none.md) | 38 | 37 | 13/19 | 13.1 |
| fdabench/superstore | [md](reports/none/fdabench-superstore__none.md) | 64 | 67 | 13/19 | 24.5 |
| fdabench/world_development_indicators | [md](reports/none/fdabench-world_development_indicators__none.md) | 46 | 47 | 23/26 | 10.1 |
| kramabench/archeology | [md](reports/none/kramabench-archeology__none.md) | 24 | 39 | 7/11 | 9.9 |
| kramabench/biomedical | [md](reports/none/kramabench-biomedical__none.md) | 46 | 61 | 6/9 | 27.4 |
| kramabench/environment | [md](reports/none/kramabench-environment__none.md) | 100 | 107 | 18/19 | 17.3 |
| kramabench/legal | [md](reports/none/kramabench-legal__none.md) | 64 | 71 | 25/30 | 22.5 |
| kramabench/wildfire | [md](reports/none/kramabench-wildfire__none.md) | 80 | 86 | 17/19 | 22.6 |

## T2 · 金标本体（10 份）

| 单元 | 报告 | 轮数 | 工具调用 | 通过 | 用时(min) |
|---|---|---:|---:|---:|---:|
| bi-bench/101102807 | [md](reports/gold/bi-bench-101102807__gold.md) | 11 | 15 | 1/1 | 1.3 |
| bi-bench/151159190 | [md](reports/gold/bi-bench-151159190__gold.md) | 33 | 36 | 3/3 | 3.6 |
| fdabench/professional_basketball | [md](reports/gold/fdabench-professional_basketball__gold.md) | 44 | 74 | 14/19 | 10.2 |
| fdabench/superstore | [md](reports/gold/fdabench-superstore__gold.md) | 35 | 38 | 18/19 | 12.2 |
| fdabench/world_development_indicators | [md](reports/gold/fdabench-world_development_indicators__gold.md) | 27 | 29 | 23/26 | 5.7 |
| kramabench/archeology | [md](reports/gold/kramabench-archeology__gold.md) | 33 | 53 | 11/11 | 68.8 |
| kramabench/biomedical | [md](reports/gold/kramabench-biomedical__gold.md) | 60 | 62 | 8/9 | 34.0 |
| kramabench/environment | [md](reports/gold/kramabench-environment__gold.md) | 106 | 111 | 19/19 | 19.2 |
| kramabench/legal | [md](reports/gold/kramabench-legal__gold.md) | 77 | 77 | 28/30 | 11.2 |
| kramabench/wildfire | [md](reports/gold/kramabench-wildfire__gold.md) | 74 | 75 | 18/19 | 74.3 |

## T2 · 自建本体（10 份）

| 单元 | 报告 | 轮数 | 工具调用 | 通过 | 用时(min) |
|---|---|---:|---:|---:|---:|
| bi-bench/101102807 | [md](reports/pred/bi-bench-101102807__pred_dsh-deepseek.md) | 14 | 19 | 1/1 | 1.8 |
| bi-bench/151159190 | [md](reports/pred/bi-bench-151159190__pred_dsh-deepseek.md) | 15 | 15 | 3/3 | 3.0 |
| fdabench/professional_basketball | [md](reports/pred/fdabench-professional_basketball__pred_dsh-deepseek.md) | 63 | 66 | 15/19 | 69.8 |
| fdabench/superstore | [md](reports/pred/fdabench-superstore__pred_dsh-deepseek.md) | 54 | 61 | 16/19 | 74.5 |
| fdabench/world_development_indicators | [md](reports/pred/fdabench-world_development_indicators__pred_dsh-deepseek.md) | 45 | 44 | 22/26 | 9.0 |
| kramabench/archeology | [md](reports/pred/kramabench-archeology__pred_dsh-deepseek.md) | 29 | 46 | 4/11 | 11.6 |
| kramabench/biomedical | [md](reports/pred/kramabench-biomedical__pred_dsh-deepseek.md) | 65 | 65 | 8/9 | 52.6 |
| kramabench/environment | [md](reports/pred/kramabench-environment__pred_dsh-deepseek.md) | 90 | 96 | 18/19 | 12.7 |
| kramabench/legal | [md](reports/pred/kramabench-legal__pred_dsh-deepseek.md) | 62 | 64 | 26/30 | 68.7 |
| kramabench/wildfire | [md](reports/pred/kramabench-wildfire__pred_dsh-deepseek.md) | 71 | 74 | 17/19 | 20.8 |

共 40 份轨迹。
