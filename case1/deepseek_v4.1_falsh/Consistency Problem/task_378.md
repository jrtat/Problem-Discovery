# task_378

## 问题&错误

- 问题：According to the industry sector scope defined in the video, how many companies in that sector have submitted A-share IPO declaration filings?
- 期望列：Company Count(number)｜order_sensitive=False
- 形状：gold 1×1 → pred 1×1
- gold 前 2 行：1
- pred 前 2 行：90

## 错因分析

该问题需要先从视频`video/briefing.mp4`中找到“the industry sector scope defined in the video”，

然后到`json/A股发行申报企业信息.json`这个文件中筛选出结果。

![](https://github.com/jrtat/Problem-Discovery/blob/main/case1/_presentation/task_378/_t378_key_decoy.png?raw=true)

![](https://github.com/jrtat/Problem-Discovery/blob/main/case1/_presentation/task_378/_t378_key_rule.png?raw=true)

![](https://github.com/jrtat/Problem-Discovery/blob/main/case1/_presentation/task_378/_t378_key_sector.png?raw=true)

## 结论

涉及多源异构，与一致性关系不明确，属于有复杂过程的分析。
