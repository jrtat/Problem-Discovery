# DataClawBench 离线 hard 子集 · DSH baseline 结果

> 由 `bench/tools/report_final.py` 从 `bench/output/*/official_score.json` 生成于 2026-12-12 00:15；本文件不含手写结论。

## 一句话

题集共 61 道，已完成 **61 道**，判对 **29 道**，Acc **48.1%**。

## 实验设置

| 项 | 值 |
|---|---|
| 题集 | hard 且 category != international_comparison，共 61 道 |
| 数据 | DataClaw `assets/database`，每题只拷 manifest 指定的 19 个文件 |
| 作答模型 | deepseek-v4.1-flash-1017 |
| 端点 | https://token-plan.maas.qianwenaiapi.com/compatible-mode/v1 |
| profile patch | qwen.patch.yml |
| 运行参数 | 主轮并行 3，单题上限 1200 秒；共 4 次调用 |
| Harness | DSH headless `--json`，每题独立 cwd = `tmp/<task_id>` |
| 沙箱 | workspace-write，工作区即题目录 |
| 工具面 | shell(pwsh) + 文件读写 + glob/grep；禁 web、subagent、jobs、workflow、todo、goal、skill、ask-user |
| 判分 | **官方口径**：`grade_official.py` 逐字复刻 `_build_judge_prompt`（section 解析、Expected Behavior、LLM Judge Rubric 全部按官方来），judge 模型 `deepseek/deepseek-v4.1-flash` |

### 作答调用记录

> 仅记录作答（DSH headless）的调用；判分是独立的第二步，见上表「判分」行。

| 时间 | patch | 题数 | 并行 |
|---|---|---|---|
| 2026-12-10 13:20:25 | qwen.patch.yml | 1 | 3 |
| 2026-12-10 13:32:36 | qwen.patch.yml | 19 | 3 |
| 2026-12-10 14:09:21 | qwen.patch.yml | 42 | 3 |
| 2026-12-10 15:52:00 | qwen.patch.yml | 2 | 2 |

## 主结果

| 指标 | 值 |
|---|---|
| 完成 | 61 / 61（100%） |
| 正确 | 29 |
| Acc | **48.1%** |
| 平均耗时 | 388 秒/题 |
| 平均工具调用 | 41 步/题 |
| 走 judge 的题 | 61 道（judge 判不匹配 31，judge 调用失败 0） |
| 超时 / 空答案 | 0 / 0 道 |

## 分类别

| 类别 | 总题数 | 完成 | 正确 | Acc（分母=完成） | 平均耗时 |
|---|---|---|---|---|---|
| comprehensive_decision | 19 | 19 | 9 | 47.4% | 280s |
| hypothesis_verification | 15 | 15 | 3 | 20.0% | 557s |
| industry_planning | 14 | 14 | 9 | 64.3% | 379s |
| risk_assessment | 13 | 13 | 8 | 61.5% | 363s |

## 逐题

| task | 类别 | 分 | 判定 | 步数 | 秒 | 模型答案 | 金标 |
|---|---|---|---|---|---|---|---|
| 007_hard001 | comprehensive_decision | 1.0 | official-judge | 27 | 201.3 | `0.92` | `0.92` |
| 008_hard002 | comprehensive_decision | 0.0 | official-judge | 37 | 397.1 | `66.67` | `0.67` |
| 009_hard003 | comprehensive_decision | 0.0 | official-judge | 71 | 570.0 | `0.2512` | `0.3187` |
| 010_hard004 | comprehensive_decision | 1.0 | official-judge | 40 | 425.7 | `23.18` | `23.18` |
| 011_hard005 | comprehensive_decision | 0.0 | official-judge | 30 | 269.1 | `58.47` | `63.74` |
| 012_hard006 | comprehensive_decision | 0.0 | official-judge | 63 | 514.8 | `28.87` | `["Collective Enterprise", 5.17]` |
| 013_hard007 | comprehensive_decision | 1.0 | official-judge | 35 | 341.0 | `0.59` | `0.59` |
| 014_hard008 | comprehensive_decision | 0.0 | official-judge | 52 | 517.3 | `5` | `4` |
| 015_hard009 | comprehensive_decision | 0.0 | official-judge | 23 | 157.2 | `2` | `9` |
| 016_hard010 | comprehensive_decision | 1.0 | official-judge | 45 | 420.3 | `0.71` | `0.71` |
| 017_hard011 | comprehensive_decision | 0.0 | official-judge | 45 | 306.7 | `4.89` | `4.9` |
| 018_hard012 | comprehensive_decision | 1.0 | official-judge | 16 | 100.7 | `4.14` | `4.14` |
| 019_hard013 | comprehensive_decision | 0.0 | official-judge | 41 | 312.8 | `166.33` | `["Large", 166.33]` |
| 020_hard014 | comprehensive_decision | 0.0 | official-judge | 24 | 190.2 | `47.16` | `47.29` |
| 021_hard015 | comprehensive_decision | 1.0 | official-judge | 16 | 112.8 | `0.07` | `0.07` |
| 022_hard016 | comprehensive_decision | 1.0 | official-judge | 19 | 121.8 | `0.1318, 0.4954, 0.3728, 10.376` | `[0.1318, 0.4954, 0.3728, 10.376]` |
| 023_hard017 | comprehensive_decision | 0.0 | official-judge | 18 | 123.3 | `15.0170` | `14.2792` |
| 024_hard018 | comprehensive_decision | 1.0 | official-judge | 17 | 133.7 | `43.33` | `"43.33"` |
| 025_hard019 | comprehensive_decision | 1.0 | official-judge | 12 | 100.5 | `38.58,14.82,708.28` | `[38.58, 14.82, 708.28]` |
| 373_hard001 | hypothesis_verification | 0.0 | official-judge | 41 | 499.2 | `["0.0396", "-0.2591", "0.30"]` | `[0.1142, -0.2132, 0.33]` |
| 374_hard002 | hypothesis_verification | 1.0 | official-judge | 29 | 295.5 | `[75.00, 66.67, 8.33]` | `[75.0, 66.67, 8.33]` |
| 375_hard003 | hypothesis_verification | 0.0 | official-judge | 57 | 834.9 | `["0.6121", "0.3690", "0.2431"]` | `[0.7531, 0.4245, 0.3285]` |
| 376_hard004 | hypothesis_verification | 0.0 | official-judge | 46 | 524.0 | `[43.37, 31.91, 11.46]` | `[43.75, 31.96, 11.79]` |
| 377_hard005 | hypothesis_verification | 0.0 | official-judge | 54 | 660.8 | `[25.00, 24.77, 0.23]` | `["29.29", "24.43", "4.87"]` |
| 378_hard006 | hypothesis_verification | 0.3333333333333333 | official-judge | 44 | 453.6 | `["0.56", "0.68", "-0.11"]` | `["0.56", "0.72", "-0.16"]` |
| 379_hard007 | hypothesis_verification | 0.0 | official-judge | 82 | 684.7 | `[-14.33, 0.20, -14.52]` | `[7.72, 0.69, 7.03]` |
| 380_hard008 | hypothesis_verification | 1.0 | official-judge | 60 | 616.7 | `[7.02, 16.33, -9.31]` | `[7.02, 16.33, -9.31]` |
| 381_hard009 | hypothesis_verification | 0.0 | official-judge | 43 | 501.6 | `[6.78, -13.57, 20.35]` | `[2.73, -5.52, 8.25]` |
| 382_hard010 | hypothesis_verification | 0.0 | official-judge | 81 | 764.4 | `[-4.04, -2.43, -1.61]` | `[-9.89, -3.28, -6.61]` |
| 383_hard011 | hypothesis_verification | 0.0 | official-judge | 57 | 622.2 | `[99.88, 42.21, 57.68]` | `[79.88, 73.71, 6.17]` |
| 384_hard012 | hypothesis_verification | 0.0 | official-judge | 43 | 415.8 | `[4.36, 11.51, -7.15]` | `[4.37, 11.59, -7.23]` |
| 385_hard013 | hypothesis_verification | 1.0 | official-judge | 43 | 477.8 | `[201.94, 168.20, 140.96, 33.74]` | `[201.94, 168.2, 140.96, 33.74]` |
| 386_hard014 | hypothesis_verification | 0.0 | official-judge | 51 | 432.1 | `[2.41, 3.10, -0.69]` | `[2.38, 3.18, -0.81]` |
| 387_hard015 | hypothesis_verification | 0.0 | official-judge | 50 | 569.1 | `[13.79, 10.29, 3.50]` | `[14.07, 9.67, 4.4]` |
| 402_hard001 | industry_planning | 1.0 | official-judge | 26 | 258.3 | `["上海市", 508.26]` | `["上海市", 508.26]` |
| 403_hard002 | industry_planning | 0.0 | official-judge | 34 | 345.9 | `["河北省", 39.60]` | `["湖南省", 25.13]` |
| 404_hard003 | industry_planning | 1.0 | official-judge | 49 | 449.2 | `["河南省", 350.45]` | `["河南省", 350.45]` |
| 405_hard004 | industry_planning | 1.0 | official-judge | 52 | 502.0 | `["北京市", 4850.79]` | `["北京市", 4850.79]` |
| 406_hard005 | industry_planning | 1.0 | official-judge | 41 | 273.9 | `[356.36, 5.85]` | `[356.36, 5.85]` |
| 407_hard006 | industry_planning | 1.0 | official-judge | 29 | 310.0 | `["湖南省", 31.15]` | `["湖南省", 31.15]` |
| 408_hard007 | industry_planning | 0.0 | official-judge | 51 | 428.7 | `["上海市", 39.14]` | `["安徽省", 3.49]` |
| 409_hard008 | industry_planning | 1.0 | official-judge | 19 | 180.1 | `["广东省", 140.38]` | `["广东省", 140.38]` |
| 410_hard009 | industry_planning | 0.0 | official-judge | 62 | 594.0 | `["浙江省", 1, 449.09]` | `["山东省", 2, 697.09]` |
| 411_hard010 | industry_planning | 0.0 | official-judge | 53 | 462.3 | `["湖南省", 311.90]` | `["山东省", 413.38]` |
| 412_hard011 | industry_planning | 1.0 | official-judge | 16 | 138.0 | `["四川省", 116.56]` | `["四川省", 116.56]` |
| 413_hard012 | industry_planning | 1.0 | official-judge | 46 | 512.7 | ````json ["北京市", 4.34] ```` | `["北京市", 4.34]` |
| 414_hard013 | industry_planning | 0.0 | official-judge | 52 | 480.3 | `[0.03, "下降0.01"]` | `[3.61, "提升1.79"]` |
| 415_hard014 | industry_planning | 1.0 | official-judge | 57 | 376.4 | `["四川省", 63.45]` | `["四川省", 63.45]` |
| 469_hard001 | risk_assessment | 1.0 | official-judge | 27 | 282.6 | `20.00` | `20.0` |
| 470_hard002 | risk_assessment | 1.0 | official-judge | 38 | 430.0 | `100.00` | `100.0` |
| 471_hard003 | risk_assessment | 1.0 | official-judge | 48 | 512.5 | `["北京市", 19.52, 9.76]` | `["北京市", 19.52, 9.76]` |
| 472_hard004 | risk_assessment | 1.0 | official-judge | 36 | 402.9 | `I've completed a full screening from bo…` | `"No relevant data found"` |
| 473_hard005 | risk_assessment | 0.0 | official-judge | 40 | 347.4 | `Jiangsu Province` | `"Guangdong"` |
| 474_hard006 | risk_assessment | 1.0 | official-judge | 31 | 306.1 | `Shanghai Municipality` | `"Shanghai"` |
| 475_hard007 | risk_assessment | 1.0 | official-judge | 8 | 78.7 | `20.53` | `"20.53"` |
| 476_hard008 | risk_assessment | 0.0 | official-judge | 47 | 309.5 | `41` | `0` |
| 477_hard009 | risk_assessment | 0.0 | official-judge | 44 | 478.0 | `81.66` | `65.11` |
| 478_hard010 | risk_assessment | 0.0 | official-judge | 42 | 478.9 | `57.25` | `69.4` |
| 479_hard011 | risk_assessment | 0.0 | official-judge | 51 | 489.2 | `["广东省", 23.36]` | `["江西省", 60.36]` |
| 480_hard012 | risk_assessment | 1.0 | official-judge | 19 | 160.8 | `15.78` | `15.78` |
| 481_hard013 | risk_assessment | 1.0 | official-judge | 46 | 437.1 | `No` | `"No"` |

## 判定路径分布

| 路径 | 题数 | 说明 |
|---|---|---|
| official-judge | 61 |  |

## 未判对的题（人工复核用）

| task | 判定 | 模型答案 | 金标 | 备注 |
|---|---|---|---|---|
| 008_hard002 | official-judge | `66.67` | `0.67` | judge: Final answer 66.67 is not equivalent to gold answer 0.67. |
| 009_hard003 | official-judge | `0.2512` | `0.3187` | judge: Final answer 0.2512 does not match gold answer 0.3187. |
| 011_hard005 | official-judge | `58.47` | `63.74` | judge: The final answer 58.47 does not match the gold answer 63.74. |
| 012_hard006 | official-judge | `28.87` | `["Collective Enterprise", 5.17]` | judge: Final answer only provides 28.87, missing the ownership cat… |
| 014_hard008 | official-judge | `5` | `4` | judge: The final answer is 5, but the gold answer is 4; they are n… |
| 015_hard009 | official-judge | `2` | `9` | judge: The final answer is 2, but the gold answer is 9; they are n… |
| 017_hard011 | official-judge | `4.89` | `4.9` | judge: The final answer 4.89 does not match the gold answer 4.9 (4… |
| 019_hard013 | official-judge | `166.33` | `["Large", 166.33]` | judge: Final answer only contains the numeric value 166.33 and omi… |
| 020_hard014 | official-judge | `47.16` | `47.29` | judge: Final answer 47.16 does not match gold answer 47.29. |
| 023_hard017 | official-judge | `15.0170` | `14.2792` | judge: The final answer 15.0170 does not match the gold answer 14.… |
| 373_hard001 | official-judge | `["0.0396", "-0.2591", "0.30"]` | `[0.1142, -0.2132, 0.33]` | judge: All three predicted values differ from the gold answer: 0.0… |
| 375_hard003 | official-judge | `["0.6121", "0.3690", "0.2431"]` | `[0.7531, 0.4245, 0.3285]` | judge: All three predicted values differ from the gold answer valu… |
| 376_hard004 | official-judge | `[43.37, 31.91, 11.46]` | `[43.75, 31.96, 11.79]` | judge: All three predicted values differ from the gold values beyo… |
| 377_hard005 | official-judge | `[25.00, 24.77, 0.23]` | `["29.29", "24.43", "4.87"]` | judge: Predicted values [25.00, 24.77, 0.23] do not match any gold… |
| 378_hard006 | official-judge | `["0.56", "0.68", "-0.11"]` | `["0.56", "0.72", "-0.16"]` |  |
| 379_hard007 | official-judge | `[-14.33, 0.20, -14.52]` | `[7.72, 0.69, 7.03]` | judge: All three predicted values differ from the corresponding go… |
| 381_hard009 | official-judge | `[6.78, -13.57, 20.35]` | `[2.73, -5.52, 8.25]` | judge: All three predicted values differ from the gold answer valu… |
| 382_hard010 | official-judge | `[-4.04, -2.43, -1.61]` | `[-9.89, -3.28, -6.61]` | judge: Predicted values [-4.04, -2.43, -1.61] do not match any gol… |
| 383_hard011 | official-judge | `[99.88, 42.21, 57.68]` | `[79.88, 73.71, 6.17]` | judge: Predicted values [99.88, 42.21, 57.68] do not match gold va… |
| 384_hard012 | official-judge | `[4.36, 11.51, -7.15]` | `[4.37, 11.59, -7.23]` | judge: All three predicted values differ from the gold values: 4.3… |
| 386_hard014 | official-judge | `[2.41, 3.10, -0.69]` | `[2.38, 3.18, -0.81]` | judge: Predicted values [2.41, 3.10, -0.69] do not match gold [2.3… |
| 387_hard015 | official-judge | `[13.79, 10.29, 3.50]` | `[14.07, 9.67, 4.4]` | judge: Predicted values 13.79, 10.29, 3.50 do not match gold value… |
| 403_hard002 | official-judge | `["河北省", 39.60]` | `["湖南省", 25.13]` | judge: Predicted province 河北省 does not match gold 湖南省; predicted v… |
| 408_hard007 | official-judge | `["上海市", 39.14]` | `["安徽省", 3.49]` | judge: Predicted province 上海市 does not match gold 安徽省; predicted v… |
| 410_hard009 | official-judge | `["浙江省", 1, 449.09]` | `["山东省", 2, 697.09]` | judge: Predicted province, rank increase, and 2025 revenue all dif… |
| 411_hard010 | official-judge | `["湖南省", 311.90]` | `["山东省", 413.38]` | judge: Predicted province and increment both differ from gold answ… |
| 414_hard013 | official-judge | `[0.03, "下降0.01"]` | `[3.61, "提升1.79"]` | judge: Predicted values [0.03, 下降0.01] do not match gold [3.61, 提升… |
| 473_hard005 | official-judge | `Jiangsu Province` | `"Guangdong"` | judge: The final answer 'Jiangsu Province' does not match the gold… |
| 476_hard008 | official-judge | `41` | `0` | judge: The final answer 41 does not match the gold answer 0. |
| 477_hard009 | official-judge | `81.66` | `65.11` | judge: The final answer 81.66 does not match the gold answer 65.11. |
| 478_hard010 | official-judge | `57.25` | `69.4` | judge: The final answer 57.25 does not match the gold answer 69.4. |
| 479_hard011 | official-judge | `["广东省", 23.36]` | `["江西省", 60.36]` | judge: Both parts are incorrect: predicted 广东省/23.36 vs gold 江西省/6… |

## 未完成

无：61 道全部有 `official_score.json`。

## 限制

- **样本**：完成 61/61。分类别 Acc 的分母是已完成数，题目全量完成。
- **单轮无重复**：没有多次采样，无法估计方差；
- **只算 Acc**：官方还有 EE、GPR、TPE 三项过程指标，本轮未实现；
- **工具面比官方窄**：官方 OpenClaw 容器给的是 shell + 文件；这里禁了 web 和子代理，没有 Docker 级隔离；
- **与论文表 4 不可比**：模型、工具面、判分实现都不同，本表只用于 DSH 自身的横向对照。

## 复现

```powershell
$env:ARK_PLAN_API_KEY='<key>'
python bench\tools\run_dsh.py --patch qwen.patch.yml --parallel 3 --timeout 1200 --resume `
  --judge-url "None" --judge-model deepseek/deepseek-v4.1-flash --judge-key-env ARK_PLAN_API_KEY
python bench\tools\summarize.py
python bench\tools\report_final.py
```

`--resume` 只补缺 `run.json` 的题；换模型/换 patch/换数据后必须清空 `output`、`logs`、`log`、`report`、`state` 再跑。
