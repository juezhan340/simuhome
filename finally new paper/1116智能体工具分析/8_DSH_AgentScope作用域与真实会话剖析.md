# DSH Agent Scope：源码机制与真实 Subagent 会话剖析

最后修改：2026-11-19 20:05（Asia/Shanghai）

本文回答一个具体问题：`Agent Scope` 到底是什么，它在 DSH 中负责什么，又通过哪些运行时关系影响一个真实的多 Agent 会话。分析对象为本地 DSH `master` 快照 `39163dd30f70`。

## 1. 一句话结论

`Agent Scope` 是每个在线 `ReactLoopAgent` 私有的运行时注册与生命周期边界。

```text
ReactLoopAgent
  ├─ Session：持久事件日志，跨实例恢复
  └─ Agent Scope：当前在线实例的局部上下文与注册边界
       ├─ 工具注册
       ├─ 提示词片段
       ├─ 事件监听器与 hooks
       ├─ 插件注册的 Agent 局部能力
       └─ 这些注册的销毁边界
```

它不保存对话历史，不替代 Session；也不直接决定 allow / deny、沙箱和审批。它解决的是“当前 Agent 的运行时能力注册在哪里、对其他 Agent 是否可见、何时统一清理”。

![Agent Scope 的结构与职责](assets/08_AgentScope结构.svg)

## 2. 在线 Agent 如何获得自己的 Scope

ReactLoopAgent 初始化时建立一个只属于自己的 Scope，并把 Agent 的运行时上下文挂到这个 Scope 上。源码中的构造路径在 `packages/core/agent-loop/src/agent.ts`，Scope 的通用能力在 `packages/core/scope/src/index.ts`。

```text
创建在线 ReactLoopAgent
  → 建立私有 Scope
  → 通过该 Scope 注册当前 Agent 的局部能力
  → Agent 销毁时统一释放这些注册
```

Scope 提供三个边界：

- 注册边界：通过它注册的工具、提示词片段、监听器和插件能力归当前 Agent；
- 路由边界：注册内容带有作用域身份，事件可以沿 Scope 链匹配；
- 清理边界：Scope 销毁时统一释放这些注册，避免跨 Agent 泄漏和悬挂回调。

Scope 属于在线运行实例。Session 可以恢复，但旧 Scope 不会从 Session 中重建；恢复会创建新的在线 Agent，再建立一个新 Scope。

## 3. Agent Scope 如何影响模型看到的内容

![Agent Scope 如何影响 System Prompt 与 Tool Schema](assets/08_Scope如何影响模型请求.svg)

Agent Scope 不直接写出最终 System Prompt，也不直接向模型塞入工具说明。它提供注册来源，后续组件再按职责组装请求。

```text
Agent Scope
  ├─ 提示词注册 → Prompt Assembly → System Prompt
  └─ 工具注册   → Tool Registry  → Tool Schema

Session Event Log
  → 派生 Message History

System Prompt + Message History + Tool Schema + 请求配置
  → Model Request
```

系统提示词和工具 Schema 是两条不同通道。System Prompt 进入请求的 `messages`，负责告诉模型“应该怎样使用工具”；Tool Schema 进入请求的 `tools`，定义工具名、参数类型、必填项和默认值。这里与 [6_DSH真实会话剖析_事件翻译与上下文.md](6_DSH真实会话剖析_事件翻译与上下文.md) 的结论一致。

Tool Registry 在每次 Step 准备阶段按当前 Agent 和 Scope 链重新解析工具，再叠加 allow / deny 限制。新 MCP Server 如果挂载在当前 Scope，它的工具会在下一次解析时进入当前 Agent 的 Tool Schema；其他独立 Scope 不会自动看到。挂载在全局或共同父 Scope 时，继承该 Scope 链的 Agent 才可能看到。

[7_DSH_AgentLoop逻辑架构与真实执行.md](7_DSH_AgentLoop逻辑架构与真实执行.md) 中“一个 Step 如何执行”的链路在这里进一步展开：Session 不生成工具 Schema；System Prompt 也不能代替工具 Schema；Context Assembly 把消息、工具定义和请求配置装入同一次 Model Request。

## 4. Agent Scope 管什么

### 4.1 工具与提示词的注册边界

ReactLoopAgent 每个 Step 都按当前 Agent 重新解析工具集合。Tool Registry 结合当前 Scope 链计算可见工具，再形成发给模型的工具 Schema。提示词片段使用相同的 Scope 机制注册和排序。

对使用者的直接含义是：同一个 Host 可以同时运行多个 Agent，而它们可以在自己的 Scope 中挂载不同的 MCP 工具、插件工具、提示词贡献和运行时 hook。

### 4.2 事件路由与隔离

Scope 不只是命名空间，还参与事件路由。带有父 Scope 标记的监听器可以接收子 Scope 的事件；子 Scope 不会自动接收父 Scope 的私有事件。这样 Root Agent 可以观察其运行树中的部分事件，不同 Child Agent 之间又不会共享全部内部监听器。

源码中的事件准入规则按 Scope 链匹配作用域身份：事件可以沿链向上被父级监听器观察，子级不会自动接收父级私有作用域中的全部事件。

### 4.3 生命周期清理

在线 Agent 结束时，Agent Loop 会销毁它的 Scope。清理链会注销该 Scope 拥有的工具、提示词贡献、监听器、插件注册和其他运行时资源，避免 Agent 销毁后留下悬挂回调。

Session 独立于这条路径。Agent Scope 销毁后，Session 的 Header 和 Event Log 仍然保留；恢复 Session 时会创建新的 ReactLoopAgent，并重新装配一个新的 Agent Scope。

## 5. 不要把 Agent Scope 和权限策略混为一谈

| 概念 | 作用 |
|---|---|
| Agent Scope | 当前在线 Agent 的局部注册、事件路由和清理边界 |
| Tool Registry | 汇总并解析当前可见工具 |
| Tool Restriction | 对工具集合执行 allow / deny |
| Sandbox Policy | 限制文件、进程和系统资源的操作范围 |
| Approval Policy | 决定风险操作直接执行、询问还是拒绝 |
| Session | 持久保存消息、工具结果和业务状态 |

Scope 让某个 Agent 拥有自己的工具和提示词注册，但这些工具最终是否可执行，仍由独立的权限策略检查。真实 Subagent 日志里的“权限范围在启动时固定、内部不能扩大”属于委派权限约束，与 Agent Scope 的注册隔离是两条不同机制。

## 6. 真实会话：一个 Root Agent 启动 7 个 Subagent

选用的真实父会话是：

```text
session-6314ae84-c292-49b2-aef4-bb9e76a6549b
标题：阅读中文译文七篇文档
工作目录：D:\D_coderesource\writetry
```

用户输入：

```text
D:\D_coderesource\writetry\smart_home_rules\中文译文
读一下这里头的七篇
```

![真实的 7 个 Subagent 会话](assets/08_AgentScope真实Subagent会话.svg)

父 Agent 在 Turn 1 中连续发起 7 个 `subagent` 工具调用，事件序号为 `tool/call seq 68–74`，标签分别是：

| Child Session | 子任务 |
|---|---|
| `f60009ed-b351-48ec-8515-2d5d6ec0da67` | MemAura 精读 |
| `969c6e42-ddb9-4efb-869b-65c4bc83e63f` | TSGen 精读 |
| `5af75136-8c2e-4af5-84ec-ba3c62519f05` | MultiResident 精读 |
| `5ebf97b2-da28-4352-8556-e56b644c407a` | LastAct 精读 |
| `65b89908-918e-46cb-9290-e405f9f968b3` | Room for Improvement 精读 |
| `c65a3559-9922-4ac1-93a7-4fb864b05028` | EchoLIFE 精读 |
| `f76b43e5-dd70-4d9b-b817-2bd4e136a886` | OurData 精读 |

父会话的 `subagent/catalog seq 75–87` 记录了 7 个 Child Session。每个 Child 都创建了自己的 Session 记录，并带有：

```text
parentSession = session-6314ae84-c292-49b2-aef4-bb9e76a6549b
origin = subagent
delegationDepth = 1
mode = continuable
```

这证明它们在运行时是 7 个独立 Agent，而不是 Root Agent 内部的 7 个临时函数调用。

## 7. 一个 Child Agent 的完整执行链

以 TSGen 子 Agent `969c6e42-ddb9-4efb-869b-65c4bc83e63f` 为例：

```text
seq 0    subagent/descriptor：continuable，label = Digest TSGen paper
seq 4    收到独立任务提示：全文精读 TSGen 中文译文
seq 5    turn/start
seq 18   第一次 read
seq 18–60 连续分片 read，覆盖整篇论文
seq 66   write 临时笔记文件
seq 178  send_message 给父 Agent
seq 179  tool/result：message delivered
seq 183  assistant/message：最终精读笔记
seq 185  turn/end：reason.kind = completed
```

这里有四个与 Agent Scope 有关的关键点。

第一，Child 拥有自己的 Session、Inbox、Turn 和 Step。它从独立任务提示开始，独立完成自己的上下文组装和模型请求。

第二，Child 拥有自己的 Agent Scope。虽然真实事件日志没有保存 Scope key，但源码规定每个 ReactLoopAgent 实例在构造时创建一个 Scope，因此这个 Child Session 对应的在线 Agent 必然有自己的 Scope。

第三，Child 的工具调用和临时文件注册在自己的 Agent 运行时中。`seq 66` 写出的 `_tsgen_notes_tmp.md` 位于共享工作目录，说明 Agent Scope 不隔离文件系统；文件权限仍由 Task Sandbox 管。

第四，Child 不会自动把完整 transcript 推给父 Agent。它通过 `send_message` 将结果送回父 Session；父会话后来在 `agent-message` 和 `subagent-settled` 消息中看到结果。

## 8. 另一条 Child 轨迹的交叉验证

MemAura 子 Agent `f60009ed-b351-48ec-8515-2d5d6ec0da67` 呈现相同结构：

```text
seq 4    收到 MemAura 独立任务提示
seq 18   检查文件大小和行数
seq 26   开始分段 read
seq 68   写草稿文件
seq 82–94 修订笔记内容与数字
seq 128  send_message 给父 Agent
seq 129  message delivered
seq 133  assistant/message：最终笔记
seq 135  turn/end：completed
```

两条子轨迹的 Tool 调用、Turn 编号和 Event Log 都独立产生，但最终都通过明确的消息投递回到共同父 Session。这与“每个 Child Agent 有自己的 Scope，父 Agent 通过 Agent Tree 的消息接口与它通信”的结构一致。

## 9. 真实日志能证明什么，不能证明什么

日志可以直接证明：

- 父 Agent 启动了 7 个 Child Session；
- 每个 Child 有独立 Session、Inbox、Turn 和 Step；
- Child 使用自己的任务提示和工具轨迹；
- Child 通过 `send_message` 向父 Agent 返回结果；
- 父 Agent 收到 `agent-message` 与 `subagent-settled` 事件。

日志不能直接展示：

- Agent Scope 的内部身份标识；
- 当前 Scope 中具体注册了哪些监听器对象；
- Scope 的父子绑定在内存中的最终拓扑。

这些内容属于进程内运行时状态，没有作为独立事件写入 Session。它们需要由源码构造关系推导。本文对 Scope 实例存在的判断来自源码的强制构造路径，不对日志中不存在的结构作额外猜测。

## 10. 最终心智模型

```text
Session
  持久发生过什么

Agent Scope
  当前在线 Agent 注册了哪些局部能力、接收哪些事件、何时统一清理

Tool Registry
  根据 Agent 和 Scope 计算当前可见工具

Sandbox / Approval
  决定这些工具实际能操作到什么范围、是否需要批准

Agent Tree
  定义 Root 与 Child 的委派、消息和权限关系

Job Registry
  管理可跨 Turn 的后台运行及其 owner
```

Agent Scope 的价值在于让多个在线 Agent 可以共享同一个 Host 和部分基础服务，同时保留各自的工具、提示词、事件监听器和清理边界。它使 Agent 之间的运行时隔离成为结构规则，而不是依赖调用方手工避免全局污染。
