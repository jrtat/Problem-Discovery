# DataSpace 基准 × KDD Cup 2026 冠军方案

目录：

```
case1/
├── _presentation/        # 图床
├── dataspace/            # DataSpace 基准（KDD Cup 2026 官方评测集）
├── dataspace_champion/   # 冠军方案代码（zhezh/kddcup2026_champion）
├── hy_flash_free/        # hy4-flash-free 在 60 道公开题上的运行结果
└── deepseek_v4.1_flash/  # deepseek-v4.1-flash 在同样 60 题上的运行结果
```

## 1. `dataspace/` —— 基准本体

```text
dataspace/
├── README.md / CITATION.cff / LICENSE
├── data/
│   ├── tasks.jsonl                      # 410 题索引（question / workspace_path / modalities / 文件清单）
│   └── public_reference_tasks.json      # 60 道公开参考题的 task_id 列表
├── release/
│   ├── DataSpace-Benchmark.zip          # 2.68 GB 原始包（SHA256 已校验）
│   └── DataSpace-Benchmark.zip.sha256   # 文件校验和
├── DataSpace-Benchmark/                                             # 解压后的基准（14.0 GB）
│   ├── input/task_1..task_410/{task.json, context/}                 # 410 道题：每题 task.json（只有 question）+ context/
│   ├── output/task_N/gold.csv                                       # 仅 60 道公开参考题有 gold
│   ├── evaluation/configs/task_N.json                               # README + 60 个 task_N.json 评测配置
│   ├── metadata/{task_metadata.csv, public_reference_tasks.json}    # task_metadata.csv（每题模态统计）+ 公开题清单
│   ├── manifest.json                                                # 可以不用管
│   └── checksums.sha256                                             # 7,977 条文件校验和（每个文件一条）
└── dataspace_evaluator/   # 官方 evaluator（HKUSTDial/DataSpace 克隆，纯标准库）
```

## 2. 运行&评测方法

### 2.1 配置模型的 API key

三个环境变量（`dataspace_champion/src/data_agent_baseline/tools_v2/general_tools.py:35-37`）：
- `DEFAULT_MODEL_API_URL`（形如 `https://host/v1`）、
- `DEFAULT_MODEL_API_KEY`、
- `DEFAULT_MODEL_NAME`。
支持把多个端点写进 `DEFAULT_MODEL_API_URLS`（逗号分隔）来做轮询。

辅助脚本（由LLM生成，位于 `dataspace_champion/_deploy/`）统一从 `dataspace_champion/_deploy/.env.oc` 读取：

```bash
cd dataspace_champion
cp _deploy/.env.oc.example _deploy/.env.oc
# 编辑 .env.oc：
#   OC_KEY = <实际 API key>
#   DEFAULT_MODEL_NAME = <实际模型名，如 deepseek-v4.1-flash>
#   PARALLEL=4              # 单进程并发题数
#   BASE_RUN=run60ds        # 分片模式下的输出目录前缀
```

- `.env.oc` 里的 `OC_KEY` 会被脚本转成 `DEFAULT_MODEL_API_KEY`；`DEFAULT_MODEL_API_URL` 不填则默认走
  OpenCode Go 网关（`https://opencode.ai/zen/go/v1`）。换成别的 OpenAI 兼容端点时，把
  `DEFAULT_MODEL_API_URL=` 一起写进 `.env.oc` 即可。

- 该网关**强制要求** `x-opencode-session` 请求头，缺了会返回 `400 MissingSessionID`；
  `_deploy/oc_launch.py` 已在 httpx 层统一补上。所以**启动请用下面的脚本**，直接
  `python src/data_agent_baseline/zz_agent_v2.py` 会因为缺头而报错。

### 2.2 启动冠军方案

前置条件：Python ≥ 3.12 + [uv](https://docs.astral.sh/uv/)；冠军代码里有 `import pwd/grp`（Linux-only），
**Windows 请用 WSL**；视频题需要本地 ASR 权重放到 `asr_models/{tiny,medium}/`（Systran/faster-whisper-*）。

```bash
cd dataspace_champion
uv sync                                    # 安装依赖（.venv）

bash _deploy/run_oc.sh pilot task_10       # 单题试跑（可并列多题）
bash _deploy/run_shards.sh                 # 60 道公开题：3 片并行，跑完自动合并
```

产物：

```text
runs/<RUN_ID>/
├── predictions/task_N/prediction.csv   # 评测输入
└── temp/logs/task_N/                   # 逐题日志（对话、solver 尝试、timing.json）
```

`run_oc.sh` / `run_shards.sh` 会自动设置 `INPUT_DIR` / `OUTPUT_DIR` / `TEMP_DIR`；手工跑入口脚本时才需要自己
`export` 这三个变量。脚本顶部的 `WS=` 是本机绝对路径，**换机器时改这一行**即可。

### 2.3 评测

评测口径：`task_accuracy`（二值，60 道公开题做分母）。用法：

```bash
python dataspace_evaluator/evaluation/evaluate.py \
  --prediction-root <预测目录> \
  --gold-root dataspace/DataSpace-Benchmark/output \
  --config-root dataspace/DataSpace-Benchmark/evaluation/configs \
  --output <输出.json>
```

## 3. 两次运行结果

两个目录结构相同：

```text
<run>/
├── ANALYSIS.md                        # （LLM总结得到的）逐题失败证据 + 归因 + evaluator 容忍度实测
├── REPORT.md                          # （LLM仅做排版）官方 evaluator 逐题 PASS/FAIL 明细
├── per_task.csv                       # （LLM总结得到的）逐题明细
├── evaluation_summary.json            # 官方 evaluator 原始输出
├── predictions/task_N/prediction.csv  # 冠军方案的 agent 产出
└── Consistency Problem/task_N.md      # 对ANALYSIS中，可能涉及一致性问题的错误题目的错因分析
```

| | `hy_flash_free` | `deepseek_v4.1_flash` |
|---|---|---|
| 模型 | `hy4-flash-free` | `deepseek-v4.1-flash` |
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

两个重点：

1. 冠军自带 README 的 **0.8033 是部分分口径**（`max(0, recall − 0.1×多余列比例)`），不是「80.3% 的题全对」；
   官方 evaluator 是二值 `task_accuracy`。同一批预测，hy 的部分分 0.6628 vs 官方 0.5333。

2. 换 `deepseek-v4.1-flash` 后**只要跑完就更准**（54.7% vs 50.9%），但它在 doc-heavy 题上容易跑不完，官方分母下反而更低。
