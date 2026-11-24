# Agent Scope 结构图说明

最后修改：2026-11-19 20:05（Asia/Shanghai）

该图展示 Agent Scope 在运行时的位置。每个在线 ReactLoopAgent 初始化时建立只属于自己的 Scope，并通过这个作用域注册当前 Agent 的局部能力。Agent Scope 是局部注册、事件路由和清理的边界；Session 是持久事件日志，独立存在。

Scope 中注册的能力进入 Tool Registry、System Prompt、事件监听器和插件系统。Scope 本身不负责工具 allow / deny、沙箱或审批；这些由独立策略层执行。在线 Agent 销毁时，Scope 统一移除该 Agent 的局部注册和监听器。恢复 Session 会重新创建在线 Agent 与 Agent Scope。
