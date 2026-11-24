# React Agent Loop 单步数据流图说明

该图把任务阶段和单步执行分开。任务包含读取、修改、测试和最终回答四个阶段；每个阶段通过一个或多个 Step 完成。每个 Step 中，React Agent Loop 用虚线触发上下文组装，Session 向 Context Assembly 提供历史，Context Assembly 再把完整 Model Request 发送给模型。模型返回工具调用或最终回答；工具调用由运行器交给工具执行，结果写回 Session。需要继续时重新触发下一 Step，最终回答写入 Session 后结束 Turn。
