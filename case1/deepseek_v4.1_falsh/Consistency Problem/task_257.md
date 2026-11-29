# task_259

## 问题&错误

- 问题：嗨，能展示一下哪些基金获得过奖项吗，并列一下是谁颁发的
- 期望列：Fund(text), AppraisalOrg(text)｜order_sensitive=False
- 形状：gold 17×2 → pred 17×2
- gold 前 2 行：天治中国制造2025 / 证券时报 ; 工银瑞信文体产业股票 / 证券时报
- pred 前 2 行：天治中国制造2025 / 证券时报 ; 景顺长城鼎益混合（LOF） / 中国证券报

![展示](https://github.com/jrtat/Problem-Discovery/blob/main/case1/_presentation/cdeepseek_v4.1_flash/task_257/%E5%B1%8F%E5%B9%95%E6%88%AA%E5%9B%BE%202026-11-29%20211825.png?raw=true)

## 原因分析

答案完全来自`context/doc/mf_awards.pdf`。

错误（易错）的原因在于，答案散落在pdf各处，需要根据奖项记录号链接各个文段：

![](https://github.com/jrtat/Problem-Discovery/blob/main/case1/_presentation/cdeepseek_v4.1_flash/task_257/%E5%B1%8F%E5%B9%95%E6%88%AA%E5%9B%BE%202026-11-29%20213257.png?raw=true)

![](https://github.com/jrtat/Problem-Discovery/blob/main/case1/_presentation/cdeepseek_v4.1_flash/task_257/%E5%B1%8F%E5%B9%95%E6%88%AA%E5%9B%BE%202026-11-29%20213317.png?raw=true)
