# DataClawBench 离线 hard 子集：DSH baseline 结果

- 已完成：61 / 61 道
- 判分口径：**官方 LLM judge**（`grade_official.py` 复刻 `_build_judge_prompt`，judge 模型 deepseek/deepseek-v4.1-flash）
- 平均准确率 Acc：**0.4809**（29/61）
- 超时：0 道；走 judge 的：61 道
- 平均耗时：388 秒

## 分类别

| 类别 | 题数 | 正确 | Acc | 平均耗时 |
|---|---|---|---|---|
| comprehensive_decision | 19 | 9 | 0.474 | 280s |
| hypothesis_verification | 15 | 3 | 0.222 | 557s |
| industry_planning | 14 | 9 | 0.643 | 379s |
| risk_assessment | 13 | 8 | 0.615 | 363s |

## 逐题

| task | 类别 | 分 | 判定路径 | 步数 | 秒 | 答案 | 金标 |
|---|---|---|---|---|---|---|---|
| 007_hard001 | comprehensive_decision | 1.0 | official-judge | 0 | 201.3 | `0.92` | `0.92` |
| 008_hard002 | comprehensive_decision | 0.0 | official-judge | 0 | 397.1 | `66.67` | `0.67` |
| 009_hard003 | comprehensive_decision | 0.0 | official-judge | 0 | 570.0 | `0.2512` | `0.3187` |
| 010_hard004 | comprehensive_decision | 1.0 | official-judge | 0 | 425.7 | `23.18` | `23.18` |
| 011_hard005 | comprehensive_decision | 0.0 | official-judge | 0 | 269.1 | `58.47` | `63.74` |
| 012_hard006 | comprehensive_decision | 0.0 | official-judge | 0 | 514.8 | `28.87` | `["Collective Enterprise", 5.17]` |
| 013_hard007 | comprehensive_decision | 1.0 | official-judge | 0 | 341.0 | `0.59` | `0.59` |
| 014_hard008 | comprehensive_decision | 0.0 | official-judge | 0 | 517.3 | `5` | `4` |
| 015_hard009 | comprehensive_decision | 0.0 | official-judge | 0 | 157.2 | `2` | `9` |
| 016_hard010 | comprehensive_decision | 1.0 | official-judge | 0 | 420.3 | `0.71` | `0.71` |
| 017_hard011 | comprehensive_decision | 0.0 | official-judge | 0 | 306.7 | `4.89` | `4.9` |
| 018_hard012 | comprehensive_decision | 1.0 | official-judge | 0 | 100.7 | `4.14` | `4.14` |
| 019_hard013 | comprehensive_decision | 0.0 | official-judge | 0 | 312.8 | `166.33` | `["Large", 166.33]` |
| 020_hard014 | comprehensive_decision | 0.0 | official-judge | 0 | 190.2 | `47.16` | `47.29` |
| 021_hard015 | comprehensive_decision | 1.0 | official-judge | 0 | 112.8 | `0.07` | `0.07` |
| 022_hard016 | comprehensive_decision | 1.0 | official-judge | 0 | 121.8 | `0.1318, 0.4954, 0.3728, 10.376` | `[0.1318, 0.4954, 0.3728, 10.376]` |
| 023_hard017 | comprehensive_decision | 0.0 | official-judge | 0 | 123.3 | `15.0170` | `14.2792` |
| 024_hard018 | comprehensive_decision | 1.0 | official-judge | 0 | 133.7 | `43.33` | `"43.33"` |
| 025_hard019 | comprehensive_decision | 1.0 | official-judge | 0 | 100.5 | `38.58,14.82,708.28` | `[38.58, 14.82, 708.28]` |
| 373_hard001 | hypothesis_verification | 0.0 | official-judge | 0 | 499.2 | `["0.0396", "-0.2591", "0.30"]` | `[0.1142, -0.2132, 0.33]` |
| 374_hard002 | hypothesis_verification | 1.0 | official-judge | 0 | 295.5 | `[75.00, 66.67, 8.33]` | `[75.0, 66.67, 8.33]` |
| 375_hard003 | hypothesis_verification | 0.0 | official-judge | 0 | 834.9 | `["0.6121", "0.3690", "0.2431"]` | `[0.7531, 0.4245, 0.3285]` |
| 376_hard004 | hypothesis_verification | 0.0 | official-judge | 0 | 524.0 | `[43.37, 31.91, 11.46]` | `[43.75, 31.96, 11.79]` |
| 377_hard005 | hypothesis_verification | 0.0 | official-judge | 0 | 660.8 | `[25.00, 24.77, 0.23]` | `["29.29", "24.43", "4.87"]` |
| 378_hard006 | hypothesis_verification | 0.3333333333333333 | official-judge | 0 | 453.6 | `["0.56", "0.68", "-0.11"]` | `["0.56", "0.72", "-0.16"]` |
| 379_hard007 | hypothesis_verification | 0.0 | official-judge | 0 | 684.7 | `[-14.33, 0.20, -14.52]` | `[7.72, 0.69, 7.03]` |
| 380_hard008 | hypothesis_verification | 1.0 | official-judge | 0 | 616.7 | `[7.02, 16.33, -9.31]` | `[7.02, 16.33, -9.31]` |
| 381_hard009 | hypothesis_verification | 0.0 | official-judge | 0 | 501.6 | `[6.78, -13.57, 20.35]` | `[2.73, -5.52, 8.25]` |
| 382_hard010 | hypothesis_verification | 0.0 | official-judge | 0 | 764.4 | `[-4.04, -2.43, -1.61]` | `[-9.89, -3.28, -6.61]` |
| 383_hard011 | hypothesis_verification | 0.0 | official-judge | 0 | 622.2 | `[99.88, 42.21, 57.68]` | `[79.88, 73.71, 6.17]` |
| 384_hard012 | hypothesis_verification | 0.0 | official-judge | 0 | 415.8 | `[4.36, 11.51, -7.15]` | `[4.37, 11.59, -7.23]` |
| 385_hard013 | hypothesis_verification | 1.0 | official-judge | 0 | 477.8 | `[201.94, 168.20, 140.96, 33.74]` | `[201.94, 168.2, 140.96, 33.74]` |
| 386_hard014 | hypothesis_verification | 0.0 | official-judge | 0 | 432.1 | `[2.41, 3.10, -0.69]` | `[2.38, 3.18, -0.81]` |
| 387_hard015 | hypothesis_verification | 0.0 | official-judge | 0 | 569.1 | `[13.79, 10.29, 3.50]` | `[14.07, 9.67, 4.4]` |
| 402_hard001 | industry_planning | 1.0 | official-judge | 0 | 258.3 | `["上海市", 508.26]` | `["上海市", 508.26]` |
| 403_hard002 | industry_planning | 0.0 | official-judge | 0 | 345.9 | `["河北省", 39.60]` | `["湖南省", 25.13]` |
| 404_hard003 | industry_planning | 1.0 | official-judge | 0 | 449.2 | `["河南省", 350.45]` | `["河南省", 350.45]` |
| 405_hard004 | industry_planning | 1.0 | official-judge | 0 | 502.0 | `["北京市", 4850.79]` | `["北京市", 4850.79]` |
| 406_hard005 | industry_planning | 1.0 | official-judge | 0 | 273.9 | `[356.36, 5.85]` | `[356.36, 5.85]` |
| 407_hard006 | industry_planning | 1.0 | official-judge | 0 | 310.0 | `["湖南省", 31.15]` | `["湖南省", 31.15]` |
| 408_hard007 | industry_planning | 0.0 | official-judge | 0 | 428.7 | `["上海市", 39.14]` | `["安徽省", 3.49]` |
| 409_hard008 | industry_planning | 1.0 | official-judge | 0 | 180.1 | `["广东省", 140.38]` | `["广东省", 140.38]` |
| 410_hard009 | industry_planning | 0.0 | official-judge | 0 | 594.0 | `["浙江省", 1, 449.09]` | `["山东省", 2, 697.09]` |
| 411_hard010 | industry_planning | 0.0 | official-judge | 0 | 462.3 | `["湖南省", 311.90]` | `["山东省", 413.38]` |
| 412_hard011 | industry_planning | 1.0 | official-judge | 0 | 138.0 | `["四川省", 116.56]` | `["四川省", 116.56]` |
| 413_hard012 | industry_planning | 1.0 | official-judge | 0 | 512.7 | ````json
["北京市", 4.34]
```` | `["北京市", 4.34]` |
| 414_hard013 | industry_planning | 0.0 | official-judge | 0 | 480.3 | `[0.03, "下降0.01"]` | `[3.61, "提升1.79"]` |
| 415_hard014 | industry_planning | 1.0 | official-judge | 0 | 376.4 | `["四川省", 63.45]` | `["四川省", 63.45]` |
| 469_hard001 | risk_assessment | 1.0 | official-judge | 0 | 282.6 | `20.00` | `20.0` |
| 470_hard002 | risk_assessment | 1.0 | official-judge | 0 | 430.0 | `100.00` | `100.0` |
| 471_hard003 | risk_assessment | 1.0 | official-judge | 0 | 512.5 | `["北京市", 19.52, 9.76]` | `["北京市", 19.52, 9.76]` |
| 472_hard004 | risk_assessment | 1.0 | official-judge | 0 | 402.9 | `I've completed a full screening from bot` | `"No relevant data found"` |
| 473_hard005 | risk_assessment | 0.0 | official-judge | 0 | 347.4 | `Jiangsu Province` | `"Guangdong"` |
| 474_hard006 | risk_assessment | 1.0 | official-judge | 0 | 306.1 | `Shanghai Municipality` | `"Shanghai"` |
| 475_hard007 | risk_assessment | 1.0 | official-judge | 0 | 78.7 | `20.53` | `"20.53"` |
| 476_hard008 | risk_assessment | 0.0 | official-judge | 0 | 309.5 | `41` | `0` |
| 477_hard009 | risk_assessment | 0.0 | official-judge | 0 | 478.0 | `81.66` | `65.11` |
| 478_hard010 | risk_assessment | 0.0 | official-judge | 0 | 478.9 | `57.25` | `69.4` |
| 479_hard011 | risk_assessment | 0.0 | official-judge | 0 | 489.2 | `["广东省", 23.36]` | `["江西省", 60.36]` |
| 480_hard012 | risk_assessment | 1.0 | official-judge | 0 | 160.8 | `15.78` | `15.78` |
| 481_hard013 | risk_assessment | 1.0 | official-judge | 0 | 437.1 | `No` | `"No"` |
