# DSH Sandbox 真实故障时序图说明

该图对应本机真实 Session `session-352f99c3-dcdc-40b4-b49b-a7e38351e537`。Agent Scope 位于执行链上游，它让当前 Agent 能在 Tool Schema 中看到 `pwsh` 和 `skill`，但不提供 Sandbox 写权限。会话以 `workspace-write` 开始；Turn 1 Step 1 的 `pwsh` 在 Windows ACL runner 准备阶段失败，命令没有运行，也没有无隔离直通。这属于 Sandbox 基础设施故障，不是一次路径策略拒绝。Step 2 模型加载平台诊断技能，Step 4 才以 `danger-full-access` 和中文理由请求升权。`approval/asked` 与 `approval/decided: allowed-once` 只批准该次修复脚本，之后一次性授权被消费。图中右侧单独展示 `permission/preset`、`sandbox/mode` 和 `approval/policy` 的持久会话切换，用来强调该切换是另一条用户选择链，不能解释成一次性批准自动延长。最后 Step 5 的列目录和 Git 检查成功，说明会话已在新长期模式下继续。
