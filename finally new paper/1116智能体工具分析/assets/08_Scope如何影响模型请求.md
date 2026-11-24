# Agent Scope 如何影响模型请求图说明

最后修改：2026-11-19 20:05（Asia/Shanghai）

该图展示 Agent Scope 影响模型可见内容的完整链路。Agent Scope 中的提示词注册先经过 Prompt Assembly 形成当前 Step 的 System Prompt；工具注册经过 Tool Registry 与 allow / deny 限制，形成 Tool Definitions 和 Tool Schema。Session Event Log 单独派生 Message History。

最终 Model Request 包含两条不同通道：System Prompt 和 Message History 进入 `messages`；Tool Schema 数组进入 `tools`；provider、model 和 reasoning effort 进入请求配置。系统提示词可以描述工具使用规则，真正的机器调用合同来自 Tool Schema。

如果新的 MCP Server 挂载在当前 Agent Scope 中，它的工具注册会在下一次 Step 解析时进入 Tool Registry，并改变当前 Agent 后续请求的 Tool Schema。其他独立 Scope 不会看到这组工具；挂载在全局或共同父 Scope 时，继承该 Scope 链的 Agent 可以看到它。
