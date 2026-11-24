# Agent Loop 核心组件与工具图说明

该图展示 `AgentLoop` 与 React Agent Loop 的分层关系。`AgentLoop` 是全局运行服务，负责创建、恢复和销毁每个会话的 React Agent Loop。React Agent Loop 的输入队列就是 Inbox，它随后经过上下文组装、模型交互和工具执行，并与持久 Session 进行历史读取和结果写回。核心循环右侧列出内层工具示例，包括文件读写、文件搜索、命令执行、网络检索、网页抓取、用户交互和 Todo 等工具。工具执行结果写回 Session，Projection 再从 Session 事件计算当前状态。图的下半部说明 Inbox、Session、Projection 的职责边界。Goal、Subagent、Workflow、Job 属于核心循环外的扩展能力。
