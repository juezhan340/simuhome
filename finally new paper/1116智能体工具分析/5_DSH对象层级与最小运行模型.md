# DSH 最小运行模型：对象、Loop 与 Session

最后修改：2026-11-20 18:03（Asia/Shanghai）

分析对象为本地 DSH `master` 快照 `39163dd30f70`。本文围绕最小运行闭环说明 Agent Loop 如何消费输入、形成模型请求、执行工具并写回 Session，再说明 Projection、Goal、Subagent、Workflow 和 Job 分别接在哪一层。源码细节只保留理解控制关系所必需的字段。

## 1. 最小运行闭环

Agent 是执行身份，Agent Loop 是驱动该 Agent 的控制流。一次 Turn 可以包含多个 Step；一个 Step 是一次模型请求加上该请求可能产生的工具执行。Step 得到 `completed` 或 `max-tokens` 后仍会检查 next-step；确认没有待处理 Step，才进入 Turn 停止判断。

![最小运行闭环](assets/05_最小运行闭环.svg)

最小时序图展示的路径是：用户消息进入 Inbox，Agent Loop 认领输入并把消息写入 Session；下一次组装上下文时，系统提示词、对话历史和当前工具表共同形成 Model Request。模型返回 tool-call 后，权限检查和工具执行结果写回 Session，下一 Step 再读取这些结果；模型返回普通回答时，本地循环生成 Step 控制结果，再结合 Inbox 判断是否结束 Turn。

```text
Host / UI
  └─ 创建 Session，持有当前 Agent 的执行句柄

Agent
  ├─ Session：持久事件日志与恢复依据
  ├─ Inbox：next-turn / next-step 待处理输入
  ├─ Model：当前 provider / model / effort
  ├─ Agent Scope：当前 Agent 可见的工具、提示词与监听器
  └─ Agent Loop：认领输入、组装请求、执行工具、写回 Session、决定继续或停止
```

Tool、Goal、Todo、Subagent 和 Workflow 都不替代 Loop。它们分别在工具执行、外层续行、计划状态和委派编排位置接入。

## 2. 从 Inbox 到 Step：一次请求如何推进

用户输入“读取 `config.yaml`，告诉我设置了哪些模型”时，最小 Demo 不创建 Goal、Todo、Subagent、Workflow 或 Job，只使用 Root Agent 及其普通工具。下面的图直接展示这个具体请求如何执行两次 Step Loop。

![读取 config.yaml 的两次 Step 循环](assets/05_读取config_yaml双层循环.svg)

第一次 Step 先由模型生成 `read(config.yaml)`，工具结果写回 Session 后得到 `null`，因此同一个 Turn 继续第二次 Step。第二次 Step 重新组装上下文时已经包含 `tool/result`，模型据此输出答案并得到 `{ kind: 'completed' }`；没有 next-step 时才退出 Step Loop。

这张图只保留最小对象关系：Inbox 决定下一批可处理输入，Session 提供持久事件和模型上下文来源，Tool Registry 提供当前可见工具，Model 决定是否调用工具或输出回答。Turn/Step 的完整控制分支、next-step、事件类型和上下文组装细节统一放在 [7_DSH_AgentLoop逻辑架构与真实执行.md](7_DSH_AgentLoop逻辑架构与真实执行.md) 中说明。

## 3. 最小运行组件及扩展关系

![DSH 最小运行组件及扩展关系](assets/05_DSH最小运行组件及扩展关系_执行边界.svg)

对象总览图把组件分成两层。核心闭环中，Host/UI 通过 `AgentLoop Service` 创建或恢复 Agent；在线 Agent 绑定一个持久 Session，并从 Inbox 取得输入、通过 Model 推理、在 Agent Scope 限定的 Tool Registry 中执行工具，Todo 则作为 Session 内的计划状态维护。核心闭环与外围扩展之间增加了一条横切执行边界：Sandbox 作为约束层出现在有真实副作用的工具执行处，不作为独立运行对象与 Agent、Session 或 Loop 并列。文件变更进入文件系统 Sandbox，命令执行进入进程 Sandbox 和平台 runner；读取、网络搜索与 Todo 不经过同一个文件写边界。外围扩展中，Goal Round Driver 在长期目标激活时启动新 Turn；Subagent 创建独立 Child Agent 和 Child Session；Workflow 编排多个 Child Agent；Job 承载后台命令或后台 Workflow。

源码中的 `Agent` 是一个专门存在的公开接口，最小身份字段为 `SessionId`；在线运行阶段会扩展出 Inbox、Model、Scope、Session 和消息投递等能力。`ReactLoopAgent` 实现这个 `Agent` 接口，是单个 Session 的实际执行器。AgentLoop` 是实现 Agent 工厂和运行服务的对象，负责把持久 Session 变成在线 `ReactLoopAgent`，发布 `AgentHandle`，并在停止或销毁时回收这组资源。

```text
AgentLoop Service
  创建 / 恢复 / 登记 / 销毁
        ↓
Agent：公开在线句柄，身份绑定 Session
        ↓ 具体实现
ReactLoopAgent：单 Session 的 Turn / Step 执行器
```

AgentHandle 是所有权能力：创建方持有销毁权，普通查询只能读取 Agent，不能随意拆除它。一个 Session 当前只有一个在线 Agent，但恢复会形成新的在线实例。

权限检查发生在工具调用执行前，不在模型产生 Tool Call 文本时。模型可以“请求”调用某工具，最终能否执行由当前 Agent Scope、工具 restriction、沙箱和审批策略共同决定。

| 权限层 | 控制对象 | 作用 |
|---|---|---|
| Agent Scope | 当前 Agent | 决定哪些工具、提示词和事件对当前 Agent 可见 |
| Tool Restriction | 继承的全局工具 | allow / deny 取交集，不能遮蔽 Agent scope 自己注册的能力 |
| Sandbox Policy | Session / 执行调用 | 限制文件与进程作用域，例如 read-only、workspace-write、danger-full-access |
| Approval Policy | Session / 调用 | 决定风险操作是直接执行、询问还是拒绝 |
| Goal Authority | Root Agent | 创建、编辑、暂停和恢复 Goal 需要直接人类输入 |
| Tree Authority | Subagent Tree | 消息、中断和任务归属按同一棵树检查 |

Subagent 的权限范围在启动时固定，无法从内部扩大；需要审批的操作默认拒绝，并把限制报告给父 Agent 或用户。Root Agent 的“高”体现在调度权，仍然不能绕过 Host 的沙箱、审批和 Agent Scope。

顶层 Session 的 Agent 是 Root Agent。使用 subagent 控制工具时，模型看到的根名称是 `lead`；子 Agent 名称是从根开始的路径，例如 `reviewer/checker`。

```text
Root Agent: lead
  ├─ reviewer
  │    └─ reviewer/checker
  └─ tester
```

每个成员都有自己的 Agent Loop，但整棵树的运行时根只有一个。Root 拥有容量池、树级资源归属和整树清理；Subagent Manager 负责创建、消息接纳、冷恢复、结果结算与释放。通信要求发送者和目标属于同一棵树，名称解析本身不授予权限；中断要求祖先权限。

## 4. Session 如何形成模型上下文与业务状态

![Session 的四类事件如何进入模型请求](assets/05_Session四类事件到模型请求.svg)

`Session` 是一份追加式事件日志，也是恢复、fork 和模型消息历史的共同事实源。模型不会直接读取整份日志，而是经过三条不同通道：

```text
Session Event Log
  ├─ 消息事件 → deriveMessages() → Message History
  ├─ 请求元数据 → 工具 Schema + provider / model / request config
  └─ 业务状态事件 → 各领域 Projection → 当前 Todo / Goal / Job / Workflow 状态
```

消息历史与请求元数据进入 `Context Assembly`，共同形成一次 `Model Request`。`Projection（状态投影）`按业务域分别分发：Inbox Projection 供 Agent Loop 判断输入，Goal Projection 供 Goal 工具、Goal Round Driver 和 UI 读取，Todo Projection 供 UI 与回放使用，Workflow 和 Job Projection 供各自工具与管理器读取。业务状态不会直接进入模型；只有变成新的 `tool/result`、`system/message` 或 `user/message` 后，才能重新进入 Message History。

Step 控制结果与 Projection 是两条独立链路。`null / completed / max-tokens` 由本地 React Agent Loop 根据模型响应、工具批次和 Provider 完成原因生成，Projection 不计算它们。`concluded` 也只属于本地工具批次，不从 Todo、Goal 或其他业务投影中推导。某个工具可以读取 Projection 后决定是否结束 Turn，但最终仍要由本地工具执行结果携带结束标记。

## 5. 外层扩展：Goal、Subagent、Workflow 与 Job

Goal 和 Turn 外层循环的关系如下：

![Goal 与 Turn 外层循环](assets/05_Goal与Turn外层循环.svg)

Goal 不执行工具，也不直接调用 Workflow 或 Todo。它保存长期完成目标、phase、Round 预算和 activation。Goal Round Driver 读取这些状态，在满足条件时向 Root Agent 注入新的 Goal Round，从而启动一个新的 Turn。

```text
Goal
  → Goal Round Driver
  → Root Agent Turn
  → Agent Loop / Steps / Tools
  → Root Agent 判断是否达标
  → update_goal(complete / blocked / pause)
```

Goal 完成需要 Root Agent 根据实际验收结果显式更新。Todo 全部为 `completed` 不会自动完成 Goal；Workflow 成功不会自动完成 Goal；后台 Job 完成也不会自动完成 Goal。

![Subagent、Workflow 与 Job 扩展](assets/05_多Agent_Workflow与Job竖版.svg)

普通 Subagent 是一个独立的 Child Session 和 Child Agent，因此拥有自己的 Agent Loop、Inbox、Model、Scope 和 Todo。它不共享父 Agent 的对话历史；`subagent_fork` 则用父历史作为子 Session 种子。

Workflow 是 Root Agent 发起的一次临时编排运行。脚本通过 `agent()` 启动多个 Subagent，通过 `parallel()` 或 `pipeline()` 控制数据流，最终返回 JSON。Workflow 只管理本次运行创建的 Child Agents；它不能修改 Root Goal，也不会自动更新 Root Todo。

```text
Root Agent Loop
  ├─ subagent → Child Agent Loop
  └─ workflow → WorkflowRun
                    ├─ Child Agent Loop A
                    ├─ Child Agent Loop B
                    └─ Child Agent Loop C
```

Job 是后台旁路运行容器，可以包装后台命令或后台 Workflow。它管理运行状态、输出和停止，不拥有业务目标或计划语义。Job 可以跨 Turn 继续运行；当前 Turn 结束后仍受 Job Registry 管理。完成时默认向忙碌 Agent 的下一 Step 注入，或唤醒空闲 Agent 开启新的 Turn。它仍受所属 Agent / Session 的生命周期约束，Agent Scope 销毁或 Session 被归档时会取消其拥有的 Job。

## 6. 生命周期与总模型

| 对象 | 生命周期 | 所有者 | 是否持久 |
|---|---|---|---|
| Session | 创建、恢复、结束 | Session Store / Host | 是 |
| Agent | 在线运行，停止后移除 | AgentHandle 持有者 | Agent 实例不持久 |
| Inbox | 跟随 Agent | Agent | 输入事实写入 Session |
| Todo | 跟随 Agent Session | 单个 Agent | 是 |
| Goal | 跨 Turn，直到 clear 或替换 | Root Session | 是 |
| Subagent Activation | 单次委派运行 | Subagent Manager / Workflow | Session 与目录事实可持久 |
| WorkflowRun | 单次工具调用 | 调用者 | 运行状态不持久 |
| Job | 后台运行期 | Host Job Registry | 运行记录可观察 |
| Team Task | Team mode 期间及历史 | Root Session / Team service | 是 |

```text
Agent
  Loop 的运行时身份

Agent Loop
  一次 Turn 内认领输入、调用模型、执行工具、写回 Session 的控制流

Session
  Loop 的持久历史和上下文真源

Goal Round Driver
  在 Turn 外决定是否为长期 Goal 开启下一轮

Subagent
  启动另一条独立 Agent Loop

Workflow
  编排多条 Subagent Loop

Job
  承载后台运行的独立生命周期
```

DSH 的主要构建方式可以概括为：以一个最小 Agent Loop 为核心，向外增加 Session 持久化、Agent Scope 权限、工具执行、Goal 续行、Subagent 多实例和 Workflow 编排。模型消息通过 `deriveMessages()` 与请求元数据组装；业务状态通过 Projection 分域维护；Step 是否继续则由本地 React Agent Loop 的控制结果和 Inbox 状态共同决定。所有高层对象最终都通过 Root Agent 或它启动的 Child Agent，落到具体的 Agent Loop 和工具调用上。
