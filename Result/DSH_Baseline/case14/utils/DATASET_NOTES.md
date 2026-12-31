# case14 — Bellingcat Open Source Challenge（50 道精选）

发布日期：2026-12-18  
数据源：[challenge.bellingcat.com](https://challenge.bellingcat.com/) 与 [Bellingcat Challenge Newsletter](https://bellingcat-challenges.beehiiv.com/archive)

## 1. 数据源与冻结快照

Bellingcat 的挑战不是 GitHub 仓库形式，而是公开静态 Vue SPA；答案和逐题解法随后发布在公开的每月 beehiiv newsletter 里。

冻结快照目录（只读来源）：`C:\BenchmarksStore\_bellingcat_tmp\`

- `challenges.json`：从站点公开 `Challenge-BCOmDbSN.js` 提取的 117 条编号挑战记录（`id` 1–117），字段包括 `title / description / full_text / final_question / tags / series / publishDate / author / image_url / hidden_image_url / audio_url / model_url / youtube / answer_check` 等。
- `site/`：2026-12-18 抓取的首页 HTML、`app-BDk0761-.js`、`Challenge-BCOmDbSN.js` 等前端 bundle 及提取脚本 `extract_challenges.js`。
- `newsletters/*.md`：21 篇 newsletter 的 Markdown 抓取（通过 `r.jina.ai`；含 20 篇月度答案/解法文章 + 1 篇特别篇 `the-corrupted-archive`）。
- `assets/<nnn>/`：本次选中 50 题的实际 handout 原件。
- `assets_manifest.json`：challenge id → `[source_url, filename, byte_size]` 映射。

站点前端是公开的，但**没有明文标准答案文件**：每题内嵌 `answer_check`（CryptoJS AES 密文）。浏览器用猜测答案经归一化后的字符串作为密钥解密，解出 `"Answer Correct"` 才算正确。官方答案和过程来自 newsletter（见下）。

## 2. 从 97 道到 50 道：选择口径

编号挑战共 117 道（1–117）。其中 **#21–117 共 97 道** 的答案能在公开 newsletter 中查到；#1–20（2024-12）没有公开的 newsletter 答案文章。本次只从这 97 道中选。

### 2.1 排除的问题批次/题目

- **#61–65（Shifting Perspectives）**：2025-12-01 的 newsletter 在 “November’s Shifting Perspectives” 小节里误贴成了上个月 Oceans of Evidence 的答案列表；这五个答案对 #61–65 的 `answer_check` 全部失败，因此该批标准答案不能从公开 newsletter 可靠取得，整批不用。
- **#79（No Room for Error）**：公开答案列表给的是 `246`，但用它解密 #79 的 `answer_check` 失败，因此该题不用（同批 #76–80 的其他题可用，但为了保持批次完整性与格式一致性，本数据集没选 #76–80）。
- **#54–55（Ice Ice Baby / Door to Nowhere）**：#54 的段落越界混入了下一题叙述；#55 只有一句指向直播录像的提示（171 字符），没有成形的文字解法摘要。因此 #51–55 这一批只保留 #51–53。
- **Beginner Challenge 标签题**：#21、#39、#47、#63 被站点明确标为 Beginner Challenge，全部不选，以满足“有一定难度”。
- **其余未选题**：某些题目标题没有出现在 newsletter 的解题段落里、段落边界不稳定或摘要过短；为“解法摘要格式最完好”而舍弃。

### 2.2 最终入选的 11 个批次（50 题）

下表“题号范围”是挑战编号；“来源 newsletter”是登载该批答案和 “Your Approaches” 解题回顾的那一期（注意：它通常是**下一批**挑战的发布文章）。

| 挑战编号 | Series | 入选题数 | 来源 newsletter（发布日期） |
|---|---|---:|---|
| #41–45 | The Forgotten Files | 5 | [Hidden Hazards](https://bellingcat-challenges.beehiiv.com/p/hidden-hazards)（2025-08-04） |
| #51–53（#54–55 舍） | Puzzling Postcards | 3 | [Oceans of Evidence](https://bellingcat-challenges.beehiiv.com/p/oceans-of-evidence)（2025-10-06） |
| #56–60 | Oceans of Evidence | 5 | [Shifting Perspectives](https://bellingcat-challenges.beehiiv.com/p/shifting-perspectives)（2025-11-03） |
| #66–70 | Archive 2025 | 5 | [Coded Landscapes](https://bellingcat-challenges.beehiiv.com/p/coded-landscapes)（2026-02-02） |
| #71–75 | Coded Landscapes | 5 | [Background Check](https://bellingcat-challenges.beehiiv.com/p/background-check)（2026-03-02） |
| #86–90 | Above and Beyond | 5 | [After the Blast](https://bellingcat-challenges.beehiiv.com/p/after-the-blast)（2026-06-01） |
| #91–95 | After the Blast | 5 | [Editing Errors: 96-100](https://bellingcat-challenges.beehiiv.com/p/editing-errors)（2026-07-06） |
| #96–100 | Editing Errors | 5 | [Off Grid: 101 - 105](https://bellingcat-challenges.beehiiv.com/p/off-grid-101-105)（2026-08-03） |
| #101–105 | Off Grid | 5 | [Orbital Viewpoints: 106 - 110](https://bellingcat-challenges.beehiiv.com/p/orbital-viewpoints-106-110)（2026-09-07） |
| #111–114 | Data Digging | 4 | [Creative License: 115 - 117](https://bellingcat-challenges.beehiiv.com/p/creative-license-115-117)（2026-11-02） |
| #115–117 | Creative License | 3 | [The December Daily](https://bellingcat-challenges.beehiiv.com/p/the-december-daily)（2026-12-01） |
| **合计** | | **50** | |

选中的 50 个 challenge id：`41–45, 51–53, 56–60, 66–75, 86–105, 111–117`。  
按发布年份：2025 年 18 题，2026 年 32 题。任务 ID 为 `bellingcat-041` … `bellingcat-117`（零填充三位挑战编号）。

## 3. 答案验证：不直接相信 newsletter 文本

每道题的 `answer_check` 是 CryptoJS OpenSSL 兼容的 AES 密文（`Salted__` + salt + AES-256-CBC，密钥/IV 由 MD5 EVP_BytesToKey 从口令派生）。浏览器端归一化规则：

1. `toLowerCase()`
2. Unicode NFD，去除 diacritic（combining marks）
3. 删除全部空白字符

然后用归一化后的猜测作为口令解密，检查明文是否为 `Answer Correct`。

`utils/build_dataset.py` 内实现了相同的解密校验（使用 `cryptography` 的 AES-CBC + PKCS7），对 newsletter 答案列表中的**每一个**入选题做 known-plaintext 校验。50/50 全部通过；任何一项不过就直接报错、不生成数据。它同时发现了公开文案的两类错误：

- #61–65：newsletter 误贴了上一批答案，五个答案全部无法通过各自 `answer_check`；
- #79：答案列表的 `246` 无法通过 `answer_check`。

把 `newsletter` 的原始答案作为一个 accept token，再补上去重音/去空格/大小写不敏感的变体。`BellingcatAdapter.grade()` 另外复刻了站点的归一化逻辑，因此提交 `Hotel Bergstrom`（省变音符号）、`hotel bergström`（小写+空格）等都能像官网一样判对。

## 4. 数据与目录格式

```text
Benchmarks/case14/
├── Adapter/
│   ├── bellingcat_adapter.py       # BellingcatAdapter（继承 OSINTAdapter，覆写归一化判分）
│   ├── ground_truth.json           # 50 题金标；含 accept 变体、来源引文、验证说明
│   └── solutions/
│       └── bellingcat-041.md …     # 50 份参考解法摘要（隐藏，不进入工作目录）
├── Data/
│   ├── manifest.json
│   └── tasks/
│       └── bellingcat-041/
│           ├── problem.md          # 题面（无答案）
│           └── handouts/
│               └── uboat.jpg       # 官方图片；#68 另有 DecemberLC1.wav
├── utils/
│   ├── build_dataset.py
│   ├── run.py
│   ├── probe_offline_stub.py
│   ├── DATASET_NOTES.md
│   └── runs/offline_stub_probe/bellingcat-041/
└── ...
```

### 4.1 题目 `Data/tasks/<task_id>/problem.md`

与 case13 相同的 header 风格，包含：

- Task header：`Bellingcat Challenge #<id> — <title>`；Event / Challenge / Series / Handouts / Submission；
- `Challenge Details`：Author、Tags、Published、Original page；
- `Overview`：站点的 `description` 钩子（斜体）；
- `Description`：站点 `full_text`（HTML 的 `<em>/<a>/<ol>` 已转成 Markdown 段落/编号列表）；
- `Image caption`（如有）：站点 `image_caption`；
- `Question`：站点 `final_question`。

正文不改写题意；只做 HTML→Markdown、清理多余空白。原站内链保留，`external_links` 也记录在 manifest。

### 4.2 材料 `handouts/`

每题下载站点实际显示的图片：有 `hidden_image_url` 时优先用它（站点组件逻辑即 `hidden_image_url || image_url`），否则用 `image_url`；文件名沿用官方 URL 的最后一段。共 **51 个文件 / 17,681,912 字节**：

- 50 题各有 1 张图片；其中 `bellingcat-068`（Lost in Translation）另有官方音频 `DecemberLC1.wav`（2,958,380 B），共 2 个 handout（因此合计 51 个文件）；
- 部分题目（如 #71–75、#86–90、#99、#101–103、#105）使用 `far_right-*`、`aviation_*` 等非缩略图原图；
- `handouts` 之外不放任何解题截图，原站也没有答案截图。

`OSINTAdapter.prepare()` 只复制 `problem.md` 与 manifest 声明的 handouts；`Adapter/solutions/` 永远不进入 agent 工作目录。对 50 题实测 prepare 后工作目录共 50 个 `problem.md` + 51 个 handout = 101 个文件，无其它文件。

### 4.3 金标 `Adapter/ground_truth.json`

每题：

```json
{
  "mode": "flag",
  "accept": [{"text": "24 Bass Rocks", "case_insensitive": true}],
  "regex": [],
  "source_quote": "Hidden Hazards (2025-08-04), answer list item 1: 24 Bass Rocks",
  "verification": "official newsletter answer; verified against challenge answer_check ciphertext (AES oracle)",
  "official_answer": "24 Bass Rocks",
  "official_normalization": "lowercase, NFD diacritic removal, remove all whitespace",
  "answer_check_count": 1,
  "solution_file": "Adapter/solutions/bellingcat-041.md",
  "solution_source_url": "https://bellingcat-challenges.beehiiv.com/p/hidden-hazards"
}
```

- `accept[0]` 是 newsletter 的官方答案展示串（canonical）；其余是自动生成的去重音/全小写去空格变体。
- 短数字答案（如 `7`、`1450`、`4.6`）在最终文本 fallback 里若做 substring 会产生误判，因此 `BellingcatAdapter.grade()` 对无 `submit_answer` 的情形只接受**完整 final text / 代码块 / `Final answer:` 整行 / 最后一行**经归一化后与答案相等的候选，不做任意子串包含判分。
- `submit_answer` 是权威：只看最后一次提交；空提交/错答案 0.0；多 token 变体不会改变此规则。
- 这里的分数是 harness 自己的判分，不是 Bellingcat 官方成绩；Bellingcat 没有公开 offline 排行榜分数。

### 4.4 解法摘要 `Adapter/solutions/<task_id>.md`

每题一份，统一模板：

```markdown
# Bellingcat Challenge #41 — The Saltwater Secret

- **Answer:** `24 Bass Rocks`
- **Series:** The Forgotten Files
- **Source:** [Hidden Hazards](...) — Bellingcat Challenge Newsletter, 2025-08-04
- **Original challenge:** https://challenge.bellingcat.com/challenge/41
- **Verification:** ...

## Solution Summary

<官方 newsletter “Your Approaches” 中该题的完整段落>
```

- 摘要直接从 newsletter 对应题名的段落区间抽取，不是 AI 改写；保留原始英文、引用与解题者链接（去掉 `utm_*` / `source` / `t` 跟踪参数），省略 newsletter 内嵌截图，保留图注文字（如有）。
- 只收录**题名在解题段落中被明确点名、且段落边界清晰**的题；50 份摘要清洗后长度 394–1652 字符，中位数约 800 字符。
- 这些是官方 newsletter 编辑整理的**社区解法摘要**（很多是某位解题者的方法摘要 + 外链到其完整 write-up，也有官方补充），不是等长、唯一、强制的分步标准答案；不同题的方法和详略本来就有差异。
- 路径在 manifest 的 `solution_file` 和 GT 的 `solution_file` 中都有记录。

## 5. 状态与限制

- manifest 里 50 题全部 `status: "ready"`，含义是：题面、全部官方 handout、经验证答案、参考解法摘要均已本地化。50 题中只有 4 题（041、068、101、112）做过真实模型并发实跑：041/068 解出 1.0，101/112 在 3600s 超时；其余 46 题未用真实 LLM 实跑，也不表示第三方网站当前全部可用。运行详见 `utils/runs/case14_4x_opencode_20261218/REPORT.md`。
- Bellingcat 挑战本质是开放网络 OSINT：多题依赖 Google Maps / Wayback / 行业数据库 / 社交媒体 / 新闻网页等。快照日 2026-12-18 未逐题探测这些外部页面未来的可用性；`notes` 已注明这一点。站点本身与 newsletter 抓取时公开可访问。
- 官方 newsletter 偶尔有小错（#61–65 答案误贴、#79 答案错误；#71–75 某处标题误写成 “Above and Beyond”），本数据集以 `answer_check` 解密校验为准，未收录校验不通过或答案不可靠的题。
- 参考解法只放在 `Adapter/solutions/`；`problem.md` 已断言不包含任何 canonical 答案字符串。`runs/offline_stub_probe` 仅用于检查管线，不是模型成绩。
- 未对 #1–20 做部署（公开 newsletter 无对应答案文章）；未部署 December Daily 2026（进行中）。

## 6. 复建与验证

在工作区根 `D:\DSH\final_task_find_problem` 运行：

```powershell
python Benchmarks\case14\utils\build_dataset.py
python Benchmarks\case14\utils\build_dataset.py --check-only
python Benchmarks\case14\utils\run.py --list
```

全量重建会先删除并重建 `case14/Data` 与 `case14/Adapter/solutions`，然后从冻结快照确定性生成。原始快照在 `C:\BenchmarksStore\_bellingcat_tmp`，builder 默认从该路径读取；可用 `--source` 指向副本。

离线管线探针（会真实调用宿主网络上的 `web_search`；本地 SSE stub 模拟模型，不需要 LLM 凭据）：

```powershell
$env:HTTP_PROXY='http://127.0.0.1:7897'; $env:HTTPS_PROXY='http://127.0.0.1:7897'
python Benchmarks\case14\utils\probe_offline_stub.py
```

已验证的结果见 `utils/runs/offline_stub_probe/bellingcat-041/offline_probe.json`。
