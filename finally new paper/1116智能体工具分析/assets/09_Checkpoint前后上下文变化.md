# Checkpoint 前后上下文变化图说明

该图只描述上下文处理的主过程。压缩前，Session 当前可见历史是 `System + A+B+C+D+E`，上下文组装后模型也看到全部消息。压缩发生时，系统选择 A+B+C，摘要模型生成 S，并用 Checkpoint S 接替这三条旧消息；原始日志仍保留 A+B+C。

压缩后，当前可见历史变为 `System + Checkpoint-S + D + E`，上下文组装后模型只看到 `System + S + D + E`。后续新增 F 时，模型请求变为 `System + S + D + E + F`。图中不展开内部字段，只保留“之前、压缩中、之后”的组件关系。
