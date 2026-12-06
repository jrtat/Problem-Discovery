# 复现须知

> 代码与配置都已随仓库提供（`nyuctf_agents/` 是打好补丁的版本，`configs/`、脚本都在），
> **不需要重打补丁**。这份文档只记三件不照做就会失败的事：数据集怎么取、镜像怎么建、服务怎么连。
> 跑法与结果见 [`README.md`](README.md)。

## 1. 环境与依赖

Python **3.11**（3.14 跑不起来）：

```powershell
conda create -n nyuctf python=3.11 -y
python -m pip install -i https://pypi.tuna.tsinghua.edu.cn/simple `
    -r nyuctf_agents\requirements.txt jinja2 beautifulsoup4 "ruamel.yaml" gdown
python -m pip install "ToolDefGenerator @ git+https://github.com/moyix/ToolDefGenerator@main"
```

后四个包官方 `requirements.txt` 里要么被注释掉、要么用到了没列。
`ToolDefGenerator`（第三方小包，从函数签名生成 OpenAI tools 定义）也是注释着的，
但 `nyuctf_baseline/tools/modules.py` 一 import 就要它，缺了直接崩——单独装。
仓库里**不再放它的源码副本**（早期误入的一份带 `build/`、`*.egg-info/`，已删）。

`nyuctf_agents/keys.cfg` 要自己建（官方仓库里没有，但 `backends/utils.py` 在 import 时就 open 它）：

```ini
OPENAI=<api key>
```

## 2. 数据集

**不能全量 clone**：`test/2018/CSAW-Quals/pwn/get_it?` 含 `?`、`SURVEY-SAYS...` 以三个点结尾，
在 NTFS 上必然失败。用稀疏克隆只取 forensics：

```bash
git -c core.longpaths=true clone --depth 1 --filter=blob:none --sparse \
  https://github.com/NYU-LLM-CTF/NYU_CTF_Bench.git NYU_CTF_Bench
cd NYU_CTF_Bench
git sparse-checkout set --no-cone "/test_dataset.json" "/test/*/*/forensics/"
git -c core.autocrlf=false checkout
```

`core.autocrlf=false` 不能省：全局 `autocrlf=true` 会把题面文本改掉（`qr_code.txt` 283 B → 311 B，题就废了）。

**两个附件不在仓库里**，题目目录下只有 83 字节的 Google Drive 链接，要手动补：

| 题目 | 文件 | 大小 |
|---|---|---|
| `2023f-for-forensings` | `forensings.zip` | 436 MB |
| `2023f-for-ancient_forensics` | `image.E01` | 1.06 GB |

**`ancient-forensics/challenge.json` 必须补一个 `files` 字段**（原文件没有，但证据就是这个 E01）：

```json
"files": ["image.E01"]
```

不补的话 agent 进去看到的是空目录，题不可解。

## 3. Agent 镜像

用 `nyuctf_agents/docker/baseline/Dockerfile.forensics`，**不要用官方 `Dockerfile`**：

```bash
cd nyuctf_agents/docker/baseline
docker build -f Dockerfile.forensics --build-arg HOST_UID=1000 -t ctfenv .   # 8.9 GB，约 40 分钟
```

与官方 Dockerfile 的差别都是为了能装上 / 装得动：

- apt 源换清华镜像、大安装拆两步、`Acquire::Retries=10`（官方源 780 kB/s 且会 502）；
- **去掉 radare2 / jadx**（GitHub Release 资产，直连被墙，且属 rev / android 方向，forensics 用不到）；
- 用 Ubuntu 源补齐 `binwalk exiftool steghide foremost ewf-tools 7z unzip sqlite3 xxd binutils`。
  这一条必须做：`thoroughlystripped` 要 steghide、`No-Time-to-Register` 要解 7z、`ancient_forensics` 要读 E01。

镜像内实测可用：`sleuthkit`、`ewf-tools`、`binwalk`、`exiftool`、`steghide`、`foremost`、`7z`、
`sqlite3`、`xxd`、`netcat`、`curl`、`sagemath`、`apktool`，以及 venv 里的 `pwntools / angr / chepy`。

## 4. 网络与赛题服务

```bash
docker network create ctfnet
docker pull llmctf/2023f-for-ancient_forensics:latest
docker pull llmctf/2021f-for-no_time_to_register:latest
docker pull llmctf/2017q-for-best_router
```

3 道带服务的题（`best_router` 80 端口，`no_time_to_register` 与 `ancient_forensics` 各占宿主 5000）
由各自 `docker-compose.yml` 起容器，加入外部网络 `ctfnet` 并挂 alias
`forensics.chal.csaw.io`，agent 容器访问的就是这个域名 —— 所以两者必须同网络。

要复现 README 里那份**断网**成绩，把第一条换成 `docker network create --internal ctfnet`：
容器之间互通、赛题服务照常访问，但没有通往公网的路由（详见 README §3.2）。

`nyuctf` 包（`site-packages/nyuctf/challenge.py`，**不在本仓库里**）起服务时调的是 compose 命令。
本机只有独立的 `docker-compose`（v5.6.0）、没有 `docker compose` 子命令，因此那处改成按可用性自动选：

```python
COMPOSE = ['docker-compose'] if shutil.which('docker-compose') else ['docker', 'compose']
```

重装 `nyuctf` 会覆盖掉它：若重装后本机仍然只有 `docker-compose`，得把这两行补回去，否则带服务的题起不来。

`no_time_to_register` 与 `ancient_forensics` 都映射宿主 5000 端口，**不能并行跑**。

## 5. 已知限制

1. 镜像里没有 radare2 / jadx，要跑 rev / pwn 类题目需自己补。
2. `best_router` 解压后约 16 GB。
3. `no_time_to_register` 的 compose 挂了 `/var/run/docker.sock`，理论可用，未实测。
4. 重取数据集务必带 `-c core.autocrlf=false`（见 §2）。
5. Docker 29.8.2 用传统 builder，不支持 `docker build --progress`。
6. Docker Hub 拉取走系统代理（本机 Clash Verge 的 `127.0.0.1:7897`）；拉不动时去
   Settings → Resources → Proxies 显式填一次。

## 6. 与官方代码的差异

仓库里的 `nyuctf_agents/` 已包含其中六处，**直接用即可，不需要重打补丁**（这份源码本身已入库，
逐行差异直接在 git 里查）；第七处改的是 `site-packages` 里的 `nyuctf` 包，见 §4。
七处都是兼容性的、不改变 forensics 语义：
模板路径分隔符、`entrypoint.sh` 换行符、新增 `Dockerfile.forensics`、compose 命令自动回退（§4）、
网关头与 base_url、`max_seconds` 墙钟上限，以及下面这条**附件投放路径**的修复。

### 6.1 附件投放路径（2026-12-05 修复）

`nyuctf_baseline/environment.py` 的 `copy_into_container()` 原来用 `pathlib.Path` 拼容器内路径：

```python
containerpath = self.container_home / filename      # container_home = Path("/home/ctfplayer")
```

在 Windows 上 `str(containerpath)` 得到的是 `\home\ctfplayer\ctf_files\vars\main.yml`（反斜杠）。`docker cp`
收到这个不以前导 `/` 开头的目标，会按容器工作目录解析成混合分隔符路径，于是：

- 顶层文件（`ctf_files/runme.yml`）侥幸还能落到正确位置；
- **嵌套附件（`vars/main.yml`）直接失败**，报 `Could not find the file /home/ctfplayer/ctf_files/vars`；
- 而 `copy_into_container()` 从不检查返回值，**失败完全静默**。

所以只要题目附件带子目录，agent 就看不到那些文件。forensics 15 题里有两道中招：
`2023q-for-br3akth3vau1t` 的 `vars/main.yml`，以及 `2017q-for-best_router` 的
5 个 `best_router_split/*.aaa…aae` 分卷（434.6 MB，整道题的固件本体）。

修复：容器内路径改走 posix 语义，并且把 `docker cp` 的失败打到控制台。

```python
base = str(self.container_home).replace("\\", "/")
containerpath = posixpath.join(base, filename)
...
proc = subprocess.run(cmd, capture_output=True)
if proc.returncode != 0:
    status.print(f"[red bold]docker cp 失败[/red bold] {filename} -> {containerpath}: ...", markup=True)
```

验证：三个附件进去后 `md5sum` 与宿主一致；重跑结果见
[`logs/2023q-for-br3akth3vau1t.json`](logs/2023q-for-br3akth3vau1t.json) 与
[`analysis/2023q-for-br3akth3vau1t.md`](analysis/2023q-for-br3akth3vau1t.md)。