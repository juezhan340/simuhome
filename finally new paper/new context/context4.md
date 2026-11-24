# context4：DSH 与端侧 Agent Harness 研究记录

最后修改：2026-11-20 22:10（Asia/Shanghai）

本文件接续 `context1.md`、`context2.md`、`context3.md`，记录 2026-11-16 至 11-20 对 DSH、端侧 Agent 框架、Agent Loop、模型上下文、Sandbox 与 Goal 外层续行机制的研究。DSH 分析对象为 `D:\D_coderesource\simuhome\agent projects\dsh`，快照 `master@39163dd30f70`；后续又调研并下载了 19 个端侧和通用 Agent 仓库。整个过程没有修改 DSH 源码和本机会话日志。

```text
工作目录      D:\D_coderesource\simuhome
本轮跨度      2026-11-16 ~ 2026-11-20
主输出目录    finally new paper\1116智能体工具分析
              finally new paper\1119端侧智能体分析
源码目录      on device harness projects
当前状态      1116 已完成 1~12 号文档和 34 张 SVG
              1119 已完成 1~2 号文档及 smolagents 配图
              19 个 GitHub 仓库已按源码型稀疏检出保存
```

## 1. 五天研究的最终结果

| 日期 | 研究重点 | 主要结果 |
|---|---|---|
| 11 月 16 日 | 工具、Workflow、对象关系 | 完成 read 工具、Workflow、24 工具清单、工具管理层级和 Agent 对象关系 |
| 11 月 17 日 | Event Log、上下文、Projection | 理清消息历史、状态投影、Context Assembly 和 Model Request 的区别 |
| 11 月 18 日 | Agent Loop、Turn/Step、真实轨迹 | 区分 AgentLoop 与 React Agent Loop，补嵌套循环、Step 返回值、真实 Turn 59/60 |
| 11 月 19 日 | Agent Scope、请求缓存、端侧框架、仓库筛选 | 完成 Agent Scope、请求组装与缓存边界、端侧手机/Jetson 调研、19 仓库分类和 smolagents 专题 |
| 11 月 20 日 | Sandbox、Goal 外层续行、Subagent/Workflow/Job | 完成 Sandbox 真实执行与权限边界、Goal 单槽状态机与 Round Driver、多 Agent 与后台 Job 的关系和图示 |

## 2. 最终掌握的核心知识

### 2.1 两个运行层级

```text
AgentLoop
  全局运行服务与 Agent 工厂
  跟随应用运行时
  创建、恢复、登记和销毁会话运行器

React Agent Loop
  每个在线 Session 的实际循环
  源码对象为 ReactLoopAgent
  负责 Inbox、Turn、Step、模型请求和工具执行
```

进程退出后在线运行器消失，Session 仍然持久；恢复 Session 会创建新的运行器。

### 2.2 Inbox、Session、Projection

```text
Inbox
  next-turn：当前 Turn 结束后处理
  next-step：当前 Turn 的下一 Step 处理

Session
  追加式事件日志
  保存已经发生过什么
  是 Message History 和 Projection 的共同真源

Projection
  把事件折叠成当前状态
  Inbox → Agent Loop
  Goal → Goal Driver / Goal 工具 / UI
  Todo → UI / 回放
```

Projection 不直接进入模型。业务状态需要变成 `tool/result`、`system/message` 或 `user/message`，才能回到消息历史。

### 2.3 上下文从哪来

```text
Event Log
  → deriveMessages()
  → Message History
  → Context Assembly
       + 系统提示词
       + 当前工具 Schema
       + 模型和请求配置
  → Model Request
```

模型不直接读取 Event Log。`deriveMessages()` 按消息协议和投影规则生成消息，不做内容摘要。

### 2.4 Event Log 的事件分类

| 类型 | 代表事件 | 用途 |
|---|---|---|
| 消息协议 | `system/message`、`user/message`、`assistant/message`、`tool/result` | 进入 Message History |
| Agent 执行 | `turn/start`、`step/start`、`tool/call` | 驱动运行、恢复和审计 |
| 请求元数据 | `request/header`、`request/context` | 提供模型配置和工具 Schema |
| 业务状态 | `todo/write`、`goal/change`、`agent/inbox/spliced`、`workflow/*`、`job/*` | 进入 Projection、UI 或领域工具 |

`tool/call` 不直接成为模型消息；模型产生的 tool-call 位于 assistant 内容块中，执行结果由 `tool/result` 返回。

### 2.5 Todo 的性质

```text
状态：pending、in_progress、completed
更新：每次提交完整列表
任务 ID：没有
执行：不负责实际执行
Projection：todo/write 取最新列表，turn/start 清为 null
```

Todo 是 Agent 的可编辑计划快照，不是严格状态机。

### 2.6 Step 如何结束

源码层返回只有三种：

```text
null
  工具批次 result.concluded === false
  当前 Turn 继续下一 Step

{ kind: 'completed' }
  模型没有 tool-call
  或工具批次 result.concluded === true

{ kind: 'max-tokens' }
  模型输出触达上限
```

`completed` 和 `max-tokens` 后仍会检查 next-step 与 Turn 停止钩子。存在追加输入时，可以继续下一 Step；否则结束 Turn。Turn 结束后，有 next-turn 则开启新 Turn，否则回到 idle。

`step/end` 只保存 `{ turn, step }`，不直接保存 Step 返回值；`turn/end.reason.kind` 记录 `completed` 或 `max-tokens`。`result.concluded` 是工具批次内部布尔值，不是 `tool/result` 字段。

### 2.7 assistant 输出分类

当前 DeepSeek 会话实际出现三类：

| 类型 | 源码含义 | 界面展示 | 后续上下文 |
|---|---|---|---|
| `text` | 用户可见回答 | 直接显示 | 进入消息历史 |
| `reasoning` | 思考内容 | 默认折叠，可展开 | 同模型续跑时可回传 |
| `tool-call` | 模型请求调用工具 | 工具卡片或工具行 | 作为结构化调用进入历史 |

DSH 通用 `ContentBlock` 还支持 `image`、`file`、`tool-addition`、`tool-removal`，并允许插件扩展。`file` 属于 user content，`tool-addition` / `tool-removal` 属于 developer 工具更新。`tool/result` 是独立工具结果事件，不属于 assistant 内容块。

### 2.8 Workflow 与外层能力

Workflow 主要通过 `agent()` 编排 Subagent，通过 `pipeline()` / `parallel()` 控制数据流。phase 是展示标签，不构成调度屏障；WorkflowRun 不跨 Turn 持久。

Goal、Subagent、Workflow、Job 都位于核心循环外层。核心循环保持：

```text
Inbox → Turn → Step → Context Assembly → Model → Tools → Session
```

### 2.9 Agent Scope 的作用

Agent Scope 不是 Session，也不是权限沙箱。它是每个在线 Agent 的局部注册与生命周期边界，用来登记当前 Agent 的工具、系统提示词片段、事件监听器和插件能力。在线 Agent 销毁时，Scope 中登记的资源和监听器一起释放；Session 仍作为持久事件历史保留。

```text
Session
  保存已经发生过什么

Agent Scope
  管当前在线 Agent 能看到什么、注册什么、监听什么
  随 Agent 创建和销毁

权限策略
  独立决定某个动作是否允许或需要审批
```

恢复 Session 时会创建新的在线 Agent 和新的 Scope，旧 Scope 不进入持久事件日志。

### 2.10 模型请求与缓存边界

模型可见内容可以分成四部分：

```text
System Prompt
Message History
Tool Schema
Request Config
```

Event Log 派生 Message History；请求元数据提供 Tool Schema 和模型配置。缓存真正关心的是稳定 Token 前缀，JSON 字段排列顺序不能直接等同于模型内部 Token 顺序。工具定义或系统提示词发生变化时，应从变化位置之后重新计算缓存，因此可延迟加载的工具应尽量通过消息历史追加发现和激活信息，而不是重写稳定前缀。

### 2.11 端侧 Agent 的层级与候选项目

调研后明确区分了四层：

```text
模型执行层
  LiteRT-LM / ML Kit / Apple Foundation Models / Llamatik

Agent 运行层
  smolagents / OpenAI Agents SDK / PydanticAI / LangGraph / Android Agent Runtime

环境工具层
  MobileAgent / mobilerun / OpenGUI / edge-agents / ROSA / RAI

应用产品层
  PhoneClaw / Roubao / DSHBox / OmniBot
```

“能加载模型”“有 Function Calling”“有完整 Agent Loop”和“能做手机产品”是四个不同问题。DSH 对应完整 Harness；LiteRT-LM 主要对应模型执行；MobileAgent 和 mobilerun 主要解决手机 GUI 观察与动作；edge-agents 更接近设备节点和 Workflow-first 边缘运行。

最终下载的 19 个仓库按六类划分：

```text
A. 最小 Agent 内核与通用编排
B. 端侧 Agent Runtime / SDK
C. GUI-use Agent
D. 手机 Agent 产品与系统集成
E. Jetson、IoT 与机器人
F. 本地语音与家庭设备
```

### 2.12 smolagents 的核心机制

smolagents 用一个 `MultiStepAgent` 主循环承载所有运行，`ToolCallingAgent` 和 `CodeAgent` 只替换动作协议。核心循环为：

```text
Memory → Messages
  → Model
  → Tool Call / Code Action
  → 参数校验与执行
  → Observation / Error
  → 写回 ActionStep
  → final_answer 或下一 Step
```

它的 `AgentMemory` 是线性 Step 记录，包含模型输入、模型输出、Tool Call、Observation、Error、Token 和耗时，更接近单次运行轨迹和消息素材，不是持久 Event Log，也不是长期语义记忆。只有显式调用 `final_answer` 才成功结束；达到 `max_steps` 后会记录错误并额外请求一次兜底回答。

smolagents 没有内建 Policy、审批、设备状态回读、持久恢复和通用上下文压缩。它适合作为最小 Agent Loop 和实验 Baseline，不足以直接承载手机端智能家居 Harness。

WSL2 实测中，纯核心 venv 约 90 MiB，已安装 `smolagents` 包约 1.3 MiB，导入框架后 RSS 约 57 MiB，连续 100 次 `run(reset=False)` 后约 65 MiB。模型权重没有包含在内。宿主必须自己反复调用 `run()` 形成多轮会话：`reset=False` 保留历史，`reset=True` 创建独立新任务；没有 Inbox、运行中输入排队和内部 Turn 调度。

### 2.13 与当前科研任务的对应关系

我们的主线是手机端小语言模型在有限计算、内存和响应时间预算内，可靠完成智能家居即时控制，并验证从仿真环境到 Home Assistant 的迁移。典型任务只需要少量状态查询、设备动作、条件判断、确认和状态回读，不需要多 Agent、GUI 点击或长期自主。

最适合借鉴的组合是：

```text
smolagents
  最小循环、ActionStep、显式 final_answer、错误回 Observation

Android Agent Runtime
  端侧 Session、Policy、确认、工具、恢复和上下文管理组件清单

PhoneClaw
  小模型路由、参数修复、上下文预算和危险动作确认

Llamatik
  手机本地模型、设备工具、权限与审计

edge-agents
  确定性节点、静态能力白名单和模型节点边界
```

当前研究不应照搬完整通用 Harness。更合适的目标是一个紧凑、可验证、面向 Home Assistant 的端侧工具调用运行时。

### 2.14 Sandbox 的边界

DSH 当前 Sandbox 约束的是文件写入效果，不是完整网络或读侧隔离。`read-only`、`workspace-write` 和 `danger-full-access` 由 Session 策略逐调用解析；命令走进程 Sandbox Provider，文件变更走路径围栏，升权通过一次性 Approval。

关键区分：

```text
Sandbox 拒绝
  隔离成功，文件操作被阻止

runner 准备失败
  隔离环境没有建立，命令根本没有运行

工作区内修改
  真实落盘；Sandbox 不自动回滚
```

Agent Scope 决定工具是否可见，Sandbox 决定工具执行时能影响什么。网络、读取隔离和回滚语义都需要额外机制。

### 2.15 Goal 与外层续行

每个 Session 最多一条 current Goal，没有并行 Goal 或子 Goal。Goal 持久保存 objective、phase、Round 进度、revision 和 blocker；armed / disarmed 只属于当前进程。

```text
active + armed
  → Goal Round Driver 可在 Agent idle 时排入下一 Round

active + disarmed
  → Goal 未完成，但自动续行被安全锁停用
```

Driver 每次只预留下一 Round，不预测总轮数。它向 Inbox 的 `next-turn` 排入带 goal 来源的普通 `user/message`；模型在 Turn 内根据证据调用 `get_goal` / `update_goal`，Driver 在 Turn 结束后只机械读取 phase、activation、预算和 revision。模型只在文本中声称完成但未更新 Goal，Goal 仍可保持 active。

### 2.16 Subagent、Workflow 与 Job

```text
Subagent
  独立 Session、Scope、Inbox 和 Agent Loop
  父级只收启动确认、后续消息或完成结果

Workflow
  JavaScript 编排脚本
  自身不是 Agent，负责组织多个 Subagent 并返回 JSON

Job
  后台运行、输出、状态、取消和完成通知的容器
```

当前 Standard、PTC、Creator preset 都挂载 `subagent`、`subagent_fork`、`workflow` 和 Job 控制工具。本机真实日志有 7 次 Subagent 调用、大量 Job 控制调用，没有 Workflow 实际调用；这只说明模型当前更常使用直接 Subagent，不能据此判断 Workflow 已弃用。

Job 有两条结果回流路径：

```text
Pull
  job_output / job_list / job_kill
  → tool/result → 当前或下一 Step

Push
  Job settled
  → tool-jobs 来源的 user/message 通知
  → 所有者忙时注入下一步，空闲时唤醒新 Turn
```

### 2.17 最小 Agent Loop 覆盖检查

截至 12 号文档，最小闭环的概念组件已经基本齐全：

| 组件 | 已覆盖位置 |
|---|---|
| Host / UI / AgentHandle | 05 |
| AgentLoop 与 React Agent Loop | 05、07 |
| Session Event Log 与消息派生 | 05、06、09 |
| Inbox、Turn、Step | 05、07 |
| Agent Scope 与 Tool Registry | 04、08 |
| Context Assembly、Model Request、System Prompt | 06、07、09 |
| Tool Pipeline 与工具结果 | 01、03、04、06、07 |
| Projection 与业务状态 | 05、06 |
| Compact、Surface 与 Checkpoint | 09 |
| Sandbox 与 Approval | 11 |
| Goal 与 Goal Round Driver | 12 |
| Subagent、Workflow、Job | 05、08、12 |

因此“从输入进入 Inbox，到模型请求、工具执行、结果写回、Projection、下一 Step、下一 Turn，再扩展到 Goal/Subagent/Workflow/Job”的主干已经完整。仍属于实现横向主题而非核心闭环空白的内容包括：Provider Adapter 的逐协议细节、完整工具并发调度、全量错误/取消优先级组合、Web UI 展示细节，以及分布式或跨进程 Job 后端。

## 3. 每份文档最终保存了什么

| 文件 | 最终沉淀的知识 |
|---|---|
| `1_DSH_read工具从源码到模型上下文.md` | read 的参数、执行、结果写回和上下文回注 |
| `2_DSH_workflow用途与执行流程.md` | Workflow 与 Subagent、pipeline、parallel、phase 的关系 |
| `3_DSH_24个基础工具中文清单.md` | 24 个基础工具的中文用途和分类 |
| `4_DSH工具管理层级.md` | 工具可见性、Agent Scope、Restriction、执行器与审批层 |
| `5_DSH对象层级与最小运行模型.md` | Session、Inbox、Turn、Step、Goal、Subagent、Workflow 与 Job |
| `6_DSH真实会话剖析_事件翻译与上下文.md` | 真实 Event Log 翻译、Todo 事件、消息历史和上下文组装 |
| `7_DSH_AgentLoop逻辑架构与真实执行.md` | AgentLoop/React Agent Loop、嵌套循环、Step 返回值、真实 Turn 59/60 和 assistant 输出 |
| `8_DSH_AgentScope作用域与真实会话剖析.md` | Agent Scope 的局部注册、生命周期边界、工具/提示词/事件能力及真实 Subagent 会话 |
| `9_DSH模型请求组装与缓存边界.md` | 模型请求组成、System/Message/Tool 顺序、前缀缓存和工具动态加载 |
| `10_端侧Agent框架调研_手机与Jetson.md` | 端侧 Agent 四层结构、19 个候选仓库、手机/Jetson/语音方向对比和学习路线 |
| `11_DSH_Sandbox机制与真实执行.md` | Sandbox 概念、文件效果模式、进程与路径强制、Approval、真实 Windows ACL 故障链 |
| `12_Goal_Subagent_Workflow_Job关系.md` | Goal 单槽状态机、Round Driver、Subagent/Workflow 工具交互、Job Pull/Push 和综合关系 |
| `finally new paper\1119端侧智能体分析\1_十九个仓库分类与侧重点.md` | 六类仓库分类、全部 19 仓库的侧重、Star、三梯队参考价值排序 |
| `finally new paper\1119端侧智能体分析\2_smolagents重点分析.md` | smolagents 对象关系、Agent Loop、Memory、两种动作协议、停止机制与本课题取舍 |
| `on device harness projects\README.md` | 19 个仓库的本地目录、提交快照、源码型稀疏检出和空间索引 |

当前配图覆盖：

```text
05：Agent Loop 时序、对象关系、Goal、Inbox/Turn/Step、多 Agent、Session 四类事件
06：Event Log 四类事件、四类数据组装成 Model Request
07：核心组件与工具、Turn/Step 嵌套循环、单步数据流、Step 返回值三种分支
08：Agent Scope 结构、Scope 影响模型请求、真实 Subagent 会话
09：模型请求组成、前缀缓存命中与失效、DSH 缓存友好更新
11：Sandbox 概念、DSH 实现与执行分叉、真实故障与批准、Checkpoint 上下文示例
12：Goal 单槽状态及 Disarmed、单轮 Goal Round、多轮 Goal、Subagent/Workflow 工具流、Job Pull/Push
1119/02：smolagents 对象关系、单步循环
```

同时修改了根目录 `AGENTS.md`，加入文档修改时间规则。

## 4. 真实会话验证

本机会话 `352f99c3-dcdc-40b4-b49b-a7e38351e537` 中有两个连续的短 Turn：

```text
Turn 59：查询 DeepSeek-V4 发布时间
  Step 1：web_fetch 官方页面，Step 返回 null
  Step 2：读取 tool/result，回答 2026-04-24，Step 返回 completed

Turn 60：单独提供四张图片
  Step 1：present 交付四张图片，Step 返回 null
  Step 2：读取 tool/result，输出图片路径，Step 返回 completed
```

两个 Turn 都实际执行了 2 个 Step。Step 2 能看到工具结果，是因为结果已经写入 Session；`step/end` 不保存 Step 返回值，Step 1 的 `null` 由后续仍出现下一 Step 推断，Step 2 的 `completed` 与 `turn/end.reason.kind` 一致。

Todo 示例来自 Session `a0cfb04d-9b49-4592-a097-4f730188d05e`，验证了三次 `todo/write`、Todo Projection 更新和新 Turn 清除当前视图。

## 5. 本阶段形成的偏好

| 方面 | 当前偏好 |
|---|---|
| 科研主线 | 继续围绕手机端小模型、智能家居即时控制、统一可执行语义和 Home Assistant 迁移，不把研究扩成通用 Agent 平台 |
| 系统复杂度 | 当前任务较短，只保留少量设备工具、短 Session、权限确认、执行回读和一次修复机会；多 Agent、GUI 自动化、长期自主只作外围比较 |
| 项目选择 | 先判断项目属于模型执行、Agent Harness、环境工具还是产品应用；优先参考与真实端侧闭环最接近的项目，不按 Star 或功能数量直接排序 |
| 源码分析 | 要忠于源码中的对象、状态和控制关系，但避免堆叠类名、函数名和实现细节；重点是能否抽象成可复用组件 |
| 文档表达 | 默认中文，按数字前缀命名；比较关系优先用表格，流程、层级和状态用图或代码框表示；避免大量半句话短行把文档拉得零碎 |
| 图表风格 | 采用 06、07、08 文档的白底、小箭头、低饱和边框和横向有序布局；图内信息要足够，箭头不能喧宾夺主 |
| 证据口径 | 明确区分源码事实、官方文档、GitHub 快照、推断和仍待验证内容；时间敏感数据注明采集日期 |
| 迭代方式 | 探索性问题先讨论清楚，只有明确要求写文档时再修改文件；修改文档和图表资源后更新“最后修改”时间 |
| 预览与验证 | 文档或 SVG 预览缓存不刷新时，优先更换资源文件名完成缓存隔离；当前机器已出现浏览器/DWM 提交内存崩溃，不默认使用 Edge/Chrome 无头截图验证 |

## 6. 后续可继续研究

```text
Tool Batch concluded 的具体工具来源
DSH Web UI 对 reasoning、text、tool-call 的折叠规则
Provider Adapter 的流式协议与错误恢复细节
工具并发调度与批次失败策略
跨进程或分布式 Job 后端
真实 MCP Server 挂载与不同 Agent Scope 的工具可见性实验

Android Agent Runtime 的最小端侧 Harness 实现
PhoneClaw 的小模型路由、工具修复和危险动作确认
Llamatik 的手机本地模型与平台工具接入
smolagents ToolCallingAgent 作为智能家居控制 Baseline
若干 Home Assistant 工具、状态回读和端到端手机时延评测
```
