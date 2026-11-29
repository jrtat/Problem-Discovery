# task_103

## 问题&错误

- 问题：For the 2021 batch shown in the video, which companies announced A-share additional issuance proposals, and what were their stated purposes? Return each company's abbreviated name and corres
- 期望列：中文名称缩写(text), 增发目的(text)｜order_sensitive=True
- 形状：gold 23×2 → pred 23×2
- gold 前 2 行：兔宝宝 / 用于公司偿还银行贷款和补充流动资金 ; 亚星化学 / 用于补充流动资金
- pred 前 2 行：金信诺 / 用于信丰金信诺安泰诺高新技术有限公司年产168万平方米多层线路板(… ; 康跃科技 / 用于总部运营中心及信息化建设等

![展示](https://github.com/jrtat/Problem-Discovery/blob/main/case1/_presentation/task_103/%E5%B1%8F%E5%B9%95%E6%88%AA%E5%9B%BE%202026-11-29%20232350.png?raw=true)

## 错因分析

从`video/briefing.mp4 `中得到“the 2021 batch”中的2021指的是“预案公布日期”，

然后在`db/sub_db.sqlite`中筛选相应的行和列

![](https://github.com/jrtat/Problem-Discovery/blob/main/case1/_presentation/task_103/_t103_key_batch.png?raw=true)

![](https://github.com/jrtat/Problem-Discovery/blob/main/case1/_presentation/task_103/_t103_key_rule.png?raw=true)

![](https://github.com/jrtat/Problem-Discovery/blob/main/case1/_presentation/task_103/%E5%B1%8F%E5%B9%95%E6%88%AA%E5%9B%BE%202026-11-29%20232657.png?raw=true)

错因是没有按照顺序输出。

## 分析

题目并没有指出要按序输出。
