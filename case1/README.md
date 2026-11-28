# DataSpace 基准 × KDD Cup 2026 冠军方案

本目录是「基准 + 程序 + 两次运行结果」的整合包。

```
case1/
├── dataspace/ # DataSpace 基准（KDD Cup 2026 官方评测集）
├── dataspace_champion/ # 冠军方案代码（zhezh/kddcup2026_champion
├── hy_preview_free/  # hy4-flash-free 在 60 道公开题上的运行结果
└── deepseek_v4.1_falsh/  # deepseek-v4.1-flash 在同样 60 题上的运行结果
```

## 1. `dataspace/` —— 基准本体

```text
dataspace/
├── README.md / CITATION.cff / LICENSE
├── data/
│   ├── tasks.jsonl 
│   │    # 410 题索引（question / workspace_path / modalities / 文件清单）
│   └── public_reference_tasks.json 
│        # 60 道公开参考题的 task_id 列表
├── release/
│   ├── DataSpace-Benchmark.zip  # 2.68 GB 原始包（SHA256 已校验）
│   └── DataSpace-Benchmark.zip.sha256
├── DataSpace-Benchmark/  # 解压后的基准（14.0 GB）
│   ├── input/task_1..task_410/{task.json, context/}
│   ├── output/task_N/gold.csv  # 仅 60 道公开参考题有 gold
│   ├── evaluation/configs/task_N.json
│   ├── metadata/{task_metadata.csv, public_reference_tasks.json}
│   ├── manifest.json  # 7439 文件 / 15,008,119,560 字节（已逐项核对）
│   └── checksums.sha256  # 7977 条
└── dataspace_evaluator/ # 官方 evaluator（HKUSTDial/DataSpace 克隆，纯标准库）
    └── evaluation/evaluate.py
```

评测口径：`task_accuracy`（二值，60 道公开题做分母）。用法：

```bash
python dataspace_evaluator/evaluation/evaluate.py \
  --prediction-root <预测目录> \
  --gold-root dataspace/DataSpace-Benchmark/output \
  --config-root dataspace/DataSpace-Benchmark/evaluation/configs \
  --output <输出.json>
```

## 2. `dataspace_champion/` —— 冠军方案

只有源码与配置（2.8 MB）：`src/data_agent_baseline/**`、`pyproject.toml`、`uv.lock`、`uv.toml`、
`Dockerfile`、`build.sh`、`docker_run_all.sh`、`make_snapshot.sh`、`README.md`、`.git`。

**不包含**（体积大、可重建）：`.venv/`、`.venv-linux/`、`asr_models/`、`runs/`。

`_deploy/` 是本次实验用的辅助脚本（原方案没有，可删）：

| 文件 | 作用 |
|---|---|
| `setup_wsl.sh` | WSL 内装 uv + `uv sync`（`UV_LINK_MODE=copy`，避开 Windows 硬链接被杀软/AC 策略拦） |
| `oc_launch.py` | 给发往 opencode.ai 的请求补 `x-opencode-session`（网关强制要求，缺失返回 400 MissingSessionID） |
| `run_oc.sh` | 单进程跑若干题（`pilot` / `public60`） |
| `run_shards.sh` | 60 题切 N 片并行跑 + 自动合并预测与 token 汇总 |
| `monitor.sh` / `monitor4.sh` / `procinfo.sh` | 进度与进程体检 |
| `report.py` | 官方 evaluator + 逐题明细（`per_task.csv` / `REPORT.md`） |
| `make_analysis.py` + `verdicts_*.json` | 生成 `ANALYSIS.md`（逐题失败证据与归因） |
| `compare_runs.py` | 两次运行对比（`COMPARISON.md`） |
| `micro_test.py` | evaluator 容忍度实测（千分位/日期/单位/百分号…） |
| `DEPLOYMENT.md` | 完整部署与踩坑记录 |
| `DIAGNOSIS_slow.md` | 「为什么 deepseek 那轮跑得慢」的解剖 |
| `RESUME_next.md` | 断点续跑的步骤 |

### 密钥

**本目录不含任何 API key**。运行前自行创建：

```bash
cp _deploy/.env.oc.example _deploy/.env.oc   # 填入你自己的 OpenCode Go key
```

`.env.oc` 在仓库 `.gitignore` 之外，请注意不要提交。

## 3. 两次运行结果

两个目录结构相同：

```text
<run>/
├── ANALYSIS.md              # 逐题失败证据 + 归因 + evaluator 容忍度实测
├── REPORT.md                # 官方 evaluator 逐题 PASS/FAIL 明细
├── COMPARISON.md            # 两次运行对比（含公平口径、逐题胜负）
├── per_task.csv             # 机器可读的逐题明细
├── evaluation_summary.json  # 官方 evaluator 原始输出
└── predictions/task_N/prediction.csv
```

| | `hy_preview_free` | `deepseek_v4.1_falsh` |
|---|---|---|
| 模型 | `hy4-flash-free`（免费、开源权重） | `deepseek-v4.1-flash`（开源权重） |
| 官方 task_accuracy | **32/60 = 53.3%** | **29/60 = 48.3%** |
| 产出预测 | 60/60 | 53/60 |
| 只看 ds 有产出的 53 题 | 27/53 = 50.9% | **29/53 = 54.7%** |
| 单题墙钟中位数 | 674s | 1,406s |
| 单题输入 token 均值 | ~26 万 | ~16 万 |

失败类型分布：

| error_code | hy | deepseek |
|---|---:|---:|
| （通过） | 32 | 29 |
| `relation_mismatch` | 14 | 7 |
| `column_count_mismatch` | 6 | 9 |
| `row_count_mismatch` | 6 | 4 |
| `type_normalization_failed` | 2 | 4 |
| `missing_prediction` | 0 | 7 |

结论要点：

1. 冠军自带 README 的 **0.8033 是部分分口径**（`max(0, recall − 0.1×多余列比例)`），不是「80.3% 的题全对」；
   官方 evaluator 是二值 `task_accuracy`。同一批预测，hy 的部分分 0.6628 vs 官方 0.5333。
2. 换 `deepseek-v4.1-flash` 后**只要跑完就更准**（54.7% vs 50.9%），但它在 doc-heavy 题上容易跑不完
   （7 题没产出预测），官方分母下反而更低。
3. 慢的根因是 `doc_prepare` 占 78% 墙钟，而 `fanout_struct` 的成本 = 列数 × 5 轮修正 × 重试；
   deepseek 的 planner 规划的列数是 hy 的 11.5 倍。详见 `dataspace_champion/_deploy/DIAGNOSIS_slow.md`。
4. 格式类失败被高估：evaluator 容忍千分位、小数位、百分号、列顺序、表头文字；
   真正致命的只有「单元格里写单位（元）」和「非 ISO 日期」。详见各 `ANALYSIS.md` 末节。
