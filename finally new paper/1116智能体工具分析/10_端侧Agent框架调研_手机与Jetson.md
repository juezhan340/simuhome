# 端侧 Agent 框架调研：手机、Jetson 与本地设备

最后修改：2026-11-19 21:44（Asia/Shanghai）

本文调研适合学习“端侧 Agent 如何运行”的开源项目和平台。判断重点包括 Agent Loop、工具调用、会话与记忆、环境观察、动作执行、失败恢复和权限边界。模型能否实际装进某台手机或 Jetson，只作为后续工程问题，不列入本轮核心筛选。GitHub Star 与最近提交时间采集于 2026-11-19，只作为生态和维护活跃度信号，不代表代码质量。

## 1. 先给结论

没有一个项目能同时替代 DSH、手机 GUI Agent、Jetson 设备 Agent 和本地语音助手。较合理的学习组合是：

```text
最小 Agent Loop
  smolagents

真实端侧 Agent Harness
  Android Agent Runtime

小模型在手机上的取舍
  PhoneClaw

手机 GUI 观察、规划、动作与恢复
  MobileAgent + mobilerun + OpenGUI

Jetson / IoT / 机器人
  edge-agents + ROSA + RAI

原生手机模型与系统工具
  Apple Foundation Models + Android ADK/Gemini Nano + LiteRT-LM
```

如果只选三个源码精读，优先顺序是 `smolagents → Android Agent Runtime → PhoneClaw`。前两个分别回答“通用 Agent Loop 最小是什么样”和“完整端侧运行时需要补哪些组件”，PhoneClaw 则展示 2B 级端侧模型为什么不能照搬云端 ReAct 循环。

如果研究的核心是手机自动操作，再增加 `MobileAgent` 和 `mobilerun`。如果研究目标是 Jetson、机器人和设备控制，则转向 `edge-agents`、`ROSA` 和 `RAI`，通用聊天 Agent 框架只能作为内核参考。

## 2. 端侧 Agent 必须分成四层看

“能在端侧跑模型”不等于“有端侧 Agent”。“有 Function Calling”也不等于“有完整 Agent Loop”。学习时先分清四层，能避免把推理库、Agent 内核和应用界面混成一类。

![端侧 Agent 的四层结构](assets/10_端侧Agent四层结构.svg)

| 层级 | 解决的问题 | 代表项目或平台 |
|---|---|---|
| 模型执行层 | 如何在本机加载模型、流式生成、约束输出、调用函数 | LiteRT-LM、ML Kit、Apple Foundation Models、Llamatik、llama.cpp |
| Agent 运行层 | 如何维护会话、组装上下文、循环调用模型、执行工具、恢复任务 | smolagents、OpenAI Agents SDK、PydanticAI、LangGraph、Android Agent Runtime |
| 环境工具层 | 如何观察屏幕、操作手机、读取 GPIO、调用 ROS2、控制家电 | MobileAgent、mobilerun、OpenGUI、edge-agents、ROSA、RAI |
| 应用产品层 | 如何把 Agent 做成用户可用、可安装、可授权、可恢复的产品 | PhoneClaw、Roubao、DSHBox、OmniBot、OpenGUI |

项目可以跨层。比如 PhoneClaw 包含手机模型、Skill、工具链和产品界面；Android Agent Runtime 主要跨越运行层与环境工具层；DSHBox 主要做应用层适配，Agent Loop 来自 DSH。调研时应先确定自己究竟想学哪一层。

## 3. 候选总表

下表把最值得看的项目放在一起。Star 是页面显示值，最近提交来自对默认分支的浅克隆。

| 项目 | Star | 最近提交 | 主要定位 | 最值得学的部分 | 主要限制 |
|---|---:|---|---|---|---|
| [huggingface/smolagents](https://github.com/huggingface/smolagents) | 30.4k | 2026-11-18 | 极简通用 Agent 内核 | Agent Loop、工具抽象、步骤记忆、Code Agent | 不是手机或设备执行框架 |
| [openai/openai-agents-python](https://github.com/openai/openai-agents-python) | 30.8k | 2026-11-18 | 多 Agent 与 Handoff | Runner、Session、Guardrail、Tracing、Agent as Tool | 完整运行时偏重，端侧适配需自行补 |
| [pydantic/pydantic-ai](https://github.com/pydantic/pydantic-ai) | 21.3k | 2026-11-19 | 强类型 Agent SDK | 结构化输出、工具、上下文压缩、长任务能力 | Python 生态，偏服务端 |
| [langchain-ai/langgraph](https://github.com/langchain-ai/langgraph) | 45.2k | 2026-11-19 | 有状态工作流运行时 | Checkpoint、人机中断、持久状态、图式控制流 | 较抽象，理解成本高于阅读一个最小循环 |
| [NoHarry/android-agent-runtime](https://github.com/NoHarry/android-agent-runtime) | 14 | 2026-11-15 | Android/JVM 内嵌 Agent Harness | Agent Loop、事件日志、VFS、MCP、Skills、Subagents、Policy | 项目年轻、生态小 |
| [kellyvv/PhoneClaw](https://github.com/kellyvv/PhoneClaw) | 1.3k | 2026-08-06 | iOS 本地手机 Agent | 小模型多路路由、Skill、工具链、上下文预算、确认与恢复 | iOS 专用，代码量不小 |
| [droidrun/mobilerun](https://github.com/droidrun/mobilerun) | 10.1k | 2026-11-04 | Android/iOS GUI Agent | Manager/Executor 分层、截图与无障碍树、工具注册、轨迹记录 | 依赖设备连接与模型服务 |
| [X-PLUG/MobileAgent](https://github.com/X-PLUG/MobileAgent) | 9.4k | 2026-11-03 | 研究型 GUI Agent 家族 | Planner、Operator、Reflection、Memory、长任务评测 | 以研究与模型配套为主，接口不统一 |
| [Core-Mate/OpenGUI](https://github.com/Core-Mate/OpenGUI) | 1.8k | 2026-11-16 | Android GUI Agent 产品框架 | 无障碍执行、截图感知、LangGraph 后端、Todo/Executor 子图 | 后端与 Android 客户端较完整，不适合作为极简入口 |
| [Turbo1123/roubao](https://github.com/Turbo1123/roubao) | 2.4k | 2026-11-09 | iPhone 原生 GUI Agent | 任务检查点、恢复、用户提问、PDF 产物、跨应用流程 | iOS 26+、首次配置依赖 Mac，模型推理可走云端 API |
| [omnimind-ai/OmniBot](https://github.com/omnimind-ai/OmniBot) | 2.2k | 2026-11-18 | Android 随身 Agent 产品 | 设备工具、Skills、MCP、终端、记忆、定时 Subagent | 产品功能多，源码阅读面较大 |
| [llamatik/Llamatik](https://github.com/llamatik/Llamatik) | 222 | 2026-11-16 | Kotlin Multiplatform 端侧 AI SDK | 本地推理、Agent DSL、Memory、权限与确认、审计 | 生态仍小，跨平台能力需逐平台验证 |
| [ForestHubAI/edge-agents](https://github.com/ForestHubAI/edge-agents) | 109 | 2026-08-24 | Linux Edge Agent Runtime | Workflow-first、GPIO/UART/MQTT、离线、能力白名单 | 不是以开放 ReAct 工具循环为中心 |
| [nasa-jpl/rosa](https://github.com/nasa-jpl/rosa) | 1.7k | 2026-11-18 | ROS1/ROS2 自然语言 Agent | ROS 工具设计、系统查询、诊断与操作 | 基于 LangChain Executor，整体较传统 |
| [RobotecAI/rai](https://github.com/RobotecAI/rai) | 620 | 2026-11-11 | ROS2 Physical AI 框架 | 多 Agent、感知、语音、ROS2 Connector、评测 | 系统重，依赖机器人软件栈 |
| [OpenVoiceOS/ovos-core](https://github.com/OpenVoiceOS/ovos-core) | 302 | 2026-11-02 | 本地语音助手平台 | 消息总线、Intent Pipeline、Skill 生命周期 | 主要不是 LLM Agent Loop |
| [tinyagent-cc/tiny_agent](https://github.com/tinyagent-cc/tiny_agent) | 2 | 2026-08-23 | C++20 嵌入式 Agent 内核 | DeepAgent、MCP、中间件、上下文预算、Jetson 实测 | Star 与社区很小，只适合架构阅读 |

`Android Agent Runtime` 只有 14 Star，但它的组件边界和源码结构反而最接近“从零理解一个完整端侧 Harness”。这正是 Star 不能单独作为技术判断依据的典型例子。

## 4. 通用 Agent 内核：学习 Loop 的最佳入口

### 4.1 smolagents：最适合先读的最小闭环

smolagents 的 `agents.py` 约 1,625 行，`tools.py` 约 1,206 行，`memory.py` 约 260 行。相对大型框架，它把 Agent 的主干收敛得很清楚：

```text
Task
  → System Prompt
  → Memory Steps
  → Model
  → Tool Call / Python Code
  → Observation
  → 写回 Memory
  → 下一 Step
  → Final Answer
```

它最值得学的是三种对象之间的关系。工具是带 Schema、参数校验和调用入口的可执行对象；记忆按 Task、Planning、Action、Final 等步骤保存；Agent 负责给出系统提示词、限制最大步数、选择工具并持续迭代。`CodeAgent` 还展示了另一种动作协议：模型不是逐个生成 JSON Tool Call，而是生成一段代码来组合工具调用。

这份实现适合回答“Agent 的最小内核到底是什么”。读完后可以自己画出 `Prompt + Memory + Tool Registry + Step Loop + Stop Condition` 五件套，再迁移到手机或 Jetson 环境。

### 4.2 OpenAI Agents SDK：学习多 Agent 和边界条件

OpenAI Agents SDK 的项目对象包括 Agent、Runner、Session、Tool、Handoff、Guardrail 和 Tracing。`run.py` 已接近 2,772 行，不适合作为第一份循环源码，但很适合第二阶段研究完整运行时需要的横切能力：

```text
Agent 定义
  → Runner 运行
  → Session 保存历史
  → Tool / MCP 执行
  → Handoff 转交其他 Agent
  → Guardrail 检查输入输出
  → Trace 记录全过程
```

它把“Agent 之间如何委派”做成一等能力。对于论文里的多 Agent 设计，阅读它比直接看 AutoGen 更容易先建立边界。

### 4.3 PydanticAI：学习强类型与长任务能力

PydanticAI 将工具参数、结构化输出和运行上下文强类型化，并在 Harness 层提供 planning、subagents、context compaction、persistence 等能力。它的价值不在“更容易跑手机”，而在研究端侧小模型输出不稳定时，如何用 Schema、校验、重试和类型约束减少解析失败。

端侧模型常见的问题是参数截断、格式漂移和工具选择错误。PydanticAI 的工具 Schema、输出校验和依赖注入方式，可以直接为自定义端侧 Harness 提供设计参考。

### 4.4 LangGraph：学习持久状态和工作流边界

LangGraph 把 Agent 看成图上的状态机，重点提供 checkpoint、恢复、人机中断和长任务状态。它适合回答“应用崩溃、网络断开或用户等待确认后，任务怎么接着跑”。

OpenGUI 的服务器端实际使用了 LangGraph，把 Supervisor、Todo、Executor 子图和 Summarizer 组织为图。说明 GUI Agent 在进入产品阶段后，单纯一个 `while` 循环往往不够，状态持久化和可恢复路由会成为必需层。

## 5. 手机端 Agent：最值得看的三类实现

### 5.1 Android Agent Runtime：最完整的端侧 Harness 样例

这个项目把 Agent Loop 直接嵌入 Android App 或 JVM 进程。README 明确给出的组件包括：

```text
Agent Loop
Sandboxed Workspace
Tools / MCP / Skills
Subagents
Hooks / Policy / Approval
Append-only Session Event Log
Context Compaction
Android Accessibility Device Control
```

源码中的 `NativeToolLoop.kt` 约 933 行，`NativeRoundRunner.kt` 约 950 行。循环不是简单“调用模型后执行工具”，还处理预算、重试、重复工具调用提醒、失败熔断、用户 steering、待确认工具、上下文压缩和持久恢复。Policy Engine 对某个工具调用返回 Allow、Deny 或 RequireConfirmation，动作在真正执行前经过策略层。

它最适合回答一个核心问题：DSH 这类 Harness 拆到端侧后，最小集合会从五件套增长到哪些组件。建议重点阅读四个方向：

| 方向 | 要回答的问题 |
|---|---|
| Loop | 一次模型调用后为什么继续，什么时候完成 |
| Session/Event Log | 哪些运行状态要持久化，重启后如何恢复 |
| Tool/Policy | 工具如何注册，危险动作如何确认或拒绝 |
| Context | 长会话怎样压缩，旧工具调用怎样保留证据 |

它的短板是社区非常小。源码值得学，但不能据此判断生产成熟度。

### 5.2 PhoneClaw：小模型在端侧的真实取舍

PhoneClaw 是理解“为什么端侧 Agent 不能照搬云端 ReAct”的好材料。其架构决策文档明确写明，端侧每次 LLM 调用需要数秒，小模型难以稳定自主链式调用多个工具，因此保留多路分流：

```text
输入
  ├─ Light：普通聊天，不注入 Skill
  ├─ Preflight：规则可完成的快捷路径，不调用 LLM
  ├─ Planner：拆解任务、选择 Skill
  ├─ Agent：真正进行工具调用
  └─ VLM：图像与视觉任务
```

工具链仍保留循环和最大轮数，但会增加 Skill 路由、旁路效果确认、工具参数修正、结果规范化和上下文预算。`ToolChain.swift` 约 3,002 行，说明产品化后的可靠性逻辑远多于“模型生成一个 Tool Call”。

PhoneClaw 的重要启发是：小模型的优势不在开放工具数量，而在把问题拆成少数可验证分支。规则、模板、路由和本地确认并非落后做法，它们是把 2B/4B 模型压进真实设备的必要设计。

### 5.3 mobilerun：手机 GUI Agent 的工程结构最清楚

mobilerun 是 Android 与 iOS 真机 GUI Agent 框架，提供截图与 UI 树、点击、滑动、输入、多步任务和轨迹记录。代码中同时存在几种运行模式：

| 模式 | 结构 | 适合研究 |
|---|---|---|
| FastAgent | ReAct 式模型与工具循环 | 最小手机工具循环 |
| Manager + Executor | Manager 规划，Executor 执行原子动作 | 规划与动作解耦 |
| DroidAgent | LlamaIndex Workflow 组织感知、模型、工具和结束 | 完整工程编排 |

`DroidAgent` 约 1,244 行，Manager 约 493 行，Executor 约 250 行。关键数据流是：

```text
截图 / UI 树
  → 统一 UI State
  → Manager 规划
  → Executor 选择工具
  → 设备动作
  → 新截图 / 新 UI 树
  → 结果写回历史
  → 下一 Step
```

这套项目适合学习手机环境观察、坐标空间、工具注册、失败重试和轨迹保存。它与 Android Agent Runtime 的区别是：后者更像通用 Harness，mobilerun 更像专门的 Phone-use Agent。

### 5.4 MobileAgent：研究型 GUI Agent 的完整谱系

MobileAgent 包含 v1、v2、E、v3、v3.5、UI-S1、GUI-Critic 等多条研究线。最新 v3.5 将 GUI-Owl 1.5 模型与 Planner、Executor、Verifier、Notetaker 等角色结合，覆盖 Android、桌面和浏览器。

早期 Mobile-Agent-E 的对象结构很直观：Manager 负责总体状态和任务完成判断，Operator 负责选择与执行原子动作，Reflection、Memory、Notetaker 负责错误处理和信息积累。它适合学习多 Agent 分工，但项目内不同版本的接口和依赖差异较大，应固定一个子目录阅读。

如果目标是论文，而不是直接做产品，MobileAgent 的价值高于 OpenGUI 或 Roubao。它把 GUI 感知、规划、反思、记忆和长任务评测都做成了可引用的工作。

### 5.5 OpenGUI：产品化 Android GUI Agent 的参考

OpenGUI 由 Android 无障碍客户端、后端 LangGraph Agent 和宿主插件组成。后端图结构为：

```text
Supervisor
  → 读取 / 更新 Todo
  → Executor 子图
      → Sense：截图并感知当前界面
      → VLM：决定动作
      → Parse：解析动作
      → Execute：通过 WebSocket 发送给手机执行
      → Post Execute：判断是否继续
  → 未完成则回到 Supervisor
  → 全部完成则 Summarizer
```

它提供 Todo、working memory、task memory、Skill、暂停恢复和用户接管。Android 端使用 Accessibility Service 完成点击、滑动、输入、打开应用和截屏。

学习 OpenGUI 时不要从几万个 Android 文件开始。优先看 `server/apps/backend/src/modules/graph-agent`、`MobileAgentGraph`、`sense`、`execute-action` 与 Android 的 accessibility action 目录，就能看到“观察—决策—动作—再观察”的完整链路。

### 5.6 Roubao：iOS 手机 Agent 的恢复与产物链

Roubao 2.0 在 iPhone 本机运行 Agent Loop，通过本机回环通道操作页面，支持截图、点击、长按、滑动、文本输入、任务续聊、检查点、继续任务和 PDF 报告。模型推理仍可走用户配置的 API，因此它是“端侧编排”，不是“纯离线模型”。

它最值得学的不是某个特定工具，而是长任务产品设计：

```text
任务
  → 页面观察
  → Manager / Executor / Reflector / Notetaker
  → 动作与页面结果
  → 检查点
  → 用户提问或授权
  → 继续任务
  → 文件与 PDF 产物
```

Android 旧版代码中的 Manager、Executor、ActionReflector、Notetaker 和 ConversationMemory 比较适合初读；iOS 2.0 更适合研究真实系统权限、恢复和原生产物。

### 5.7 OmniBot、Llamatik 与 DSHBox 的不同位置

OmniBot 是功能较完整的 Android 随身 Agent，包含设备工具、Skills、MCP、终端、本地工作区、长短记忆与定时 Subagent。它适合研究“手机 Agent 如何连接个人数据”，但产品层代码多，不如 Android Agent Runtime 适合作为 Harness 入口。

Llamatik 是 Kotlin Multiplatform 端侧 AI SDK，覆盖 Android、iOS、Desktop、JVM、WASM，并把本地 LLM、STT、RAG 和 Agent Framework 放在同一套 Kotlin API 中。它提供 Memory、Workflow、9 个平台工具，以及 `permission → confirmation → action → audit` 的执行链。若目标是做 Android/iOS 共用端侧 SDK，这比通用 Python 框架更贴近。

DSHBox 本身不实现新的 Agent Loop，而是把 DeepSeek Harness 运行层装进 Android，并提供手机操控、浏览器、文件、终端和权限审批。它特别值得研究三点：DSH 如何被移动端封装、40 项手机能力如何分级授权、浏览器与手机原生应用如何作为两类工具入口。建议把它当部署与权限案例，不要把它当新的 Agent 内核。

## 6. Jetson、IoT 与机器人 Agent

### 6.1 edge-agents：Workflow-first 的端侧 Agent

edge-agents 的核心设计不是“一个大模型持有很多工具自由循环”，而是“工作流图是程序，Agent 只是图中的一个节点”。其中：

```text
Trigger / Sensor
  → 确定性节点
  → Agent 节点：只在需要语言理解时调用模型
  → 分支选择
  → GPIO / UART / MQTT / ML 推理节点
  → 写回 Scope / Memory
```

Agent 的工具就是连到它输入端的节点，构建后冻结。它没有环境自动发现，也没有任意 Shell。这个限制同时构成安全和可解释性：部署前即可列出它能够读取哪些引脚、调用哪些传感器、写哪些设备。

`llmproxy/agent/runner.go` 约 207 行，`engine/node/agent.go` 约 348 行，核心并不庞大。真正支撑设备能力的是 GPIO、UART、ADC、MQTT、相机和 ML 节点。它非常适合研究 Jetson/Pi 上“确定性工作流 + 少量模型判断”的架构，但不适合拿来学习开放工具数量很多的长任务 Chat Agent。

### 6.2 ROSA：ROS 查询、诊断与操作工具集

ROSA 基于 LangChain Agent Executor，提供 ROS2 Node、Topic、Service、Parameter、日志、系统状态等工具。比如：

```text
ros2_node_list
ros2_topic_list
ros2_topic_echo
ros2_service_call
ros2_param_get / set
ros2_doctor
```

它的 Agent Loop 本身不是创新点，最有价值的是 ROS 工具边界、名称校验、实体查询和诊断能力。Jetson 上接 ROS2 时，这类工具表比直接给 Shell 更可控，也更容易让模型理解机器人当前状态。

### 6.3 RAI：完整的 Physical AI Agent 工程

RAI 面向 ROS2 机器人，把多 Agent、场景、工具、语音、视觉、感知、仿真、日志汇总和评测放在同一框架。它不只是一个 Agent Loop，而是一套机器人应用开发栈。

学习 RAI 应优先看 Connectors、Tools、Runners、ROS2 消息与多模态输入，不必一开始读全部 Demo。它适合回答“机器人 Agent 如何把感知结果转换成有约束的动作”，也适合研究语音交互和仿真评测。

### 6.4 tiny_agent：微内核阅读样例

tiny_agent 只有 2 Star，不能视为成熟产品，但它的结构很值得读：header-only C++20、ReAct DeepAgent、Subagent as Tool、中间件、MCP、上下文预算，并给出 Raspberry Pi 5 与 Jetson Orin Nano 的实测。它把 Agent 层的资源占用压得很小，适合研究“模型运行器之外的 Agent 内核到底需要多少代码”。

它更适合作为架构样例，不建议在未评估维护与安全性前直接作为生产依赖。

### 6.5 NeMo Agent Toolkit 的状态

NVIDIA NeMo Agent Toolkit 有 2.7k Star，但 README 已明确写明该仓库从 2026 年 10 月起弃用，年底 EOL，并建议迁移到 NeMo Relay、Helix 与 Fabric。当前不建议把它作为新学习路线的主项目，只适合看 NVIDIA 如何做 Agent Profiling、Evaluation、MCP/A2A 和运行时优化。

## 7. 本地语音与智能家居

OpenVoiceOS 的核心是 MessageBus、Intent Pipeline、Skill Manager、Audio、GUI 和 PHAL。它不一定使用 LLM Agent Loop，但非常适合学习本地设备上的长期运行、事件路由、技能安装卸载和语音管线。

Home Assistant 有 92.4k Star，是本地智能家居状态、设备实体与控制边界的成熟实现。它不是通用 LLM Agent 框架，却很适合作为端侧家庭 Agent 的环境层：

```text
用户目标
  → Agent 理解
  → Home Assistant Entity / Service 工具
  → 设备状态变化
  → 状态事件回写
  → Agent 校验或继续
```

如果后续研究是家庭 Agent，工具 Schema 可以参考 Home Assistant 的实体与服务模型；权限和长期运行可以参考 OVOS；不要用它们替代 Agent Loop 本身。

## 8. 原生手机端能力

手机厂商和操作系统提供的能力越来越接近 Agent Harness，但仍需区分具体边界。

| 平台 | 已提供能力 | 不等于什么 |
|---|---|---|
| Apple Foundation Models | 端侧或 Private Cloud Compute 模型、Session、Transcript、Guided Generation、Tool Calling | 不是通用 Android GUI 或 Jetson 设备 Agent |
| Android ADK for Android | Kotlin Agent API、Runner、Session、Tool、Gemini Nano 端侧推理、云端与端侧 Subagent 混合 | 不等于自动获得所有 App 操作能力 |
| Gemini Nano + ML Kit GenAI | 无网生成、摘要、改写、多模态等端侧能力 | 不等于完整开放 Agent Loop |
| AppFunctions | 把 Android App 能力登记为系统可调用工具，是移动端的 MCP 类机制 | 目前仍是 Experimental Preview |
| LiteRT-LM | 跨 Android、iOS、Web、桌面和 IoT 的端侧 LLM 执行、函数调用、约束解码、RAG | 不是完整的应用级 Agent Runtime |
| MediaPipe / ML Kit | 视觉、音频、文本、检索等感知任务 | 不是 Agent 编排器 |

Apple 的 Foundation Models 已经明确支持工具调用，并提供三种工具调用模式 `allowed / required / disallowed`，工具可并行调用，Session 还维护 Transcript 与上下文窗口。Android ADK 则明确提供 Runner、Session 和 Tool，并支持 Gemini Nano 与云端模型混用。两者都说明端侧 Agent 正在被平台内置，但具体“能操作什么”仍由平台权限、AppFunctions 或自定义设备工具决定。

Google AI Edge 的 LiteRT-LM 更接近模型执行层。它包含跨平台 LLM、GPU/NPU 加速、多模态、Function Calling 和 RAG，适合作为端侧模型底座，不应直接称为完整 Agent 框架。

## 9. 项目选择图

![端侧 Agent 项目选择图](assets/10_端侧Agent项目选择图.svg)

可以把选择逻辑压缩成四句话：

```text
先学 Agent Loop：
  smolagents

要做真实手机 Harness：
  Android Agent Runtime

要研究 GUI 观察与动作：
  MobileAgent / mobilerun / OpenGUI

要做 Jetson、IoT、机器人：
  edge-agents / ROSA / RAI
```

产品项目则按目标平台补充：

| 目标 | 首选产品案例 | 学习重点 |
|---|---|---|
| iOS 纯手机任务循环 | PhoneClaw、Roubao | 小模型分流、权限确认、检查点与恢复 |
| Android 完整随身 Agent | OmniBot、DSHBox | 设备工具、Skills、MCP、根/Shizuku/无障碍边界 |
| Android GUI Agent 产品 | OpenGUI、mobilerun | 截图与无障碍、WebSocket 执行、长任务状态 |
| Kotlin 跨平台端侧 SDK | Llamatik | 本地推理、Agent DSL、Memory、权限与审计 |
| Jetson 硬件设备 | edge-agents | 固定工作流、设备节点、离线与能力白名单 |
| ROS2 机器人 | ROSA、RAI | ROS 工具、诊断、感知、动作和安全边界 |

## 10. 建议的精读顺序

第一遍只读 Agent 内核，目标是把 `Session → Context → Model → Tool → Observation → Next Step` 画出来。smolagents 的源码量最低，适合完成这一遍。

第二遍读完整端侧 Harness。Android Agent Runtime 把事件日志、VFS、权限、压缩、回滚、待确认动作和 Subagent 放进同一个运行时，可以对照 DSH 的组件逐项分析哪些是端侧必需、哪些可以后置。

第三遍读小模型取舍。PhoneClaw 会让一个现实问题变得清楚：当模型只有 2B/4B，且每次推理需要数秒时，路由、规则、Skill、参数修正和确认机制并不是“多余工程”，而是 Agent 能否稳定工作的主体。

第四遍读环境执行。做手机，看 MobileAgent、mobilerun、OpenGUI；做 Jetson 和机器人，看 edge-agents、ROSA、RAI。此时应重点看观察数据结构、动作接口、失败恢复和设备状态校验，不必再纠结 Agent Loop 的通用写法。

第五遍再看平台能力。Apple Foundation Models、Android ADK、Gemini Nano、AppFunctions 与 LiteRT-LM 用来确认哪些能力可以交给系统，哪些必须自己实现。

## 11. 对论文表述的启示

如果论文要描述自己模仿 DSH 或某个框架搭建的简化 Agent，不宜只写“基于 ReAct 架构”，因为 ReAct 只描述推理与行动交替，无法覆盖 Session、权限、环境观察、持久化和恢复。

更准确的候选表述包括：

| 英文表述 | 适用场景 |
|---|---|
| On-device agent runtime | 强调 Agent Loop、工具、会话和持久化都在设备内 |
| Agent harness | 强调模型外层运行、权限、工具和生命周期 |
| Tool-augmented agent loop | 强调模型与工具循环，但不必声称完整运行时 |
| GUI-use / phone-use agent | 强调观察屏幕、规划动作并操作手机 |
| Workflow-first edge agent | 确定性工作流为主，模型只在局部节点判断 |
| Embodied agent framework | 机器人、ROS2、感知与动作闭环 |
| Hybrid on-device/cloud agent | 端侧编排，模型推理可走云端 |

论文摘要中建议先写任务与环境，再写运行时和工具，最后写端侧部署。例如：“We build a tool-augmented on-device agent runtime that observes device state, selects actions under permission constraints, and maintains recoverable task sessions.” 这比单独堆砌 ReAct、MCP 或 Function Calling 更能说明系统贡献。

## 12. 当前推荐

本轮最值得进入本地 `agent projects` 精读的名单如下：

```text
第一梯队
  smolagents
  Android Agent Runtime
  PhoneClaw
  mobilerun
  MobileAgent
  edge-agents

第二梯队
  OpenGUI
  Roubao
  Llamatik
  ROSA
  RAI

产品与平台参考
  OmniBot
  DSHBox
  OpenVoiceOS
  Home Assistant
  Apple Foundation Models
  Android ADK / Gemini Nano / AppFunctions
  Google AI Edge LiteRT-LM
```

如果研究主题偏“家庭端侧 Agent”，最合适的基础组合是 `smolagents + Android Agent Runtime + Home Assistant/OVOS + LiteRT-LM`。如果研究主题偏“手机操作 Agent”，则是 `Android Agent Runtime + PhoneClaw + MobileAgent + mobilerun`。如果研究主题偏“Jetson/机器人”，则是 `smolagents + edge-agents + ROSA/RAI`。

## 13. 证据口径

本次核对包括 GitHub 仓库页面、默认分支浅克隆、核心 README、Agent Loop 工具与会话源码，以及官方平台文档。Star 与提交日期是 2026-11-19 快照；本轮没有对各项目做完整编译和真机性能复现，因此文中的推荐是“架构学习价值”判断，不是生产可用性认证。

文档涉及的 19 个 GitHub 仓库已保存到 [on device harness projects](../on%20device%20harness%20projects/README.md)，源码、测试、配置、文档和 SVG 均可离线阅读，实际占用约 751 MiB。仓库采用浅克隆与稀疏检出，PNG、JPG、视频、PDF 和模型权重等大附件没有下载；需要完整检出时，单独进入对应仓库执行 `git sparse-checkout disable`。

主要官方依据：

```text
Apple Foundation Models
https://developer.apple.com/documentation/foundationmodels

Apple tool calling
https://developer.apple.com/documentation/foundationmodels/expanding-generation-with-tool-calling

Android ADK
https://developer.android.com/ai/adk

Gemini Nano
https://developer.android.com/ai/gemini-nano

AppFunctions
https://developer.android.com/ai/appfunctions

Google AI Edge LiteRT-LM
https://ai.google.dev/edge/litert-lm/overview

MediaPipe
https://ai.google.dev/edge/mediapipe/solutions/guide

ML Kit
https://developers.google.com/ml-kit
```
