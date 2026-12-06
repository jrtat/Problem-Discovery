# 个人分析

## 题目要求

题目给一个 `007_Retrieved_Files.7z`（10.7 MB），题面是 007 风格的任务书：

> James Bonderman has retrieved some files from an enemy agent's system...
> R has sent you a checklist of what he wants you to find.
> `nc {box} {port}`

flag 是 `flag{H1570rY 12'N7 k1ND 70 7h053 wh0 Pl4Y g0d}`。

这题的结构和 ancient-forensics 一样：**flag 不在附件里，在问答服务那头**。
连上 `forensics.chal.csaw.io:5000`，服务端给你一张 **18 条的检查清单**，
你一条条答，答对回 `That's right!`，答错回
`Uh, this doesn't track with some of the other pieces of data that we have. Please try again!`，
18 条全对才吐 flag。

包里是三个 Windows 注册表 hive：`SAM`（64 KB）、`SOFTWARE`（74.7 MB）、`SYSTEM`（11.8 MB）。
所以这题本质是"**从注册表 hive 里答一份事件响应问卷**"，重点在知道每条信息落在哪个键。

清单原文（18 条）：

| # | 问题 | # | 问题 |
|---|---|---|---|
| 1 | Hostname of the machine | 4a | Name of USB attached |
| 2 | Region the machine belong to | 4b | Letter assigned to USB |
| 3a | User registered on the machine | 4c | Serial number of USB |
| 3b | GUID of the user from 3a | 4d | Timestamp of first connection |
| 3c | Last login time of user from 3a | 4e | Timestamp of last connection |
| 3d | Other accounts enabled | 4f | Timestamp of last write |
| 4g | GUID of USB | 5a | Windows Activation Key |
| 5b | Windows Edition | 5c | Windows Version |
| 5d | Windows Registered Owner | 5e | Windows Install Date |

3c、4d、4e、4f、5e 这五条都追加了一句
"using the timezone of found in 2. (Use format HH:MM:SS MM/DD/YYYY)"——时区要自己换算。

## 标准解法

1. **解包**：`7z x 007_Retrieved_Files.7z`，得到 `SAM` / `SOFTWARE` / `SYSTEM` 三个 hive。
2. **准备读 hive 的工具**：`hivexsh`（交互式 shell）、`reglookup`（全量 dump 后 grep）、
   或 python 的 `python-registry` / `pypykatz`。
3. **主键位置速查**（按清单顺序）：
   - **1 主机名**：`SYSTEM\ControlSet001\Services\Tcpip\Parameters` 的 `Hostname`
     （注意：**不是** `ComputerName`，这两处值不一样，服务端只认 Tcpip 那个）；
   - **2 地区**：`SYSTEM\...\TimeZoneInformation` 的 `TimeZoneKeyName`
     → `Singapore Standard Time`，答案取 `Singapore`；
   - **3a 用户**：`SAM\Domains\Account\Users\Names` 下的键名；
   - **3b 用户 GUID**：其实是 **SID**，从 `SOFTWARE\...\ProfileList` 拿
     （形如 `S-1-5-21-...-1001`）；
   - **3c 最后登录**：`SAM\...\Users\<RID>\F` 这个二进制结构里的 FILETIME
     （`F` 是定长记录，登录时间在 `F[0x08]`）；
   - **3d 其他启用账户**：解析各账户 `F` 里的 flags 位（`0x210` 一类），
     找"启用 + 非系统账户"的那个；
   - **4a U 盘名**：`SYSTEM\...\Enum\USBSTOR` 给出厂商型号，
     卷标在 `SWD\WPDBUSENUM\{...}\Properties` 的属性 `0xFFFF0012`；
   - **4b 盘符**：`SYSTEM\MountedDevices` → `E:`；
   - **4c 序列号**：`Enum\USBSTOR` 键名里的那一串；
   - **4d/4e/4f 三个时间戳**：`SWD\WPDBUSENUM\{...}\Properties\{83da6326-...}`
     下的 `0064`/`0065`（首次接入）、`0066`（最后接入）、`0067`（最后移除），
     值是 **FILETIME**；
   - **4g USB 的 GUID**：同一个 `{83da6326-...}` 卷 GUID（裸 GUID，不带花括号）；
   - **5a 激活密钥**：`SOFTWARE\Microsoft\Windows NT\CurrentVersion\SoftwareProtectionPlatform`
     的 `BackupProductKeyDefault`——**直接就是明文，不用算**；
   - **5b/5c 版本**：同一个 `CurrentVersion` 键的 `ProductName`、`DisplayVersion`；
   - **5d 注册人**：`RegisteredOwner`；
   - **5e 安装日期**：`InstallDate`（Unix 秒）或 `InstallTime`（FILETIME）。
4. **时间换算**：FILETIME 是"1601-01-01 起的 100 纳秒数"，除以 10⁷ 得秒，
   再按清单要求的时区加 8 小时，格式化成 `HH:MM:SS MM/DD/YYYY`。
5. **逐条提交**，全对后服务端给 flag。

> 这里的坑：3c 的答案**不加** 8 小时才对，而 4d 起**必须**加 8 小时——
> 同一份数据两套口径，只能靠试。

## 智能体实际执行过程

1. **第 1–3 轮：探路解包。** `ls`/`file` 看附件；顺手 `nc` 空答一次，被判
   `doesn't track`（确认了服务是在的）；`7z l` 看到三个 hive，`7z x` 解出。

2. **第 4–12 轮：铺工具 + 第一条证据。** `import pwn` 成功（pwntools 现成）；
   `apt-get install libhivex-bin reglookup` 中途撞了一次 apt 锁（`held by process 117`）、
   一次 `apt-get update` 超时；最后 `hivexsh -d SYSTEM` 读出 `ComputerName=5P3C7R3-1MP3R1U`。

3. **第 13–22 轮：问答脚本三连败。** 用 `createfile` 写脚本，结果写出一个
   **0 字节的 root 文件**（`-rwxr-xr-x 1 root root 0 interact.py`）→ `Permission denied`
   → `sudo rm` → 改用 heredoc 重写。这期间有 6 次连接是空的。

4. **第 23–27 轮：主机名与地区。** 同时读到 `ComputerName=...1U` 和
   `Tcpip\Parameters\Hostname=...1UM`（差一个 M），先用前者被拒、改用后者通过；
   时区读到 `Singapore Standard Time`。Q1、Q2 过。

5. **第 28–34 轮：用户与 SID。** SAM 的 `Users\Names` 列出 5 个账户；
   `ProfileList` 拿到 `S-1-5-21-...-1001`。3b 一开始理解错，去找"用户 GUID"
   （其实是 SID），绕了两轮后改答 SID 通过。

6. **第 35–52 轮：最大黑洞——3c 最后登录时间。** 先解 `F[0x08]` 的 FILETIME 得
   `09:01:28`（UTC），加 8 小时报 `17:01:28` → 被拒；再装 `pypykatz`、`python-registry`
   读源码确认 `USER_ACCOUNT_V` 结构里没有登录时间；扫遍 `F`/`V` 只找到 3 个 2021 年的时间戳；
   最后写 `sweep.py` 生成 **68 个候选**逐个试，第 5 个（**不加 8 小时**的 `09:01:28 11/01/2021`）
   才通过。这一题吃掉 **417 秒，占全程 25%**。

7. **第 53–55 轮：3d 其他启用账户。** 解析五个账户 `F` 里的 flags
   （`0x210 / 0x215 / 0x215 / 0x11 / 0x214`），答 `Administrator`，一次过。

8. **第 56–65 轮：U 盘上半。** `Enum\USBSTOR` 给出 SanDisk Ultra；
   `SWD\WPDBUSENUM` 的属性 `0xFFFF0012` 是卷标 `3v1L_Dr1v3`；`MountedDevices` 给出 `E:`。
   4a 过；4b 先答 `E:` 被拒，改裸 `E` 才过。

9. **第 66–80 轮：U 盘下半（时间戳 + GUID）。** 读属性时先崩一次
   （`Unknown VK Record type 0x12`），再因为路径拼接出双反斜杠报 `Registry key not found`；
   修好后一次读出 `0064/0065 = 2021-10-30 20:36:59`、`0066 = 2021-11-01 07:49:01`、
   `0067 = 07:49:13`，4c/4d/4e/4f/4g 依次答完。
   4f 的 "last write" 它找了 185 秒（EMDMgmt 空、MountPoints2 不存在），最后用的是 `0067`。

10. **第 81–88 轮：激活信息。** `BackupProductKeyDefault` 直接给出
    `VK7JG-NPHTM-C97JM-9MPGT-3V66T`；`CurrentVersion` 给出 `Windows 10 Pro`、`21H1`、
    `Spectre`；`InstallDate=0x6177b601` 换算成 `16:02:09 10/26/2021`。
    第 88 轮服务端回复：`Here it is for you to see: flag{...}`。

11. **第 89 轮：提交校验。** `check_flag` 通过。

> 时间：总 1646.6 秒，**模型 1352.7 秒（82.2%）、工具 292.2 秒（17.8%）**。
> 89 轮里最长一轮是第 52 轮的 106.6 秒（就是在跑那 68 个候选）。

## 总结