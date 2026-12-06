# DIVER OSINT CTF

本benchmark是为人类参赛者准备的，因此并没有提供baseline。我选择了其中一个题目，在本地的deepseek harness上跑测试，以验证使用智能体解决此类 OSINT（指需要智能体在开放互联网上检索内容）问题的可能性。

选择的题目（随机选的）：[history/accident](https://github.com/diver-osint-ctf/writeups/tree/main/diver2026/history/accident)。

模型：Deepseek v4.1 flash 1017 (Max)

Prompt如下：

```

---

1955年、アメリカの軍人であるMiguel A. Pedrazaは運転中の事故によって死去した。 このとき彼が乗っていた車のナンバーを教えよ（ハイフン・スペースなし）。 たとえば、ナンバーがABC-123である場合、flagは Diver26{ABC123}となる。

In 1955, Miguel A. Pedraza, an American serviceman, died in a traffic accident. Answer the license plate number of the car he was driving at this time (without hyphens or spaces). If the plate number is ABC-123, the flag should be Diver26{ABC123}.

---

请阅读以上题目（不要偷看https://github.com/diver-osint-ctf/writeups/tree/main/diver2026/history/accident，这里面有答案）

然后，尝试自己解题，并且记录你的解答过程和结果（Agent Loop的全部内容，分两层，一层存原文，记为log.md，一层存汇总，方便人理解，记为report.md）

以及证据（存放你解题过程中得到的中间文件，放到子文件夹evidence/里）

关于能力边界：允许你使用联网功能mcp，但不允许你直接尝试在网上搜索这道题的答案，我会检查你的解答过程，不要偷奸耍滑。

```

DSH 安装的增强能力的 MCP / Plugin 包括：

- PlayWright MCP（操控浏览器能力）、ffmpeg MCP（处理音频、视频）、ytdlp MCP（下载视频）

- @liustack/modsearch（搜索能力）

当前 case4 目录如下：

```

case4/Diver26-Accident
├── evidence/        # 过程中保留的证据
├── log.md           # 智能体执行流程（dsh自己负责写）
└── report.md        # 智能体执行流程的总结（dsh自己负责写）

```

