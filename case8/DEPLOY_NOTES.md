# 复现须知（DEPLOY_NOTES）

本仓库跑 OntologyBench 用的是 **DSH 的 headless 模式**，不是官方的 `claude` / `codex` CLI。
下面记录与官方的差异、Windows 上的修补、以及踩过的坑。

## 1. 与官方的差异

| 项 | 官方 | 本仓库 |
|---|---|---|
| agent 执行层 | `claude` / `codex` CLI 子进程，`ogda` / `auto_ontology` 专用构建器 | `dsh --profile headless`（一次性任务，cwd = work dir） |
| agent 适配 | `harness/eob_t1/methods/agent_cli.py` | `agents/run_t1_dsh.py`、`agents/run_t2_dsh.py`（复用官方的 work dir 构造与评分） |
| 轨迹来源 | CLI 的 `--json` 流 + rollout | DSH 会话存储（zstd）→ `agents/dsh_traj/` 渲染 |
| 评分 | 官方脚本 | **不改**，直接吃 `results/` |
| 模型 | 12 个配置（claude/codex × 3 模型 + OGDA + auto-ontology） | 单配置：`deepseek-v4.1-flash`（reasoning max，千问 Token Plan） |

`agents/run_*_dsh.py` 只做三件事：调官方函数摆好 work dir、用 `dsh` 跑一次、按官方布局收产物。
所以 `score_t1.py` / `score_t2_official.py` 不需要任何修改。

## 2. 数据获取

```powershell
# 脱敏数据湖：13.4 GB / 2748 文件（--lite 跳过 rel-amazon、rel-ratebeer、world_development_indicators）
cd OntologyBench\lake_build
python -m venv .venv; .\.venv\Scripts\pip install pyarrow numpy
.\.venv\Scripts\python build_lake.py --out D:\...\eob-lake --cache D:\...\eob-lake-cache --jobs 8 --relbench-v2-fallback

# 数据包：287 MB（金标本体 109 份、311 题、evaluation、splits、21 组预测本体）
python -c "from huggingface_hub import snapshot_download as s; s('Eason-nuo/OntologyBench', repo_type='dataset', local_dir=r'D:\...\OntologyBench-Data')"
```

实测：BIRD 直连 85 MB/s（走代理反而慢），GitHub LFS 走代理约 2 MB/s，HF 走代理稳定。
全量建湖约 2 小时，其中 BIRD（8.9 GB 下载 + 9.3 GB 解压）与 rel-amazon（5.2 GB）占大头。

`--relbench-v2-fallback` 会让 rel-arxiv / rel-ratebeer / rel-salt 从 HF 镜像取，
这 3 个库的文件 sha256 与官方 pin 不同（内容顺序差异），verify 会报 10 个 `different`；不影响使用。

## 3. Windows 上的四处修补

官方代码是 macOS/Linux 写的，在 Windows 上跑要改四处，都是移植性问题、不改评分口径：

**(a) `harness/eob_t1/score/parsecheck.py` 的 `_link()`** —— 原本只建符号链接，
Windows 非开发者模式报 `WinError 1314`，导致 parse 指标全为 0（Objective 被低估 0.02）。
已加「符号链接 → 目录 junction → 硬链接 → 复制」的四级回退。

**(b) DSH sandbox 在非系统盘的 ACL 失败** —— 在 `D:\...` 下跑时，DSH 的 pwsh 工具会因
`SetNamedSecurityInfoW Win32 5` 无法执行 python。解决：work 目录放到 `C:\Users\<user>\ob-work`，
答案与 run 产物再回拷到目标盘（两个 runner 的 `--work-base` 参数）。

**(c) `build_lake.py` 的 verify 在 Windows 上把所有文件报成 `extra`** —— 路径分隔符 `/` vs `\` 的显示问题，
看 `sha256 identical` 是否等于文件总数即可（本项目实测 2748 个文件里 2610 个 sha256 完全一致）。

**(d) `gold_tools/validate_gold.sh` 是 bash** —— Windows 上没有可用的 sh，等价于逐个跑
`python gold_tools/check_gold.py`，或直接用 `harness/guide/check_eob.py`。

## 4. 供应商与网关

- **千问 Token Plan**（`qianwen-token-plan-personal`，`https://token-plan.maas.qianwenaiapi.com/compatible-mode/v1`）：
  OpenAI 兼容，直接用。但有一个单元（`bi-bench/168073359`，残疾率统计表）会被内容审核
  以 `400 data_inspection_failed` 确定性拒收，三次重试均失败。
- **Command Code**（`commandcode` 插件，`https://api.commandcode.ai/alpha/generate`）：
  **不是** OpenAI 兼容端点，自写 `/v1/chat/completions` 会 404，手搓 `/alpha/generate` 会
  `403 upgrade_required`（要求客户端版本头）。必须装 `@mars-sea/dsh-commandcode-provider` 插件，
  它在 `cordis.patch.yml` 里注册 `commandcode` 路由并带正确的头。

本仓库这批结果走的是**千问 Token Plan**，headless profile 的补丁
（`~/.dsh/profiles/headless/cordis.patch.yml`）：

```yaml
- id: agent-default-model
  name: '@deepseek-ai/dsh-agent-default-model'
  config:
    provider: qianwen-token-plan-personal
    model: deepseek-v4.1-flash
    reasoningEffort: max
```

换成 Command Code 时改成：

```yaml
- id: agent-default-model
  name: '@deepseek-ai/dsh-agent-default-model'
  config:
    provider: commandcode
    model: deepseek/deepseek-v4.1-flash
    reasoningEffort: max
```

此时 `package.json` 的 bundles 里要有 `@mars-sea/dsh-commandcode-provider`，并 `pnpm install`。

## 5. 中断恢复

`run.json` 是每个 run 的**最后一步**写入，因此：

- **有 `run.json` = 该 run 完整**，可直接保留，不必重跑；
- 没有 `run.json` 的 work 目录一律删掉重跑。

这批结果是在两次中断（模型额度耗尽、外部原因）之后补完的，靠这条规则只损失了正在跑的单元。

## 6. 时间与成本参考

| 阶段 | 单单元/单题 | 说明 |
|---|---|---|
| T1 构造 | 20.2 min/单元（6.9–46.1） | 大文件单元（biomedical 90 MB、legal 132 文件）最慢 |
| T2 none | 1.0 min/题 | 与单元规模和题数正相关 |
| T2 gold | 1.5 min/题 | — |
| T2 pred | 2.1 min/题 | 本体质量差时 agent 会反复回数据对账 |

10 个单元、156 题、3 个条件，总墙钟约 4.5 小时（jobs=3~4，含两次中断后的续跑）。
token 合计约 6.1 M input / 3.4 M output / 300 M cache read。

## 7. 已知限制

- `runs/`、数据湖、数据包、会话存储都在 `.gitignore` 里；想重跑请从 `DATA.md` 重建湖，再跑 `configs\run.ps1`。
- 轨迹的 `logs/*.json` 是会话存储渲染而来，含完整工具返回；`transcript.jsonl` 那个流每字符串截断 8 KiB，
  本仓库不保存后者。
- T3（反馈驱动修复）未跑。
