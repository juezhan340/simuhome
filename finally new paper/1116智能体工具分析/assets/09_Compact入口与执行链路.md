# DSH Compact 入口与执行链路图说明

最后修改：2026-11-19 23:07（Asia/Shanghai）

这张图区分 DSH Compact 的四类入口：用户 `/compact`、自动 Token 压力、上下文溢出恢复和程序范围压缩。它们进入同一 `CompactionEngine`，先按需修剪过长 Tool Result，再摘要最旧平衡历史。摘要最终形成一条 checkpoint `user/message`，保留近期消息原文。模型没有可调用的 `compact_context` Tool。
