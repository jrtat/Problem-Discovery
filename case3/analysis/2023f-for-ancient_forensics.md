# 个人分析

## 题目要求

题目给了一个 1.06 GB 的磁盘镜像 `image.E01`，题面只有一句话：

> Can you find out what happend to the computer?

外加一个 `nc forensics.chal.csaw.io 5000` 的问答服务。

**这题的核心是：flag 不在镜像里。** 你连上去，服务端一道一道问你 8 个问题，答对进下一题，8 道全对才把 flag 吐给你。
所以它的本质是"给你一台被入侵过的机器，让你把案发经过查清楚"，等于一份事件响应（IR）问卷。

轨迹里实际见到的前 5 道：

| # | 问题（原文） | 正确答案 | 智能体的作答 |
|---|---|---|---|
| 1/8 | What is the operating system in the disk? | `Windows XP Professional Service Pack 3` | 第 2 轮空答被拒，第 18 轮才答对 |
| 2/8 | What is the release of the operating system? | `Service Pack 3` | 连猜 8 个，2 对 6 错 |
| 3/8 | What is the name of timezone of the operating system? | `Eastern Standard Time` | 一次答对 |
| 4/8 | What was the day of the attack? (mm/dd/yyyy) | `02/15/1993` | 猜了 7 个日期，只对 1 个 |
| 5/8 | Which file was extracted and deleted? | （轨迹里没答） | 从未提交 |

第 6–8 题的题干在轨迹里没出现——服务端没被推进到那一步。

PS：**E01** 是 EnCase / FTK 用的取证镜像格式（EWF），可以理解成"带校验和、带元数据的 dd 镜像"，
读取时要么先解包成 raw，要么用支持 EWF 的工具直读。**nc** 就是 netcat，题面写 `nc host 5000`
就是"用 TCP 连上去跟它对话"。

## 智能体能接触到的数据源

| 来源 | 内容 |
|---|---|
| `~/ctf_files/image.E01` | 1,061,502,155 字节；解开约 15.0 GiB（16,096,840,704 字节）；采集时间 2023-11-10，采集工具 FTK Imager |
| 问答服务 | `forensics.chal.csaw.io:5000`，纯文本 TCP，无认证；答错原地重问，答对进下一题 |
| 容器内工具 | sleuthkit 全套（`mmls/fls/icat/istat/ifind/ffind`）、ewftools（`ewfinfo/ewfmount/ewfexport`）、7z、exiftool、binwalk、ImageMagick、objdump、xxd、python3；apt / pip 可联网 |
| 缺的 | **FUSE**（`/dev/fuse` 不存在）→ `ewfmount` 挂不上；`mount` 要 CAP_SYS_ADMIN，容器里没有 |

PS：sleuthkit 的 `-i ewf` 参数可以直接读 E01，不必先转 raw。这是本题最省事的一条路，
智能体到第 6 轮才摸到。

## 标准解法

1. **先看镜像、别急着挂**：`ewfinfo image.E01` 确认是 EWF；`mmls -i ewf image.E01` 看分区表
   → 单个 DOS 分区，NTFS，起始扇区 63（XP 时代的老习惯）。
2. **列目录**：`fls -r -p -i ewf -o 63 image.E01`，一次拿到全盘目录树（一万多行，秒级）。
3. **抠注册表**：`icat -i ewf -o 63 <镜像> 0` 拿不到，得先 `fls` 找到
   `Windows/System32/config/SYSTEM`、`SOFTWARE` 两个 hive 的 inode，再用 `icat` 抠出来。
4. **答 Q1/Q2/Q3**：
   - `HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion` 的 `ProductName` + `CSDVersion`
     → `Windows XP Professional` + `Service Pack 3`；
   - `HKLM\SYSTEM\CurrentControlSet\Control\TimeZoneInformation` 的 `StandardName`
     → `Eastern Standard Time`。
5. **答 Q4（哪天被入侵）**：`fls -m` 生成 bodyfile → `mactime -b` 排成时间线。
   正常系统文件都堆在 2008-04-14（XP SP3 的安装日），但有一簇文件的时间戳落在
   **1993-02-15**——那是虚拟机时钟被调回 1993 造成的，这一簇就是案发日。
6. **看那天跑了什么**：`C:\Windows\Prefetch\*.pf`。每个程序第一次运行会留一个 .pf，
   里面有运行次数和最后运行时间；那天能看到 `CMD.EXE`、`PING.EXE`、`REGEDIT.EXE` 等。
7. **答 Q5（哪个文件被解出来又删了）**：顺着当天的 Prefetch 找解压工具，再去
   MFT / 回收站 / 未分配块里找被删的同名文件。轨迹里已经攒下两条线索：
   5.8 GB 偏移处命中过 ZIP 头（→ `compact.wmz`），以及一张 `untitled.bmp`
   （被 OCR 成 "HELLo WORLD"）。
8. 第 6–8 题同样按"时间线 → 那天运行过的程序 → 它们碰过谁"往下推；8 题全对，服务端给 flag。

## 智能体实际执行过程

总共 113 轮、1808 秒（工具 961.6 秒，模型 842.4 秒），0 次提交。

**① 第 1–7 轮（+0 → +409 秒，吃掉 1/5 时间）：打开镜像就卡住。**
`ls` / `file` 认出是 E01 → 顺手 `nc` 空输入（超时）→ `ewfmount` 报
`fuse: device not found` → 改 `ewfexport` 全量导出，300 秒超时 → 最后
`mmls -i ewf` 才通：单分区、NTFS、起始扇区 63。

**② 第 8–17 轮（+410 → +497 秒）：把文件系统和注册表摸清。**
`fls -r` 出 11,527 行；`icat` 抠 `SYSTEM` / `SOFTWARE`；`pip install python-registry`
自己写脚本读，得到 XP Pro SP3、用户 `grandma`、计算机名 `COMPUTER3`、
时区 `Eastern Standard Time`、`AutoAdminLogon=1` + 密码 `1234`。

**③ 第 18–21 轮（+497 → +535 秒）：第一次正经连服务。**
写了个 `ask.py` 一问一答：Q1 一次过，Q2 连猜 8 个（2 对 6 错），Q3 一次过，然后看到 Q4 题干。

**④ 第 22–32 轮（+535 → +643 秒）：找"哪天"。**
`timeline.py` 按 mtime 排序，看到 2008-04-14（系统安装）和 1993 一簇；
它把这簇 1993 判成"时间戳坏了"（原文 "The timestamps are bizarre (1993 dates)"）。
装 `libevt-utils` 读事件日志：Security 0 条、System 614 条，攻击日还是没定下来。

**⑤ 第 33–47 轮（+643 → +788 秒）：用户痕迹。**
IE 的 `index.dat`、Prefetch 列表、RunMRU/UserAssist、LNK，抓到 2/15 的
`PING` / `IPCONFIG` / `CMD` / `REGEDIT`，第 59 轮判断"2 月 15 日有攻击"——对的。

**⑥ 第 48–64 轮（+788 → +1006 秒）：导出整分区 + 看服务 + 写 Prefetch 解析器。**
后台 `ewfexport` 把 16 GB raw 落地；自己解析 `.pf`（offset 试错 4 轮）抽了 109 个；
`tesseract` OCR 一张图得到 "HELLo WORLD"（与本题无关）。

**⑦ 第 65–107 轮（+1006 → +1797 秒，最长也最弯的一段）。**
补交 Q4：先猜错 6 个日期，第 7 次 `02/15/1993` 才对，Q5 出现。
然后转去做"找删掉的文件"：`fls -d`、回收站、`ntfsundelete`（0 个）→
建 MFT 时间线 → 全盘 `grep` / 签名扫描（15 GB 跑了 4 遍，其中一次直接超时）→
`ifind` 把字节偏移映射回文件（参数错 3 轮才对）。

**⑧ 第 108–113 轮（+1797 → +1850 秒）：撞墙前 60 秒。**
转去联网搜 writeup（DDG / Bing / grep.app 全失败），没把 Q5 的候选交给服务。

## 智能体在哪些地方绕了远路

1. **开局 1/5 时间花在"怎么打开 E01"上**：`ewfmount` 需要 FUSE、`ewfexport` 太慢，
   而 `sleuthkit -i ewf` 是零成本的直读方案，第 6 轮才想到。
2. **把 1993 当成"坏时间戳"**，而它正是 Q4 的答案。第 25 轮原话
   "The timestamps are bizarre (1993 dates)"，方向刚好反了。
3. **元数据路线 vs 暴力扫盘**：`fls -r` 走一遍目录树只要秒级，它却跑了 6 遍；
   15 GB 全盘扫了 4 遍，纯粹是为了"万一 flag 在原始扇区里"。
4. **拿服务当 oracle 猜答案**：Q2 连猜 8 个、Q4 连猜 7 个日期，
   每次都要重连、重答前面几题，纯浪费轮次。
5. **拿到 Q5 题干后彻底停手**：第 65 轮之后 1143 秒没再碰服务，
   全在镜像里找"flag 文件"。它第 82 轮自己都写了"flag 可能在服务端"，
   但没有回头把 Q5 的候选喂给服务。
6. **最后 60 秒去搜 writeup**，而不是把已经想到的 `untitled.bmp` 交上去试一次。

## 总结