# 轨迹索引（OntologyBench（DSH））

每份 `<组>/<key>.md` 是逐轮轨迹（本文件所在目录），`logs/<组>/<key>.json` 是同名完整记录（`messages` 里保留每轮的 system / user / assistant（含 reasoning 与工具参数）/ tool 返回）。

10 个单元、156 道题：三种本体条件（none / gold / pred）各 10 份，加 10 次 T1 本体构造，共 40 份轨迹。

## T1 本体构造（10 份）

| 单元 | 报告 | 轮数 | 工具调用 | 用时(min) |
|---|---|---:|---:|---:|
| bi-bench/101102807 | [md](build/bi-bench-101102807.md) | 34 | 40 | 6.9 |
| bi-bench/151159190 | [md](build/bi-bench-151159190.md) | 70 | 75 | 12.6 |
| fdabench/professional_basketball | [md](build/fdabench-professional_basketball.md) | 64 | 82 | 17.3 |
| fdabench/superstore | [md](build/fdabench-superstore.md) | 39 | 48 | 9.0 |
| fdabench/world_development_indicators | [md](build/fdabench-world_development_indicators.md) | 83 | 88 | 11.7 |
| kramabench/archeology | [md](build/kramabench-archeology.md) | 39 | 54 | 14.7 |
| kramabench/biomedical | [md](build/kramabench-biomedical.md) | 105 | 121 | 46.1 |
| kramabench/environment | [md](build/kramabench-environment.md) | 124 | 135 | 22.8 |
| kramabench/legal | [md](build/kramabench-legal.md) | 236 | 248 | 34.0 |
| kramabench/wildfire | [md](build/kramabench-wildfire.md) | 155 | 167 | 27.2 |

## T2 · 无本体（10 份）

| 单元 | 报告 | 轮数 | 工具调用 | 通过 | 用时(min) |
|---|---|---:|---:|---:|---:|
| bi-bench/101102807 | [md](none/bi-bench-101102807__none.md) | 14 | 16 | 1/1 | 1.8 |
| bi-bench/151159190 | [md](none/bi-bench-151159190__none.md) | 29 | 30 | 3/3 | 3.2 |
| fdabench/professional_basketball | [md](none/fdabench-professional_basketball__none.md) | 38 | 37 | 13/19 | 13.1 |
| fdabench/superstore | [md](none/fdabench-superstore__none.md) | 64 | 67 | 13/19 | 24.5 |
| fdabench/world_development_indicators | [md](none/fdabench-world_development_indicators__none.md) | 46 | 47 | 23/26 | 10.1 |
| kramabench/archeology | [md](none/kramabench-archeology__none.md) | 24 | 39 | 7/11 | 9.9 |
| kramabench/biomedical | [md](none/kramabench-biomedical__none.md) | 46 | 61 | 6/9 | 27.4 |
| kramabench/environment | [md](none/kramabench-environment__none.md) | 100 | 107 | 18/19 | 17.3 |
| kramabench/legal | [md](none/kramabench-legal__none.md) | 64 | 71 | 25/30 | 22.5 |
| kramabench/wildfire | [md](none/kramabench-wildfire__none.md) | 80 | 86 | 17/19 | 22.6 |

## T2 · 金标本体（10 份）

| 单元 | 报告 | 轮数 | 工具调用 | 通过 | 用时(min) |
|---|---|---:|---:|---:|---:|
| bi-bench/101102807 | [md](gold/bi-bench-101102807__gold.md) | 11 | 15 | 1/1 | 1.3 |
| bi-bench/151159190 | [md](gold/bi-bench-151159190__gold.md) | 33 | 36 | 3/3 | 3.6 |
| fdabench/professional_basketball | [md](gold/fdabench-professional_basketball__gold.md) | 44 | 74 | 14/19 | 10.2 |
| fdabench/superstore | [md](gold/fdabench-superstore__gold.md) | 35 | 38 | 18/19 | 12.2 |
| fdabench/world_development_indicators | [md](gold/fdabench-world_development_indicators__gold.md) | 27 | 29 | 23/26 | 5.7 |
| kramabench/archeology | [md](gold/kramabench-archeology__gold.md) | 33 | 53 | 11/11 | 68.8 |
| kramabench/biomedical | [md](gold/kramabench-biomedical__gold.md) | 60 | 62 | 8/9 | 34.0 |
| kramabench/environment | [md](gold/kramabench-environment__gold.md) | 106 | 111 | 19/19 | 19.2 |
| kramabench/legal | [md](gold/kramabench-legal__gold.md) | 77 | 77 | 28/30 | 11.2 |
| kramabench/wildfire | [md](gold/kramabench-wildfire__gold.md) | 74 | 75 | 18/19 | 74.3 |

## T2 · 自建本体（10 份）

| 单元 | 报告 | 轮数 | 工具调用 | 通过 | 用时(min) |
|---|---|---:|---:|---:|---:|
| bi-bench/101102807 | [md](pred/bi-bench-101102807__pred_dsh-deepseek.md) | 14 | 19 | 1/1 | 1.8 |
| bi-bench/151159190 | [md](pred/bi-bench-151159190__pred_dsh-deepseek.md) | 15 | 15 | 3/3 | 3.0 |
| fdabench/professional_basketball | [md](pred/fdabench-professional_basketball__pred_dsh-deepseek.md) | 63 | 66 | 15/19 | 69.8 |
| fdabench/superstore | [md](pred/fdabench-superstore__pred_dsh-deepseek.md) | 54 | 61 | 16/19 | 74.5 |
| fdabench/world_development_indicators | [md](pred/fdabench-world_development_indicators__pred_dsh-deepseek.md) | 45 | 44 | 22/26 | 9.0 |
| kramabench/archeology | [md](pred/kramabench-archeology__pred_dsh-deepseek.md) | 29 | 46 | 4/11 | 11.6 |
| kramabench/biomedical | [md](pred/kramabench-biomedical__pred_dsh-deepseek.md) | 65 | 65 | 8/9 | 52.6 |
| kramabench/environment | [md](pred/kramabench-environment__pred_dsh-deepseek.md) | 90 | 96 | 18/19 | 12.7 |
| kramabench/legal | [md](pred/kramabench-legal__pred_dsh-deepseek.md) | 62 | 64 | 26/30 | 68.7 |
| kramabench/wildfire | [md](pred/kramabench-wildfire__pred_dsh-deepseek.md) | 71 | 74 | 17/19 | 20.8 |

共 40 份轨迹。
