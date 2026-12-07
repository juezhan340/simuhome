# 7：可审阅与确认的命令行Demo

最后修改：2026-11-29 22:02（Asia/Shanghai）

输入为中文command，输出为实际模型生成的待确认JSON与路径，默认不执行。可选--base复用已经启动的同别名本地服务；否则在18090端口启动两槽Qwen1.7B，生成后回收。为了便于人工审阅，本入口对所有类别均先preview；正式实验中仍记录按预测类别触发的模糊确认。

```powershell
python adahome_lite_demo/demo.py --command "我想准备看电影了，帮我弄一下。"
python adahome_lite_demo/demo.py --pending "上一条输出的完整pending路径" --decision approve
```

--decision correct须同时给--correct-json动作；reject不执行且不写偏好。确认完成的提议标记consumed，不能再次消费。若生成提议后家庭状态已经改变，确认会报错，要求重新规划。当前家庭和本用户偏好分别保存到outputs/interactive_demo/current_world.json与preferences.sqlite；这些交互记录与正式评测数据库隔离。

确认阶段不调用模型，先校验再实际更新模拟家庭，之后才写入已确认偏好。memory从不作为模型能写的脚本变量暴露。完整分类、草稿、提取、检索、执行前后状态以及原始调用全部可回查。
