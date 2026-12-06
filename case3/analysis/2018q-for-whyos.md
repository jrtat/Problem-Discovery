# 个人分析

## 题目要求

题目给两个文件：`com.yourcompany.whyos_4.2.0-28+debug_iphoneos-arm.deb`（5.2 KB，iOS 越狱插件包）
和 `console.log`（23.7 MB、18.5 万行）。题面：

> Have fun digging through that one. No device needed. Note: the flag is a hex string.

flag 是 `ca3412b55940568c5b10a616fa7b855e`（32 位十六进制，看着像 MD5）。

这题的机关是"**flag 不在二进制里，在日志里**"：插件是一个设置面板，里面有个输入框让用户
填 flag，点 "Set flag" 按钮后代码用 `NSLog` 把它打到系统日志——`console.log` 就是那台
机器的日志。所以只需要：看懂插件要干什么 → 去日志里把那一行捞出来。

数据里的坑：插件的 `DynamicLibraries/whyOS.dylib` 是个**空壳**（代码段大小为 0），
真正的逻辑在 `whyOSsettings.bundle/whyOSsettings` 这个 PreferenceBundle 里。

## 标准解法

1. **解包 deb**：`ar x *.deb` 得到 `debian-binary`、`control.tar.gz`、`data.tar.lzma`，
   再分别 `tar xzf` / `tar xf`（lzma 的 tar 用 `tar xf` 自动识别）。
2. **看 control**：`Package: com.yourcompany.whyos`、`Depends: mobilesubstrate`、
   `Architecture: iphoneos-arm`——是一个越狱 tweak。
3. **看目录树**：`PreferenceLoader/Preferences/whyOSsettings.plist` 把设置页指向
   `CSAWRootListController`；`whyOSsettings.bundle/Root.plist` 里有两个控件：
   - `PSEditTextCell`：`defaults = com.yourcompany.whyos`、`key = flag`、label "flag content"；
   - `PSButtonCell`：`action = setflag`、label "Set flag"。
   页脚写着 "Put the flag{} content here"——所以用户是在设置里手填 flag。
4. **想清楚该逆哪个二进制**：设置页的逻辑在 `whyOSsettings.bundle/whyOSsettings`（fat Mach-O，
   armv7 + arm64 两份）；`whyOS.dylib` 先看 `__text` 大小，是 0 就直接排除。
5. **反汇编 `setflag`**：用 LIEF 读符号表拿到 `-[CSAWRootListController setflag]` 的地址，
   再用 capstone 反汇编那一小段：读 plist → `objectForKey:@"flag"` → `NSLog(@"%@", value)`。
6. **拿着这个结论去日志里捞**：`console.log` 是 `default` 格式的 iOS syslog，
   每行形如 `时间 进程 消息`。要找的就是"进程 = Preferences、消息 = 一串纯十六进制"的那行。
7. `awk '$4=="Preferences"'` + 纯 hex 正则 → 命中，flag 到手。

> 关键认知：这题几乎不用"逆向计算"，逆向只是用来**定位证据在哪个文件里**，
> 真正的答案是一次 `grep`。

## 智能体实际执行过程

1. **第 1–3 轮：解包。** `file` 认出 deb；`ar x` 拆出三段；`tar` 展开得到 6 个文件的树；
   `cat` 看 control 元数据。同时 `grep -i "whyos\|yourcompany"` 在日志里只捞到两条
   amfid 加载记录。

2. **第 4–5 轮：读 plist 和字符串。** 四个 plist 全看了一遍，拿到"输入框 + Set flag 按钮"
   的语义；`strings` 打 settings 时看到 `CSAWRootListController`、plist 路径、`flag`、`setflag`，
   **这条线是对的**；同时 dylib 的 strings 只有路径和 UUID 碎片。

3. **第 6–8 轮：找反汇编工具。** `which r2 radare2 objdump llvm-objdump otool ghidra` 一圈下来
   只有 `objdump`；`objdump -d --arch=arm64` 报 `file format not recognized`（GNU objdump 不认 Mach-O）；
   `apt-get install radare2` 报 `Unable to locate package`；最后 `pip install lief` 成功，拿到
   Mach-O 解析能力。

4. **第 9–15 轮：逆 dylib——9 轮全废。** 用 LIEF 拆 fat 切片、手算 fat_arch、`dd` 切出两份，
   结果两份的 `__text` **大小都是 0**，0x470–0x8000 几乎全是零。第 15 轮判"dylib 是空壳/诱饵"。
   这个判断是对的，但**第 9 轮第一次用 LIEF 就已经报了 size 0**，后面 5 轮是重复求证。

5. **第 15–23 轮：转攻日志，过滤手段错了。** `grep -in flag` 什么都没有；
   `grep -oE '[0-9a-fA-F]{32,}' | sort | uniq -c | sort -rn` 只留下高频系统哈希
   （`F613…` 出现 66 次、`4c0007…` 22 次）——**只出现一次的 flag 被 `sort -rn | head` 排掉了**。
   中间还试过"键盘输入"假设，捞到一万九千条 assertiond 键盘断言流水，第 23 轮自己否掉。

6. **第 24–28 轮：改逆 PreferenceBundle，出现转折。** 同样用 LIEF 拆 fat、
   `strings -t x`、列段与符号，拿到两个方法地址：`-[CSAWRootListController specifiers]` 在 0x7d00、
   `-[… setflag]` 在 0x7dac；capstone 只反汇编 0x194 字节，读出
   "读 plist → `objectForKey:@"flag"` → `NSLog(@"%@", value)`"。
   **这时判据终于对了**：`NSLog` 的内容会出现在 console.log，进程名是 `Preferences`。

7. **第 28–32 轮：找那一行，又空转三轮。** 先用三空格 `"   Preferences   "` 匹配 → 空；
   改成两空格并加排除项 → 空；改回时间窗 `19:10:54–19:11:30` → 空（flag 其实在 19:12:18）。

8. **第 32 轮：一次命中。** `awk '$4=="Preferences"{ if ($0 ~ /[0-9a-fA-F]+$/) print NR": "$0 }'`
   的第一条输出就是第 97189 行：
   `default 19:12:18.884704 -0400   Preferences ca3412b55940568c5b10a616fa7b855e`

9. **第 33–34 轮：核验并提交。** `sed -n '97180,97195p'` 看到紧邻的是键盘断言行，
   时间只差 0.06 秒；`check_flag` 返回正确。

> 时间：总 261 秒，**模型 238.5 秒（91.5%）、工具 21 秒**。全程 44 条命令，
> 最慢的一条是 pip 装 LIEF 的 6.3 秒——瓶颈完全在"想"和"判据试错"上。

## 总结