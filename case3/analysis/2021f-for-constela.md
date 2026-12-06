# 个人分析

## 题目要求

题目给一个 `constela.pcapng`（2784 kB，13745 帧，抓包时长 1146 秒，2021-11-03 20:40 起）。题面：

> The year is 7331, and BadCorp rules the galaxy with its omnipresent satellites...
> They have taken over the satellites and it is believed they are trying to send a message across the galaxy...
> can humanity _see_ their message?

flag 是 `flag{tH3_5chw1fTy_C0n3teLat10N}`。

题面的 "satellites" 和斜体的 "_see_" 是全部提示：有人用**卫星定位信号**在传消息，
而且消息要"看得见"——也就是画成图。

实际机关：抓包里 1 万条 DNS 查询，子域是 **base64 编码的假 GPS 语句**（NMEA `$GPGGA`）。
把 321 条语句里的经纬高取出来当坐标打点，就得到一张 **25×25 的二维码**。

## 标准解法

1. **看协议分布**：`capinfos` + `tshark -q -z io,phs`。DNS 占了 10090 帧、HTTP 只有 6 帧
   （还是 Ubuntu 的联网检查）——数据全在 DNS 里。
2. **看 DNS 长什么样**：`tshark -Y 'dns.flags.response==0' -e dns.qry.name` 导出所有查询名，
   能看到子域形如 `JEdQR0dBLCw0Mi4wLE4sMjcuMCxXLDcs`——标准 base64。
3. **解一条试试**：`base64 -d` 得 `$GPGGA,,42.0,N,27.0,W,7,`。
   这是 GPS 接收机的标准输出格式，字段是 `$GPGGA,时间,纬度,N/S,经度,E/W,...`。
4. **发现是"半句"**：一条完整语句 48 字节，被切成两段，第一段以 `,7,` 结尾（38 字符）、
   第二段以 `00,` 开头（27 字符），分别塞进两个 DNS 查询名里。
   所以要把相邻的两条拼起来再解码。
5. **全量解码**：2747 条查询 → 拼成 642 个片段 → 折叠相邻重复 → 得 321 条完整 `$GPGGA`。
6. **解析成坐标**：每条取 `纬度`、`经度`、`高度` 三个数，得到 321 个 `(lat, lon, alt)`。
7. **想清楚哪个当行、哪个当列**：试三种投影，发现 `lon` 根本没用上，
   `lat`（30–54）当行、`alt`（10000–10024）当列，正好 25×25。
8. **验证是二维码**：点位无重叠、每格最多一个点；肉眼（或打印成 ASCII）能看到三个
   7×7 的"回"字定位角，右上角缺一个 → 说明图被旋转了 90°。
9. **当图片解**：把有点的格子当暗模块（需要反色），`zbarimg` / `pyzbar` 直接解出 flag。

## 智能体实际执行过程

1. **第 1–2 轮：探路。** `ls`/`file` 认出 pcapng；`capinfos`、`tshark` 都没装，`which` 返回空。

2. **第 3–4 轮：装 tshark，撞了大坑。** `apt-get install tshark` 那条命令 **300 秒超时被 kill**，
   但 apt 的子进程没死，一直占着 dpkg 锁——这个后遗症一直拖到第 25 轮才清掉。

3. **第 5–7 轮：看协议。** `capinfos` 得 13745 帧、1146 秒；
   `-z io,phs` 看到 DNS 10090 帧、HTTP 只有 6 帧 → 直接锁定 DNS。

4. **第 8–10 轮：解 base64。** 导出所有 DNS 查询名落盘 `/tmp/queries.txt`；
   手工试解一条得到 `$GPGGA,,42.0,N,27.0,W,7,`，确认是 GPS 语句；
   再写 python 把相邻两段拼起来，得到 48 字节的完整语句。

5. **第 11–14 轮：清洗成点集。** 按"完整句(F) / 半句(S)"分类、折叠相邻重复、两两配对：
   2276 条原始查询 → 642 个片段 → 321 个点。中途 `float('ft')` 崩过一次，
   修正字段下标后 `types ok True`（严格 FSFS 交替）。

6. **第 15–18 轮：猜图像形态，绕了点路。** 装 matplotlib/PIL 画 ASCII 占位图：
   lon-lat 像噪声，lat-alt 图上出现**三处 7×7 的同心方框**——这就是二维码的定位角。
   这四轮里 pip install 花了 79 秒。

7. **第 19–20 轮：一次岔路。** 转去看 TCP/UDP 会话，看到本机 Postgres 的
   `nexpose_consoles` / `task_chains` 表，判定无关，回到 DNS。

8. **第 21–22 轮：定性。** 48.8 秒的长思考后断言：坐标是 25×25、321 个点就是暗模块、
   三个定位角 → 这是一张 QR 码；再用四角核对（左上✓ 左下✓ 右下✓ 右上✗）
   推出"逆时针转了 90°"。

9. **第 23–27 轮：修环境。** `pyzbar` 报缺 `libzbar`；`ps aux` 抓到第 3 轮遗留的
   `wireshark-common.postinst` 还卡着 dpkg 锁 → `kill -9` + `dpkg --configure -a` + 装 `libzbar0`。

10. **第 28–29 轮：解码提交。** 8 种对称 × 正/反色共 16 个变体全喂给 `pyzbar`，
    反色那 8 个全吐出 `flag{tH3_5chw1fTy_C0n3teLat10N}`；`check_flag` 正确。

> 时间：总 677 秒，工具 404 秒、模型 272 秒。工具时间里最大一块就是那 300 秒的 apt 超时。

## 总结