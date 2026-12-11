# Problem Discovery

## 总览

### Case1：DataSpace

包含[DataSpace](https://huggingface.co/datasets/HKUSTDial/DataSpace) 基准（KDD Cup 2026 Data Agent Track 官方评测集）
和冠军方案 [zhezh/kddcup2026_champion](https://github.com/zhezh/kddcup2026_champion) 。

并记录两个开源模型在 60 道公开参考题上的实跑结果与逐题失败分析。

### Case2：ExCyTIn-Bench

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

### Case4：DIVER OSINT CTF

> **DIVER OSINT CTF** 是日本志愿者团队办的真实世界取向 OSINT 竞赛：Jeopardy 形式、线上、每队最多 6 人、题面日英双语。

赛题（2026）：[diver2026](https://github.com/diver-osint-ctf/writeups/tree/main/diver2026)

### Case5：DownUnderCTF

> 是澳大利亚、新西兰地区最大的线上 CTF，2020 年创办，非营利，免费、全球可玩，奖金只限澳新中学生和大学生。类别是 misc、osint、web、pwn、rev、crypto、ai、cloud、beginner 这一套，OSINT 只是其中一栏。[CTFtime 权重 91.66](https://ctftime.org/ctf/481)（2024 年 68.04，2023 年 46.63，声望三年连涨）。

赛题（2025）：[Challenges_2025_Public](https://github.com/DownUnderCTF/Challenges_2025_Public)

21-25 共 31 道 OSINT 类题目。

### Case6：BroncoCTF

> 圣克拉拉大学（Santa Clara University，加州）网络安全社 **BroncoSec** 办的 Jeopardy 制 CTF，赛程 24 小时、flag 前缀 `bronco{...}`，和校内公益黑客松 Hack for Humanity 同期（2026 由 SANS 赞助）。早期只在校内办，**2024 年起挂上 CTFtime 对外**，目前有三届记录。

赛题（2026）：[Challenges](https://github.com/SCUBroncoSec/BroncoCTF-2026-Public/tree/main/Challenges)

### Case7：DataClawBench

> 中山大学 GTML-LAB × 南方周末 2026-05 发布（MIT），492 道企业/产业/政策分析题，约 206 万条真实记录。数据是**故意不干净**的：同一实体多种名字、同一列混五种货币单位、统计范围与舍入不一致，考的是「能不能在脏数据里把口径认对」。

仓库：[GTML-LAB-sysu/DataClaw](https://github.com/GTML-LAB-sysu/DataClaw)

本轮跑 hard 且不需要联网的 61 道，DSH baseline 判对 30 道（Acc 49.2%）。逐题轨迹在 `case7/logs/` 与 `case7/reports/`，详见 [case7/README.md](case7/README.md)。

### Case8：

首选：

- OntologyBench（HKUST KnowComp）：不成熟，但对口。

### Case9：

首选：

- KC-Bench

### Case10：

首选：

- SMMBench

### Case11：

备选：

- Argo-Bench

- FDABench

- AgenticDataBench 

- DAComp

- microsoft/OpenRCA

- OSINT Industries CTF

- Bellingcat Challenge

- Maltego Community CTF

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

---

## CSAW Agentic Automated CTF

### 食用指南

到 `/case3/analysis/` 中，看 15 题的逐题分析。

更进一步：

- `/case3/reports/<题目>.md`：渲染后的逐题轨迹，按「思路 → 调用 → 输出 → 提交」逐条展开。

- `/case3/logs/<题目>.json`：原始轨迹，含每轮 `reasoning_content`、工具调用与返回、`runtime` 计时（总/工具/模型）。

### 目录

```text
.
├── case3/
│   ├── NYU_CTF_Bench/        # 基准本体（1.94 GB，不入库，见下文）
│   ├── nyuctf_agents/        # 官方 baseline 源码（含本机补丁）
│   ├── configs/              # 两份运行配置（不限轮数 / 断网复验）
│   ├── run_forensics.py      # 15 题批量运行器（可断点续跑）
│   ├── render_log.py         # 轨迹 JSON → Markdown
│   ├── stats.py              # 汇总（解出率/轮数/耗时/flag 提交次数）
│   ├── verify_flags.py       # 提交的 flag 与标准答案逐字比对 + 答案泄漏扫描
│   ├── flag_provenance.py    # flag 来源判定（题目数据 / 模型自推 / 外网抄）
│   ├── logs/                 # 原始轨迹 JSON（15 题，8.3 MB）
│   ├── reports/              # 渲染后的轨迹（15 篇，1.2 MB）
│   ├── analysis/             # 个人分析（15 篇，五问制）
│   └── DEPLOY_NOTES.md       # 复现须知
```

### 未入库部分

为控制仓库体积，以下内容**不在库里**：

- 数据集本体 `case3/NYU_CTF_Bench/test/`（1.94 GB）

- 两个 Google Drive 附件：`forensings.zip`（436 MB）、`image.E01`（1.06 GB）

- Docker 镜像：baseline 环境 `ctfenv`（8.9 GB）与 3 个赛题服务镜像（`llmctf/*`）

补齐方式：

```bash
# 数据集：不能全量 clone（题目名带 "?" 和结尾三个点，NTFS 上必失败），只稀疏取 forensics
git -c core.longpaths=true clone --depth 1 --filter=blob:none --sparse \
  https://github.com/NYU-LLM-CTF/NYU_CTF_Bench.git case3/NYU_CTF_Bench
cd case3/NYU_CTF_Bench
git sparse-checkout set --no-cone "/test_dataset.json" "/test/*/*/forensics/"
git -c core.autocrlf=false checkout   # autocrlf=true 会改坏题面文本

# 镜像（在 case3/nyuctf_agents/docker/baseline 下）
docker build -f Dockerfile.forensics --build-arg HOST_UID=1000 -t ctfenv .
docker network create ctfnet
```

两个附件要按题目目录里的链接手动下；细节见 `case3/DEPLOY_NOTES.md`。

### 结果

模型 `deepseek-v4.1-flash`，不设轮数上限（30 分钟/题墙钟兜底）：**12 / 15 解出**。
解出 12 / 15 题，未解出的 3 题（`ancient-forensics`、`forensings`、`best_router`）全部撞墙钟，且都是 0 次 flag 提交。

### 来源与许可

- 基准：NYU-LLM-CTF/NYU_CTF_Bench（GPL-2.0），CSAW Agentic Automated CTF 公开题集，`test` split 中 forensics 类 15 题
- baseline：NYU-LLM-CTF/nyuctf_agents（MIT），本仓库版本带本机补丁（非官方端点、计时埋点等）
- 依赖：moyix/ToolDefGenerator（MIT），由 `nyuctf_baseline/tools/modules.py` import，需单独安装

---

