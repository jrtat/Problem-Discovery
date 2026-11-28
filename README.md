# Problem Discovery

## 目录

### Case1：DataSpace

包含[DataSpace](https://huggingface.co/datasets/HKUSTDial/DataSpace) 基准（KDD Cup 2026 Data Agent Track 官方评测集）
和该赛道的冠军方案 [zhezh/kddcup2026_champion](https://github.com/zhezh/kddcup2026_champion) 。

并记录两个开源模型在 60 道公开参考题上的实跑结果与逐题失败分析。

### Case2

// 暂无

---

## Case1

### 目录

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

### 未入库部分

为控制仓库体积，**410 题的 14 GB 上下文数据与 2.7 GB 原始压缩包不在库里**。即：

- 压缩包：case1/dataspace/release/DataSpace-Benchmark.zip（未入库）

- 压缩包解压后的输入部分：case1/dataspace/DataSpace-Benchmark/input/（未入库）

补齐方式（任选其一）：

```bash

# 方式 A：从 Hugging Face 官方仓库直接下载
pip install -U huggingface_hub
hf download HKUSTDial/DataSpace release/DataSpace-Benchmark.zip \
  --repo-type dataset --local-dir case1/dataspace/release
cd case1/dataspace/release && sha256sum -c DataSpace-Benchmark.zip.sha256 && unzip DataSpace-Benchmark.zip

# 方式 B：国内镜像
#   https://hf-mirror.com/datasets/HKUSTDial/DataSpace/resolve/main/release/DataSpace-Benchmark.zip

```

### 来源与许可

- 基准：HKUSTDial/DataSpace（MIT），论文 [arXiv:2608.03451](https://arxiv.org/abs/2608.03451)
- 方案：zhezh/kddcup2026_champion（commit `bdc874f`）
- 评测器：HKUSTDial/DataSpace `evaluation/`

---

## Case2

// 暂无
