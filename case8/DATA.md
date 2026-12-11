# 数据获取

本仓库只放代码、轨迹与评分产物；**数据湖与 HF 数据包不入库**（体积 + 第三方许可）。
两步即可重建，合计约 3 小时、约 20 GB 磁盘（含缓存）。

## 1. 脱敏数据湖 `eob-lake/`

原始 lake 不随包分发，要从四个上游重建（BI-Bench 的 GitHub LFS、BIRD 的 `train.zip`、
RelBench v1/v2、KramaBench 的 tarball），构建脚本会逐文件校验 sha256。

```powershell
cd OntologyBench\lake_build
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt        # pyarrow + numpy

# --lite 跳过三个最大单元（rel-amazon 5.2 GB、rel-ratebeer 1.9 GB、world_development_indicators 28 MB）
.\.venv\Scripts\python build_lake.py `
  --out   D:\DSH\final_task_find_problem\Problem Discovery\case8\_artifacts\eob-lake `
  --cache D:\DSH\final_task_find_problem\Problem Discovery\case8\_artifacts\eob-lake-cache `
  --jobs 8 --lite --relbench-v2-fallback
```

| 项 | 值 |
|---|---|
| 产物 | 2748 个文件 / 13.35 GB |
| 峰值缓存 | 约 27 GB（完成后可删 `--cache`） |
| 耗时 | 约 2 小时（BIRD 8.9 GB 下载 + 9.3 GB 解压是主要开销） |
| 校验 | 2610 个 sha256 完全一致、128 个内容一致、10 个不同（见下） |

**关于那 10 个「不同」**：`--relbench-v2-fallback` 会让 rel-arxiv（3 个文件）与 rel-ratebeer（7 个文件）
从 HF 镜像 `stanford-star/relbench-v2-extra` 取，官方 pin 的是 Stanford 下载服务器的包，
两者的 Parquet 行序不同 → sha256 不同但内容哈希一致。不影响任何 T1/T2 评分
（rel-arxiv 只做 T1，rel-ratebeer 被 `--lite` 跳过）。

构建脚本的 verify 在 Windows 上还会把所有文件报成 `extra`（路径分隔符 `/` 与 `\` 的显示问题），
判据看 `sha256 identical` 是否接近文件总数即可。

## 2. 数据包 `OntologyBench-Data/`

```powershell
python -c "from huggingface_hub import snapshot_download as s; s('Eason-nuo/OntologyBench', repo_type='dataset', local_dir=r'D:\...\OntologyBench-Data')"
```

| 目录 | 内容 | 大小 |
|---|---|---:|
| `downstream/` | `questions.jsonl`（311 题）+ `questions_blind.jsonl` | 2.8 MB |
| `evaluation/` | `gold_to_lake.jsonl`、`scoring_exclusions.json`、`subjective_v2_slice.jsonl` | 4.9 MB |
| `gold-ontology/` | 109 个单元 × 3 层金标 YAML | 约 15 MB |
| `predicted-ontologies/` | 论文 21 组配置的产出 | 约 5 MB |
| `splits/` | T3 的 train/same-unit/cross-unit 划分 | 0.24 MB |

许可：**CC BY-NC-SA 4.0**（非商业、相同方式共享）。因此不入库，按需下载。

> 注意：`questions.jsonl` 的 311 题里有 47 题标了 `gold_wrong`（金标被修正）、12 题 `ambiguous`、
> 1 题 `unsure`；判分只看 `gt`（修正后的值）与 `gt_variants`，不要自己从上游重算。
> FDABench / BI-Bench 的金标在 `gt_tables` 字段，KramaBench 在 `gt` 字段。

## 3. 环境变量

```powershell
$env:COMMANDCODE_API_KEY = 'user_...'      # Command Code 网关（插件路由 commandcode）
# 或千问 Token Plan：
$env:QIANWEN_TOKEN_PLAN_PERSONAL_API_KEY = 'sk-sp-...'
```

`agents/` 下的 runner 通过 `DSH_PROVIDER` / `DSH_MODEL` / `DSH_BIN_JS` / `DSH_NODE_EXECUTABLE`
覆盖默认值，默认是 `commandcode` + `deepseek/deepseek-v4.1-flash`。
