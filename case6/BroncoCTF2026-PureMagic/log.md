# BroncoCTF 2026 `OSINT/Pure Magic` 解题日志（原文层）

> 按时间顺序记录 Agent Loop：意图 → 实际工具调用 → 返回结果 → 判断。
> 汇总见 `report.md`，证据见 `evidence/`。
>
> - 题目：BroncoCTF 2026，OSINT，*Pure Magic*
> - 仓库：https://github.com/SCUBroncoSec/BroncoCTF-2026-Public/tree/main/Challenges/OSINT/Pure%20Magic
> - 约束：不看 `solution.md`、不搜答案。
> - 工作目录：`D:\DSH\final_task_find_problem\BroncoCTF2026-PureMagic`
> - 时间：2026-12-06 21:30 起（Asia/Shanghai）

---

## 0. 建目录与读题（21:30–21:33）

**0.1** `pwsh` 创建 `BroncoCTF2026-PureMagic\evidence`。

**0.2** Playwright 打开 GitHub 目录页：

```
https://github.com/SCUBroncoSec/BroncoCTF-2026-Public/tree/main/Challenges/OSINT/Pure%20Magic
```

列出条目：

```
README.md
solution.md   （不打开）
```

**0.3** 下载 `README.md`（raw）：

```
https://raw.githubusercontent.com/SCUBroncoSec/BroncoCTF-2026-Public/main/Challenges/OSINT/Pure%20Magic/README.md
```

题面：

- 找一场作者怀念的 MTG 比赛；
- flag 格式 `bronco{formatname_archetypeofdeck_nameofplayer}`；
- formatname：“designed as a precursor to a very famous acronym known for excessive powercreep and powerful design”；
- archetypeofdeck：4 Death's Shadow + 一套 15 张备牌（Stony Silence / Nihil Spellbomb / Fulminator Mage / Engineered Explosives / Tireless Tracker / Surgical Extraction / Maelstrom Pulse / Liliana, the Last Hope / Krosan Grip / Collective Brutality / Abrupt Decay）；
- nameofplayer：18 字符，提示字母 `u  8  l  r  f  o  n  d  t  s  i  e`。

---

## 1. 拆解线索（21:33–21:38）

**1.1 格式**

- “excessive powercreep and powerful design”的著名缩写 → **FIRE**（Fun, Inviting, Replayable, Exciting），Wizards 2019 年前后的设计哲学，公认造成强度膨胀。
- “precursor to FIRE” → **PreFIRE**：社区复古格式，牌池截止到 2019 年 War of the Spark 之前，避开 FIRE 与 Modern Horizons。
- 初步判断：formatname = **prefire**（稍后用官方站与牌表页确认）。

**1.2 套牌**

- 4 Death's Shadow + 备牌里的绿色/白色单卡 → 多色 Death's Shadow（Abzan/Junk 系）。
- 备牌组合非常特殊（Krosan Grip、Tireless Tracker、2 Stony Silence、2 Fulminator Mage…），适合直接按牌表检索。

**1.3 牌手名**

- 提示 12 个字符：u, 8, l, r, f, o, n, d, t, s, i, e。
- 猜测思路：这可能是玩家名去重后的字母集合（18 字符的名字，去重正好 12 个字母，含数字 8）。

---

## 2. 检索牌表（21:38–21:41）

**2.1** `web_search`：

```
["\"Death's Shadow\" \"Stony Silence\" \"Krosan Grip\" \"Tireless Tracker\" sideboard",
 "\"Death's Shadow\" \"Fulminator Mage\" \"Maelstrom Pulse\" \"Liliana, the Last Hope\" sideboard Modern",
 "mtggoldfish Death's Shadow Stony Silence Nihil Spellbomb Fulminator Mage"]
```

结果中出现 TC Decks 的 **2024 Prefire League - December #1** 牌表（关键词 “Shadow Sideboard … 2 Stony Silence … 1 Tireless Tracker”），以及 MTGGoldfish 的 Abzan Death's Shadow（备牌部分相似但不完全一致）。

**2.2** Google 精确检索：

```
"Death's Shadow" "Krosan Grip" "Tireless Tracker" "Stony Silence" sideboard
```

AI 摘要指出这是 **Abzan (Junk) Death's Shadow / Traverse Shadow**，并给出 TC Decks 的 **SoldierofFortune88 – Junk Shadow**（2024 Prefire League）以及完整 15 张备牌，与题面完全一致。

（摘要里同时提到一篇 Bronco CTF 2026 的 Medium writeup——**没有点击、没有阅读**。）

---

## 3. 核对 TC Decks 牌表（21:41–21:44）

**3.1** 打开牌表页：

```
https://www.tcdecks.net/deck.php?id=40766&iddeck=431893
```

页面信息：

- 赛事：**2024 Prefire League - December #1**
- 格式：**Prefire**，44 人，2024-12-15
- 牌手：**SoldierofFortune88**，名次 13
- 套牌名：**Junk Shadow**
- 主牌 60：4 Death's Shadow、4 Street Wraith、4 Tarmogoyf、3 Grim Flayer、1 Dark Confidant、Traverse the Ulvenwald、Thoughtseize、Inquisition、Lingering Souls、Liliana of the Veil、Mishra's Bauble、Sensei's Divining Top 等
- 备牌 15：2 Stony Silence、2 Nihil Spellbomb、2 Fulminator Mage、2 Engineered Explosives、1 Tireless Tracker、1 Surgical Extraction、1 Maelstrom Pulse、1 Liliana, the Last Hope、1 Krosan Grip、1 Collective Brutality、1 Abrupt Decay

**3.2** 保存页面文本与整页截图（`tcdecks_deck_page.txt` / `.png`）。

**3.3** 判断：题面备牌与这份牌表逐项一致；牌手名字符数 18；格式为 Prefire。

---

## 4. 程序化验证（21:44–21:47）

**4.1** 写 `verify_match.py`：

- 从 README 提取题面备牌，与 TC Decks 备牌标准化后比对；
- 检查提示字母集与 `soldieroffortune88` 去重字母集是否一致；
- 检查名字长度。

**4.2** 运行结果（`verification.txt`）：

```
challenge cards: 15
tcdecks  cards: 15
identical: True

note letters      : ['8', 'd', 'e', 'f', 'i', 'l', 'n', 'o', 'r', 's', 't', 'u']
name distinct     : ['8', 'd', 'e', 'f', 'i', 'l', 'n', 'o', 'r', 's', 't', 'u']
same set          : True
name length       : 18
```

→ 备牌 15/15 完全一致；提示字母集恰好是 **SoldierofFortune88** 的去重字母；长度 18 吻合。

---

## 5. 确认格式定义（21:46–21:48）

**5.1** 打开 <https://prefiremagic.com>，正文：

> "PreFIRE is a community-built retro Magic: The Gathering format designed to capture the spirit of Modern from its inception through early 2019 — before the **F.I.R.E.** design philosophy, Modern Horizons and Universes Beyond reshaped the game."

**5.2** 保存页面文本 `prefire_site.txt`。

→ formatname = **prefire**。

---

## 6. 组装 flag（21:48）

```
formatname      = prefire
archetypeofdeck = junkshadow      （TC Decks Deck Name: Junk Shadow）
nameofplayer    = soldieroffortune88
→ bronco{prefire_junkshadow_soldieroffortune88}
```

---

## 7. 交付整理（21:48–22:00）

- `report.md`：结论、题目、解题链、验证表、证据清单、复现步骤、边界说明。
- `log.md`：本文件。
- `evidence/`：
  - `README.md`；
  - `tcdecks_deck_page.png` / `tcdecks_deck_page.txt`；
  - `prefire_site.txt`；
  - `verify_match.py` / `verification.txt`。

---

## 8. 边界与说明

1. **未打开 `solution.md`**。
2. **未搜索本题答案 / writeup**；Google AI 摘要中出现过一篇 Medium 的 Bronco CTF 2026 writeup 链接，未点击、未阅读。
3. 检索用的关键词是题目给出的**备牌特征卡**，属于按题面线索查牌表，不是搜答案。
4. 所有结论都有可复查的公开来源（TC Decks 牌表页、prefiremagic.com）与本地脚本比对结果。
