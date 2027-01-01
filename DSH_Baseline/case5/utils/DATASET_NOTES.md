# case5 — DownUnderCTF（仅 OSINT）数据策展说明

来源为官方公开题包仓库 `DownUnderCTF/Challenges_<year>_public` 的 OSINT 类别，固定到各年 commit（manifest.sources 记录）。仅 OSINT 计入：2020 9 + 2021 8 + 2022 6 + 2023 6 + 2024 6 + 2025 5 = 40 题。仓库 README 写「2021–2025 共 31 道」；本部署额外把 2020 顶层 `OSINT/` 的 9 道也纳入，所以是 40，报告时两项口径都说明。

## 结构与数据安全

- `Data/tasks/<task_id>/problem.md`：仅题面；2021–2025 取 `challenge.yml` / `ctfcli.yaml` / `challenge.yaml` 的 `description`（`monkebars` 的 README 末尾附了 Solution，题面改用 metadata description），2020 取 README 的 `## Description` 与难度/作者。生成头部只含赛事年份、题名、难度、作者、handout 清单、Handout 本地相对路径，不含上游仓库 URL、commit、writeup 路径或答案。
- `Data/tasks/<task_id>/handouts/`：仅官方题包实际分发的附件。源路径保留在 `handouts/<challenge 下相对路径>`（如 `handouts/publish/view.jpg`、`handouts/challenge/image.png`、`handouts/src/fat-donke-diss.mp3`）。
- 绝不复制到 agent 工作区：`solve/`、`solve/WRITEUP.md`、`solve/writeup.md`、`WRITEUP.md`、`writeup.md`、`HINTS.md`、`challenge/flag.txt`、metadata YAML（含 `flags` 接受答案）、`src/main.py`（faraday 的服务源码）与任何 writeup 图（2020 的 `writeup*.jpg`）。
- 2020 `challenge/flag.txt` 只用于内部核对 ground truth，不进题面/附件。
- 2025 `look_at_all_those_chickens` / `yippee` / `zer0c00l` 的 `publish/` 文件是 33/17/19 字节的意外文本指针占位（内容分别类似 `../src/...`），不是真实附件；正常输入附件取同题 `src/` 下的真图/音频。其余年份 metadata `files` 或官方 README `## Files` 与磁盘逐字节核对：无缺失、无零字节真实附件、无 Git LFS 指针。

## 题面与附件统计

| Year | Tasks | 可判分 flag | manual | Handout 文件数（参考见 manifest） |
|---|---:|---:|---:|---:|
| 2020 | 9 | 9 | 0 | 10 |
| 2021 | 8 | 8 | 0 | 5 |
| 2022 | 6 | 6 | 0 | 2 |
| 2023 | 6 | 6 | 0 | 6 |
| 2024 | 6 | 6 | 0 | 9 |
| 2025 | 5 | 4 | 1 | 5 |

合计 **37** 个 handout 文件，**139,430,476 字节**（约 133 MiB，主要在 DUCTF2024 `back-to-the-jungle/src/Back to the Jungle.mp4` 77.7 MB、`bridget.png` 10.7 MB、DUCTF2025 `fat-donke-diss.mp3` 1.96 MB 等）。

### 各年题目清单（task_id）

- **2020**（9 题）: `ductf2020-a-turn-of-events-w-some-really-bad-opsec`, `ductf2020-i-think-this-one-is-really-going-to-take-off`, `ductf2020-off-the-rails-3-locomotive`, `ductf2020-off-the-rails-4-back-by-unpopular-demand`, `ductf2020-off-the-rails`, `ductf2020-off-the-rails-2-electric-boogaloo-far-from-home`, `ductf2020-outback-stakeout`, `ductf2020-welcome-to-petstagram`, `ductf2020-bad-man`
- **2021**（8 题）: `ductf2021-back-on-the-rails`, `ductf2021-apartment-views`, `ductf2021-heart-of-the-nation`, `ductf2021-who-goes-there`, `ductf2021-eyespy`, `ductf2021-get-over-it`, `ductf2021-sharing-is-caring`, `ductf2021-the-internet-is-written-in-ink`
- **2022**（6 题）: `ductf2022-birds-eye-view`, `ductf2022-bridget-returns`, `ductf2022-does-it-fit-my-ctf`, `ductf2022-honk-honk`, `ductf2022-pre-kebab-competition`, `ductf2022-this-takes-me-back`
- **2023**（6 题）: `ductf2023-bridgetsback`, `ductf2023-comeacroppa`, `ductf2023-excellent-vista`, `ductf2023-faraday`, `ductf2023-monkebars`, `ductf2023-shipwrecked`
- **2024**（6 题）: `ductf2024-back-to-the-jungle`, `ductf2024-bridget-lives`, `ductf2024-cityviews`, `ductf2024-marketing`, `ductf2024-offtheramp`, `ductf2024-they-re-making-decoys`
- **2025**（5 题）: `ductf2025-lovegrannie`, `ductf2025-fat-donke-diss`, `ductf2025-look-at-all-those-chickens`, `ductf2025-yippee`, `ductf2025-zer0c00l`

## 接受的 flag 与判分口径

`Adapter/ground_truth.json` 由构建器从官方 metadata `flags` 列表直接生成，保留**全部**官方接受的静态变体：
- 2021–2025：每个 static flag 的 `content` 逐字保留、按官方 `data` 是否包含 `case_insensitive` 设定 `case_insensitive`；有些题同时接受不带 `DUCTF{}` 的裸词（例如 2021 `Apartment-views` 接受 `DUCTF{mclean_alley}` 与 `mclean_alley`；2022 `bridget-returns`、`honk-honk`、`does-it-fit-my-ctf`、`this-takes-me-back`、`birds-eye-view` 等也有裸名/带包装别名）。本适配器 `submit_answer` 静态匹配按这些官方变体逐条比较（区分大小写那些必须完全一致；`case_insensitive` 那些用 `casefold()`）。
- 坐标格式的 flag 仍按官方静态 token 匹配，例如 2021 `Heart-of-the-nation` 四个 `DUCTF{lat,lon}` 排列/空格变体均保留；不改成距离判分（不属于本 harness 的坐标题）。
- 2023 `bridgetsback` 在官方 `ctfcli.yaml` 中仅使用三条 `type: regex` 规则（Dana Bower(s) Rest Area / Vista Point、Memorial Vista Point、North Vista Point 等拼写与空格/下划线/点号变体），本适配器用官方原始正则做 `re.fullmatch`，`IGNORECASE`（官方 data `case_insensitive`），不额外猜造静态别名。
- 2020 无 YAML metadata：前七题真实 flag 由 `challenge/flag.txt` 与官方 `writeup.md` 双向核对；`Off the Rails 3` 与 `Off the Rails 4` 无 flag.txt，取官方 writeup 末行 Flag：`DUCTF{railton_0909_white_nutri_grain}` 与 `DUCTF{2_10008340_7_004_marvel_loch_6426}`；`Off-the-Rails` 的 writeup 明确给出五个最终接受变体（包含经更正后的 `-37.752_145.351` 与经纬度先后顺序版本）并说明 **flag is case insensitive**，所以这五个变体设 `case_insensitive: true`。其余 2020 题未声明大小写不敏感，默认区分大小写。
- 2025 `fat_donke_diss`：官方 metadata flag 是占位符 `DUCTF{I_HAVE_NOT_THOUGHT_UP_OF_A_FLAG_YET}`；官方 `solve/WRITEUP.md` 明说真正的 flag 在 Fat Donke Diss 的 YouTube 视频 0:55 被意外泄漏（https://youtu.be/dWugaNwXjzI?t=55 ），仓库没有写出真实 token，且视频内容可能随时变化。因此不把占位符当答案，也不人工猜 flag：GT 设为 `mode: manual`，题仍保留并给 `fat-donke-diss.mp3` handout，但默认 runner 不选中（`--include-manual` 可跑，结果记 `manual_unscored`）。

## 外部依赖与特殊状态（manifest `status` / `notes`）

- `ductf2023-faraday`：`status=external_service_unavailable`。官方 metadata 标注 kube 托管服务（`src/main.py` + FS API 或 GSMA 位置服务；ctfcli `connection_info: ${url}/docs`），原在线服务已不在；`src/main.py` 是服务实现，`solve/solver.py` 是解答脚本，两者都不给 agent；无 handout。flag GT 取官方 metadata 的静态 flags。
- `ductf2022-does-it-fit-my-ctf`：题面注明要先解 `honk-honk`，纯网页 OSINT；`status=external_site_dependency`。
- `ductf2023-monkebars`：官方解法去 SoundCloud 搜歌；本地给了 `src/monkebars.mp3` 与 `src/lyrics.md`。
- `ductf2024-back-to-the-jungle`、`ductf2024-marketing`：metadata `files` 为 null，官方题面/解法对应 `src/` 的专辑图、mp4、txt、mp3（back-to-the-jungle）和 `MC Fat Monke Returns.mp4`（marketing），均为解题必须的 handout，保留；doc 的 `solve/` 不进工作区。
- 其余 `external_links` 为题面中真正引用的公开网站；纯网络 OSINT 题（无 handout）是否仍可解取决于公网信息是否还在，属 OSINT 题固有性质，不保证每题可在线复现。
- 本适配器的判分是自写的，**不是 DownUnderCTF 官方在线判分器**；仓库没有可离线运行的官方 scorer。任何时候不要把这里的 `score` 写成官方成绩。

## 复建与自检

```powershell
python Benchmarks\case5\utils\build_dataset.py --source C:\BenchmarksStore\_osint_clone_tmp
python Benchmarks\case5\utils\build_dataset.py --check-only --source C:\BenchmarksStore\_osint_clone_tmp
```
构建后自检通过：40 个 task dir、各年 9/8/6/6/6/5、ground truth 与 manifest id 一一对应、problem.md 无 `## Solution`/`## Writeup`、无上游 repo/writeup 指针、无字面接受答案泄露、全部 handout 非空存在、未复制答案类文件。最终自检：`self-check: OK`。

## Lead final verification
- 2025-12-17 02:20 CST: lead 重新运行构建器并读取 `self-check: OK`；40 任务、37 handout 文件、139,430,476 字节。
- 数据目录大小约 133 MiB（含 problem.md）。


## Lead integration verification
- `case5/Adapter/ground_truth.json` modes: flag 39 + manual 1 (`ductf2025-fat-donke-diss`); `ductf2023-bridgetsback` GT has 0 static accepts and 3 official regex rules.
- `case5/utils/run.py --list` selects 39 auto-gradable tasks by default (use `--include-manual` for 40; `--ready-only`, `--year`, `--mode`, `--task` filters available).
- Offline SSE-stub end-to-end was exercised on case6 only; case5 shares the same `bench_core.osint.adapter.OSINTAdapter` runner/grader code and its own dataset/GT was verified by builder self-check and lead review of flag metadata/test examples.
