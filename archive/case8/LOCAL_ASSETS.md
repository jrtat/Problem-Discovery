# 本地资产（不入库，但要留着）

GitHub 上只有代码、轨迹和评分产物。**数据湖、数据包、原始运行树都在本地 `_artifacts/`**，
被 `.gitignore` 排除，不会上传，但一直保留。

```
case8/
├── OntologyBench/            官方基准代码
├── agents/ configs/ docs/    DSH 适配器、流水线、文档
├── logs/ reports/ results/   轨迹与评分产物
└── _artifacts/               ← 本地资产（不入库）
    ├── eob-lake/             13.4 GB  脱敏数据湖：109 单元 / 2748 文件  ← 数据源
    ├── OntologyBench-Data/    287 MB  官方数据包：311 题 + 109 份金标本体  ← 题目
    ├── eob-lake-cache/       26.5 GB  建湖缓存（可删）
    ├── eob-lake-cache-kb/     0.4 GB  KramaBench 构建缓存（可删）
    └── runs/
        ├── m/                62 MB    这批结果的原始运行树（t1_all / t2_all，10 单元）
        ├── pilot/             1 MB    两个标定实验
        └── _sessions/        270 MB   DSH 会话 JSONL（logs/ 由它渲染）
```

## 题目

| 文件 | 内容 |
|---|---|
| `_artifacts/OntologyBench-Data/downstream/questions.jsonl` | 311 题：`qid`/`dataset`/`unit`/`question`/`answer_type`/`gt` 或 `gt_tables`/`gt_variants`/`judgment`/`eval_kind` |
| `…/downstream/questions_blind.jsonl` | 去掉金标的版本（T3 用） |
| `…/gold-ontology/<dataset>/<unit>/*.yaml` | 每单元三份金标本体（S/M/O 三层 Ossie） |
| `…/evaluation/gold_to_lake.jsonl` | 金标里的原始路径 → 脱敏 lake 文件的映射 |
| `…/evaluation/scoring_exclusions.json` | 判分排除表（`ambiguous` / `unsure` 的题） |
| `…/splits/splits.json` | T3 的 train / same-unit / cross-unit 划分 |

本仓库跑过的 156 题已整理成 [`docs/QUESTIONS.md`](docs/QUESTIONS.md)（含题面与数据文件清单）；
全量 311 题按单元统计也在那一份里。

## 数据源

```
_artifacts/eob-lake/<dataset>/<unit>/     # 109 个单元
```

- `bi-bench/*`：CSV（Power BI 工程导出）
- `fdabench/*`：Parquet（BIRD SQLite 导出）
- `kramabench/*`：多格式（csv / xlsx / npz / 文本 / 二进制）
- `relbench/*`：Parquet（关系库）

掩码后的数据**没有 schema、主外键、列描述、下游题**——这是基准的设计，不要拿原始上游去对。
文件级指纹（sha256 + 来源 URL）在 `OntologyBench/lake_build/manifest.jsonl`。

## 原始运行树

```
_artifacts/runs/m/
├── t1_all/runs/dsh-deepseek/<dataset>-<unit>/{eob,cli-info.json,run.json,transcript.jsonl}
└── t2_all/<条件>/<dataset>-<unit>/{answers,run.json,transcript.jsonl,stderr.log}
```

`t1_all` / `t2_all` 是 10 单元的合并视图，与仓库里 `results/` 对应；`t1` / `t2` 是当时增量跑的那 4 个单元。

> 每个 run 的 `work/`（工作副本，含 `tasks.json` 与 lake 拷贝）在结束时被 runner 删掉了。
> 题目本身在 `questions.jsonl`，给 agent 的完整提示词在 `reports/*.md` 的「任务」一节。

## 删了怎么恢复

见 [`DATA.md`](DATA.md)：`build_lake.py --lite` 约 1 小时，`snapshot_download` 约 1 小时。
`eob-lake-cache*` 只是下载缓存，删掉不影响任何东西，只是重建时要重新下载 13 GB。
