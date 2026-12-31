# task_106

## 问题&错误

- 问题：How many fund managers have a QDII management scale exceeding RMB 20 billion?
- 期望列：Fund Manager Count(number)｜order_sensitive=False
- 形状：gold 1×1 → pred 1×1
- gold 前 2 行：3
- pred 前 2 行：22

## 错因分析

数据来自于`json/mf_fmscaleanalysisn.json`中，

错误原因是把“20 billion RMB”当成了“20 亿元”。

![](https://github.com/jrtat/Problem-Discovery/blob/main/case1/_presentation/task_166/%E5%B1%8F%E5%B9%95%E6%88%AA%E5%9B%BE%202026-11-30%20003156.png?raw=true)

## 总结

纯粹是模型能力问题。
