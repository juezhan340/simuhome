# DSH Agent Loop 的逻辑架构与真实执行

最后修改：2026-11-18 16:44（Asia/Shanghai）

DSH 的 Agent Loop 由全局运行层和单会话循环层组成。理解这条主线后，再看组件、Turn/Step 和真实执行轨迹，关系会更容易对应。

## 1. 两个运行层级

| 名称 | 生命周期 | 核心职责 |
|---|---|---|
| `AgentLoop` | 跟随应用运行时 | 创建、恢复、登记和销毁每个会话的运行器 |
| React Agent Loop | 跟随在线 Agent | 认领 Inbox 输入，执行 Turn 和 Step |

```text
AgentLoop
  ├─ 创建 React Agent Loop A → Session A
  ├─ 创建 React Agent Loop B → Session B
  └─ 恢复 React Agent Loop C → Session C
```

源码中，全局服务对应 `AgentLoop`，每个在线 Session 的循环实例对应 `ReactLoopAgent`。进程退出后在线运行器消失，Session 仍然持久；恢复 Session 时会创建新的运行器。

## 2. 系统组件与职责

![Agent Loop 的核心组件与工具](assets/07_AgentLoop核心组件与工具.svg)

React Agent Loop 使用 Inbox 获取输入，完成上下文组装、模型交互和工具执行，并把结果写回 Session。工具执行区域包含文件、搜索、命令、网络、交互和 Todo 等内层工具；Goal、Subagent、Workflow、Job 位于核心循环之外。

| 组件 | 关注的问题 |
|---|---|
| Inbox | 接下来还要处理哪些输入 |
| Session | 已经发生过什么 |
| 上下文组装 | 本轮应该给模型哪些提示词、历史和工具 Schema |
| 模型交互 | 模型决定继续调用工具还是给出回答 |
| 工具执行 | 检查权限并执行当前工具 |
| Projection | 运行时现在处于什么状态 |

Projection 不直接进入模型。业务状态需要变成 `tool/result`、`system/message` 或 `user/message`，才能重新进入模型历史。

## 3. Turn 与 Step 的嵌套关系

![外层 Turn 循环与内层 Step 循环](assets/07_Turn与Step嵌套循环.svg)

Turn 是外层循环，表示一次完整处理；Step 是内层循环，表示一次模型请求及该响应产生的工具执行。

```text
Turn
  ├─ Step 1：上下文 → 模型 → 工具 → 结果写回
  ├─ Step 2：重新组装上下文并继续
  └─ 不再需要 Step → Turn 结束
```

模型不会预先声明“这个任务固定有多少 Step”，运行器也不会提前计算 Step 总数。每次模型响应和工具结果都会产生新的继续或结束条件，下一步由运行器据此决定。

## 4. 一个 Step 如何执行

![React Agent Loop 的单步数据流与任务阶段](assets/07_ReactAgentLoop单步数据流.svg)

控制流和数据流分开表示：React Agent Loop 用虚线触发上下文组装；Session 向 Context Assembly 提供消息历史；Context Assembly 再把完整 Model Request 发送给模型。模型返回工具调用或最终回答，工具结果由运行器写回 Session。

以一个具体任务为例：

```text
用户：检查配置，修改模型名称，然后运行测试并汇报

Step 1：模型调用 read / grep，取得配置与测试入口
Step 2：模型调用 edit，修改模型名称
Step 3：模型调用命令工具，运行测试并读取结果
Step 4：模型不再调用工具，汇总最终回答
```

每个 Step 都从最新 Session 历史重新组装上下文，所以后续 Step 能看到前一步的工具结果。

## 5. Step 如何结束，Turn 如何停止

![Step 返回值三种分支](assets/07_Step返回值三种分支.svg)

| 本地 Step 控制结果 | 来源与运行器处理 |
|---|---|
| `null` | 模型产生了 tool-call，但本地工具批次汇总为 `result.concluded === false`；运行器开启下一 Step，让模型读取工具结果 |
| `{ kind: 'completed' }` | 本地运行器返回：模型没有产生 tool-call；或有 tool-call，且本地工具批次汇总为 `result.concluded === true` |
| `{ kind: 'max-tokens' }` | Provider 返回的完成原因为 max-tokens，本地运行器将它转换成 Step 控制结果 |

`next-step` 不是用户专属输入。它可以来自用户 steering、插件注入、工具附带的额外上下文，或 Turn 停止钩子追加的 steering。没有 next-step 时，工具调用本身仍可能触发下一 Step，因为模型需要读取刚写回 Session 的工具结果。

这里的 `kind` 不是模型输出的字段，而是本地 React Agent Loop 对当前 Step 的处理结论。模型只产生普通回答或 tool-call；运行器拿到模型响应后，才决定返回哪类 Step 控制结果。工具正常执行成功也只说明该工具调用完成，不会自动产生 `completed`。只有成功的工具结果显式带有 `concludesTurn` 标记时，本地工具批次才汇总为 `concluded: true`，运行器随后返回 `{ kind: 'completed' }`；没有这个标记时，即使工具成功执行，Step 结果仍是 `null`，下一 Step 仍会开启以读取 tool/result。

```text
本地工具代码调用 concludeTurn()
  → 该工具的执行结果携带 concludesTurn: true
  → 工具批次汇总 concluded: true
  → React Agent Loop 返回 { kind: 'completed' }

普通工具成功，但未设置 concludeTurn()
  → 结果没有 concludesTurn 标记
  → 工具批次汇总 concluded: false
  → React Agent Loop 返回 null，继续下一 Step

源码中的显式终端示例：
  Plan Mode 的方案审核被用户取消 → 本地工具要求结束当前 Turn
  结构化 Subagent 提交最终结构化结果 → 本地工具要求结束当前 Turn
  web_fetch、read、present 等普通工具正常返回 → 不自动结束当前 Turn
```

`result.concluded` 是工具批次结果中的内部布尔字段，不属于 `tool/result` 消息内容。`step/end` 事件只保存 `{ turn, step }`，也不会直接保存上面三种 Step 返回值；只有 Turn 结束时，`turn/end.reason.kind` 才记录 `completed` 或 `max-tokens`。

当前 Turn 结束后，如果 Inbox 还有 next-turn，就开启下一 Turn；否则 React Agent Loop 回到 idle。

## 6. 两个真实 Turn

本地真实 Session 中有两个连续的短 Turn，可以直接对应上面的循环机制：

| Turn / Step | 新增给模型的上下文 | 模型返回与行动 | 工具执行及 Event Log 结果 | 本地 Step 控制结果（来源） | 原始日志依据 |
|---|---|---|---|---|---|
| Turn 59 / Step 1 | `user/message：`“DeepSeek-V4 是多会发布的？” | `reasoning：`判断需要核实官方发布日期；　　　　`tool-call：`调用 `web_fetch`，URL 指向 DeepSeek 官方新闻页 `news260424`；　　　　本步没有 `text` 内容 | `tool/call 3570` 请求 DeepSeek 官方页面；`tool/result 3571` 返回 HTTP 200 和完整公告 | `null`（本地运行器）：本步有 tool-call，工具批次 `concluded=false` | `step/end 3572` 后直接出现 `step/start 3573`，没有 next-step 输入 |
| Turn 59 / Step 2 | `tool/result：`HTTP 200 的 DeepSeek 官方公告正文，包含 V4 发布日期、Pro / Flash 版本和 1M 上下文信息 | `reasoning：`确认 V4 预览版为 2026-04-24，并整理后续版本时间；　　　　`text：`返回发布日期、Pro / Flash 双版本、1M 上下文和完整时间线；　　　　本步没有 tool-call | 本 Step 无工具调用 | `{ kind: 'completed' }`（本地运行器）：本步没有 tool-call，未进入工具批次 | `step/end 3576`；`turn/end 3577 reason.kind = completed` |
| Turn 60 / Step 1 | `user/message：`“在 MD 里反而不好复制了，把 4 张图片单独给我吧。” | `reasoning：`判断用户需要独立图片交付物；　　　　`tool-call：`调用 `present`，一次提交四个图片路径及日期、场合说明；　　　　本步没有 `text` 内容 | `tool/call 3585` 提交四个图片文件；`deliverables/presented 3586` 登记交付物；`tool/result 3587` 返回四个已提供路径 | `null`（本地运行器）：本步有 tool-call，工具批次 `concluded=false` | `step/end 3588` 后直接出现 `step/start 3589`，没有 next-step 输入 |
| Turn 60 / Step 2 | `tool/result：`四个文件均已成功提供及其完整路径 | `reasoning：`确认四张图已交付，准备简短汇报；　　　　`text：`返回四个文件名、日期、场合和文件夹路径，并提出可复制到桌面根目录；　　　　本步没有 tool-call | 本 Step 无工具调用 | `{ kind: 'completed' }`（本地运行器）：本步没有 tool-call，未进入工具批次 | `step/end 3592`；`turn/end 3593 reason.kind = completed` |

最核心的跨 Step 关系是：Turn 59 的 Step 2 能看到 Step 1 的官方页面，是因为 `tool/result 3571` 已写入 Session；Turn 60 的 Step 2 能看到四张图已交付，是因为 `tool/result 3587` 已写入 Session。模型实际读取的是由 Session 派生出的消息历史。

原始 `tool/result` 中没有 `concluded` 字段，`step/end` 中也没有保存本地 Step 控制结果。表中 Step 1 的 `null` 是根据“有 tool-call、随后仍出现下一 Step，且没有额外 next-step 输入”推断；两个 Step 2 的 `{ kind: 'completed' }` 则是本地运行器在“没有 tool-call”路径上的直接结果，并与 `turn/end.reason.kind = completed` 一致。这两条真实轨迹没有走到“工具显式要求结束 Turn”的分支，因此不能把 Step 2 的 completed 理解成某个工具正常执行完成后的自动结果。

## 7. assistant/message 与 user/message 分类

按当前 DeepSeek 路由，`assistant/message` 主要有三类内容块：

| 块类型 | 含义 | 界面展示 | 下一轮上下文 |
|---|---|---|---|
| `text` | 面向用户的助手文本 | 直接显示为回复 | 进入消息历史 |
| `reasoning` | 与可见文本分离的思考内容 | 默认折叠，用户可展开 | 同模型续跑时可能原样传回 |
| `tool-call` | 模型请求调用工具，含工具名和 JSON 参数 | 显示为工具调用行或卡片 | 作为结构化工具调用进入消息历史 |

`user/message` 主要有三类内容块：

| 块类型 | 含义 | 界面展示 | 发给模型时的处理 |
|---|---|---|---|
| `text` | 用户输入文本或运行时上下文 | 普通文本消息 | 直接进入消息历史 |
| `image` | 用户添加的图片引用 | 图片附件或预览 | Vision 模型保留图片；纯文本模型改用占位文本 |
| `file` | 用户上传的文件引用 | 文件附件 | 投影成包含文件名、大小和只读路径的文本句柄 |

因此可以记成：

```text
assistant/message
  text + reasoning + tool-call

user/message
  text + image + file
```

`tool/result` 是独立的工具结果消息，不属于上面两类。DeepSeek 在序列化 user 消息时会省略其中的 `reasoning` 和 `tool-call` 块；这些块正常属于 assistant。
