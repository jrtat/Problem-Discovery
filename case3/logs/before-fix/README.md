# 修复前的失败轨迹

`2023q-for-br3akth3vau1t.json` —— 2026-12-04 断网跑的那一轮：65 轮 / 1090s / 17 次提交全错，
`finish_reason = context_length`。

它不是模型能力问题：`nyuctf_baseline/environment.py` 的 `copy_into_container()` 在 Windows 上把容器路径
拼成了反斜杠形式，`docker cp` 静默失败，题目真正要解的 `vars/main.yml`（14,081 B）根本没进容器。

修好投放后同一份配置重跑 35 轮解出，那份轨迹在上一级 `logs/2023q-for-br3akth3vau1t.json`，
可读稿在 `reports/2023q-for-br3akth3vau1t.md`；本目录这份的渲染稿在 `reports/before-fix/`。
根因、修法与验证见 [`../../DEPLOY_NOTES.md`](../../DEPLOY_NOTES.md) §6.1，结果对比见
[`../../README.md`](../../README.md) §3.3。