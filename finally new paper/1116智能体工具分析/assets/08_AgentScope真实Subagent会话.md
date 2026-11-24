# Agent Scope 真实 Subagent 会话图说明

最后修改：2026-11-19 20:05（Asia/Shanghai）

该图使用本地真实会话 `session-6314ae84-c292-49b2-aef4-bb9e76a6549b`。父 Agent 在一次用户请求中通过 7 个 `subagent` 工具调用启动 7 个论文精读子 Agent，分别处理 MemAura、TSGen、MultiResident、LastAct、Room for Improvement、EchoLIFE 和 OurData。

7 个 Child Session 都记录 `parentSession`、`origin: subagent` 和 `delegationDepth: 1`。每个 Child 拥有自己的 Agent Scope、Inbox、Turn、Step 与 Session 日志；父 Agent 不会自动读取 Child 的完整 transcript。代表性 TSGen 子 Agent 在 `seq 4` 收到任务提示，在 `seq 18–60` 连续调用 read 分片读完论文，在 `seq 66` 写入临时笔记，在 `seq 178` 调用 `send_message` 返回父 Agent，并在 `seq 185` 以 `{ kind: 'completed' }` 结束 Turn。
