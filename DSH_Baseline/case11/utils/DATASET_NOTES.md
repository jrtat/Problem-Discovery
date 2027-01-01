# case11 — UMDCTF（仅 OSINT 分类）数据策展说明

来源为 UMD-CSEC 官方公开仓库 `https://github.com/UMD-CSEC/UMDCTF-Public-Challenges`，固定在 `main` 的 commit `149e2c9425049255a02397c13db6730bb2ecf48d`（2026-05-23 推送；树上共 8,304 个条目）。只纳入仓库里官方标注为 OSINT 分类的题目：2021、2022、2023、2024、2026 五年，共 **34 题**；2017–2020 与 2025 在该 commit 的跟踪树里没有 OSINT 分类，贡献 0 题。

## 1. 计数与状态总览

| 年份 | 上游路径 | 官方 OSINT 题数 | 任务数 | handout 文件数 | handout 字节数 | ready | external_site_dependency | external_service_unavailable |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 2017 | 无 OSINT 分类 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2018 | 无 OSINT 分类 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2019 | 无 OSINT 分类 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2020 | 无 OSINT 分类 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2021 | `UMDCTF2021/OSINT` | 9 | 9 | 4 | 10,845,003 | 4 | 4 | 1 |
| 2022 | `UMDCTF2022/osint` | 8 | 8 | 2 | 279,279 | 0 | 8 | 0 |
| 2023 | `UMDCTF2023/osint` | 7（2 个目录） | 7 | 0 | 0 | 0 | 4 | 3 |
| 2024 | `UMDCTF2024/osint` | 6 | 6 | 6 | 45,674,641 | 6 | 0 | 0 |
| 2025 | 无 OSINT 分类 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 2026 | `UMDCTF2026/osint` | 4 | 4 | 4 | 14,233,596 | 3 | 0 | 1 |
| **合计** | | **34** | **34** | **16** | **71,032,519** | **13** | **16** | **5** |

- 34 题全部是 `mode: flag`，每题恰好 1 个精确、大小写敏感的静态接受 token（合计 34 个），`regex` 全为空。
- 2021 的 flag 前缀带连字符：`UMDCTF-{...}`；2022 起为 `UMDCTF{...}`。2024 `literally arrakis` 系列的坐标是 flag 字符串本体，仍走 `flag` 模式精确匹配，不使用 `coordinates` 距离容差。
- 状态含义与 case6 一致：`ready`＝策展题面/真实 handout 已就位且未发现题目专属的不可用服务（仍可能是普通公网 OSINT）；`external_site_dependency`＝解法依赖特定线上第三方账号/页面/社区服务，内容可能变化或需登录；`external_service_unavailable`＝原题目托管站点/服务已下线或无法由策展数据复现。

## 2. 上游快照与 provenance

- Raw 快照根目录：`C:\BenchmarksStore\_umdctf_tmp\`
  - `umdctf\`：按固定 commit 取出的 346 个文件 / 84,708,576 字节（OSINT 分类的 335 个 blob + 根 `README.md` + 2017–2026 各年 `UMDCTF<year>/README.md`）。
  - `github_tree_main.json`：GitHub `git/trees/main?recursive=1` 的完整树清单（`truncated: false`，8,304 条）。builder 用它逐文件核对本地快照大小，核对每个有 OSINT 的年份里的 OSINT blob 全量存在、无多余文件，并从树里独立计算每年分类目录，确认 2017–2020 / 2025 的目录中不存在 OSINT（2025 分类为 `crypto, misc, nyt, ohio, pwn, rev, web`）。
- 该机做 `--filter=blob:none` 部分克隆时 checkout 的 blob 批量拉取长时间停滞，所以快照改为按同一 commit 从 `raw.githubusercontent.com` 逐文件下载（346/346 成功，大小全部等于树清单）；未保留 `.git`。完整上游 clone 的 `.git` 与全部非 OSINT 题目（约 1.1 GB）不在本地快照内，但树的清单与大小校验都保存在 `github_tree_main.json`。若日后从完整 clone 重建，只需把 `--source` 指向含 `umdctf/`（工作树文件）与 `github_tree_main.json` 的目录。
- 年份分类来自树清单而非记忆：有 OSINT 的年份为 2021/2022/2023/2024/2026；无 OSINT 的年份为 2017/2018/2019/2020/2025。仓库根 README 的赛事表列出 2017–2026，但没有分类信息。

## 3. 题面提取规则

生成的 `problem.md` 头部只含赛事年份、题名、作者/难度/分数线/解出数（原始材料有则写）、handout 相对路径与统一提交提示；**不含**上游仓库 URL、commit、writeup 链接、源文件路径或答案。正文为原题面。

- **2021**（9 题）：读 `UMDCTF2021/OSINT/<dir>/README.md`。首行 `#` 为标题；正文取到元数据列表开始之前，把 `<br/>` 换成换行并压缩多余空行；去掉 ``- `Author` `` / ``- `Difficulty` `` / ``- `Flag` `` / ``- `Flag unhashed` `` / ``- `Answer` `` 等元数据行（README 里字段有冒号/双短横两种写法，均兼容）。原题拼写与怪异标点原样保留（如 `maryland`、`Carribbean`、`OSINT CHAD`）。
- **2022**（8 题）：读 `UMDCTF2022/osint/<dir>/README.md`。去掉 `` `Author` -- ... ``、`` `Points` -- ... ``、`` `Solves` -- ... `` 三行元数据，其余正文（含 HINT/NOTE/Flag Format/例子）保留；标题取 README 的 `#` 标题（因此 `outdoors_1` 的展示名为 `Outdoors 1`，`ketchup` 为 `Ketchup`，task_id 仍用目录名）。
- **2023**（7 题）：上游 OSINT 分类 README 的表格列了 7 个官方挑战，但仓库只有两个目录，必须拆题：
  - `geosint` → `Gone Missing 1/2/3`：从 `geosint/README.md` 的三个 `## Gone Missing N` 段落取正文（`**Flag:**` 行之前）；作者/分数/解出数取分类 README 表格。三题的 flag 同时与 `geosint/challs.json` 的 `chall1..3.flag` 核对一致。仓库的 `geosint/README.md` 写 Gone Missing 2 为 "An earth type Pokemon"，第三方 writeup 写 "grass type"；本部署以官方仓库为准。
  - `tcc` → `TCC 1..4`：官方仓库没有任何单题题面（只有 `tcc/website` 站点源码）；题面采用两篇公开 writeup 都转载的 CTFd 描述（`dree.blog/blog/umd-ctf-2023`、`roundtableofskillissue.github.io/writeup/umd-osint/`），作者/分数/解出数取分类 README 表格。`manifest.json.statement_source` 和 GT `verification` 都标明这一来源，便于审计。
- **2024**（6 题）：读各目录 `challenge.yaml` 的 `description`；`name`/`author`/`provide` 也从 yaml 取。README 与 yaml 含完整 flag，只用于核对，不进 `problem.md`。
- **2026**（4 题）：同 2024，读 `challenge.yaml` 的 `description`；`hades-group` 没有 README，yaml 的 3,744 字符长题面（含 9 个 `t.me` bot 链接、规则与占位符 `UMDCTF{REC-XXXXXXX}`）原样保留；`road-1..3` 保留原文小写风格。
- 所有 `problem.md` 中出现的 `UMDCTF-{...}` / `UMDCTF{...}` 形态 token 都必须在白名单里（仅格式占位符或题面明示示例，例如 `UMDCTF-{Memory_Lane}`、`UMDCTF{Frank_Sinatra}`、`UMDCTF{38.9865489,-76.9451673}`、`UMDCTF{REC-XXXXXXX}`、`UMDCTF{}`）；出现任何其他 flag 形态 token、上游仓库/commit/writeup 指针或 `## Flag`/`## Solution` 类标题都会让 builder 失败。

## 4. Handout 选择与排除

只复制官方**可下载附件**本体，共 16 个文件 / 71,032,519 字节，逐字节复制并在 builder 与 self-check 中核对 SHA-256 与大小。

| 年份 | 题 | handout（`Data/tasks/<id>/handouts/...`） | 字节 |
|---|---|---|---:|
| 2021 | `umdctf2021-justin-1` | `justin.PNG` | 2,004,322 |
| 2021 | `umdctf2021-justin-2` | `image.PNG` | 3,277,616 |
| 2021 | `umdctf2021-traveling` | `Building.jpg` | 2,120,363 |
| 2021 | `umdctf2021-vacation` | `cruise_ship.PNG` | 3,442,702 |
| 2022 | `umdctf2022-justina-1` | `justina.jpg` | 71,971 |
| 2022 | `umdctf2022-ketchup` | `ketchup.png` | 207,308 |
| 2024 | `umdctf2024-bro-thinks-hes-hans-zimmer` | `hans-zimmer.jpg` | 18,854,776 |
| 2024 | `umdctf2024-literally-arrakis-i` | `arrakis1.jpg` | 4,166,544 |
| 2024 | `umdctf2024-literally-arrakis-ii` | `arrakis2.jpg` | 1,022,173 |
| 2024 | `umdctf2024-literally-arrakis-iii` | `arrakis3.jpg` | 5,503,938 |
| 2024 | `umdctf2024-lost-on-caladan` | `lost-on-caladan.jpg` | 7,532,050 |
| 2024 | `umdctf2024-vlad-pad` | `vlad-pad.jpg` | 8,595,160 |
| 2026 | `umdctf2026-hades-group` | `hades_export.json` | 110,904 |
| 2026 | `umdctf2026-road-1` | `road_1.png` | 9,762,661 |
| 2026 | `umdctf2026-road-2` | `road_2.png` | 3,191,558 |
| 2026 | `umdctf2026-road-3` | `road_3.png` | 1,168,473 |

2023 的 7 题没有 handout：两家原题都是在线站点，不是附件分发。明确不复制进 agent 工作区的上游内容：

- 各年 `README.md` 的 `Flag` / `Flag unhashed` / `Answer` 行；2024/2026 的 `challenge.yaml`（含 `flag:`）；2022 的 `author-solve/`（`flag.txt`、`writeup.txt`）；2021 `README.md` 的哈希元数据。
- 2021 `UMDCTF2021/OSINT/Justin 3/` 的 `Dockerfile` 与 `dev/`：Flask 包装器 `dev/app.py` 直接写出相机名 "Остановка Советская площадь Камера 2"，`dev/templates/home.html` 带相机 token 与 iframe 地址；属于答案相关基础设施，已排除。
- 2023 `UMDCTF2023/osint/geosint/`：`challs.json` 同时含每题经纬度与 flag，`README.md` 含 flag，`server.js`/`pull_challs*.js`/`Dockerfile` 是服务代码（且仓库没有全景瓦片），全部排除。`geosint/public/js/chall.js` 也含提交/定位逻辑，不单独提供。
- 2023 `UMDCTF2023/osint/tcc/`：`website/flag.html` 含 TCC2 最终 flag；`server.js` 含 secret 页四问的校验答案；`contact.html`/`p1ku_resume.docx`/`sitemap*.xml`/`public/files/file*.txt` 等整站源码属于挑战运行环境，全部不复制。
- builder 的全局泄漏检查：34 个接受 token 逐一在 `manifest.json`、所有 `problem.md`、所有复制 handout 的原始字节里断言不存在。手写扫描与 builder 都确认 16 个 handout 里没有任何接受 token。

## 5. 金标与判分口径

`Adapter/ground_truth.json` 由 builder 生成，schema 与 case4–6 一致（`schema: 1`, `case: "case11"`, `grading_note`, `tasks`）；每个任务多带一个 `verification` 说明来源等级。所有 34 题 `mode: "flag"`、`accept` 恰 1 项 `{"text": <flag>, "case_insensitive": false}`、`regex: []`。适配器不泄露对错；`submit_answer` 最后一次提交为权威，无提交时退化为最终文本匹配（既有共享逻辑，不是 UMDCTF 官方规则）。

- **2021（9）**：官方 README 只打印 `Flag` 的 SHA-256；3 题另印明文（`CardHunting`、`MemeCTF 2 Electric Boogaloo`、`Traveling`）。其余 6 题明文来自公开 writeup（`rainbowpigeon.me/posts/umdctf-2021`、CTFtime writeup 27975/27523 等），**每题都用 `sha256(flag)` 与官方 README 的 `Flag` 哈希核对通过**（9/9）。因此明文有官方哈希背书，不是凭记忆。
- **2022（8）**：直接取各题 `author-solve/flag.txt` 的官方 flag；`ketchup` 与 `outdoors_1` 的 `author-solve/writeup.txt` 另用于状态说明。
- **2023 Gone Missing（3）**：`geosint/README.md` 的 `**Flag:**` 与 `geosint/challs.json` 的 `challN.flag` 双向一致。
- **2023 TCC（4）**：TCC2 的 flag 来自官方 `tcc/website/flag.html`（也在两篇 writeup 中得到引用）；TCC1、TCC3、TCC4 的 flag 只在两篇相互独立的公开 writeup（`dree.blog/blog/umd-ctf-2023` 与 `roundtableofskillissue.github.io/writeup/umd-osint/`）中一致出现，官方仓库没有保存。TCC1/3/4 属于“第三方来源金标”，已在 GT `verification` 与 manifest `notes` 明示。
- **2024（6）**：`challenge.yaml` 的 `flag:`；未发明拼写/坐标变体。`literally arrakis I/II/III` 的示例坐标（`UMDCTF{38.9865489,-76.9451673}`）只是题面格式示例，不是接受答案。
- **2026（4）**：`challenge.yaml` 的 `flag:`；`hades-group` 的 `UMDCTF{REC-XXXXXXX}` 是格式占位符，接受答案 `UMDCTF{REC-9305174}` 不在 handout 与题面中；`road-2` 的 `UMDCTF{}` 是占位符。
- 大小写：所有题按精确、大小写敏感匹配；仓库没有 CTFd 配置说明是否大小写不敏感或接受别名，因此没有添加官方未记录的变体。被判分器实现为共享 `bench_core.osint.adapter.grade_task`，本题库自写，不是 UMDCTF 官方离线判分器，分数不得写成官方成绩。

## 6. 外部依赖与状态备注

2026-12-18 对原题托管服务的有限探测（仅作状态依据，不是每题逐一验证）：

| 目标 | 结果 | 相关题 |
|---|---|---|
| `https://tcc.lol/` | HTTP 403（可能是站点防护或不可用） | TCC 1–4 |
| `https://gone-missing.chall.lol/` | TLS 握手失败（HTTP 000） | Gone Missing 1–3 |
| `https://osint.golf/` | TLS 握手失败（HTTP 000） | Gone Missing 1–3（仓库 README 提到的后续托管） |
| `http://157.230.221.9:8000/` | HTTP 502 | Justin 3 |

逐题状态（task_id → status）：

- **2021**：ready = `card-hunting`, `justin-2`, `traveling`, `vacation`；external_site_dependency = `justin-1`, `memectf-2-electric-boogaloo`, `nikolai-1`, `nikolai-2`；external_service_unavailable = `justin-3`。
- **2022**：8 题全部 external_site_dependency（`justina-1..4`、`ketchup`、`outdoors-1/2`、`unaccounted-for-co-worker`）；原题采用具体人物账号/第三方人脸与以图搜图/直播平台/历史航班与列车时刻表，官方 `outdoors_1` writeup 甚至称现在可能已不可解。8 题 flag 仍有官方 `author-solve/flag.txt`，照常可判分。
- **2023 Gone Missing 1–3**：external_service_unavailable；**TCC 1–4**：external_site_dependency。
- **2024**：6 题全部 ready（都是 Street View/图片地理定位，依赖普通公开地图与图片线索，无题目专属账号）。只做了材料策展，没有逐张图重解验证 2026 年 Street View 是否仍可看到同一画面。
- **2026**：`hades-group` = external_service_unavailable（`challenge.yaml` 自己写 `deployed: false`，9 个题目托管 Telegram bot 不在可用范围；题目规则还限制不得用外部抓取，离线不可复现，仅保留研究与判分覆盖）；`road-1..3` = ready。

## 7. 复建、运行与自检

```powershell
# 从固定快照重建（会重写 Data/tasks、Data/manifest.json、Adapter/ground_truth.json）
python Benchmarks\case11\utils\build_dataset.py
python Benchmarks\case11\utils\build_dataset.py --source C:\BenchmarksStore\_umdctf_tmp

# 只校验现有文件与快照/期望完全一致，不写盘
python Benchmarks\case11\utils\build_dataset.py --check-only

# 查看与筛选
python Benchmarks\case11\utils\run.py --list
python Benchmarks\case11\utils\run.py --year 2024 --ready-only --limit 3 --run-id pilot
python Benchmarks\case11\utils\run.py --task umdctf2024-literally-arrakis-i --run-id smoke --timeout 3600

# 无真实模型的端到端桥接/多模态/判分冒烟（本地 SSE stub）
python Benchmarks\case11\utils\probe_offline_stub.py
```

预期 builder 摘要：`tasks=34`，`counts_by_year={2021:9, 2022:8, 2023:7, 2024:6, 2026:4}`，`handouts=16`，`handout_bytes=71032519`，`accepted_tokens=34`，`statuses={ready:13, external_site_dependency:16, external_service_unavailable:5}`；`self-check: OK`；`--check-only` 输出 `check errors: none`。builder 会先删除并重建 `Data/tasks/`；raw 快照只读，不被修改。

## 8. 已知风险与未决问题

1. **TCC1/3/4 金标为第三方来源**：官方仓库只保存 TCC2 的 `flag.html`；TCC1/3/4 依赖两篇独立 writeup 一致引用。两篇一致度高，但不是官方 metadata。TCC1–4 的题面同样是 writeup 转载的 CTFd 描述，不是官方仓库原文。
2. **Gone Missing 2 属性措辞不一致**：官方 `geosint/README.md` 写 earth type，dree writeup 写 grass type；题面按官方仓库。Gone Missing 1/2/3 的官方 flag 与 `challs.json` 一致（第三方 writeup 里出现的 `idk_rn_infra_taken_down` 是服务下线时的占位，不是答案）。
3. **2021 明文由哈希反验**：来源是公开 writeup，但 9/9 与官方 README SHA-256 完全相等；任何拼写/大小写错误都会对不上，因此风险很低，但仍不是官方明文。
4. **精确匹配可能漏掉官方未记录的变体**：所有题只接受官方列出的单个 token，未添加坐标容差、大小写折叠、空格或别名变体；CTFd 原始接受规则不可得。2024 arrakis 的坐标必须与 `challenge.yaml` 字符串逐字符一致。
5. **状态是策展判断**：只对 `tcc.lol`、`gone-missing.chall.lol`、`osint.golf`、`157.230.221.9:8000` 做了有限的实时探测；`ready` 的题仍依赖普通公网资料、Google Street View 等，无法保证 2026 年逐题可复现。`external_site_dependency` 不阻止判分。
6. **2023 站点题没有本地 handout**：`tcc.lol` 的静态站点快照和 `geosint` 全景瓦片都没有随仓库发布（geosint 瓦片由 Dockerfile 运行时从 Google 拉取）；按官方分发口径没有复制站点源码/答案文件，因此这 7 题在离线环境下基本只保留题面与金标。
7. **验证边界**：`probe_offline_stub.py` 只对 `umdctf2024-literally-arrakis-i` 做了无真实模型的桥接/多模态/判分冒烟，不是模型能力成绩，也不是官方 UMDCTF 成绩；没有用真实 LLM 跑过 34 题，没有验证 `--container` 模式，也没有逐题重解外部依赖。

## 9. 本次交付验证记录

- `python Benchmarks\case11\utils\build_dataset.py` → 摘要 34 题 / 16 handouts / 71,032,519 字节 / 34 tokens；`self-check: OK`。
- `python Benchmarks\case11\utils\build_dataset.py --check-only` → `check errors: none`。
- `python Benchmarks\case11\utils\run.py --list` → 列出 34 个可选任务（全部 flag 模式）。
- 适配器逐题冒烟（本机，2026-12-18）：34/34 题正确提交得 1.0、错误提交与大小写翻转得 0.0、最终文本回退匹配得 1.0 且 `submission_source=final_text`、空提交得 0.0；`prepare()` 后每题 `work/` 仅含 `problem.md` 与声明的 handout 文件。
- `probe_offline_stub.py`（2026-12-18）：`umdctf2024-literally-arrakis-i` 真跑 headless DSH + ToolBridge + OSINT `web_search`/`view_image`；12 个桥接工具、3 步、21.7s、`image_seen=true`、`run_error=null`、正确提交 `score=1.0 static_match`、错误提交 `0.0 no_match`、`submit_answer` 结束 turn；产物在 `Benchmarks/case11/utils/runs/offline_stub_probe/umdctf2024-literally-arrakis-i/offline_probe.json`。证明管线/多模态回传/判分打通，不是模型解题成绩。
- 首次真实模型单题实跑（2026-12-18）：`umdctf2021-card-hunting`，默认 Ark 路由先遇到 429 五小时额度耗尽（118s，非题目结果），按既有 `RERUN_ON_OPENCODE.py` 切到 OpenCode Go（`deepseek-v4.1-flash`）后跑满 `--timeout 7200`：441 步、460 次工具调用、7200.72s 超时、0 次提交，`score=0.0 / empty final text`。详见 `Benchmarks/OSINT_7200_CASE11_20261218_REPORT.md` 与 `Benchmarks/case11/utils/runs/osint_7200_opencode_case11_20261218/`。其余 33 题未做真实模型实跑。
