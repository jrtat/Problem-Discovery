
# 一道题的运行流程

```
① run.py 选择 task_id
        ↓
② Adapter.prepare(task, workdir)   
# 清空并重建 work/，只复制允许的文件，写 TASK.md
        ↓
③ Adapter.spec(...) / make_spec(...)      
# 形成 TaskSpec：prompt、system prompt、工具、timeout
        ↓
④ run_oneshot(spec, run_dir)  （或 case9 的 SessionDriver）
   4.1 如有 bridge 工具：起 127.0.0.1 随机端口，登记工具，生成本次随机 token
   4.2 写 artifacts/patch.yml   # 模型、系统提示、开/关哪些工具、有时加入工具桥
   4.3 启动 node ... --profile headless --patch ... --json <题面>
   4.4 模型循环：思考 → 调用工具 → 看结果 → 再思考 → …… → 最终答复
   4.5 超时杀进程树 / 清容器；收 stdout 事件和持久会话日志
        ↓
⑤ Adapter.collect(...)  # 把最终文本/模型写的文件整理成该 benchmark 要的交付物
        ↓
⑥ Adapter.grade(...) / 官方 judge # 该 case 自己的判分
        ↓
⑦ result.json + artifacts/{conversation,outcome,patch}.json

```