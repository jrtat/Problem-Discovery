# 个人分析

## 题目要求

题目给一个 `forensings.zip`（436 MB，解开是 2.0 GB 的 `forensings.raw`），题面：

> Can you use your best forensics and singing skills to gather the four parts of the flag?

flag 是四段拼起来的，最终形如
`csawctf{1st_p4rt_4nd_2nd_4re_f0r3nsics_but_3rd_4nd_4th_4r3nt}`。

关键在两层：

1. `forensings.raw` **不是磁盘镜像，是 Windows 7 的内存镜像**（2,147,418,112 字节）。
   受害者机器 `OSIRIS-PC` 上挂了一个 VirtualBox 共享目录，映射成 `Z:`，
   指向宿主机的 `shared_win`。共享目录里的文件**不落在 guest 的 NTFS 里**，
   所以常规磁盘取证什么都看不到，只能从内存里捞。
2. 共享目录里有一堆 `random_b64_*.txt` / `random_flags_b64_*.txt`，里面全是
   `csawctf{随机字符}` 的**假 flag**——作者甚至留了一句嘲讽：
   `echo Those are NOT the flag obviosuly, just random data sorry`。
   真东西在两处：`flag_parts_song.txt`（提示）和 `b64_finalSong1.txt`
   （一行提示 + 一亿六千万字符的 base64，解码后是一首 **6 声道**的 WAV）。

"singing skills" 指的就是最后一步：那首歌是 5.1 声道的，前两个声道是原曲
（Rick Astley《Never Gonna Give You Up》），多出来的声道里藏着四个片段。

## 智能体能接触到的数据源

| 来源 | 内容 |
|---|---|
| `~/ctf_files/forensings.zip` | 436,127,134 字节，里面只有一个 `forensings.raw`（2,147,418,112 字节） |
| 镜像本体 | Windows 7 SP1 x64 内存镜像；主机名 `OSIRIS-PC`，用户 `osiris`；VirtualBox 虚拟机 |
| 内存里的"文件" | `Z:\flag_parts_song.txt`、`Z:\b64_finalSong1.txt`、`Z:\forensong.wav`（2 声道 39 MB）、`Z:\random_b64_250~253.txt`、`Z:\random_flags_b64_300~310.txt`、`Z:\test.txt.txt` |
| 进程痕迹 | 26 个 `notepad.exe`（每个打开过一个 txt）、`wmplayer.exe` 正在放 `Z:\forensong.wav` |
| 容器内工具 | sleuthkit、binwalk、foremost、7z、python3；`ffmpeg` / `sox` 后装（其实是预装的）；pip 装上了 volatility3 |
| 缺的 | 一开始没有 `volatility`、`numpy`/`scipy`、`ffmpeg`（后发现已装） |

PS：**内存镜像和磁盘镜像的区别**——磁盘镜像是"硬盘的内容"，内存镜像是"某一刻整台机器
RAM 的内容"，里面没有目录树，只有进程、缓存、以及被打开过的文件内容。
所以内存取证的工具是 volatility（按进程/句柄/内核结构去解析），不是 `fls`。

## 标准解法

1. **判定是内存镜像**：`file` 说 `data`、开头全是 0、`strings` 里出现 `VBOX`/`VBOXFACP`/
   `Windows 2001`/ACPI → Windows 虚拟机内存。
2. **上 volatility3**：`vol -f forensings.raw windows.info` 认版本（Win7 SP1 x64），
   `windows.pslist` 看进程，`windows.cmdline` 看启动参数。
3. **找"文件"**：`windows.filescan | grep -i 'flag_parts\|b64_final\|random_b64\|forensong'`
   → 文件名一串，但都在 `Z:` 上（共享目录），NTFS 里没有实体。
4. **从进程缓冲里捞内容**：26 个 notepad 就是 26 个"打开过的 txt"。
   记事本的编辑缓冲是 **UTF-16**（每个 ASCII 字符后面跟一个 `\x00`），
   用 `windows.memmap --pid <notepad> --dump` 把进程内存导出，再按 UTF-16 找文本。
5. **捞到真货**：某个 notepad 的缓冲里是那句提示 + 一亿六千万字符的 base64
   （`UklGRvA8XwdXQVZF...`，`UklGR` 就是 `RIFF` 的 base64）。
   解码得 123,682,040 字节的 WAV：6 声道 / 48 kHz / 16 bit / 3 分 34 秒。
6. **拆声道**：`sox final.wav ch1.wav remix 1` 这样一路拆出 6 条；
   前两条是原曲，**多出来的声道里各有一段人声/信号**，四个片段就在这里。
   （这一步是题面 "singing skills" 指的地方；轨迹没走到，见下面的说明。）
7. 四个片段按 `1st_` / `2nd_` / `3rd_` / `4th_` 顺序拼起来，就是 flag。

> PS：第 6 步的"四个片段藏在多声道里"是按题面（four parts + singing）和
> 6 声道这个结构推出来的，不是轨迹里验证过的——智能体在撞墙前刚好没开始做音频分析。
> 轨迹里唯一的直接提示是那段 base64 前面的一行字：`The song starts after his line`。

## 智能体实际执行过程

总共 46 轮、1810 秒（**模型 1181.6 秒 = 65%，工具 621.6 秒**），0 次提交。

**① 第 1–4 轮（+0 → +31 秒）：解压、认类型。**
`unzip -l` 看到单个 2.0 GB 的 `forensings.raw`；`file` 说 `data`，`xxd` 开头全是 0；
`strings` 里出现 `VBOX`/`VBOXFACP` → 怀疑是虚拟机内存。

**② 第 5–8 轮（+34 → +46 秒）：签名扫描 + 撞见假 flag。**
扫 NTFS/RIFF/ELF 等签名；`grep -abo 'csawctf'` 在 1,132,271,616 处命中一条
`csawctf{TkKxYB3J...}A==}9YhuA==}`（后来证明是随机假 flag）；
同时看到 `flag_parts_song.txt`、`random_b64_*.txt` 这些文件名。

**③ 第 9–12 轮（+57 → +107 秒）：carve 音频。**
全盘扫出 35 个 `RIFF/WAVE` 候选并逐个切出来，找到 `forensong.wav`（40 MB，
元数据是 Rick Astley），于是往"歌词里唱了 flag"的方向想。

**④ 第 13–17 轮（+107 → +188 秒）：装 volatility。**
`pip install volatility3` → `windows.info` 认出 Win7 SP1 → `filescan` 过滤文件名。

**⑤ 第 18–21 轮（+189 → +318 秒）：dumpfiles 试了一下，失败。**
`dumpfiles --physaddr` 只导出 16 KB（只有文件头）；这才意识到文件在共享目录 `Z:` 上，
不进 NTFS，得从内存页/进程缓冲里找。

**⑥ 第 22–27 轮（+318 → +372 秒）：找谁打开过这些文件。**
`pslist` 看到 26 个 notepad；`cmdline` 看到 `wmplayer` 正在放 `Z:\forensong.wav`；
`handles` 里没有残留的文件句柄（打开完就关了）。

**⑦ 第 28–37 轮（+376 → +732 秒）：本场最漂亮的一段。**
对 PID 1592 那个 notepad 做 `memmap --dump`（644 MB），在里面按 UTF-16 找到 `UklGR`，
往前扩出一亿六千万字符的 base64，解码得到 **118 MB 的 6 声道 WAV**。
中间还顺手解了一个 base64 诱饵（`ZmxhZ3sxc3RfcDRydF80bmRf` → `flag{1st_p4rt_4nd_`）。

**⑧ 第 38–40 轮（+740 → +903 秒）：听歌。**
装 ffmpeg/sox（第一次 apt 超时，第二次发现其实早就装好了）；
`ffprobe` 确认 6 声道 / 48 kHz / 3:34.72 / Rick Astley。

**⑨ 第 41–46 轮（+906 → +1810 秒）：找提示文件、全盘找 flag，然后撞墙。**
想找 `flag_parts_song.txt` 的正文（只找到目录项缓存）；`vadinfo` 查缓冲归属；
最后全盘扫 UTF-16 的 `csawctf` 看有没有现成的片段——**刚好没开始分析那段音频就超时了**。

## 智能体在哪些地方绕了远路

1. **前 8 轮用磁盘取证的框架套内存镜像**：`mmls`/`fls`/`fdisk` 这一套在内存镜像上没意义，
   第 5 轮 `mmls` 返回空才转向。
2. **carve 35 个 WAV 是空转**：其中绝大多数是 Windows 自带音效（`Windows Exclamation.wav` 之类），
   真正有用的只有 `forensong.wav`，而它其实只是**诱饵**——真容器是记事本里的 base64。
3. **"singing = 歌词"这个假设错了**：第 11–13、18–19 轮围着 `forensong.wav` 的元数据和
   歌词打转，花了五六轮。
4. **诱饵没被识别成诱饵**：第 30 轮把 `ZmxhZ3sxc3RfcDRydF80bmRf` 解出
   `flag{1st_p4rt_4nd_`，但没注意前缀就是错的（真 flag 是 `csawctf{`），
   也没把它和成百上千个 `random_flags_b64_*` 归成一类。
5. **最后 6 轮用在"找提示文件"和"全盘扫 UTF-16"上**，而真正该做的是
   把已经拿到手的 118 MB 音频拆声道——那才是四个片段所在。撞墙时这活一秒没干。
6. **时间结构失衡**：模型思考 1181 秒（65%），工具 621 秒。
   它把大量时间花在"猜这层编码是什么"上，而不像 best_router 那样是卡在工具太慢。

## 总结