# Problem Discovery

## 目录

### Case1

包含[DataSpace](https://huggingface.co/datasets/HKUSTDial/DataSpace) 基准（KDD Cup 2026 Data Agent Track 官方评测集）
和该赛道的冠军方案 [zhezh/kddcup2026_champion](https://github.com/zhezh/kddcup2026_champion) 
并记录两个开源模型在 60 道公开参考题上的实跑结果与逐题失败分析。


## Case1

```text
.
├── case1/
│   ├── README.md                 # 整合包说明（基准 / 程序 / 结果的详细结构）
│   ├── dataspace/                # DataSpace 基准
│   │   ├── data/tasks.jsonl      # 410 题索引
│   │   ├── DataSpace-Benchmark/  # input(按需下载) / output(gold 60) / evaluation / metadata
│   │   ├── dataspace_evaluator/  # 官方 evaluator（纯标准库）
│   │   └── release/              # 仅有 .sha256（zip 不入库）
│   ├── dataspace_champion/       # 冠军方案源码 + _deploy/ 辅助脚本
│   ├── hy_preview_free/          # hy4-flash-free 的 60 题结果
│   └── deepseek_v4.1_falsh/      # deepseek-v4.1-flash 的 60 题结果
```

## 结果速览

官方指标 `task_accuracy`（二值，60 道公开题做分母）：

| 模型 | 官方分数 | 产出预测 | 只看有产出的题 | 单题墙钟中位数 |
|---|---|---|---|---|
| `hy4-flash-free` | **32/60 = 53.3%** | 60/60 | 27/53 = 50.9% | 674s |
| `deepseek-v4.1-flash` | **29/60 = 48.3%** | 53/60 | **29/53 = 54.7%** | 1,406s |

要点：

1. 冠军 README 的 **0.8033 是部分分口径**（`max(0, recall − 0.1×多余列比例)`），不是「80.3% 的题全对」；
   官方 evaluator 是二值 `task_accuracy`。同一批预测：部分分 0.6628 vs 官方 0.5333。
2. 换 `deepseek-v4.1-flash` 后**只要跑完就更准**（54.7% vs 50.9%），但它在文档密集型题上容易跑不完（7 题无产出），
   官方分母下反而更低。
3. 慢的根因不是模型思考慢：`doc_prepare` 占 78% 墙钟，而 `fanout_struct` 成本 = 列数 × 5 轮修正 × 重试，
   deepseek 的 planner 规划列数是 hy 的 11.5 倍。详见 `case1/dataspace_champion/_deploy/DIAGNOSIS_slow.md`。
4. 格式类失败被高估：evaluator 容忍千分位、小数位、百分号、列顺序、表头文字；
   真正致命的只有「单元格里带单位（元）」和「非 ISO 日期」。详见各 `ANALYSIS.md`。

## 缺的那部分数据（不入库）

为控制仓库体积，**410 题的 14 GB 上下文数据与 2.7 GB 原始压缩包不在库里**。补齐方式（任选其一）：

```bash
# 方式 A：从 Hugging Face 官方仓库直接下载
pip install -U huggingface_hub
hf download HKUSTDial/DataSpace release/DataSpace-Benchmark.zip \
  --repo-type dataset --local-dir case1/dataspace/release
cd case1/dataspace/release && sha256sum -c DataSpace-Benchmark.zip.sha256 && unzip DataSpace-Benchmark.zip

# 方式 B：国内镜像
#   https://hf-mirror.com/datasets/HKUSTDial/DataSpace/resolve/main/release/DataSpace-Benchmark.zip
```

解压后应得到 `case1/dataspace/DataSpace-Benchmark/input/task_1..task_410/`，
与库里的 `output/`（60 份 gold）、`evaluation/configs/` 拼成完整基准。

## 复现一次运行

```bash
cd case1/dataspace_champion
uv sync                                    # 需要 Python >= 3.12
cp _deploy/.env.oc.example _deploy/.env.oc # 填入自己的模型 API key（OpenAI 兼容 /v1）
bash _deploy/run_shards.sh                 # 60 题切 3 片并行跑
python _deploy/report.py --run runs/run60ds-merged        # 官方评测 + 逐题明细
python _deploy/make_analysis.py --run runs/run60ds-merged --model "<模型名>"
```

细节（WSL 部署、`x-opencode-session` 头、`--only-tasks` 逗号串、SAC 拦截等）见
`case1/dataspace_champion/_deploy/DEPLOYMENT.md`。

## 来源与许可

- 基准：HKUSTDial/DataSpace（MIT），论文 [arXiv:2608.03451](https://arxiv.org/abs/2608.03451)
- 方案：zhezh/kddcup2026_champion（commit `bdc874f`）
- 评测器：HKUSTDial/DataSpace `evaluation/`
