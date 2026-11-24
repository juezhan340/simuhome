# Compact 修剪摘要与 ABCDE 示例图说明

该图把 09 文档的 2.3 和 2.4 合并为一条执行链。达到 Token 压力阈值后，DSH 先运行不调用模型的 Tool Result Pruner：超过 8,192 字符的结果保留前 4,096、中间标记和后 1,024 字符，原始结果仍保存在 Session Log。修剪后重新测量，如果已经低于阈值就停止；仍然超过阈值时，才构造摘要请求。

摘要请求由当前 System Prompt、Tool Schema、被压缩旧消息和最后追加的压缩指令组成，继续复用旧前缀以利用 KV Cache。摘要模型默认是产生最新 Assistant Message 的模型，也可以显式覆盖。模型只返回摘要文本，空输出、未缩小、失败或取消都不会改写历史；成功后写入摘要事件并用一个 checkpoint `user/message` 替换旧 surface 范围。

图底部的 ABCDE 示例展示最终边界：旧消息 A、B、C 被模型生成的摘要替换，最近消息 D、E 保留原文。System Prompt 和 Tool Schema 只作为摘要请求的上下文出现，不会被删除或压缩。
