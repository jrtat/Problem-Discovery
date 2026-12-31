# 轨迹（40 份）

每一轮的真实输入输出都在这里，按「运行角色」分四个目录：

| 目录 | 内容 | 份数 |
|---|---|---:|
| `build/` | T1 本体构造（每单元一次会话） | 10 |
| `none/` | T2 答题，不给本体 | 10 |
| `gold/` | T2 答题，给金标本体 | 10 |
| `pred/` | T2 答题，给 agent 自建的本体 | 10 |

`INDEX.md` 是这 40 份的索引（单元 / 轮数 / 工具调用 / 通过数 / 用时），点进去就是逐轮轨迹。

## 两类文件

**`../logs/<组>/<key>.json`** —— 完整记录，不截断：

| 字段 | 内容 |
|---|---|
| `args` | 单元、本体条件、模型、provider、session_id、运行目录 |
| `messages` | `[[时间戳, {role, content}], …]`：`system` / `user` / `assistant`（含 `reasoning` 与 `tool_calls` 参数）/ `tool`（完整返回） |
| `usage` / `usage_steps` | 总计与逐步的 input / output / cache read |
| `answers` | 该单元交付的答案文件内容 |
| `graded` | T2 的逐题判分（pass / score / detail） |
| `start_time` / `end_time` / `runtime` | 会话时间 |

**`<组>/<key>.md`** —— 可读轨迹：元信息 → 任务提示 → 交付答案表 → 判分表（含参考答案、交付值、判分说明）→
完整过程（每步的思考、`→ 工具名`+参数、`↳ 工具返回`；超长返回按 1,500 字符折叠并注明去 logs 取全文）。

## 数据来源

DSH 把每一步事件写进 `~/.dsh/sessions/<cwd-slug>/<session-…>/session.v4.jsonl.zstd`（zstd 压缩），
其中 `tool/result` **不做 8 KiB 截断**（这批里最长一条 60,554 字符），而 runner 自带的 `transcript.jsonl`
每字符串上限 8 KiB，只适合快速浏览。

```powershell
$c = 'D:\...\Problem Discovery\case8'
node $c\agents\dsh_traj\dump_sessions.mjs $env:USERPROFILE\.dsh\sessions $c\_artifacts\_sessions case8-t2
python $c\agents\dsh_traj\make_case_logs.py --runs $c\runs\t2\none --sessions $c\_artifacts\_sessions `
  --out-logs $c\logs\none --out-reports $c\reports\none `
  --questions $c\_artifacts\OntologyBench-Data\downstream\questions.jsonl --eval $c\results\t2\eval.jsonl
python $c\agents\dsh_traj\make_index.py $c --title "OntologyBench（DSH）"
```

## 已知边界

- 会话存储里**没有逐字节的 HTTP 请求体**：每步请求由会话状态重建（`request/header` 有工具 schema 与模型配置，
  `assistant/message` 有该步的完整输出）。要报文级证据得另加一层代理录制。
- `answers/` 里只留交付的 `json`/`csv`，agent 解题时写的临时脚本（`_scratch/`、`*.py`）没有入库——
  它们的内容在 `logs/` 的 `tool_calls` 里完整可见。
