<img width="2559" height="979" alt="image" src="https://github.com/user-attachments/assets/95dcb18f-41a4-4b57-ba4e-f44e9e7510fc" /># 一致性问题

## task_196

### 问题&错误

- 问题：Among funds with a recorded initial subscription minimum, which funds have the lowest required amount? Return all ties.
- 期望列：证券简称(text)｜order_sensitive=False
- 形状：gold 47×1 → pred 47×1
- gold 前 2 行：泰达效率 ; 大成恒生中小A
- pred 前 2 行：泰达宏利效率优选混合型证券投资基金(LOF) ; 大成恒生综合中小型股指数证券投资基金(QDII-LOF)A类

![展示]([https://github.com/jrtat/Problem-Discovery/blob/main/case1/_presentation/%E5%B1%8F%E5%B9%95%E6%88%AA%E5%9B%BE%202026-11-29%20194412.png?raw=true](https://github.com/jrtat/Problem-Discovery/blob/main/case1/_presentation/cdeepseek_v4.1_flash/task_196/%E5%B1%8F%E5%B9%95%E6%88%AA%E5%9B%BE%202026-11-29%20194412.png?raw=true))

### 原因分析

这道题的答案来自 `sql/` 子文件夹中的表（名为 `公募基金概况`）：

![](https://github.com/jrtat/Problem-Discovery/blob/main/case1/_presentation/cdeepseek_v4.1_flash/task_196/%E5%B1%8F%E5%B9%95%E6%88%AA%E5%9B%BE%202026-11-29%20202529.png?raw=true)

![](https://github.com/jrtat/Problem-Discovery/blob/main/case1/_presentation/cdeepseek_v4.1_flash/task_196/%E5%B1%8F%E5%B9%95%E6%88%AA%E5%9B%BE%202026-11-29%20202556.png?raw=true)

他的难点在于，题目要求列的是“funds”，但标准答案给的是“证券简称”（证券的翻译为security）。

顺带一提，`csv/`子文件夹中的文件`公募基金行业投资.csv`有干扰项，基金代码和基金简称列存在串行，且无法与sql中的实体完全对应：

![](https://github.com/jrtat/Problem-Discovery/blob/main/case1/_presentation/cdeepseek_v4.1_flash/task_196/%E5%B1%8F%E5%B9%95%E6%88%AA%E5%9B%BE%202026-11-29%20204503.png?raw=true)

![](https://github.com/jrtat/Problem-Discovery/blob/main/case1/_presentation/cdeepseek_v4.1_flash/task_196/%E5%B1%8F%E5%B9%95%E6%88%AA%E5%9B%BE%202026-11-29%20205214.png?raw=true)




