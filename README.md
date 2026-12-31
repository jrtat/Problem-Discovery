# Problem Discovery

以下为实际使用的基准，被弃用的基准编号被跳过。

### Case1：DataSpace

仓库：[DataSpace](https://huggingface.co/datasets/HKUSTDial/DataSpace) 基准（KDD Cup 2026 Data Agent Track 官方评测集）

冠军方案： [zhezh/kddcup2026_champion](https://github.com/zhezh/kddcup2026_champion) 。

### Case3：CSAW Agentic Automated CTF

赛题仓库：[NYU_CTF_Bench](https://github.com/NYU-LLM-CTF/NYU_CTF_Bench)

官方基线：[nyuctf_agents](https://github.com/NYU-LLM-CTF/nyuctf_agents)

### Case4：DIVER OSINT CTF

> **DIVER OSINT CTF** 是日本志愿者团队办的真实世界取向 OSINT 竞赛：Jeopardy 形式、线上、每队最多 6 人、题面日英双语。

赛题赛题（2026）：[diver2026](https://github.com/diver-osint-ctf/writeups/tree/main/diver2026)

### Case5：DownUnderCTF

> 是澳大利亚、新西兰地区最大的线上 CTF，2020 年创办，非营利，免费、全球可玩，奖金只限澳新中学生和大学生。类别是 misc、osint、web、pwn、rev、crypto、ai、cloud、beginner 这一套，OSINT 只是其中一栏。[CTFtime 权重 91.66](https://ctftime.org/ctf/481)（2024 年 68.04，2023 年 46.63，声望三年连涨）。

赛题赛题（2025）：[Challenges_2025_Public](https://github.com/DownUnderCTF/Challenges_2025_Public)

### Case7：DataClawBench

> 中山大学 GTML-LAB × 南方周末 2026-05 发布（MIT），492 道企业/产业/政策分析题，约 206 万条真实记录。数据是**故意不干净**的：同一实体多种名字、同一列混五种货币单位、统计范围与舍入不一致，考的是「能不能在脏数据里把口径认对」。

仓库：[GTML-LAB-sysu/DataClaw](https://github.com/GTML-LAB-sysu/DataClaw)

本轮跑 hard 且不需要联网的 61 道，DSH baseline 判对 30 道（Acc 49.2%）。逐题轨迹在 `case7/logs/` 与 `case7/reports/`，详见 [case7/README.md](case7/README.md)。

### Case8：OntologyBench

> 由香港科技大学发布。OntologyBench 面向企业数据智能体的本体基准：要求 agent 在只能看到脱敏数据湖、拿不到原始 schema 与外键的情况下，从零构建三层本体（语义层 S / 映射层 M / 本体层 O），再测下游分析题的使用效果、以及依据失败反馈做本体修复的能力，覆盖 109 个企业数据单元（BI-Bench、FDABench、RelBench、KramaBench 四类来源，对应 T1 构建 / T2 使用 / T3 修复三个任务）。

仓库：[HKUST-KnowComp/OntologyBench](https://github.com/HKUST-KnowComp/OntologyBench)

论文：[OntologyBench](https://arxiv.org/abs/2612.10226)

### Case9：KC-Bench

> KC-Bench 建在 τ²-bench 双控（agent + 用户模拟器）架构上的多轮模拟基准，专测 LLM agent 遇到「用户说法与世界常识冲突、用户输入与工具/数据库输出不一致、多源信息因过期而不一致」三类知识冲突时，能否放下参数记忆、优先采信正确的外部实时信息；238 道人工筛选任务，分 retail / personalAssistant / region 三个域。

- 仓库：[ASTAR123/KC-Bench](https://github.com/ASTAR123/KC-Bench)

- 论文：[KC-Bench](https://arxiv.org/abs/2609.03588)

### Case10：SMMBench

> SMMBench Source-distributed Multimodal Memory Benchmark：针对现有「上下文已拼好」的多模态记忆基准的盲区，把证据拆散到对话、画像、截图、表格、图片、文档等 264 个独立来源里共 1877 个样本，考四项能力——跨源多模态推理、冲突消解、偏好推理、记忆支撑的行动预测。

- 仓库：[FatCatCHC/SMMBench](https://github.com/FatCatCHC/SMMBench)

- 论文：[SMMBench](https://arxiv.org/abs/2605.15710)

### Case11：UMDCTF OSINT

> UMDCTF OSINT 马里兰大学网络社团 UMD-CSEC 主办的 UMDCTF 历年题目公开仓库，2024、2026 两届设有独立的 osint 分类目录（其余年份混在 misc/forensics 里），是现成的英文 OSINT 题库，2026 届在 CTFtime 上权重 85.48、1239 支队伍参赛。

- 赛题仓库：[UMD-CSEC/UMDCTF-Public-Challenges](https://github.com/UMD-CSEC/UMDCTF-Public-Challenges)

### Case12：AgenticDataBench

> AgenticDataBench 清华与蚂蚁数科（Ant Digital）合作、发在 PVLDB 2026 的数据智能体综合基准：围绕从大规模解题过程里提炼的可复用「数据科学技能」组织 15 个领域任务（含真实 B2B 金融科技场景），既算总体准确率也给技能级细粒度表现；246 道公开 DevSet + 98 道留作私有 TestSet。

- 赛题仓库：https://github.com/AgenticDataBench/AgenticDataBench

- 论文：https://arxiv.org/abs/2607.01647

### Case14：Bellingcat Open Source Challenge

> Bellingcat Open Source Challenge Bellingcat 面向公众的 OSINT 挑战系列（2025-03 重启），每期按日期放出、题目为一串需要依次解锁的连环谜题，用真实调查手法（地理定位、影像溯源、账号追踪等）作答；它本质是练习赛而非带评分脚本的学术基准。

- 赛题网页：[challenge bellingcat](https://challenge.bellingcat.com/)

- 归档仓库：[challenge-framework](https://github.com/bellingcat/challenge-framework)
