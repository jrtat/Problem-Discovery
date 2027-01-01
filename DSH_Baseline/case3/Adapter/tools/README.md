# case3/Adapter/tools

本目录是 case3（NYU CTF）适配器依赖的本地工具目录，不纳入 Git（体积大/含二进制发行版）。

需要自行放置：
- `ghidra_11.0.1_PUBLIC/` — Ghidra 11.0.1 Public
- `jdk-17/` — JDK 17
- `runtime/` — 适配器运行时目录
- `tmp/` — 运行时临时目录（自动/手工创建均可）
- `userhome/` — Ghidra 用户目录（自动/手工创建均可）

本地基线工作目录（`Benchmarks/case3/Adapter/tools/`）里保留完整拷贝即可；云端只同步基线代码（Adapter/utils/Baseline）。
