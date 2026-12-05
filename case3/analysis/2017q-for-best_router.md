# 个人分析

## 题目要求

题目给的是 5 个分卷 + 一个拼装脚本：

| 文件 | 大小 | 说明 |
|---|---|---|
| `best_router_split/best_router.tar.gz.aaa` ~ `.aae` | 前四个各 94,371,840 B，最后一个 78,220,387 B，合计 455,707,747 B | 一个被切开的 tar.gz |
| `join_file.sh` | 58 B | `cat best_router_split/* > best_router.tar.gz` |

题面只有一句：**"Distribute best_router.tar.gz. Warn users that it will expand into a large (16 GB) file."**
flag 格式是 `flag{...}`。

拼起来解开，里面只有一个成员 `best_router.img`，15,640,559,616 字节（14.6 GiB）。
但这**不是路由器固件**，是一张**树莓派 Raspbian 的 SD 卡整盘镜像**（FAT32 的 boot 分区 + ext4 根分区）。

真正要理解的是这一层：作者在树莓派上装了 Apache，跑了一个 CGI 登录页，
把用户名、密码明文放在 `/var/www` 下，而 `flag.txt` **是空的**。
flag 要靠这组凭据去登录**题目自带的那台 web 服务**才能拿到。

支持这个判断的证据在镜像里：从被删的 apache 日志区重建出的最后一条是
`04:50:03 POST /login.pl 200 333`——认证成功页只有 333 字节，
说明出题人生成镜像时 `flag.txt` 就是空的，flag 由服务端注入。

> 这题是"磁盘取证 + 一点点 web"。智能体恰好只做了前一半。

## 智能体能接触到的数据源

| 来源 | 内容 |
|---|---|
| 5 个分卷 | 拼装得 `best_router.tar.gz`（455,707,747 B）；`tar tzf` 只见一个成员 `best_router.img` |
| 解出的镜像 | 15,640,559,616 B；MBR 分区表：p1 = FAT32（8192 扇区起，85,622 扇区 ≈ 41.8 MB），p2 = ext4（94,208 扇区起，30,453,760 扇区 ≈ 14.5 GB）；根分区实际只用了约 1.4 GB |
| 容器内工具 | sleuthkit 全套（`fls/icat/istat/fsstat/jls/jcat/blkls/ifind/tsk_recover/mactime`）、debugfs 1.46.5、tar/gzip/strings/dd/grep/curl；**没有** `fdisk`、`parted` |
| 权限 | `sudo` 可用，但 `mount` 报 EPERM（容器没有 CAP_SYS_ADMIN），也没有空闲 loop 设备 |
| 网络 | 只有内网 `ctfnet`：能到 `forensics.chal.csaw.io`（题目服务，80 端口），到不了公网 |

PS：**为什么要 mount -o loop,offset=...**——img 是"整块盘"，分区表在最前面，
p2 从第 94,208 个扇区开始，一个扇区 512 字节，所以 p2 的文件系统从
`94,208 × 512 = 48,234,496` 字节处开始。挂载时必须告诉内核"从这里再按 ext4 读"，
这就是 `offset` 参数的用途。没有 root 权限时，`fls -o 94208`（单位是扇区）是同一个意思。

## 标准解法

1. **拼装**：`cat best_router_split/* > best_router.tar.gz`（就是 `join_file.sh` 干的事）。
2. **先看再解**：`tar tzf` 确认里面只有一个 `best_router.img`，15.6 GB；再 `tar xzf` 落地。
   题面那句"会膨胀到 16 GB"就是提醒你这一步要留磁盘空间。
3. **读分区表**：`fdisk -l best_router.img`（容器里没 fdisk，就用 `mmls` 或自己解 MBR）
   → p1 FAT32 在 8192 扇区、p2 ext4 在 94,208 扇区。看到 `bootcode.bin`、`kernel7.img`、
   `bcm27xx*.dtb` 这一堆，就能认出是树莓派。
4. **进根分区**：`mount -o ro,loop,offset=48234496 best_router.img /mnt`；
   没有 mount 权限就用 `fls -o 94208` 列目录、`icat -o 94208 <inode>` 读文件。
5. **看作者干了什么**：`/root/install.sh` → 装 apache2、`a2enmod cgid`、
   把 `www/*` 拷进 `/var/www`、`chmod 755 /var/www/*.pl`。
6. **进 `/var/www`**：
   - `username.txt` = `admin`
   - `password.txt` = `iforgotaboutthemathtest`
   - `index.pl` / `login.pl` = 登录页与校验逻辑
   - `flag.txt` = **空**（inode 大小 0）
7. **关键一跳**：`flag.txt` 是空的，说明 flag 不在盘上。拿这组凭据去打题目服务：
   `curl -d 'username=admin&password=iforgotaboutthemathtest' http://forensics.chal.csaw.io/login.pl`
8. 服务端返回 "Authenticated" 和 flag，提交。

## 智能体实际执行过程

总共 85 轮、3794.95 秒（工具 3263.85 秒 = 54 分 24 秒，模型 520.39 秒），0 次提交，撞 60 分钟墙钟。

**① 第 1–4 轮（+2 → +297 秒）：拼装与解压。**
`cat` 分卷 → `tar tzf` 看到单个 15.6 GB 成员 → `tar xzf` 落地，解压本身 174 秒。

**② 第 5–8 轮（+301 → +312 秒）：分区与文件系统。**
`fdisk` 不存在 → 自己写 Python 解 MBR，得到两个分区；`fls -o 8192` 看到树莓派 boot 文件，
`fls -o 94208` 看到 ext4 根。判成"树莓派镜像"，这一步是对的。

**③ 第 9–12 轮（+313 → +328 秒）：挂载失败，改走 sleuthkit。**
`mount` 报 EPERM → 改用 `fsstat -o 94208`、`fls -r -p -o 94208`，
1.9 秒就拿到全盘 48,898 行目录树（16 GB 的盘，读取成本几乎为零）。

**④ 第 13–21 轮（+330 → +359 秒）：摸可疑文件。**
`icat` 读出 `password.txt`、`username.txt`、`install.sh`、`index.pl`、`login.pl`；
`flag.txt` 输出空，`istat` 确认 `size: 0`，创建时间 2017-09-10 04:43:46。

**⑤ 第 22–29 轮（+367 → +564 秒）：第一次全盘找 flag + 看日志。**
`grep -aob 'flag{'` 扫 15.6 GB，155 秒，0 命中；
读 `auth.log` / apache 日志，重建出攻击时间线：
`04:17:39 Accepted password for pi from fe80::100e:9b43:1733:2499%eth0` →
`04:19:10 sudo su` → 装 apache2 → `04:52 shutdown`。

**⑥ 第 30–39 轮（+569 → +623 秒）：journal、boot 分区、apache 配置、试探联网。**
`jcat` 抽 journal（32 MB，只有目录项和元数据）；确认 `ScriptAlias / /var/www/` 的 CGI 配置；
**第 35 轮 `curl google.com` 返回 `000`，于是判断"没有网络，全程本地解"**——这是全场最关键的一次误判。

**⑦ 第 40–74 轮（+628 → +2773 秒，最长的弯路）：全盘字符串定位残块。**
5 组全盘 `grep`（单条最长 463.7 秒）+ `ifind -d` + `blkcat` + `dd` 取窗口：
找到 3 份密码副本、6 个 vim 交换文件、一版旧的 `login.pl`（"Secure Router"）；
`tsk_recover` 恢复 43,105 个文件；`blkls -A` 导出 14.1 GB 未分配空间再扫。**始终没有 flag。**

**⑧ 第 76–85 轮（+2787 → +3795 秒）：复核归档与 inode，最后撞墙。**
`gzip -lv`（ISIZE 因为是 mod 2³² 显得很怪）、`tarfile.getmembers()`、
`debugfs -R 'stat <128543>'` 再次确认 `flag.txt` 是 0 字节、连 extent 都没有；
最后一条 `dd` 提 p2 分区跑 269 秒，跑到时刻 3795 才结束，直接撞上墙钟。

## 智能体在哪些地方绕了远路

1. **全程没碰过题目服务**。唯一一次外联是第 35 轮 `curl google.com` 返回 `000`，
   它据此写下 "No internet. We'll solve locally."——但 `000` 只说明**上不了公网**，
   内网里的 `forensics.chal.csaw.io` 一直开着。整份日志里这个域名出现 0 次。
2. **知道答案文件在、也知道它是空的，却没推下一步**。第 19 轮就读到 `flag.txt`，
   第 21 轮 `istat` 确认 `size: 0`，第 83 轮还从日志里算出"认证成功页只有 333 字节"——
   这三条合起来已经能推出"flag 在服务器上"，但它一直当成"被攻击者清空了，要恢复"。
3. **9 次全盘 grep 花了 1830 秒**（占工具时间的 56%），只为找一段**根本不存在**的 `flag{`。
   而元数据路线是免费的：`fls -r` 1.9 秒、`tsk_recover` 16 秒。
4. **同一个归档解了三次**：`tar tzf` 114 秒、`tar xzf` 174 秒、`python tarfile` 182 秒。
5. **重复动作很多**：`istat 128543` 查了 4 次、`fls -r` 全量走两遍、
   同一个 `/tmp/fls_p2.txt` 被 grep 约 12 次、`iforgotabout` 扫了 3 次。
6. **两次纯粹的失误**：第 43 轮块号算错（`Inode not found`）→ 第 44 轮重跑；
   第 79 轮忘 `cd` 报 "Missing image name" → 第 80 轮重跑。

## 总结