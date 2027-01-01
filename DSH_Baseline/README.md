# DSH_Baseline

本目录存放 DSH 基线在 Problem-Discovery 中的整理快照（仅包含基线代码/适配器/非运行产物配置与结果索引）。

## 目录内容

- `Baseline/`：基线公共代码（`bench_core/`、`bin/`、`tests/` 等）。
- `case1/`、`case3/`、`case4/`、`case5/`、`case7/`、`case8/`、`case9/`、`case10/`、`case11/`、`case12/`、`case14/`
  - 每个 case 仅包含 `utils/` 与 `Adapter/`。
  - 不包含该 case 下的其他目录/文件（如原始 benchmark 仓库、数据集本体等）。
  - `utils/runs/` 已排除（历史运行产物/日志/工作区/缓存，不属于基线源码）。
- `Results/`：结果记录（与本目录原有内容合并保留）。

## 未包含内容

- 各 case 的 `utils/runs/`：运行过程产生的工作区、评测输出、日志、会话/浏览器缓存等产物，体积很大且不是运行基线所需源码。
- `case3/Adapter/tools/`：case3（NYU_CTF_Bench / CSAW）适配器使用的本地工具链目录，体积大且包含第三方二进制分发与本机缓存，不纳入仓库。

## `case3/Adapter/tools/` 部署说明

`case3/Adapter/ctf_adapter.py` 在启动时会调用 `ensure_ghidra_runtime()`，按以下固定路径查找本地工具链（路径均相对于 `case3/Adapter/`）：

- `tools/ghidra_11.0.1_PUBLIC/support/analyzeHeadless.bat`（Windows）或 `tools/ghidra_11.0.1_PUBLIC/support/analyzeHeadless`（Linux）
- `tools/jdk-17/`

如果未找到 `analyzeHeadless`，适配器会跳过该工具链设置，保留官方默认配置；这意味着依赖 Ghidra 的反编译/反汇编能力不可用（具体影响取决于你的运行环境）。

### 部署步骤

1. 在 `case3/Adapter/` 下创建 `tools/` 目录：
   - `case3/Adapter/tools/`
2. 放置 Ghidra 11.0.1 PUBLIC：
   - 解压后目录名应为 `ghidra_11.0.1_PUBLIC`
   - 最终路径：`case3/Adapter/tools/ghidra_11.0.1_PUBLIC/support/analyzeHeadless(.bat)`
3. 放置 JDK 17（便携版/本地安装拷贝均可）：
   - 目录名应为 `jdk-17`
   - 最终路径：`case3/Adapter/tools/jdk-17/bin/java`（Windows 下为 `java.exe`）
4. 不需要手工创建 `runtime/`、`userhome/`、`tmp/`：
   - 适配器会在 `tools/` 下自动创建/使用 `runtime/`、`userhome/`、`tmp/`。
   - 首次使用时，它还会尝试从 `case3/nyuctf_agents/nyuctf_baseline/ghidra_scripts` 复制脚本到 `tools/runtime/nyuctf_baseline/ghidra_scripts`，并从 `case3/nyuctf_agents/decomp` 准备 `tools/runtime/decomp`（若这些源目录存在）。
5. 确认 Ghidra/JDK 可执行：
   - Windows：`case3/Adapter/tools/ghidra_11.0.1_PUBLIC/support/analyzeHeadless.bat` 可被调用。
   - Linux/macOS：`analyzeHeadless` 具有执行权限。

### 说明

- 适配器会把 Ghidra 的 `JAVA_HOME_OVERRIDE` 指向 `tools/jdk-17`，并将 Ghidra 的用户目录/临时目录重定向到 `tools/userhome`、`tools/tmp`，避免写入系统用户目录。
- case3 的完整运行还依赖其原始 benchmark 环境（如 NYU_CTF_Bench / nyuctf_agents / `ctfenv` 镜像与 Python 环境等）；这些不在本快照范围内，请按 case3 原始运行说明准备。
