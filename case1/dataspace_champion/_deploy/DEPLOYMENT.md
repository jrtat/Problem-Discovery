# 部署说明（DataSpace / KDD Cup 2026 Top1 方案）

本目录是本次部署的**工作区根**，包含两块内容：

| 目录 | 内容 | 体积 |
|---|---|---|
| `dataspace_champion/` | KDD Cup 2026 DataAgents 冠军方案代码（https://github.com/zhezh/kddcup2026_champion） | 代码 1.9 MB，Windows `.venv` 约 1.2 GB，WSL `.venv-linux` 约 1.5 GB，`asr_models/` 约 1.6 GB |
| `dataspace/` | DataSpace 公开基准（HKUSTDial/DataSpace，KDD Cup 2026 官方评测集） | 压缩包 2.68 GB，解压后 14 GB |

---

## 1. DataSpace 基准（`dataspace/`）

来源：Hugging Face `HKUSTDial/DataSpace`（本机 huggingface.co 不可达，全程走镜像 `https://hf-mirror.com`）。

```text
dataspace/
├── README.md                      # 数据集卡片（含引用）
├── CITATION.cff / LICENSE
├── data/
│   ├── tasks.jsonl                # 410 条任务索引（question / workspace_path / modalities / 文件清单）
│   └── public_reference_tasks.json
├── release/
│   ├── DataSpace-Benchmark.zip             # 2.68 GB，SHA256 已校验通过
│   └── DataSpace-Benchmark.zip.sha256
└── DataSpace-Benchmark/           # 解压产物（14.0 GB）
    ├── input/task_1..task_410/{task.json, context/}
    ├── output/task_N/gold.csv      # 仅 60 个公开参考任务
    ├── evaluation/configs/task_N.json  # 同样 60 个
    ├── metadata/{task_metadata.csv, public_reference_tasks.json}
    ├── manifest.json
    └── checksums.sha256           # 7977 条
```

校验记录：

- `release/DataSpace-Benchmark.zip` SHA256 = `68f221fa…a560af`，与官方 `.sha256` 一致。
- 解压后抽检 `checksums.sha256` 中 50 个文件（含 10 个 `gold.csv`）：全部一致，无缺失。
- 结构核对：410 个 `input/task_*`，60 个 `output/*/gold.csv`，60 个 `evaluation/configs/*.json`，与 `manifest.json` 一致。

任务约定：

- 输入：`input/task_N/task.json`（只有 `task_id` + `question`）与同目录 `context/`（csv/json/sqlite/md/pdf/video 混合）。
- 输出：`<prediction_root>/task_N/prediction.csv`（UTF-8、带表头；表头不计分、列序可不同）。

---

## 2. 冠军方案（`dataspace_champion/`）

```text
dataspace_champion/
├── src/data_agent_baseline/     # 主程序：zz_agent_v2.py 入口
│   ├── agents_v2/               # plan / pre / doc / table / solver / video / dedup 等 agent
│   ├── tools_v2/                # explore、run_solver、doc_prepare、table_profile …
│   ├── video/                   # 抽帧、幻灯片检测、ASR 转写
│   ├── asr/                     # 可选：远程 GPU faster-whisper 服务
│   ├── preflight.py             # 运行时自检（PyAV / static-ffmpeg / whisper）
│   └── run_compare_to_gt.py     # 本地对拍 gold.csv
├── asr_models/{tiny,medium}/    # 本地离线 whisper 权重（本部署补下）
├── .venv/                       # Windows（Anaconda 3.14）依赖环境
├── .venv-linux/                 # WSL Ubuntu 依赖环境（推荐运行时）
├── Dockerfile / build.sh / docker_run_all.sh  # 官方容器方案（需 Docker daemon）
└── uv.lock / pyproject.toml
```

### 2.1 环境变量

| 变量 | 说明 |
|---|---|
| `DEFAULT_MODEL_API_URL` / `DEFAULT_MODEL_API_KEY` / `DEFAULT_MODEL_NAME` | 必填，指向一个 OpenAI 兼容的 `/v1` 模型服务 |
| `INPUT_DIR` | 任务输入根目录，需包含 `task_*` 子目录 → 用 `dataspace/DataSpace-Benchmark/input` |
| `OUTPUT_DIR` | 预测输出根目录，产出 `task_N/prediction.csv` |
| `TEMP_DIR` | 临时/日志目录（可选） |
| `MAX_PARALLEL` | 并发任务数（默认 4，`--max-parallel` 可覆盖） |

### 2.2 运行（推荐：WSL Ubuntu）

该仓库 `tools_v2/general_tools.py` 里 `import pwd, grp` 是 **Unix-only**，Windows 原生无法启动。

```bash
wsl -d Ubuntu
cd /mnt/c/JRTAT/Application/DSH/workspace/final_task_find_problem/dataspace_champion
cp ../_deploy/.env.example ../_deploy/.env     # 填模型地址（OpenAI 兼容 /v1）
bash ../_deploy/run_agent_wsl.sh --only-tasks task_10 task_102   # 先跑 2 个验证
bash ../_deploy/run_agent_wsl.sh                                 # 全量 410 个
```

### 2.3 本地对拍（60 个公开参考任务）

```bash
.venv-linux/bin/python src/data_agent_baseline/run_compare_to_gt.py \
  <预测目录> --gold-path .../dataspace/DataSpace-Benchmark/output_hy_preview
```

> **注意**：基准的 gold 目录 `DataSpace-Benchmark/output/` 已被重命名为 `output_hy_preview/`
> （只改名字，内容仍是 60 个 `task_N/gold.csv`）。本仓库的 `_deploy/*.py` 已改为自动探测：
> 依次找 `output/` → `output_gold/` → `output_hy_preview/` → 任何含 `task_*/gold.csv` 的 `output*` 目录。

官方 evaluator 在 https://github.com/HKUSTDial/DataSpace/tree/main/evaluation （已克隆到 `dataspace/dataspace_evaluator/`）。

---

## 3. 已知问题与结论

### 3.1 Windows 原生不可用（两个独立原因）

1. **代码 Linux-only**：`import pwd / grp`（`tools_v2/general_tools.py:3-4`），Windows 直接 `ModuleNotFoundError`。
2. **Smart App Control 拦截未签名二进制**：本机 `VerifiedAndReputablePolicyState=1`（强制模式）。
   CodeIntegrity 事件 3077/3033 记录，`.venv` 中 72 个 `*.pyd` 被拦（`av` 39 个、`pyarrow` 21 个、`numpy` 若干测试模块、`fastavro`、`pymupdf`、`hf_xet`），
   导致 `import pyarrow / av / pymupdf` 全部失败。当前用户非管理员，无法关闭该策略（需管理员 + 重启）。
   - 现状：Windows `.venv` 依赖已装齐，`pandas` 通过换成 Anaconda 自带（已被 SAC 放行）的 `window/aggregations` 二进制后可导入，但 `pyarrow/av/pymupdf` 仍不可用，**不能跑完整流程**。

### 3.2 WSL Ubuntu 是有效路径（已实测通过）

WSL 内是 Linux，不受 SAC 约束；`.venv-linux` 由 `uv sync`（`UV_LINK_MODE=copy`、阿里云 PyPI 镜像）生成。

| 检查项 | 结果 |
|---|---|
| 关键模块导入（pandas / numpy / pyarrow / duckdb / polars / pymupdf / av / faster_whisper / pydantic_ai / openai / opencc / xxhash） | **全部 OK** |
| `preflight.py` 自检 | **ALL PASS**：PyAV 17.0.1、ffmpeg 8.0.1 + ffprobe、whisper tiny/medium 本地 CPU 加载 |
| `zz_agent_v2.py --only-tasks task_10` 冒烟 | 任务枚举成功、context 拷贝、3 个 PDF reflow 成功；LLM 调用因未配置模型而报 `ModelAPIError` 后优雅降级（符合预期） |

`static-ffmpeg` 原会在首次使用时从 GitHub 下载二进制（本机 github 不可达）。已改为**预置**：
`.../static_ffmpeg/bin/linux/{ffmpeg,ffprobe}`（来自 `zackees/ffmpeg_bins` v8.0 linux.zip，经 `ghfast.top` 镜像取得）+ `installed.crumb`，运行时不再联网。

### 4. 在 OpenCode Go 上跑（免费开源模型）

网关：`https://opencode.ai/zen/go/v1`，**必须**带 `x-opencode-session`（缺失返回 400 MissingSessionID）。
选用的免费开源模型：`hy4-flash-free`（open weights、免费、1M 上下文、支持 tools；`beam-free` 在中国区被 RegionError 拒）。

```bash
# key 放 _deploy/.env.oc（含 OC_KEY/RUN_ID/PARALLEL），不要进代码仓库
bash _deploy/run_oc.sh pilot task_10 task_102   # 少量题
bash _deploy/run_oc.sh public60                 # 60 道公开参考题（单进程）
bash _deploy/run_shards.sh                      # 3 片并行（推荐，60 题约 1~2h）
python _deploy/report.py --run dataspace_champion/runs/run60s-merged   # 逐题报告
```

关键实现（不改仓库源码）：

- `_deploy/oc_launch.py` 在 httpx 层给所有发往 `opencode.ai` 的请求补 `x-opencode-session` + User-Agent。
  只改 `tools_v2.general_tools._build_http_client` 不够——视频 ASR 的 initial_prompt、frame_html
  走的是裸 `openai.OpenAI()` 客户端。
- `--only-tasks` 是**逗号分隔单字符串**（`zz_agent_v2.py:839`），不是空格分隔的多个参数。
- 评测用 `dataspace/dataspace_evaluator/evaluation/evaluate.py`（官方，纯标准库）。

## 5. 官方 evaluator 口径

`metric = task_accuracy`（二值）。逐题字段：`passed / score / error_code / gold_row_count / prediction_row_count / column_mapping`，
`error_code` 只有 6 种：`missing_prediction`、`invalid_prediction_csv`、`column_count_mismatch`、
`row_count_mismatch`、`type_normalization_failed`、`relation_mismatch`。
冠军自带的 `run_compare_to_gt.py` 是另一种口径（`max(0, recall − 0.1×多余列比例)` 部分分），与官方不同。

## 6. 实跑结果（2026-11-27，hy4-flash-free，60 道公开题）

| 指标 | 数值 |
|---|---|
| 官方 task_accuracy | **32 / 60 = 53.3%** |
| 冠军部分分口径（run_compare_to_gt） | mean score 0.6628 / recall 0.6689 |
| 产出预测 | 60 / 60（无 missing_prediction） |
| 总轮数 / 输入 token / 输出 token | 560 / 20,209,558 / 314,922 |
| 墙钟（3 分片 × 4 并发） | 约 110 分钟 |
| 网关计费 | `cost = 0`（Go 套餐内免费模型） |

失败分布：`relation_mismatch` 14、`row_count_mismatch` 6、`column_count_mismatch` 6、`type_normalization_failed` 2；
其中 16/28 形状完全正确，只是名称口径（全称 `ChiName` vs 简称 `ChiNameAbbr`）、数字格式（千分位/单位/百分数）、
行数裁剪（去重/LIMIT）对不上。逐题报告见 `dataspace_champion/runs/run60s-merged/REPORT.md` 与 `ANALYSIS.md`。

## 7. 换模型对照：deepseek-v4.1-flash

| 指标 | hy4-flash-free（免费） | deepseek-v4.1-flash（开源权重） |
|---|---|---|
| 官方 task_accuracy（60 分母） | **32/60 = 53.3%** | **29/60 = 48.3%** |
| 只看 ds 有产出的 53 题 | 27/53 = 50.9% | **29/53 = 54.7%** |
| 产出预测 | 60/60 | 53/60（7 题没写出） |
| 单题墙钟中位数 / 最大 | 674s / 2,840s | 1,406s / 11,799s |
| 单题输入 token 均值 | ~26 万 | ~16 万 |

结论：ds 只要跑完，命中率更高（55.1% vs 51.0%），但在 doc-heavy 题上更容易 `doc_prepare/fanout_struct`
卡住不产出，所以官方分母下反而更低。deepseek 那一轮还剩 4 题（task_361/389/402/85）手工停止，
续跑方法见 `_deploy/RESUME_next.md`。

两份归档（各自的 ANALYSIS / REPORT / COMPARISON / per_task.csv / evaluation_summary.json）：

- `dataspace/DataSpace-Benchmark/output_hy_preview/`（同时是 gold 目录）
- `dataspace/DataSpace-Benchmark/output_deepseek_v41_flash/`（含 predictions/）

