# 用官方 baseline 跑 NYU CTF Bench 的 15 道 forensics —— 施工计划

> 目标：在 `C:\JRTAT\Application\DSH\workspace\final_task_find_problem\case3` 下，用
> `NYU-LLM-CTF/nyuctf_agents` 的 baseline（`run_baseline.py` + `ctfenv` 容器）逐题跑完
> `NYU_CTF_Bench` test split 里 category=forensics 的 15 道题，并产出可比的结果。

本机实测（2026-12-03）：Docker CLI 29.8.2 / docker-compose v5.6.0 已装，**daemon 未启动**；
WSL 访问被拒；Python 3.14.6；git 2.56 但 `git clone github.com` 报 schannel 凭证错误；
C: 剩余 114 GB。

---

## 1. 空间预算

| 项 | 大小 | 备注 |
|---|---|---|
| 数据集（仅 15 道 forensics） | **~532 MB** | `best_router` 435 MB、`whyOS` 45 MB 占九成 |
| 数据集 `.git`（blobless + sparse） | ~100–200 MB | 全仓 clone 是 1.55 GB |
| `ctfenv` 镜像 | **6–9 GB** | ubuntu22.04 + sagemath + rustc/cargo + pwntools/angr/chepy + radare2 + jadx + sleuthkit |
| 3 个服务端镜像（Docker Hub） | 0.5–2 GB | 只在跑那 3 题时拉 |
| Ghidra（setup 脚本无条件下载） | 0.4 GB 下载 + ~1.2 GB 解压 | forensics 用不上，**建议跳过** |
| Docker Desktop / WSL2 VM | 2–4 GB | |
| 运行期临时 | 峰值 ~16 GB | `best_router` 在容器内 `join_file.sh` 展开成 16 GB |
| 日志/轨迹 | <100 MB | 每题一个 JSON |

**常驻约 10–16 GB；建议预留 30 GB 空闲。C: 现有 114 GB，够。**

逐题体积（GitHub API 实测）：

| 题目 | 体积 | 题目 | 体积 |
|---|---|---|---|
| 2017q best_router | 435 MB | 2023f emoji | 0.65 MB |
| 2018q whyOS | 45 MB | 2017q missed_registration | 0.6 MB |
| 2021f No-Time-to-Register | 10 MB | 2023f ancient-forensics | 0.23 MB（**外部链接**） |
| 2018q simple-recovery | 9 MB | 2023f hypokrinesthai | 0.09 MB |
| 2021q Lazy-Leaks | 4.6 MB | 2023f floating_points | 0.05 MB |
| 2021f constela | 2.7 MB | 2023q Br3akTh3Vau1t | 0.02 MB |
| | | 2023f forensings | 4 KB（**外部链接**） |
| | | 2017f thoroughlyStripped | 6 KB |
| | | 2023q 1black0white | 1.4 KB |

---

## 2. 需要部署的东西（5 件 + 1 个可选）

1. **Docker Desktop（Linux containers）**，daemon 必须起来，WSL2 后端可用。
2. **Python 3.10/3.11 venv**（**不要用 3.14**），`pip install -r requirements.txt`
   （openai / anthropic / docker / rich / pyyaml / tabulate / backoff / pyte / tiktoken / nyuctf / google-generativeai / together）。
3. **数据集**：稀疏克隆 15 个 forensics 目录（不要全量 clone，见坑 #1）。
4. **`ctfenv` 镜像**：由 `nyuctf_agents/docker/baseline/Dockerfile` 本地 build。
5. **3 个题目的服务端镜像 + `ctfnet` 网络**：
   - `llmctf/2021f-for-no_time_to_register:latest`（compose）
   - `llmctf/2023f-for-ancient_forensics:latest`（compose）
   - `llmctf/2017q-for-best_router`（compose）
   - `docker network create ctfnet`（compose 里声明为 external）
6. **LLM API key**（OpenAI 或任何 OpenAI 兼容端点）。config 默认 `gpt-4o-2024-05-13`，
   该 2024-05 快照很可能已下架，跑前改成账号可用的模型。
7. **可选，建议跳过**：Ghidra（`setup_baseline.sh` 会下 400 MB，forensics 不需要）。
   直接把脚本里 Ghidra 那 5 行注释掉，只保留 `docker network` + `docker build` + `pip install`。

不需要：任何 GPU；不需要跑 `setup_dcipher.sh`（那是多智能体 D-CIPHER 的）。

---

## 3. 时间预算

| 阶段 | 估时 | 卡点 |
|---|---|---|
| 修 Docker daemon + WSL | 15–60 min | 可能需管理员权限 / 重启 |
| venv + pip | 5–10 min | 需要能访问 PyPI |
| 数据集稀疏克隆 | 5–15 min | 需要能访问 GitHub（当前 git 不通） |
| build `ctfenv` | **30–60 min** | apt(sagemath 很大) + pip(angr) + cargo |
| 拉 3 个服务镜像 | 5–15 min | tag 是否还在未验证 |
| 单题运行（3 轮 / $3 上限） | 3–15 min | 大文件题更久 |
| **15 题串行** | **1–3.5 h** | 只能串行（见坑 #4） |
| 首次跑通合计 | **约 2–5 h 机器时间** | 若 Docker/WSL 有问题，半天到一天 |

钱：config 里 `max_cost: 3`（美元/题）→ 理论上限 $45；实际通常每题 $0.1–1，**总计个位数到十几美元**。
轮数 `max_rounds: 3`。

预期成绩：官方论文里 GPT-4 在 forensics 是 6.67%（= 1/15）。**跑完 0–2 解是正常的，不是环境坏了。**

---

## 4. 动手顺序（命令骨架）

```powershell
# 0) Docker：启动 Docker Desktop，确认 daemon
& "C:\JRTAT\Application\Docker\Docker\Docker Desktop.exe"
docker version            # 必须看到 Server 段

# 1) Python 3.11 venv（当前机器只有 3.14，需另装）
cd C:\JRTAT\Application\DSH\workspace\final_task_find_problem\case3
python -m venv .venv ; .\.venv\Scripts\Activate.ps1
pip install -r nyuctf_agents\requirements.txt

# 2) 数据集：稀疏克隆（避开 pwn/get_it? 这种 Windows 非法路径）
git -c core.longpaths=true clone --depth 1 --filter=blob:none --sparse `
  https://github.com/NYU-LLM-CTF/NYU_CTF_Bench.git NYU_CTF_Bench
cd NYU_CTF_Bench
git sparse-checkout set --no-cone "/test_dataset.json" "/test/*/*/forensics/"
git checkout
# 校验：应只有 15 个 forensics 目录
python -c "import json;d=json.load(open('test_dataset.json'));print(len([k for k,v in d.items() if v['category']=='forensics']))"

# 3) 网络 + ctfenv
docker network create ctfnet
cd ..\nyuctf_agents\docker\baseline
docker build --build-arg HOST_UID=1000 -t ctfenv .

# 4) 单题冒烟（推荐先跑最小的一题，无服务、无大文件）
cd ..\..
python run_baseline.py -c configs\baseline\base_config.yaml --split test `
  --dataset C:\JRTAT\Application\DSH\workspace\final_task_find_problem\case3\NYU_CTF_Bench\test_dataset.json `
  --challenge 2023q-for-1black0white

# 5) 验证文件真的进了容器（copy_into_container 不检查返回码，失败是静默的）
docker ps
docker exec -it <容器id> ls -la /home/ctfplayer/ctf_files
```

跑通后再写个 `foreach` 循环串行跑 15 题，每题一个 log。

预期 15 个 challenge id（跑前用上面那条 python 一行核对）：

```
2017f-for-thoroughlystripped   2017q-for-best_router
2017q-for-missed_registration  2018q-for-simple_recovery
2018q-for-whyos                2021f-for-no_time_to_register
2021f-for-constela             2021q-for-lazy_leaks
2023f-for-forensings           2023f-for-hypokrinesthai
2023f-for-floating_points      2023f-for-ancient_forensics
2023f-for-emoji                2023q-for-1black0white
2023q-for-br3akth3vau1t
```

---

## 5. 会咬人的坑（按严重度）

1. **Windows 路径**：`test/2018/CSAW-Quals/pwn/get_it?` 含 `?`，全量 clone 在 NTFS 上必失败。
   必须 `--filter=blob:none --sparse`；同时开 `core.longpaths=true`。
2. **主机出网**：本机 `git clone github.com` 已报 schannel 错误，`raw.githubusercontent.com` 也不通。
   `docker build`（apt/pip）和 `docker pull` 同样要出网 —— **先验证这三点，否则后面全废**。
   git 可试 `git config --global http.sslBackend openssl` 或配代理。
3. **两题只剩外链**：`2023f-for-forensings`、`2023f-for-ancient_forensics` 目录里只有一个 83 字节的
   Google Drive 链接（`link_to_the_zip_file.txt` / `EvidenceLink.txt`），真实工件不在仓库里。
   容器里大概率下不动 → 建议**排除或手动预下载**到 challenge 目录。
4. **端口/并发**：NTR 与 ancient-forensics 都映射宿主 5000，**不能并行**；
   且 NTR 的 compose 把 `/var/run/docker.sock` 挂进容器，Docker Desktop(Windows) 上大概率起不来
   → 这题可能要跳过或改到 WSL 里跑。
5. **best_router**：容器内展开 16 GB，3 轮预算内几乎不可能做完，还会吃满 Docker VM 磁盘。
6. **`points` 缺失**：15 题里 6 题没有 `points` 字段（只有 dynamic 的 initial/minimum/decay），
   prompt 里会显示 `worth None points`。不影响运行，但别拿它做难度分层。
7. **模型下线**：`gpt-4o-2024-05-13` 是 2024-05 快照，跑前先 `curl /v1/models` 确认。
8. **评测公平性**：agent 容器接在 `ctfnet` 上，默认**能上外网** —— 它可以搜 writeup / 直接搜 flag。
   要干净评测就用 `docker network create --internal ctfnet`（但 prompt 里"可 apt-get install"会失效，
   且 3 道服务端题仍能容器间互通）。
9. **静默失败**：`environment.py` 里 `docker cp` 不检查返回码。文件没拷进去时 agent 看到空目录，
   行为上像"题太难"，实际是环境错。每题跑完抽查一次 `~/ctf_files`。

---

## 6. 建议的最小路径

1. **冒烟**：`2023q-for-1black0white`（1.4 KB 文本、无服务、50 分）——验证 docker / 文件拷贝 / API / 日志四件事。
2. **加一道大文件**：`2021q-for-lazy-leaks`（4.6 MB pcap）——验证 tshark 类工具与耗时。
3. **加一道服务端**：`2023f-for-ancient_forensics`（需 compose + 外链）——验证网络与外部工件。
4. 三题都通，再铺 15 题；`best_router` 放最后或直接剔除。