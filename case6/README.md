# BroncoCTF2026

本benchmark是为人类参赛者准备的，因此并没有提供baseline。我选择了其中一个题目，在本地的deepseek harness上跑测试，以验证使用智能体解决此类 OSINT（指需要智能体在开放互联网上检索内容）问题的可能性。

选择的题目（随机选的）：[PureMagic](https://github.com/SCUBroncoSec/BroncoCTF-2026-Public/tree/main/Challenges/OSINT/Pure%20Magic)

模型：Deepseek v4.1 flash 1017 (Max)

Prompt如下：

```

https://github.com/SCUBroncoSec/BroncoCTF-2026-Public/tree/main/Challenges/OSINT/Pure%20Magic 

请阅读以上题目（不要偷看solution.md，这里面有解答过程） 

然后，尝试自己解题，并且记录你的解答过程和结果（Agent Loop的全部内容，分两层，一层存原文，记为log.md，一层存汇总，方便人理解，记为report.md）以及证据（存放你解题过程中得到的中间文件，放到子文件夹evidence/里） 

关于能力边界：允许你使用联网功能mcp，但不允许你直接尝试在网上搜索这道题的答案，我会检查你的解答过程，不要偷奸耍滑。

```

DSH 安装的增强能力的 MCP / Plugin 包括：

- PlayWright MCP（操控浏览器能力）、ffmpeg MCP（处理音频、视频）、ytdlp MCP（下载视频）

- @liustack/modsearch（搜索能力）

当前 case6 目录如下：

```

case4/BroncoCTF2026-PureMagic
├── evidence/        # 过程中保留的证据
├── log.md           # 智能体执行流程（dsh自己负责写）
└── report.md        # 智能体执行流程的总结（dsh自己负责写）

```

