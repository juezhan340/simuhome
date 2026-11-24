# DSH `workflow` 工具：用途与执行流程

分析对象：`D:\D_coderesource\simuhome\agent projects\dsh`。

源码快照：DSH `master` 分支，提交 `39163dd30f703a79079e2d2446545cff3c453738`。

## 0. 先说结论

`workflow` 的用途是把“多次调用 subagent、安排并发、等待阶段结果、汇总最终答案”写成一段 JavaScript 编排脚本，通过一次工具调用交给 DSH 执行。

普通 subagent 是：

```text
父模型调用一次 subagent
  ↓
等待一个子 Agent
  ↓
根据结果决定下一次委派
```

workflow 是：

```text
父模型写一段编排脚本
  ↓
一次 workflow 调用启动多个子 Agent
  ↓
脚本控制并行、流水线、阶段和汇总
  ↓
父模型只收到最终 JSON 结果
```

它特别适合：

```text
很多独立文件分头审查
同一批对象做多阶段处理
多名 Agent 从不同角度调查
先并行生成候选，再统一裁决
大型迁移、审计、研究或多智能体编排
```

只有一两个委派时，普通 `subagent` 更直接。

## 1. 用一个具体任务理解它

假设用户提出：

> 检查智能家居项目中的 20 个设备映射文件，找出每份文件的错误，再做交叉验证，最后返回统一报告。

如果逐次使用 subagent，父 Agent 可能要经历：

```text
委派文件 1
等结果
委派文件 2
等结果
……
委派文件 20
汇总 20 份结果
```

工作量和上下文管理都会落在父 Agent 的对话轮次里。

使用 workflow 后，父模型写成一个脚本：

```text
20 个文件
  ↓ pipeline()
每个文件先审查，再验证
  ↓
收集所有成功条目
  ↓
最后一个汇总 Agent 生成总报告
  ↓
return 最终 JSON
```

父模型不需要逐条接收 20 个子 Agent 的中间消息，只在工具结果中接收最终 JSON。

## 2. 模型首先看到什么

DSH 的 standard preset 会挂载：

```text
@deepseek-ai/dsh-tool-workflow
@deepseek-ai/dsh-workflow-ptc
```

模型看到工具名：

```text
workflow
```

工具的系统提示同时限定了使用场景：

```text
只有在用户明确要求 workflow 或大型多 Agent 编排时才使用。
一两个委派优先使用普通 subagent。
```

工具参数有四项：

| 参数 | 作用 |
|---|---|
| `meta` | 工作流身份：名称、描述、可选阶段声明 |
| `script` | 纯 JavaScript 脚本体 |
| `args` | 脚本可以读取的普通 JSON 输入 |
| `run_in_background` | 可选；为 true 时立即返回后台 job id |

`meta` 和 `args` 是数据，不会作为代码执行。
真正执行的代码在 `script` 中。

## 3. 为什么脚本不直接接收文件内容

workflow 脚本本身没有文件、网络、定时器或 Node.js API。

它拥有的核心能力是：

```text
agent()
parallel()
pipeline()
phase()
log()
args
```

真正的文件读取、搜索、编辑和命令执行由子 Agent 完成。

因此脚本适合回答：

```text
谁先做
谁后做
哪些可以并发
每个子 Agent 要做什么
哪些结果需要验证
最后怎样合并
```

具体业务动作由子 Agent 在自己的工具面里完成。

## 4. 第一个例子：逐文件审查再验证

### 4.1 工具调用参数

假设工作流工具收到：

```json
{
  "meta": {
    "name": "audit-device-mapping",
    "description": "审查并交叉验证设备映射文件",
    "phases": [
      {
        "title": "逐文件审查",
        "detail": "一个子 Agent 审查一个文件"
      },
      {
        "title": "交叉验证",
        "detail": "另一个子 Agent 检查审查结论"
      },
      {
        "title": "汇总",
        "detail": "统一生成最终报告"
      }
    ]
  },
  "args": {
    "files": [
      "src/mapping/xiaomi.py",
      "src/mapping/haier.py",
      "src/mapping/matter.py"
    ]
  },
  "script": "..."
}
```

这里 `meta.phases` 只提供显示和进度分组，不控制执行结构。
真正的数据依赖由脚本决定。

### 4.2 脚本

```javascript
const files = args.files

phase("逐文件审查")

const verified = await pipeline(
  files,

  async (_previous, file, index) => {
    return await agent(
      `检查仓库文件 ${file} 的设备映射错误。
       需要时使用 read 工具读取上下文。
       返回简洁的审查结论。`,
      {
        label: `review-${index + 1}`,
        phase: "逐文件审查"
      }
    )
  },

  async (review, file, index) => {
    if (review === null) return null

    return await agent(
      `交叉验证下面这份针对 ${file} 的审查结论。
       只保留真实问题。

       审查结论：
       ${review}`,
      {
        label: `verify-${index + 1}`,
        phase: "交叉验证",
        schema: {
          type: "object",
          properties: {
            file: { type: "string" },
            ok: { type: "boolean" },
            issues: {
              type: "array",
              items: { type: "string" }
            }
          },
          required: ["file", "ok", "issues"],
          additionalProperties: false
        }
      }
    )
  }
)

const successful = verified.filter(Boolean)

phase("汇总")

const summary = await agent(
  `根据下列交叉验证结果生成最终报告。
   结果：
   ${JSON.stringify(successful)}`,
  {
    label: "summary",
    phase: "汇总",
    schema: {
      type: "object",
      properties: {
        total: { type: "number" },
        failed: { type: "number" },
        report: { type: "string" }
      },
      required: ["total", "failed", "report"],
      additionalProperties: false
    }
  }
)

return {
  total: files.length,
  successful: successful.length,
  failed: files.length - successful.length,
  summary,
  findings: successful
}
```

### 4.3 脚本实际怎样运行

`pipeline()` 对每个文件独立执行完整阶段链：

```text
文件 A：审查 A → 验证 A
文件 B：审查 B → 验证 B
文件 C：审查 C → 验证 C
```

三个文件之间没有阶段屏障：

```text
时间 →

文件 A  review ─────→ verify ─────→ done
文件 B      review ─────→ verify ─────→ done
文件 C          review ─────→ verify ─────→ done
```

文件 B 可以开始审查时，不要求文件 A 已经进入验证阶段。
每个条目的两个 stage 按 `(previous, item, index)` 传递数据。

`await pipeline(...)` 只等待所有条目的所有阶段结束。
然后脚本进入最后的 `summary` Agent。

### 4.4 返回值

脚本最终 `return`：

```json
{
  "total": 3,
  "successful": 3,
  "failed": 0,
  "summary": {
    "total": 3,
    "failed": 0,
    "report": "最终审查报告……"
  },
  "findings": [
    {
      "file": "src/mapping/xiaomi.py",
      "ok": false,
      "issues": ["目标温度范围被写成了固定枚举"]
    }
  ]
}
```

父模型最终看到：

```text
workflow "audit-device-mapping" completed (7 agents).
Return value:
{
  ...
}
```

7 个 Agent 可能是：

```text
3 个审查 Agent
3 个验证 Agent
1 个汇总 Agent
= 7
```

父模型看不到这 7 个子 Agent 的完整对话，只得到脚本返回的 JSON。

## 5. 第二个例子：先并行调查，再统一裁决

有些任务必须等所有分支都结束，才开始最后裁决。
这时使用 `parallel()`。

```javascript
phase("多角度审查")

const [security, compatibility, maintenance] = await parallel([
  () => agent(
    "审查这条设备控制链路的安全边界，列出真实风险。",
    { label: "security", phase: "多角度审查" }
  ),

  () => agent(
    "审查新旧协议兼容性，列出会断开的设备能力。",
    { label: "compatibility", phase: "多角度审查" }
  ),

  () => agent(
    "审查维护成本、重复代码和扩展难度。",
    { label: "maintenance", phase: "多角度审查" }
  )
])

phase("统一裁决")

const decision = await agent(
  `综合三份审查结果，给出最终决策。
   安全：${security}
   兼容：${compatibility}
   维护：${maintenance}`,
  {
    label: "decision",
    phase: "统一裁决",
    schema: {
      type: "object",
      properties: {
        decision: {
          type: "string",
          enum: ["accept", "revise", "reject"]
        },
        reasons: {
          type: "array",
          items: { type: "string" }
        }
      },
      required: ["decision", "reasons"],
      additionalProperties: false
    }
  }
)

return decision
```

时间形状是：

```text
security       ─────→ done ┐
compatibility  ─────→ done ├─→ decision Agent
maintenance    ─────→ done ┘
```

`parallel()` 是显式阶段屏障。
最后裁决必须拿到全部三份结果，因此这里不能直接用 `pipeline()`。

## 6. `pipeline()` 和 `parallel()` 的区别

| 组合器 | 执行方式 | 适合场景 |
|---|---|---|
| `pipeline(items, ...stages)` | 每个 item 独立跑完整阶段链，没有跨阶段屏障 | 大批同构对象的“审查→验证→修复” |
| `parallel(thunks)` | 所有 thunk 并发执行，等全部完成 | 多角度调查后统一裁决 |

代码形状：

```text
pipeline
  item A  stage1 → stage2
  item B  stage1 → stage2
  item C  stage1 → stage2
  条目之间不强制阶段同步

parallel
  task A ┐
  task B ├─ 全部完成 → 下一行
  task C ┘
```

`pipeline()` 的单个 stage 抛普通异常时，只把当前 item 置为 `null`，并跳过该 item 的后续 stage。
`parallel()` 的单个 thunk 抛普通异常时，该项变为 `null`。
如果是 workflow 钩子误用、上限超出或子 Agent 基础设施故障，则会终止整个 workflow。

## 7. 一次调用从工具入口进入引擎

完整入口如下：

```text
模型调用 workflow({ meta, script, args, run_in_background? })
  ↓
tool-workflow 参数 schema 校验
  ↓
确认 exec.agent 存在
  ↓
前台或后台分支
  ↓
ctx.workflowEngine.start()
```

前台路径在：

```text
packages/workflow/tool-workflow/src/index.ts
  execute()
```

工具本身不解析并执行脚本。
它把请求交给：

```text
ctx.workflowEngine
```

当前 standard preset 使用：

```text
@deepseek-ai/dsh-workflow-ptc
```

## 8. 引擎启动前先拒绝无效请求

`ctx.workflowEngine.start()` 先做四项检查：

```text
meta 是否符合 WorkflowMeta
script 是否能够解析
subagent provider 是否存在
本次 maxTotalAgents 是否合法且不超过部署上限
```

`meta` 校验包括：

```text
name 非空
description 非空
phase title 非空
不出现未知字段
```

脚本本体以：

```javascript
(async () => {
  // model-authored body
})()
```

形式解析。

这里包含一个兼容性处理：

```text
Claude Code 风格常把 export const meta = {...} 放在脚本里
DSH 要求 meta 作为工具参数传入
如果脚本里仍出现 export const meta，会明确报 SCRIPT_PARSE
```

无效 `meta`、脚本语法错误、provider 不存在都在运行发布前失败。

## 9. 引擎建立一个独立 workflow run

检查通过后，引擎生成：

```text
runId
```

并建立：

```text
WorkflowRun
  id
  meta
  result
  cancel()
  dispose()
```

同时形成固定的父子归属：

```text
调用 workflow 的父 Agent
  ↓
workflow run
  ↓
脚本启动的所有子 Agent
```

这些子 Agent 都归属于同一个父 Agent。
脚本不能改变自己的父归属。

## 10. 脚本进入独立的 PTC Node 进程

执行不是直接在父 Agent 进程上下文里 eval。

当前 PTC 引擎会：

```text
捕获调用 Session 的 cwd
捕获当前文件沙箱策略
启动受控 Node PTC 进程
在 VM context 中注入 workflow hooks
```

注入的对象是：

```text
agent
parallel
pipeline
phase
log
args
```

脚本支持顶层 `await`。

脚本可见环境有意收紧：

```text
没有 fs
没有 fetch
没有 process
没有 setTimeout
没有 Node.js API
```

这里的 VM 主要提供脚本语义和受控全局变量。
真正的安全边界来自 PTC 进程、Session 文件策略和沙箱实现。

## 11. `agent()` 怎样启动一个子 Agent

脚本每次调用：

```javascript
await agent(prompt, options)
```

运行时先取得并发名额：

```text
检查当前 activeSlots
  ↓
未达到 maxConcurrentAgents
  → 立即进入

已经达到
  → FIFO 等待名额
```

然后通过 subagent seam 启动子 Agent：

```text
startActivation({
  provider,
  parent,
  cwd,
  prompt,
  outputSchema?,
  agentOptions?
})
```

子 Agent 正常完成时：

```text
未提供 schema
  → 返回子 Agent 最终文本

提供 schema
  → 返回验证后的对象
```

子 Agent 普通失败时：

```text
agent() 返回 null
```

脚本可以：

```javascript
.filter(Boolean)
```

过滤失败项，或者针对 `null` 做其他处理。

子 Agent 启动失败、结果通道故障等基础设施问题会抛 fatal error。

## 12. Agent 选项只开放固定几项

脚本可传：

```javascript
{
  label: "display label",
  phase: "review",
  schema: {...},
  provider: "spawn",
  model: "..."
}
```

当前支持：

| 选项 | 用途 |
|---|---|
| `label` | UI 和事件里的显示名称 |
| `phase` | 子 Agent 所属进度分组 |
| `schema` | 要求结构化输出 |
| `provider` | 覆盖本次子 Agent 提供方 |
| `model` | 覆盖本次子 Agent 模型 |

`effort`、`isolation`、`agentType` 等未实现选项会明确报错。
拼写错误不会悄悄变成普通子 Agent 失败。

## 13. 结构化输出必须适合跨 Agent 传递

带 `schema` 时，子 Agent 返回经过约束的对象，而不是自由文本。

DSH 只接受对象根 schema，并支持一组有限 JSON Schema 子集：

```text
type
properties
required
additionalProperties
items
enum
const
oneOf
```

这让父脚本拿到的是可编程数据：

```javascript
const verdict = await agent(prompt, {
  schema: {
    type: "object",
    properties: {
      ok: { type: "boolean" },
      issues: {
        type: "array",
        items: { type: "string" }
      }
    },
    required: ["ok", "issues"],
    additionalProperties: false
  }
})

if (verdict?.ok === false) {
  // 可以直接进入后续脚本逻辑
}
```

自由文本会交给下一阶段的 prompt。
结构化对象会交给脚本继续组合。

## 14. `phase()` 和 `log()` 如何工作

`phase(title)` 做两件事：

```text
设置 currentPhase
  ↓
后续没有显式 phase 的 agent() 继承该阶段

发出 workflow/phase 事件
  ↓
UI 和后台任务显示当前阶段
```

`log(message)` 发出：

```text
workflow/log
```

它只用于观察和进度叙述，不进入父模型上下文。

前台 workflow 运行时，父模型要等待整个脚本完成。
这些阶段和日志主要服务 UI、后台 job 和运行观察者。

## 15. 脚本结束时怎样形成 final JSON

脚本最后：

```javascript
return result
```

运行时会检查返回值是否属于可无损传递的纯 JSON：

```text
普通对象
数组
字符串
数字
布尔
null
```

以下值会被拒绝：

```text
函数
symbol
BigInt
循环引用
稀疏数组
非有限数字
嵌套 undefined
特殊原型对象
```

脚本没有 return 时，最终值变成：

```json
null
```

这一步把脚本内部值转换成跨 PTC、Host 和父 Session 可以稳定传输的数据。

## 16. 成功与失败怎样判定

workflow run 有三种终态：

```text
completed
  stopReason = completed
  返回 final JSON

cancelled
  stopReason = cancelled
  不报告部分成功

error
  stopReason = error
  返回 error 与可选 errorCode
```

普通子 Agent 失败：

```text
child stopReason != completed
  ↓
agent() 返回 null
  ↓
workflow 仍可继续
```

致命问题：

```text
schema 不支持
agent 选项未知
agent 总数超限
parallel/pipeline 条目超限
子 Agent 基础设施故障
结果不可序列化
```

这些问题直接结束 workflow run。

## 17. 结束后必须清理所有子 Agent

workflow 的结果和资源释放分开：

```text
脚本得到 result
  ↓
调用 run.dispose()
  ↓
取消尚未结束的工作
  ↓
等待 PTC 进程停止
  ↓
等待所有子 Agent 清理完成
  ↓
工具才完成最终结算
```

前台工具在 `try/finally` 中等待 `run.result`，并在所有路径调用 `dispose()`。

父级步骤被取消时：

```text
exec.signal abort
  ↓
run.cancel("parent step aborted")
  ↓
PTC 进程中止
  ↓
子 Agent 清理
  ↓
工具返回取消错误
```

workflow 不会把未完成的部分结果报告成成功。

## 18. 前台结果怎样回到父模型

前台完成后，工具会渲染：

```text
workflow "<name>" completed (<N> agents).
Return value:
<pretty JSON>
```

结构化 tool result 是：

```json
{
  "kind": "foreground",
  "runId": "...",
  "agentsStarted": 7,
  "result": {
    "total": 3,
    "successful": 3,
    "failed": 0
  }
}
```

模型可见文本默认最多：

```text
50000 chars
```

超过上限时，工具会截断模型投影：

```text
… [truncated: N more characters]
```

canonical result 在当前执行中保持完整。
模型上下文只接收被限制后的文本。

## 19. Session 怎样记录 workflow

顶层 workflow 会写四类 log-only Session 事件：

```text
tool-workflow/run-start
tool-workflow/agent-start
tool-workflow/agent-end
tool-workflow/run-end
```

它们负责 UI 回放和运行谱系：

```text
run-start
  runId + workflow name

agent-start
  seq + label + phase + childId

agent-end
  seq + outcome

run-end
  stopReason
```

这些事件不会把子 Agent 的完整对话注入父 Session。

父模型最终看到的仍是：

```text
workflow 的 tool/result
```

子 Agent 中间消息保存在各自 Session，供脚本结果、审查界面和关系追踪使用。

## 20. 后台运行是第二条收尾路径

如果调用：

```json
{
  "run_in_background": true
}
```

工具不会等待整个 workflow，而是立即返回：

```json
{
  "kind": "background",
  "jobId": "...",
  "runId": "..."
}
```

之后：

```text
workflow 在独立 job 中继续运行
  ↓
phase/log/agent 生命周期进入 job 输出环
  ↓
完成后任务通知出现
  ↓
job_output 读取最终返回值
```

后台运行时，父级工具步骤的 abort signal 不再传到 workflow。
停止方式改为：

```text
job_kill
后台任务列表中的停止控件
owner teardown
```

`run_in_background` 参数默认可用，但只有模型显式传 `true` 才走后台。

## 21. workflow 与 subagent 怎样选择

```text
一个独立任务
  → 普通 subagent

两个依赖明确的小委派
  → 普通 subagent

几十个独立文件统一审查
  → workflow + pipeline

多个独立角度完成后统一裁决
  → workflow + parallel

需要每一步由父模型亲自看结果再决定
  → 普通 subagent 逐轮调用
```

workflow 把编排逻辑从父模型的对话轮次移到脚本中。
代价是父模型不再逐步观察中间结果。

## 22. workflow 当前不能做什么

```text
不能保存成可复用 workflow 定义
不能再次调用 workflow() 递归嵌套 workflow
不能在脚本里直接读文件或发网络请求
没有整体经过时间 deadline
没有跨子 Agent 的统一 token budget
没有进程重启后的运行恢复
后台运行在完成前不向模型返回中间值
```

运行限制属于部署配置：

| 配置 | 默认值 | 含义 |
|---|---:|---|
| `provider` | `spawn` | 子 Agent 提供方 |
| `maxConcurrentAgents` | `0` | `0` 自动解析为 `min(16, max(1, CPU 并行度 - 2))` |
| `maxTotalAgents` | `1000` | 一次 workflow 生命周期最多启动多少子 Agent |
| `maxItemsPerCall` | `4096` | 单次 `parallel()`/`pipeline()` 最大条目数 |
| `syncTimeoutMs` | `5000` | 脚本初始同步片段 VM 超时 |

`maxConcurrentAgents: 0` 表示自动计算，不表示禁止运行。

## 23. 用一条完整路径总结

以“审查 20 个设备映射文件”为例：

```text
用户要求大规模审查
  ↓
父模型选择 workflow
  ↓
父模型写 meta、args、script
  ↓
workflow 工具校验参数
  ↓
workflowEngine.start()
  ↓
验证 meta + 解析脚本 + 检查 provider 和上限
  ↓
创建 workflow runId
  ↓
PTC Node 进程启动
  ↓
guest VM 注入 agent/pipeline/parallel/phase/log/args
  ↓
pipeline 为每个文件启动审查 Agent
  ↓
每个审查结果进入验证 Agent
  ↓
所有条目完成后
  ↓
汇总 Agent 生成结构化 summary
  ↓
脚本 return 最终 JSON
  ↓
dispose PTC 进程和所有子 Agent
  ↓
工具渲染 completed 结果
  ↓
Session 记录 tool/result 和 workflow run 事件
  ↓
父模型在下一轮看到最终 JSON
```

## 24. 对智能家居研究最直接的使用场景

```text
场景一
  对比多个 Agent 仓库的同一工具
  每个仓库起一个 Agent
  pipeline 做“提取工具名 → 核对上下文语义”
  最后汇总为对比表

场景二
  对一批智能家居任务做红队审查
  一个 Agent 检查安全
  一个检查设备可用性
  一个检查空间副作用
  parallel 完成后统一裁决

场景三
  为多个设备 Profile 生成一致的 Capability 约束
  每个 Profile 独立生成和验证
  失败项返回 null
  成功项最终汇总
```

这些任务都具有同一结构：

```text
许多独立条目
  ↓
脚本化扇出
  ↓
结构化中间结果
  ↓
统一汇总
```

这正是 workflow 比逐次 subagent 更有价值的地方。

## 25. 源码索引

```text
模型侧工具
  packages/workflow/tool-workflow/src/index.ts
    第 63 行   maxResultChars 默认 50000
    第 64 行   enableRunInBackground 默认 true
    第 160 行  workflow 工具描述与脚本钩子约定
    第 287 行  后台运行启动
    第 333 行  注册 workflow tool
    第 411 行  execute()
    第 439 行  前台 workflowEngine.start()
    第 458 行  await run.result
    第 478 行  run.dispose()

工作流 seam
  docs/subsystems/workflow.zh.md
    WorkflowStartRequest
    WorkflowMeta
    WorkflowResult
    WorkflowRun
    workflow/* 事件

当前 PTC 引擎
  packages/workflow/workflow-ptc/src/index.ts
    第 100 行起  PtcWorkflowEngine
    第 109 行    provider 默认 spawn
    第 110 行    maxConcurrentAgents 默认 0
    第 111 行    maxTotalAgents 默认 1000
    第 112 行    maxItemsPerCall 默认 4096
    第 113 行    syncTimeoutMs 默认 5000
    第 136 行    start()

脚本运行时
  packages/workflow/workflow-ptc/src/runtime.ts
    第 75 行    编译 async script
    第 86 行    注入 agent hook
    第 87 行    注入 parallel hook
    第 88 行    注入 pipeline hook
    第 149 行   并发名额
    第 169 行   agent()
    第 291 行   parallel()
    第 317 行   pipeline()
    第 358 行   phase()
    第 367 行   log()

子 Agent 所有权
  packages/workflow/workflow-ptc/src/host.ts
    PtcWorkflowRun
    startChild()
    childResult()
    disposeChild()
    drive()

Session 记录
  packages/workflow/tool-workflow/src/index.ts
    第 95 行起  createWorkflowRecorder()

  packages/workflow/tool-workflow/src/types.ts
    tool-workflow/run-start
    tool-workflow/agent-start
    tool-workflow/agent-end
    tool-workflow/run-end
```
