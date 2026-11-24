# Subagent 与 Workflow 模型交互图说明

该图先展示 Root Agent 当前 Scope 可见的委派工具，包括 subagent、subagent_fork、workflow、send_message 和 list_agents。工具是否出现取决于 preset、Scope 和 tool restriction。

直接 Subagent 调用返回启动确认后即可继续父 Turn，Child 拥有独立 Session、Scope、Inbox 和 Agent Loop；中间过程留在 Child Session，父级只收到后续消息、完成通知或最终结果。subagent_fork 使用父级已完成历史，普通 subagent 从独立任务开始。

Workflow 是脚本编排层，自身没有 Agent 身份。Root 提交脚本后，Workflow Engine 通过 agent、parallel 和 pipeline 启动并组织多个 Child Agent，最终只向 Root 返回 workflow tool/result JSON。前台 Workflow 等待完成，后台 Workflow 返回 Job id。当前 Standard/PTC/Creator preset 都挂载 workflow 工具；本机日志调用过 subagent 7 次，但没有实际调用 workflow。
