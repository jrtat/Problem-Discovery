# 轨迹与执行报告总览（Tier S / M / L）

三档运行的全部轨迹已导出成 case3 风格的 `logs/` + `reports/`，共 **125 份轨迹、91.1 MB**。

| 档位 | 运行数 | 轮数 | 工具调用 | 体积 | 目录 |
|---|---:|---:|---:|---:|---|
| Tier S（6 单元 / 83 题） | 24 | 1,185 | 1,371 | 16.1 MB | `tier_S/_traj/` |
| Tier M（10 单元 / 156 题） | 40 | 2,462 | 2,739 | 31.8 MB | `tier_M/_traj/` |
| Tier L（16 单元 / 198 题） | 61 | 3,846 | 4,119 | 43.2 MB | `tier_L/_traj/` |
| **合计** | **125** | **7,493** | **8,229** | **91.1 MB** | |

> 注：M 档是「完整 10 单元视图」，其中 6 个单元与 S 档是同一批运行（M 档当时只增量跑了新增的 4 个单元）。
> 去重后的真实运行数是 S 24 + M 16 + L 61 = **101 次**。

## 目录结构

```
runs/tier_<X>/_traj/
├── logs/build/*.json        # T1 本体构造
├── logs/none|gold|pred/     # T2 三个本体条件
├── reports/build/*.md
├── reports/none|gold|pred/
├── INDEX.md                 # 该档全部轨迹的索引（单元 / 轮数 / 工具调用 / 通过 / 用时）
└── （L 档另有 REPORT_TIER_L.md 整批执行报告）
```

## 每份产物包含什么

**`logs/<组>/<key>.json`** — 完整记录，不截断：

| 字段 | 内容 |
|---|---|
| `args` | 单元、本体条件、模型、provider、session_id、运行目录 |
| `messages` | `[[时间戳, {role, content}], …]`：`system` / `user` / `assistant`（含 `reasoning` 与 `tool_calls` 参数）/ `tool`（完整返回） |
| `usage` / `usage_steps` | 总计与逐步的 input / output / cache read |
| `answers` | 该单元交付的答案文件内容 |
| `graded` | T2 的逐题判分（pass / score / detail） |
| `start_time` / `end_time` / `runtime` | 会话时间 |

**`reports/<组>/<key>.md`** — 可读轨迹：元信息 → 任务提示 → 交付答案表 → 判分表（含参考答案、交付值、判分说明）→ 完整过程（每步的思考、`→ 工具名`+参数、`↳ 工具返回`；超长返回折叠并注明去 logs 取全文）。

## 数据来源与再生成

DSh 把每一步事件写进 `~/.dsh/sessions/<cwd-slug>/<session-…>/session.v4.jsonl.zstd`（zstd 压缩），
其中 `tool/result` **不做 8 KiB 截断**（实测最长一条 60,554 字符），而 runner 自带的 `transcript.jsonl`
每字符串上限 8 KiB，只适合快速浏览。

```powershell
$t = 'C:\JRTAT\Application\DSH\workspace\final_task_find_problem\case8'
node $t\dsh_traj\dump_sessions.mjs $env:USERPROFILE\.dsh\sessions $t\runs\_sessions case8-t1
node $t\dsh_traj\dump_sessions.mjs $env:USERPROFILE\.dsh\sessions $t\runs\_sessions case8-t2
# 任选一档/一组重新渲染
python $t\dsh_traj\make_case_logs.py --runs $t\runs\tier_S\t2\none --sessions $t\runs\_sessions `
  --out-logs $t\runs\tier_S\_traj\logs\none --out-reports $t\runs\tier_S\_traj\reports\none `
  --questions $t\OntologyBench-Data\downstream\questions.jsonl --eval $t\runs\tier_S\t2\eval.jsonl
python $t\dsh_traj\make_index.py $t\runs\tier_S\_traj --title "Tier S"
```

## 已知边界

- **原始 HTTP 请求体没有逐字节留存**：每步请求由会话状态重建（`request/header` 里有工具 schema 与模型配置，
  `assistant/message` 里有该步的完整输出）。需要报文级抓包的话得另加一层代理录制。
- 报告里的超长工具返回按 1,500 字符折叠，完整内容在同名 logs JSON 里。
- S/M 档走千问 Token Plan，L 档 T1 走千问、L 档 T2 走 Command Code；`args.provider` 记录了实际路由。
