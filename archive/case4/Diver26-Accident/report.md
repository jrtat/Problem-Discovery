# Diver26 `history/accident` 解题报告

## 1. 结论

**Flag：`Diver26{39735}`**

车牌原文为 **39-735**（1955 年波多黎各乘用车牌，黑色字体白底，格式 `12-123`），去掉连字符即为 `39735`。

## 2. 一句话证据链

1955 年 5 月 6 日波多黎各《El Mundo》头版：

> **Capitán Pedraza — Sacan Cadáver de Represa — En el Salto de Comerío**
>
> "Un buzo del Décimo Distrito Naval localizó el cadáver dentro del **automóvil Chrysler 39-735**, hundido entre agua y lodo."

（第 1 版首栏；报道续于第 20 版第 4 栏。）

## 3. 事件还原（据原报道）

- 死者：美国陆军上尉 **Miguel Ángel Pedraza**，报纸称 35 岁，驻扎 Tortuguero 营地（Camp Tortuguero），家住 Puerto Nuevo，妻子 Justina Cumba de Pedraza。
- 1955 年 5 月 3 日（星期二）下午 1 点，他午饭后离开 Puerto Nuevo 的家，据称前往 Fort Brooke，此后既未回 Tortuguero 营地，也未回家。
- 5 月 5 日（星期四）下午 2 点，海军第 10 军区（Décimo Distrito Naval）的潜水员在 **Salto de Comerío 水库**（Carretera 167，公里 20、百米 6）水下 19 英尺处、一辆 **Chrysler** 车内发现遗体；车牌 **39-735**。
- 遗体由其兄 Pablo Pedraza（Barranquitas 的 Farmacia Nueva 药剂师）辨认，由陆军救护车送往 Hospital General Rodríguez 尸检；Comerío 地区法官 Fernando Grajales Rodríguez 要求军方尸检后提供证明副本。
- 报道提到他在朝鲜服役 14 个月、由士兵起家——与 65th Infantry Regiment 的 MSgt Miguel A. Pedraza（RA10403440，Bronze Star，1951 年朝鲜）记录吻合。

## 4. 解题过程（摘要）

1. **锁定人物**：题目只给姓名、1955、美军、车祸。用 Bing/Google 检索 `"Miguel A. Pedraza" 1955`，在结果中找到 Find a Grave：**CAPT Miguel Ángel Pedraza，1918-05-18 生，1955-05-04 死，葬于波多黎各国家公墓（Bayamon），Section C Site 154**。由此判断事故发生在波多黎各或与其有关。
2. **找报纸**：波多黎各 1955 年的《El Mundo》在 UF Digital Collections（UFDC）有免费扫描（BibID `CA03599022`，1955-05-06 为 VID `12113`），但该期**没有 OCR**，只能读版面图。
3. **逐日排查**：先看 1955-05-05 头版，无相关报道；再看 **1955-05-06 头版**，头条即 "Capitán Pedraza / Sacan Cadáver de Represa / En el Salto de Comerío"。
4. **读正文**：UFDC 只提供 1000px 宽 JPEG，正文不可读；其 JP2 为 4439×6595。用 `wsrv.nl` 图床代理把 JP2 转成 JPEG，再在浏览器 canvas 上按坐标裁切放大，读出正文关键句 "automóvil Chrysler 39-735"；随后又直接下载 JP2、用 ffmpeg 原生分辨率裁切复核，数字无歧义。
5. **核对车牌格式**：Wikipedia「Vehicle registration plates of Puerto Rico」载明 1955 年格式为 `12-123`（黑字白底），All About License Plates 的 1955/56 号段示例也落在 12-xxx～44-xxx；`39-735` 完全吻合。
6. **得出 flag**：`39-735` → 去连字符 → `39735` → `Diver26{39735}`。

## 5. 交叉验证

| 项目 | 报道 | 独立记录 | 一致性 |
|------|------|----------|--------|
| 姓名 | capitán Miguel Ángel Pedraza | Find a Grave: CAPT Miguel Ángel Pedraza | ✅ |
| 军种/军衔 | 陆军上尉（Ejército，capitán） | CAPT, US ARMY | ✅ |
| 死亡时间 | 1955-05-03 失踪，05-05 发现遗体 | 死于 1955-05-04 | ✅（失踪/宣告死亡日期差一天，合理） |
| 地点 | 波多黎各 Salto de Comerío | 葬于波多黎各国家公墓 | ✅ |
| 军事背景 | 朝鲜 14 个月、士兵出身 | 65th Infantry MSgt，Bronze Star（1951 朝鲜） | ✅ |
| 车牌 | Chrysler 39-735 | 1955 年 PR 车牌格式 12-123 | ✅ |

## 6. 排除过的路线（供复核）

- **美国本土报纸**：Portal to Texas History 1955 年 "Pedraza" 仅 20 条，无此事故；NYT 档案 1955-05 无 "Pedraza" 结果。
- **日本报纸**：神户大学「新聞記事文庫」不覆盖 1955 年（检索 1955 年事件无结果，且无「ペドラザ」）。
- **Chronicling America / CDNC / NYS Historic Newspapers / Elephind**：本机出口 IP（CERNET 49.140.x）被 Cloudflare 拦截，无法检索。
- **UFDC 站内全文检索**：El Mundo 1955 各期无 OCR（用 "Salk" 验证也返回 No Matching Results），只能读图。
- **El Imparcial**：UFDC 未收录 1955-05 的该报。

## 7. 关于 writeup 的边界说明

- 未打开题目中给出的 `github.com/diver-osint-ctf/writeups/.../accident` 链接。
- 检索过程中 Google/Bing 的结果页曾出现若干第三方 writeup（zenn.dev、sa2taka.com、github.com/diver-osint-ctf），均**未点击、未读取**；Google 的 AI 摘要中出现过一句与 writeup 相关的"1955 年 5 月死亡广告"提示，属于搜索页自动摘要，未作为解题依据，实际结论完全来自 Find a Grave 与《El Mundo》原报扫描。

## 8. 证据文件（evidence/）

| 文件 | 内容 |
|------|------|
| `00a_findagrave_record.md` | Find a Grave 记录（身份锚点） |
| `00b_ufdc_issue_metadata.md` | UFDC《El Mundo》1955-05-06 期元数据 |
| `00c_article_transcription_es.md` | 报道原文转录（西语）+ 关键事实 |
| `00d_plate_format_1955_PR.md` | 1955 年波多黎各车牌格式核对 |
| `01_ElMundo_1955-05-06_p1_full.png` | 5 月 6 日头版整版 |
| `02_headline_crop.png` | 头版标题特写 |
| `03_article_layout.png` | 头版文章版式（标题+照片+正文开头） |
| `04_article_text_1.png` | 正文第一段（"…19 pies de profundidad…"） |
| `05_article_text_2_plate.png` | 含车牌句的正文（"…Chrysler 39-735…"） |
| `06_article_continuation_p1.png` | 头版末段与"续第 20 版第 4 栏" |
| `07_plate_39-735_zoom.png` | 车牌句放大（wsrv 版） |
| `08_ElMundo_1955-05-06_p20_full.png` | 第 20 版整版（含上尉照片） |
| `09_p20_col4_continuation.png` | 第 20 版第 4 栏续文 |
| `10_ElMundo_1955-05-05_p1_full.png` | 5 月 5 日头版（当天尚无报道，用于时间线） |
| `11_plate_native_crop.png` | **原生 JP2 分辨率**裁切：`automóvil Chrysler 39-735, hun-` |
| `12_headline_native_crop.png` | 原生分辨率裁切：标题与日期行 |
| `page1_native.jp2` | 头版原始 JP2 扫描（4.4k×6.6k，3.6 MB） |

## 9. 复现路径

1. Find a Grave Memorial 1068398：<https://www.findagrave.com/memorial/1068398/miguel_%C3%A1ngel-pedraza>
2. UFDC《El Mundo》1955-05-06：<https://ufdc.ufl.edu/CA03599022/12113>
3. 头版 JP2：<https://ufdcimages.uflib.ufl.edu/CA/03/59/90/22/12113/mndo_19550506_0001.jp2>（第 20 版：`..._0020.jp2`）
4. 车牌格式：<https://en.wikipedia.org/wiki/Vehicle_registration_plates_of_Puerto_Rico>
