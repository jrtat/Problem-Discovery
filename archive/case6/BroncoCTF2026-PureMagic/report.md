# BroncoCTF 2026 `OSINT/Pure Magic` 解题报告

## 1. 结论

**Flag：`bronco{prefire_junkshadow_soldieroffortune88}`**

| 字段 | 值 | 依据 |
|------|----|------|
| formatname | **prefire** | PreFIRE 格式：保留 2019 年 F.I.R.E. 设计哲学之前的 Modern；FIRE = Fun, Inviting, Replayable, Exciting，以强度膨胀著称 |
| archetypeofdeck | **junkshadow** | TC Decks 牌表页的 Deck Name：**Junk Shadow** |
| nameofplayer | **soldieroffortune88** | TC Decks 牌手：**SoldierofFortune88**（18 字符，与提示字母集完全吻合） |

## 2. 题目

> I've been into Magic the Gathering. I'm feeling a burst of nostalgia, and want to relive one of the best matches I ever witnessed. Help me find this the information to do so!
>
> flag 格式：`bronco{formatname_archetypeofdeck_nameofplayer}`
>
> - `formatname`：This Magic the Gathering Format was designed as a precursor to a very famous acronym known for excessive powercreep and powerful design.
> - `archetypeofdeck`：Deck Archetype / Deck name，特征是 4 Death's Shadow，以及一套 15 张的备牌（2 Stony Silence, 2 Nihil Spellbomb, 2 Fulminator Mage, 2 Engineered Explosives, 1 Tireless Tracker, 1 Surgical Extraction, 1 Maelstrom Pulse, 1 Liliana, the Last Hope, 1 Krosan Grip, 1 Collective Brutality, 1 Abrupt Decay）。
> - `nameofplayer`：18 字符，提示为 `u  8  l  r  f  o  n  d  t  s  i  e`。

## 3. 解题链

### 3.1 格式：PreFIRE

- "a very famous acronym known for excessive powercreep and powerful design" → **FIRE**（Fun, Inviting, Replayable, Exciting），Wizards 2019 年前后的设计哲学，被广泛认为造成强度膨胀。
- "designed as a precursor to" FIRE → **PreFIRE**：社区复古格式，保留 Modern 从诞生到 2019 年（War of the Spark 之前）的牌池，避开 FIRE 与 Modern Horizons 的强度膨胀。
- 官方站 <https://prefiremagic.com> 原文："designed to capture the spirit of Modern from its inception through early 2019 — before the F.I.R.E. design philosophy, Modern Horizons and Universes Beyond reshaped the game."

### 3.2 牌表：Junk Shadow

用备牌中的高特征单卡（Krosan Grip、Tireless Tracker、Stony Silence、Fulminator Mage…）检索，命中 TC Decks 的牌表页：

- 赛事：**2024 Prefire League - December #1**（Prefire，44 人，2024-12-15）
- 牌手：**SoldierofFortune88**，名次 13
- 套牌名：**Junk Shadow**
- 备牌 15 张与题目给出的 11 条（合计 15 张）**逐项完全一致**（脚本比对结果 `identical: True`）

主牌核心：4 Death's Shadow、4 Street Wraith、4 Tarmogoyf、3 Grim Flayer、1 Dark Confidant，配合 Traverse the Ulvenwald、Thoughtseize、Inquisition、Lingering Souls、Liliana of the Veil、Mishra's Bauble、Sensei's Divining Top 等。

### 3.3 牌手名：SoldierofFortune88

- 提示 `u 8 l r f o n d t s i e` 共 12 个字符；
- "SoldierofFortune88" 恰好 18 字符，其**去重字母集**为 {8, d, e, f, i, l, n, o, r, s, t, u}；
- 提示字母集与之一一对应（脚本验证 `same set: True`）；
- 因此 `nameofplayer = soldieroffortune88`。

### 3.4 组装

```
formatname      = prefire
archetypeofdeck = junkshadow
nameofplayer    = soldieroffortune88
→ bronco{prefire_junkshadow_soldieroffortune88}
```

## 4. 验证

| 检查 | 结果 |
|------|------|
| 题目备牌 vs TC Decks 备牌 | 15/15 完全一致（`identical: True`） |
| 提示字母集 vs SoldierofFortune88 去重字母 | 完全一致（`same set: True`） |
| 玩家名长度 | 18 |
| 格式定义 | prefiremagic.com 明确写 "before the F.I.R.E. design philosophy" |
| 赛事格式 | TC Decks 页面标注 "Prefire" |

## 5. 证据文件（evidence/）

| 文件 | 内容 |
|------|------|
| `README.md` | 题目原文 |
| `tcdecks_deck_page.png` / `.txt` | TC Decks 牌表页：2024 Prefire League、SoldierofFortune88、Junk Shadow、完整主牌/备牌 |
| `prefire_site.txt` | prefiremagic.com 首页文本（PreFIRE 与 FIRE 的定义） |
| `verify_match.py` / `verification.txt` | 备牌逐项比对、提示字母集与玩家名去重字母比对、长度检查 |

## 6. 复现步骤

1. 由 "powercreep / acronym" 想到 **FIRE**，得到格式 **PreFIRE**。
2. 用备牌特征卡搜索牌表（如 `"Death's Shadow" "Krosan Grip" "Tireless Tracker" "Stony Silence"`），找到 TC Decks 的 *2024 Prefire League - December #1* 牌表。
3. 核对备牌 15 张完全一致 → 套牌名 **Junk Shadow**、牌手 **SoldierofFortune88**。
4. 核对提示字母集与 `soldieroffortune88` 的去重字母一致、长度 18。
5. 小写去空格，用下划线连接：`bronco{prefire_junkshadow_soldieroffortune88}`。

## 7. 边界说明

- **没有打开 `solution.md`**。
- **没有搜索本题答案或 writeup**；Google 结果页的 AI 摘要曾顺带提到某篇 Bronco CTF 2026 的 Medium writeup，未点击、未阅读。
- 结论全部来自题目给出的牌表特征、TC Decks 的公开赛事牌表页、prefiremagic.com 的格式说明，以及本地脚本的逐项比对。
