# Event Log 四类事件中英说明图

该图纵向拉长四类事件卡片，每个事件名称下直接给出中文用途。模型消息协议由 `deriveMessages()` 生成 Message History；Agent 执行事件驱动 Turn、Step、工具执行、审计和恢复；请求元数据参与 Context Assembly、工具表和缓存判断；业务状态事件由 Projection 计算为 UI、工具当前值和回放状态。四类事件都并列保存在 Event Log 中，但消费者不同。
