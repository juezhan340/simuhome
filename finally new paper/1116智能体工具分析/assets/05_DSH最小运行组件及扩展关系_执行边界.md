# DSH 最小运行组件及扩展关系执行边界图说明

最后修改：2026-11-20 18:03（Asia/Shanghai）

该图采用中心运行对象加外围关系布局，并放大了标题、组件名、正文和辅助说明字体。核心闭环以 Agent/ReactLoopAgent 为中心：Host 调用 AgentLoop Service 的 create / resume，每次调用返回一个 AgentHandle。图中用虚线明确表示返回关系：AgentHandle 1 回到 Host，Host 因此持有 Agent 的访问入口与 dispose；AgentHandle 2 沿用同一机制，因此不重复画线。

图中并列画出 AgentHandle 1 和 AgentHandle 2，表达同一个 AgentLoop Service 可管理多个在线 Agent；每个 Handle 对应各自的 Agent 与 Session，并持有 dispose。两个 Handle 之间不画连接线，避免把它们误解为彼此通信的对象。UI 客户端不直接持有宿主进程内的 Handle；用户操作经过 UI，由 Host 调用 AgentLoop Service，并通过 Host 持有的 Handle 访问在线 Agent。

Agent 绑定 Session，从 Inbox 取得输入，通过 Model 推理，在 Agent Scope 限定的 Tool Registry 中选择并执行工具，工具结果写回 Session，Todo 维护 Session 内的计划状态。核心闭环下方新增一条横切执行边界：Sandbox 不作为与 Agent、Session 同级的对象，而用于标记有真实副作用的工具执行位置。文件变更进入文件系统路径围栏，命令执行进入进程 Sandbox 与平台 runner；读取、web 和 Todo 并不都经过同一个文件写边界。可选扩展再向下排列：Goal Round Driver 在长期目标激活时启动新的 Turn；Subagent 创建 Child Agent；Workflow 编排多个 Child Agent；Job 负责后台命令或后台 Workflow 的状态、输出和停止。
