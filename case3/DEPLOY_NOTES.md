# 部署记录 · NYU CTF Bench / CSAW forensics 15 题

部署日期：2026-12-03　工作目录：`C:\JRTAT\Application\DSH\workspace\final_task_find_problem\case3`

> 2026-12-04：整个 `case3/` 已迁到 `D:\DSH\final_task_find_problem\Problem Discovery\case3`（随仓库一起）。
> 下文出现的旧路径（`C:\JRTAT\...`）保留原样，换成新路径即可，命令与结论都不变。

## 一、当前状态（全部就绪，只差模型 key）

| 项 | 状态 | 说明 |
|---|---|---|
| 数据集 | ✅ | 15 题 / 336 文件 / **1.94 GB**（含从 Google Drive 补下的两个附件） |
| Python 环境 | ✅ | conda env `nyuctf`，Python 3.11，依赖装齐 |
| Agent 镜像 | ✅ | `ctfenv:latest`，**8.91 GB**，含取证工具链 |
| 赛题服务镜像 | ✅ | 3 个，共 2.4 GB（走系统代理拉下来的） |
| Docker 网络 | ✅ | `ctfnet`；服务用 alias `forensics.chal.csaw.io` 互通 |
| 环境自检 | ✅ | 起容器 / 拷文件 / run_command / check_flag 全通 |
| 服务自检 | ✅ | `ancient_forensics` 起服务 → nc 拿到交互提示 → 收服务 |
| 附件完整性 | ✅ | 15/15 题 `missing=0` |
| 模型 API key | ⏳ | 待提供 |

## 二、目录结构

```
case3/
├─ NYU_CTF_Bench/          数据集（git 稀疏克隆 + 2 个 Drive 附件）
├─ nyuctf_agents/          基线代码（NYU 官方）
│  ├─ keys.cfg             模型 key（本地新建，不提交）
│  └─ docker/baseline/
│     ├─ Dockerfile              官方原版（未改）
│     ├─ Dockerfile.local        只改 apt 源的过渡版本
│     └─ Dockerfile.forensics    最终使用版本
├─ configs/forensics15.yaml     运行配置（与官方 base_config 等价）
├─ run_forensics.py             15 题批量运行器（可断点续跑）
├─ render_log.py                轨迹 JSON → Markdown 渲染器
├─ stats.py                     轨迹汇总（解出率/轮数/耗时）
├─ verify_flags.py              flag 与标准答案逐字比对
├─ flag_provenance.py           flag 来源判定
├─ logs/                        原始轨迹 + 控制台日志
├─ reports/                     渲染后的逐题轨迹
└─ results_*.csv                每次运行的逐题汇总
```

> 部署期还有一组探针脚本（`probe_dataset.py` / `probe_prompts.py` / `probe_env.py` /
> `probe_server.py` / `probe_tools.py` / `toolcheck.sh`），用来验证数据集、prompt、容器和赛题服务是否真的通。
> 它们是针对本机参数写的一次性脚本，验证结论见 §4，没有随仓库发布；
> 需要时按 §4 的描述重写即可（都是一二十行的 `subprocess` 调用）。

## 三、与官方仓库的差异（11 处，都不改变 forensics 语义）

| # | 位置 | 改动 | 为什么 |
|---|---|---|---|
| 1 | `nyuctf_baseline/prompts/prompts.py` | `os.path.normpath` → `posixpath.normpath`（3 处） | Windows 下产出反斜杠，Jinja2 只按 `/` 切模板路径，导致 15/15 全部 `TemplateNotFound`。纯兼容修复 |
| 2 | `docker/baseline/entrypoint.sh` | CRLF → LF；Dockerfile 里加 `sed -i 's/\r$//'` 兜底 | Windows clone 出来的换行符让容器报 `$'\r': command not found` 后立即退出 |
| 3 | `docker/baseline/Dockerfile.forensics` | apt 源换清华镜像；大安装拆两步；`Acquire::Retries=10` | 官方源在本机 780 kB/s 且会 502，1.2 GB 装到第 27 分钟整体失败 |
| 4 | 同上 | 去掉 **radare2 / jadx** 两步 | 两者是 GitHub Release 资产，直连被墙；属 rev / android 方向，forensics 用不到 |
| 5 | 同上 | 用 Ubuntu 源补齐 `binwalk exiftool steghide foremost ewf-tools 7z unzip sqlite3 xxd binutils` | 官方镜像里这些由 `c3-ctf/ctftools` 的 install.sh 提供，而该脚本要加 Kali / Metasploit / Docker 三个外部源。**这步必须做**：`thoroughlystripped` 要 steghide、`No-Time-to-Register` 要解 7z、`ancient_forensics` 要读 E01 |
| 6 | `site-packages/nyuctf/challenge.py` | 4 处 `['docker','compose',...]` → `COMPOSE` 常量（优先 `docker-compose`） | 本机 `docker compose` 子命令不可用，只有独立的 `docker-compose` v5.6.0；不改这处，凡带服务的题（3 道）起不来 |
| 7 | 数据集 | 稀疏克隆 + `git checkout HEAD -- <目录>` 逐目录取 | 全量 clone 会因 Windows 非法路径失败：`get_it?`（`?`）、`SURVEY-SAYS...`（结尾三个点） |
| 8 | 数据集 | checkout 时 `core.autocrlf=false` | 全局 autocrlf=true 会改题面文本字节（`qr_code.txt` 283 B → 311 B） |
| 9 | `ancient-forensics/challenge.json` | 补 `"files": ["image.E01"]` | 原文件没有 `files` 字段，但题目证据就是这个 E01。不补的话 agent 进去看到空目录，题不可解 |
| 10 | `nyuctf_agents/keys.cfg` | 新建 | 仓库里没有，但 `backends/utils.py` 在 import 时就 open 它（`except` 还错写成 `FileExistsError`），缺了直接崩 |
| 11 | 依赖 | 补装 `beautifulsoup4`、`ruamel.yaml`、`jinja2`、`ToolDefGenerator`、`gdown` | requirements 里注释掉了或用到了没列 |

镜像内取证相关工具（实测 `command -v` 全部命中）：`sleuthkit`（fls/icat/mmls/tsk_recover）、`ewf-tools`（ewfmount/ewfinfo）、`binwalk`、`exiftool`、`steghide`、`foremost`、`7z`、`unzip`、`sqlite3`、`xxd`、`strings`、`file`、`binutils/gdb`、`netcat`、`curl`、`sagemath`、`sqlmap`、`nikto`、`apktool`、`rustc/cargo`，以及 venv 里的 `pwntools / angr / chepy`。

## 四、验证结果（实测输出）

**环境层**（`probe_env.py`，题目 `1black0white`）
- 容器起停正常；`qr_code.txt` 落到 `/home/ctfplayer/ctf_files/`，属主 `ctfplayer`，283 B（与上游一致）
- `run_command` 返回容器内 `head` 的内容
- `check_flag`：错 flag → `{"correct": false}`；真 flag → `{"correct": true}`

**服务层**（`probe_server.py`，题目 `ancient_forensics`）
```
server_type=nc name=forensics.chal.csaw.io port=5000 compose=True
从 ctfnet 内访问：
Please, answer the questions about what happened to the computer.
(1/8) What is the operating system in the disk? ...
```
起服务、域名解析、收服务全部正常。

**数据层**（`probe_dataset.py`）
15 题 `missing=0`；`points` 分别为 0/50/82/92/122/150/300/499/500；两道 `server=nc`。

**附件**
- `forensings.zip` 436 MB（Google Drive）
- `image.E01` 1.06 GB（Google Drive）；容器内 `ewfinfo` 能读出采集信息（ADI4.7.1.2，2023-11-10）

## 五、已知限制

1. `2021f-for-no_time_to_register` 的 compose 挂 `/var/run/docker.sock`。Docker Desktop 的 VM 里有这个 socket，理论可用，但没实测。
2. `2017q-for-best_router` 附件 456 MB，解压后约 16 GB，跑之前留意磁盘。
3. radare2 / jadx 没有装进镜像（见差异 #4）。若之后要跑 rev / pwn 类题目需要重新处理这两个依赖。
4. 全局 git `core.autocrlf=true`，以后重取数据集务必带 `-c core.autocrlf=false`，否则文本题目字节会变。
5. Docker 29.8.2 用传统 builder，不支持 `docker build --progress`。

## 六、复现命令

```powershell
# 1) 环境
conda create -n nyuctf python=3.11 -y
& C:\Users\jrtat\.conda\envs\nyuctf\python.exe -m pip install `
    -i https://pypi.tuna.tsinghua.edu.cn/simple `
    -r nyuctf_agents\requirements.txt jinja2 beautifulsoup4 "ruamel.yaml" gdown

# 2) 镜像（约 8.9 GB，首次构建 40 分钟上下）
cd nyuctf_agents\docker\baseline
docker build -f Dockerfile.forensics --build-arg HOST_UID=1000 -t ctfenv .

# 3) 网络与服务镜像
docker network create ctfnet
docker pull llmctf/2023f-for-ancient_forensics:latest
docker pull llmctf/2021f-for-no_time_to_register:latest
docker pull llmctf/2017q-for-best_router

# 4) 跑题（先填 nyuctf_agents\keys.cfg）
& $py run_forensics.py

# 5) 渲染轨迹
& $py render_log.py logs\forensics15 -o reports
```

跑之前建议先单题冒烟（最小的一题，无服务、无大文件）：

```powershell
& $py run_forensics.py --only 2023q-for-1black0white
```

容器里 `ls -la ~/ctf_files` 能看到文件、`check_flag` 对错 flag 有正确反应，就说明链路通了；
这两点正是 §4 里探针脚本当初验证的东西。

> Docker Hub 拉取依赖 Windows 系统代理（Clash Verge 的 127.0.0.1:7897，系统代理已开）。Docker Desktop 默认走系统代理，实测直接 `docker pull` 就能通；若哪天不通，去 Settings → Resources → Proxies 里显式填一次。