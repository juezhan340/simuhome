# Goal、Subagent、Workflow 与 Job 分层图说明

该图展示四类对象的职责。Goal 位于 Turn 外层，保存长期目标、阶段和 Round 预算；Goal Round Driver 在 Root Agent 空闲时排入 goal-round 用户消息，从而开启新的 Turn。ReactLoopAgent 仍负责 Turn 内的 Step 和工具执行。Subagent 启动独立 Agent Loop、Session 和 Scope；Workflow 是编排多个 Subagent 的脚本，自身不是 Agent；Job 管理后台运行、输出、状态、取消和完成通知，不理解 Goal 或计划语义。
