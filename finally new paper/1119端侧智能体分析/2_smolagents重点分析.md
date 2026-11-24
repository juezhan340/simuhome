# smolagents 重点分析

最后修改：2026-11-19 22:44（Asia/Shanghai）

本文基于本地 `on device harness projects/smolagents`，默认分支提交 `2689e45`。重点分析它的对象关系、Agent Loop、两种动作协议、Memory、Tool 和停止机制，并判断哪些设计适合我们的手机端智能家居 SLM 研究。

## 1. 核心结论

smolagents 最重要的价值是提供了“最小但完整”的 Agent 内核。它的主体不是多个服务，也不是持久化工作流，而是一个 `MultiStepAgent` 循环；`ToolCallingAgent` 和 `CodeAgent` 只是在同一个循环里替换“模型如何表达动作”这一环。

```text
同一套循环
  ├─ ToolCallingAgent：动作是结构化 Tool Call
  └─ CodeAgent：动作是 Python 代码
```

它适合学习五件事：

```text
上下文如何从 Memory 组装
模型如何输出下一步动作
Tool Call 如何校验和执行
Observation / Error 如何写回 Memory
什么条件允许结束一次任务
```

它不提供完整端侧 Harness 所需的 Policy、持久事件日志、设备审批、可靠回滚和通用上下文压缩。因此，对我们的研究最有价值的用法是“最小 Agent Loop 基线”，而不是直接复制成最终系统。

## 2. 对象关系

![smolagents 对象关系](assets/02_smolagents对象关系_v2.svg)

| 对象 | 职责 |
|---|---|
| `Model` | 接收消息和可选 Tool Schema，生成文本、原生 Tool Call 或流式增量 |
| `Tool` | 描述名称、用途、输入 Schema、输出类型，并提供可执行函数 |
| `AgentMemory` | 保存 System Prompt、Task、Planning、Action 和 Final Answer 步骤 |
| `MultiStepAgent` | 维护最大步数、上下文组装、循环、错误处理、结束条件和结果 |
| `ToolCallingAgent` | 把模型输出解释为结构化工具调用 |
| `CodeAgent` | 把模型输出解释为 Python 代码并交给 Python Executor |
| `RunResult` | 输出最终答案、步骤记录、Token 使用量、耗时和结束状态 |

对象关系可以概括为：

```text
MultiStepAgent
  ├─ 持有 Model
  ├─ 持有 AgentMemory
  ├─ 持有 Tool Registry
  ├─ 通过子类解释 Action
  ├─ 通过 Executor 执行 Action
  └─ 生成 RunResult
```

smolagents 的源码规模也体现了这种极简取向。`agents.py` 约 1,625 行，`memory.py` 约 260 行；复杂度较高的部分主要在 `tools.py`、模型适配和 Python Executor，而不是 Agent Loop 本身。

## 3. Agent Loop

![smolagents 单步循环](assets/02_smolagents单步循环_v2.svg)

一次 `run()` 对应一个用户任务。运行时先写入 System Prompt 和 Task，然后进入最多 `max_steps` 次 Action Step：

```text
System Prompt + Task
  → 从 Memory 组装模型消息
  → 调用 Model
  → 解析 Tool Call 或 Code Action
  → 校验工具参数
  → 执行工具
  → 获得 Observation 或 Error
  → 写入 ActionStep
  → 判断是否得到 final_answer
  → 未结束则进入下一 Step
```

`max_steps` 默认是 20。`planning_interval` 默认关闭；启用后会定期插入独立 Planning Step，让模型重新总结事实并更新计划。Planning 不是工具执行，只是一次额外的模型调用。

每一步都会重新执行 `write_memory_to_messages()`，把线性保存的步骤重新转换成模型可读消息。smolagents 没有单独的 Projection 层，也没有持久 Event Log；Memory 同时承担运行状态和历史记录。

### 3.1 单层 Step Loop 如何承接多轮用户需求

smolagents 源码内只有一个 Step 循环。一个 `run(task)` 对应一次用户请求，可以把它类比成 DSH 的一个 Turn，但 smolagents 没有 Inbox，也没有内部的外层 Turn 调度器。外层会话循环由宿主程序自己实现：

```text
宿主应用
  while 有新用户输入：
    agent.run(new_task, reset=False)
      ├─ Step 1
      ├─ Step 2
      └─ final_answer

新建独立会话：
  agent.run(new_task, reset=True)
```

`reset=False` 会保留之前的 TaskStep 和 ActionStep，下一次 `run()` 能看到前文；`reset=True` 会清空旧步骤后开始新任务。实际测试中，连续两次 `run(reset=False)` 后 Memory 中有 2 个 TaskStep 和 4 个总步骤；再执行一次 `run(reset=True)` 后只剩 1 个 TaskStep 和 2 个总步骤。

这带来两个边界：

| 能力 | smolagents | DSH |
|---|---|---|
| 内部 Step 循环 | 有 | 有 |
| 外层 Turn 调度 | 由宿主调用 `run()` 实现 | 由运行时和 Inbox 管理 |
| 新输入排队 | 无内建 Inbox | 有 next-turn / next-step |
| 运行中追加用户输入 | 宿主需等待、取消或另建控制层 | 可写入 Inbox |
| 跨 `run()` 保留上下文 | `reset=False`，保留在 Agent 进程内 | Session Event Log 持久保存 |
| 独立新会话 | `reset=True` | 新建 Session |

`interrupt()` 只设置中断标志，循环在 Step 边界检查；它不负责接收新消息，也不把输入插入正在执行的 Step。因此持续对话、并发请求、运行中补充需求都属于宿主服务层的工作。更完整的手机端产品仍需要自己增加 Inbox、Session 存储、并发控制和恢复机制。

### 3.2 WSL 轻量化实测

在 WSL2 Ubuntu、Python 3.14 中安装了本地 smolagents 核心包，只安装基础依赖，没有安装 Torch、Transformers、Gradio、模型权重或可视化浏览器。

| 指标 | 实测结果 |
|---|---:|
| 源码型仓库 | 约 1.52 MiB |
| 构建 wheel | 约 153 KiB |
| 已安装 `smolagents` 包 | 约 1.3 MiB |
| 完整核心 venv，含 pip 和基础依赖 | 约 90 MiB |
| 空 Python 进程 RSS | 约 8.9 MiB |
| `import smolagents` 后 RSS | 约 56.6 MiB |
| 创建并运行一次 ToolCallingAgent 后 RSS | 约 57.1 MiB |
| 创建并运行一次 CodeAgent 后 RSS | 约 57.7 MiB |
| ToolCallingAgent 连续 100 次 `run` 后 RSS | 约 65.3 MiB |

100 次连续调用按预期累积成 100 个 TaskStep 和 200 个总步骤，说明轻量化的代价是 Memory 线性增长，没有自动压缩。

安装位置：

```text
WSL2 Ubuntu
/root/smolagents-bench-20261119
```

轻量来自四个设计取舍：

```text
Agent 是普通 Python 对象，不是常驻 Agent 服务
Memory 保存在进程内，不需要数据库和 Event Log
模型可以走远程 API，进程不加载模型权重
只有 CodeAgent 需要 Python Executor，且默认本地执行
```

因此，“约 90 MiB 安装空间、约 57 MiB 空 Agent 运行内存”只描述框架和基础依赖。使用本地 Transformers 模型后，PyTorch、模型权重、KV Cache 和推理运行时会把开销提高到数 GB；使用远程 API 或独立的 Ollama/llama.cpp 服务时，模型内存不在这个 Python 进程里。

## 4. 两种动作协议

| 维度 | `ToolCallingAgent` | `CodeAgent` |
|---|---|---|
| 模型输出 | JSON Tool Call 或模型原生 Tool Call | Python 代码块 |
| 动作表达 | 一次调用一个或少量工具 | 可以用条件、循环、变量组合多个工具 |
| 执行器 | 直接调用 Tool | 交给 LocalPythonExecutor 或远程 Executor |
| 参数校验 | 调用前校验 Tool 参数 | 代码由 AST 解释器逐操作执行 |
| 状态连续性 | 主要依赖 Memory 和 Agent State | Python 变量可跨代码步骤保留 |
| 可预测性 | 较高 | 较低，但表达力更强 |
| 安全边界 | 只执行已注册工具，但仍需自己增加权限控制 | 本地解释器不是完整安全沙箱 |
| 对我们的适用性 | 高 | 低 |

`ToolCallingAgent` 的主路径是：

```text
Model 返回 Tool Call
  → 检查工具名
  → 替换必要状态变量
  → validate_tool_arguments()
  → 调用 Tool
  → 把返回值转为 Observation
  → 写入 ActionStep
```

模型可以一次返回多个 Tool Call，框架用 `ThreadPoolExecutor` 并发执行。对智能家居设备控制，这种并发默认不合适，因为多个动作可能有顺序和副作用依赖。

`CodeAgent` 在源码中把整段代码包装成一个 `python_interpreter` Tool Call。Python 解释器使用 AST 受限执行，不是操作系统级安全沙箱；默认禁止未授权导入，并限制循环次数和执行时间。它适合计算、数据转换和动态组合工具，不适合作为手机端家居控制的默认动作协议。

## 5. final_answer 与结束条件

smolagents 的结束条件非常明确：模型必须调用 `final_answer` 工具，或者达到最大步数后由框架触发兜底回答。

```text
模型调用 final_answer
  → is_final_answer = true
  → 可执行 final_answer_checks
  → 停止 Action Loop
  → 生成 FinalAnswerStep

达到 max_steps
  → 记录 AgentMaxStepsError
  → 再调用一次模型生成兜底答案
  → 返回 max_steps_error
```

普通工具执行成功不会自动结束任务。工具失败通常也不是进程级异常，而是被转换成 Observation 或 Error 写回 Memory，让模型在下一步修正。

`final_answer_checks` 允许在结束前检查最终答案、Memory 和 Agent State。对我们的任务，可以借用这个位置检查设备状态是否与回答一致，但当前接口仍需要自定义函数读取外部设备状态，smolagents 本身不知道设备是否真正执行成功。

## 6. Memory 的实际性质

`AgentMemory` 保存的是一个线性 Step 列表，主要包括：

```text
SystemPromptStep
TaskStep
PlanningStep
ActionStep
FinalAnswerStep
```

`ActionStep` 同时保存模型输入、模型输出、Tool Call、Observation、Error、Token 使用量和是否最终答案。`get_full_steps()` 保留完整模型输入，`get_succinct_steps()` 删除 `model_input_messages`，用于精简查看。

`to_messages()` 把这些对象转换成模型可读的角色消息：

```text
System Prompt     → system
Task              → user
模型动作           → assistant / tool_call
执行结果           → tool_response
错误               → tool_response
```

`summary_mode=True` 会省略系统提示词、普通模型文本和 Planning Step，但保留 Task、Tool Call、Observation 和 Error。它主要用于规划更新或 Managed Agent 的结果摘要，并不是通用的长上下文压缩机制。正常运行仍会把完整历史重新组装给模型。

因此，smolagents 的 Memory 与 DSH 的 Session/Event Log 不同：

| 能力 | smolagents | DSH |
|---|---|---|
| 保存执行步骤 | 有，线性 Memory | 有，Session 事件历史 |
| 区分业务事件与模型消息 | 弱 | 强 |
| 持久事件日志 | 无 | 有 |
| 多视图 Projection | 无 | 有 |
| 上下文压缩 | 仅在 summary 模式局部省略 | 有独立管理和压缩机制 |
| 重启后恢复 | 需要外部保存和恢复对象 | Session 持久恢复 |

## 7. Tool 设计

一个 Tool 必须有 `name`、`description`、`inputs` 和 `output_type`。模型可用 JSON Schema 看到工具参数，调用前框架会检查参数是否匹配。`output_schema` 可以写进提示词帮助模型理解结构，但当前源码说明它只用于说明，不执行真实输出校验。

Tool 可以来自普通类、`@tool` 装饰函数、MCP Server、LangChain Tool 或 Hub。对我们最有借鉴价值的是简单工具合同：

```text
工具名
一句明确用途
每个参数的类型与含义
执行输入
返回结构
```

smolagents 没有 Tool Policy 层。工具一旦注册，就能被模型直接调用。因此我们的 Home Assistant 控制工具不能只靠“提示词不要执行危险动作”，还需要额外的审批、设备白名单和物理状态校验。

## 8. 可观测性与失败处理

`RunResult` 可以返回：

```text
output
steps
token_usage
timing
state = success / max_steps_error
```

每个 Step 还记录模型调用耗时、Token 和工具 Observation。这适合做离线评测和错误归因，但它统计的是 Agent 内部耗时，不等于手机端到端时延。Home Assistant 请求、设备网络、状态回读和用户确认仍需额外计时。

错误处理遵循“把错误反馈给模型继续尝试”的原则。发生 `AgentError` 时，错误写入当前 ActionStep，循环进入下一步；只有实现级生成错误等少数情况会直接抛出。这种设计提升了自恢复机会，也会增加重试次数和端侧延迟。

## 9. 对我们的科研任务怎么用

我们的任务是手机端 SLM 完成较短的智能家居控制闭环。一个请求通常只需要查询设备状态、执行少量动作、回读状态和回答，不需要代码生成、多 Agent 或长期规划。因此，最适合参考的是 `ToolCallingAgent`，并做以下裁剪：

| 配置或模块 | 建议 |
|---|---|
| Agent 类型 | `ToolCallingAgent` |
| Tool 数量 | 5 至 7 个，保持 Schema 短且稳定 |
| `max_steps` | 4 至 6，而不是默认 20 |
| `planning_interval` | 默认关闭，复杂任务再单独评估 |
| 多工具并发 | 关闭或串行化，避免多个设备动作并发产生副作用 |
| Memory | 保留线性 ActionStep，但增加上下文上限和精简策略 |
| 最终回答 | 保留显式 `final_answer` 工具 |
| 结果验证 | 使用工具的读回结果确认设备状态 |
| 权限 | 在 Tool 执行前增加 Policy/Approval，不能依赖 smolagents 内置 |
| 指标 | 在 RunResult 之外记录端到端时延、工具次数、重试和确认耗时 |

一个符合条件的示例：

```text
用户：如果客厅窗户关着，就把空调开到 26 度

Step 1：查询客厅窗户状态
Observation：window_closed = true

Step 2：调用空调控制工具
Observation：service_call_succeeded

Step 3：查询空调目标温度和运行状态
Observation：power = on, target_temperature = 26

Step 4：final_answer("客厅窗户已关，空调已设置为 26 度")
```

这个任务需要 3 个有信息量的 Step。smolagents 的显式动作、Observation 和 final_answer 正好覆盖这条链路，代码生成和复杂 Planning 都没有必要。

## 10. 应该借鉴与应该放弃

| 借鉴 | 原因 |
|---|---|
| `MultiStepAgent` 的单一主循环 | 控制流集中，容易做实验和替换模型 |
| 线性 `ActionStep` | 能清楚记录模型输出、工具、Observation 和错误 |
| 显式 `final_answer` | 结束条件明确，不会把普通文本误判为任务完成 |
| Tool Schema 与参数校验 | 适合约束端侧小模型调用 Home Assistant 工具 |
| Error 转 Observation | 允许一次修复和重规划，同时保留失败轨迹 |
| `RunResult` | 基础耗时、Token 和步骤统计可直接用于实验 |

| 不借鉴 | 原因 |
|---|---|
| `CodeAgent` 主路径 | 代码执行风险和推理成本高于简单设备工具调用 |
| 多 Managed Agent | 当前任务不需要角色委派 |
| 默认 20 Step | 对端侧短任务过长，会放大延迟和重复动作 |
| 多 Tool 并行 | 家居动作可能有严格顺序，默认并发不安全 |
| 完整 Memory 无限增长 | 手机上下文窗口和 KV Cache 都有限 |
| 依赖 prompt 规则阻止重复和危险动作 | 还需要程序化 Policy、审批和状态确认 |

## 11. 与 DSH 的定位差异

smolagents 更接近“最小可运行 Agent 内核”，DSH 更接近“完整 Agent Harness”。smolagents 以最小抽象展示 ReAct 主循环；DSH 在此基础上增加 Inbox、Session Event Log、Projection、权限、持久恢复、Workflow、Subagent 和 Job。

对我们的论文，smolagents 适合作为对照组或教学基线：

```text
Baseline A：直接 Function Calling
Baseline B：smolagents ToolCallingAgent
Proposed：面向手机端智能家居的紧凑 Harness
```

如果 Proposed 只在任务完成率上略好，但端到端时延、工具调用次数、安全拒绝和状态确认明显更稳定，才能说明端侧 Harness 的设计价值。smolagents 正好提供一套公开、简单且可复现的 Baseline B。
