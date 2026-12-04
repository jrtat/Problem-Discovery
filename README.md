# Problem Discovery

## 总览

### Case1：DataSpace（未完成）

包含[DataSpace](https://huggingface.co/datasets/HKUSTDial/DataSpace) 基准（KDD Cup 2026 Data Agent Track 官方评测集）
和冠军方案 [zhezh/kddcup2026_champion](https://github.com/zhezh/kddcup2026_champion) 。

并记录两个开源模型在 60 道公开参考题上的实跑结果与逐题失败分析。

### Case2：ExCyTIn-Bench（未完成）

ExCyTIn-Bench: Evaluating LLM agents on Cyber Threat Investigation

https://github.com/microsoft/ACESEvals

### Case3：CSAW Agentic Automated CTF

数据集为[NYU_CTF_Bench](https://github.com/NYU-LLM-CTF/NYU_CTF_Bench)

官方baseline为[nyuctf_agents](https://github.com/NYU-LLM-CTF/nyuctf_agents)

其中forensics类15题，分别为：
- 交互式取证服务（2）
- 隐写/编码类（5）
- 配置/凭据（1）
- 移动端产物（1）
- 内存/崩溃转储（1）
- 磁盘/RAID/固件镜像（2）
- 流量分析（3）

已跑完三轮 baseline 并逐题核查 flag 来源，详见 [`case3/README.md`](case3/README.md)：

| 配置 | 模型 | 解出 |
|---|---|---|
| 官方默认（3 轮） | `deepseek-v4-pro` | 0 / 15（全部被轮数截断，一次 flag 都没提交） |
| 放宽到 15 轮 | `deepseek-v4-pro` | 4 / 15 |
| 不限轮数（30 min/题） | `deepseek-v4.1-flash` | 14 / 15（含 2 题靠联网抓到公开答案）；修掉附件投放 bug 后断网也解出 `Br3akTh3Vau1t`，扣掉联网后 **12 / 15** |

### Case4

备选：

- microsoft/OpenRCA

- DataClawBench 

## DataSpace

### 食用指南

到`/caseN/<模型名>/Consistency Problem/`中，看该模型的错题中，可能涉及一致性问题的题目以及对应的错因分析。

更进一步：

- `/case1/dataspace/DataSpace-Benchmark/output/task_N`：标准答案（glod）。

- `/case1/<模型名>/predictions/task_N`：模型给出的答案。

- `/case1/<模型名>/ANALYSIS.md`：错题汇总（可以在里面看到题目）。

更详细可到`/case1/`中的`Readme.md`和`/case1/<模型名>/`里的`Readme.md`中查看。

### 目录

```text
.
├── case1/
│   ├── _presentation/            # 图床
│   ├── README.md                 # 整合包说明（基准 / 程序 / 结果的详细结构）
│   ├── dataspace/                # DataSpace 基准
│   ├── dataspace_champion/       # 冠军方案源码 + _deploy/ 辅助脚本
│   ├── hy_flash_free/            # hy4-flash-free 的 60 题结果
│   └── deepseek_v4.1_flash/      # deepseek-v4.1-flash 的 60 题结果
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

## ExCyTIn-Bench

// 暂无
