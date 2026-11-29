# Task_259

## 问题&错误

- 问题：这批基金净值表现记录里，各基金简称对应的设立以来回报率分别是多少？
- 期望列：SecuAbbr(text), RRSinceStart(number/percentage_points)｜order_sensitive=False
- 形状：gold 12962×2 → pred 12962×2
- gold 前 2 行：国都多策略 / 89.2512 ; 国都量化 / -21.070000000000004
- pred 前 2 行：国都多策略混合 / 89.2512 ; 国都量化精选混合 / -21.070000000000004

![展示](https://github.com/jrtat/Problem-Discovery/blob/main/case1/_presentation/cdeepseek_v4.1_flash/task_259/%E5%B1%8F%E5%B9%95%E6%88%AA%E5%9B%BE%202026-11-29%20215251.png?raw=true)

## 错因分析

答案只来自于`csv/mf_netvalueperformancehis.csv`。

错误原因在于，题目要求“基金简称”，模型保留的是“中文名简称”，但二者实际的含义相当接近，并且没有提示这个这个“中文名”指的是什么的中文名：

![](https://github.com/jrtat/Problem-Discovery/blob/main/case1/_presentation/cdeepseek_v4.1_flash/task_259/%E5%B1%8F%E5%B9%95%E6%88%AA%E5%9B%BE%202026-11-29%20215312.png?raw=true)
