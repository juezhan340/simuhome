# Goal、Subagent、Workflow 与 Job 的关系

最后修改：2026-11-20 22:08（Asia/Shanghai）

这四个对象经常一起出现在复杂 Agent 系统中，但它们管理的不是同一件事。Goal 保存长期完成目标；Goal Round Driver 在 Agent 空闲时决定是否为该目标再开一个 Turn；Subagent 是一条独立的 Agent Loop；Workflow 是一段编排多个 Subagent 的脚本；Job 是后台运行、输出和通知的容器。

## 1. 四类对象的总体关系

![Goal、Subagent、Workflow 与 Job 的分层关系](assets/12_Goal_Subagent_Workflow_Job_总览.svg)

最稳定的关系可以概括为：

| 对象 | 负责什么 | 不负责什么 |
|---|---|---|
| Goal | 保存 objective、phase、Round 预算和进度 | 不执行工具，不直接创建 Turn |
| Goal Round Driver | 在条件满足时向 Root Agent 排入新的 goal-round 输入 | 不控制 Turn 内有多少 Step |
| Subagent | 用独立 Session、Scope 和 Agent Loop 完成被委派任务 | 不自动成为 Root 的上下文副本 |
| Workflow | 用脚本编排多个 Subagent，并返回最终 JSON | 不是 Agent，不拥有 Goal 或 Todo |
| Job | 管理后台运行、输出、状态、取消和完成通知 | 不理解 Goal、计划或任务语义 |

Goal 位于 Turn 外层，因为它的作用是让同一个 Session 在多个 Turn 中继续推进长期目标。Subagent 和 Workflow 位于工具执行外层，因为它们会创建新的 Agent 工作。Job 位于运行生命周期旁边，因为它只管理“有工作在后台继续跑”。

## 2. Goal 与 Goal Round Driver

Goal 是一份持久的长期目标状态，不是 Todo 便签。它保存目标文本、`active / paused / blocked / complete` 阶段、已启动 Round 数、Round 上限和 revision。每次 Goal 变更都写入 Session，因此恢复 Session 后仍能重建目标。完成、暂停、阻塞和清空都会停止自动续行。

每个 Session 的 Goal 槽位只允许 0 或 1 条 current Goal，不支持并行 Goal，也没有子 Goal。不同 Agent 各自拥有独立 Session，因此可以各有一条 Goal，但它们不属于同一条 Goal 父子链。`clear` 会把当前槽位变回 `null` 并停止续行，Goal 的历史事实仍保留；只有空槽位或已经完成的 Goal 可以直接创建下一条 Goal，其他阶段要先恢复、完成或清空。

`active` 表示 Goal 仍需要推进，`paused` 表示等待用户恢复，`blocked` 表示存在明确阻塞，`complete` 表示目标已经完成。Goal 还有一个只在当前进程中有效的 activation：只有 `armed` 才允许 Driver 自动续行；Session 恢复或 fork 后，即使 Goal 仍是 active，也会先变成 disarmed，直到用户明确恢复。

![Goal 的单槽位结构、状态机与 Disarmed 原因](assets/12_Goal单槽状态机_Disarmed说明.svg)

Goal 的持久状态和 activation 是两层。目标文本、phase、Round 进度、revision 和 blocker 会在 Session 回放中保留；armed / disarmed 只存在于当前进程。恢复或 fork 会重新创建运行环境，因此续行必须重新获得用户授权。

`disarmed` 是自动续行的安全锁，不等于用户暂停。用户执行 pause、block、complete 或 clear 会停用它；Session 恢复、fork 或新 Driver 装载会重新建立运行边界，也会先停用；max-token、持久化失败、取消、Agent 卸载或运行时错误同样可能只把 activation 设为 disarmed，同时保留 Goal 的 active phase。此时 Goal 仍然存在，但 Driver 不会自行开启下一 Round，通常要等用户明确 resume。

![单轮 Goal Round 如何进入 Inbox 并开启 Turn](assets/12_GoalRound单轮路径与预留说明.svg)

Round Driver 不会直接控制 Step。它等待 Root Agent 完全 idle、后代 Subagent 结束、没有新的用户输入、Goal 仍为 active 且 armed，然后再向同一个 Agent 的 Inbox 排入一条 `<goal_round>` 用户消息。ReactLoopAgent 认领这条消息后，才开启新的 Turn。

```text
Goal active + armed
  → Root Agent idle
  → 排入 Goal Round 用户消息
  → 新 Turn
  → 模型、Step、工具照常运行
  → Root 汇报本轮结果
  → Goal 仍 active 时等待下一 Round
```

因此，Driver 能决定“是否开启下一 Turn”，不能决定“这个 Turn 内一定要跑几个 Step”。Step 仍由 ReactLoopAgent 根据模型响应、工具结果和 Inbox 推进。Goal Round 的用户消息只在真正进入模型 Step 后消耗一轮额度；被拒绝或过期的预留不消耗 Round。

一轮 Turn 快结束时，模型读取最新的文件、测试和工具结果，必要时调用 `get_goal` 获取当前 revision，再决定调用 `update_goal` 标记 complete、blocked，或保持 active。Turn 结束、Agent 回到 idle 后，Driver 只机械读取 phase、activation、Round 预算和 revision；它不会理解代码或测试是否真的通过。模型只在文本里说“完成了”而没更新 Goal 时，Goal 仍可能保持 active，Driver 之后会继续下一 Round。

![多轮 Goal Round 如何连续推进](assets/12_多轮GoalRound.svg)

Goal 的 Round 数不会预先固定。每轮 Turn 结束后，Driver 重新读取当前 Goal：仍为 active、armed 且预算未耗尽时，才继续下一轮；complete、paused、blocked、disarmed、取消、持久化失败、max-token 或 Round 上限都会停止。一个 Round 可以包含多个 Step，但 Round 本身是一条新的 Turn 输入。

Todo 与这里不同。Todo 只是 Session 内最新整份计划列表，模型可以随时整体替换；它不会开启 Turn，也不会因为全部 completed 就自动完成 Goal。Todo 更像模型给自己的便签，Goal 则是有阶段、revision 和续行策略的持久状态。

## 3. Subagent 与 Workflow：模型看到什么

![Subagent 与 Workflow 的工具和结果流向](assets/12_Subagent_Workflow模型交互.svg)

当前 Standard、PTC 和 Creator preset 都给 Root Agent 挂载了 `subagent`、`subagent_fork` 和 `workflow` 工具，额外还有 `send_message`、`list_agents` 等子 Agent 控制工具。实际可见性仍受当前 Scope、tool restriction 和 preset 影响。本机真实日志实际调用过 7 次 `subagent`，没有调用过 `workflow`；这表示 workflow 工具已存在但未被使用。

直接 Subagent 和 Workflow 是两种不同入口：

| 入口 | 模型提交什么 | 运行方式 | 父级拿到什么 |
|---|---|---|---|
| `subagent` | 一个独立任务提示 | 创建 Child Session、Scope 和 Agent Loop | 立即确认、后续消息或完成结果 |
| `subagent_fork` | 一个基于父级已完成历史的任务 | 同样创建独立 Child Agent | 与普通 Subagent 类似 |
| `workflow` | meta、JavaScript 脚本和 args | Workflow Engine 运行脚本并启动多个 Child | 前台最终 JSON，或后台 Job id |

普通 `subagent` 调用不会阻塞父 Agent 等待完成。它返回 `started subagent <name>` 后，Child 在自己的 Session 中运行；最终结果通过完成通知回到父会话。`subagent_fork` 会带父级已经完成的历史，普通 `subagent` 从独立任务开始。Child 的中间 transcript 留在 Child Session，父级不会自动收到完整过程。

Workflow 自身没有 Agent 身份。它只是脚本执行器和 Child Agent 编排器：

```text
Root 调用 workflow 工具
  → Workflow 脚本
      → agent() 启动 Subagent A / B / C
      → parallel / pipeline 组织数据流
  → 返回最终 JSON
  → Root 只看到 workflow tool/result
```

前台 workflow 会阻塞父 Turn，直到脚本和所有 Child 结束；脚本失败或取消不会伪装成部分成功。后台 workflow 立即返回 Job id，最终 JSON 通过 Job 完成通知和 `job_output` 到达 Root。只有一两项委派时，直接使用 Subagent 更合适；Workflow 面向需要明确脚本化编排的多个 Child。

两种方式都不自动完成 Goal。子树进展期间，Goal Driver 还会等待后代结束，避免在当前工作未收敛时开启下一 Goal Round。

## 4. Job：模型如何控制后台任务

![Job 的 Pull 与 Push 两条结果路径](assets/12_Job两条结果路径.svg)

Job 不是模型直接创建的业务对象，DSH 也没有通用 `job_start` 工具。模型必须在生产方工具里选择后台模式：例如调用 bash 时传 `run_in_background: true`，或调用 workflow 时传 `run_in_background: true`。生产方随后向 Job Registry 注册工作并返回 Job id；bash 返回 `started background job <id>`，workflow 返回 background、jobId 和 runId。这个启动确认本身就是一次 `tool/result`。

| 模型工具 | 作用 |
|---|---|
| `job_output` | 读取增量输出；可等待一段时间，但会因用户 steer 或超时提前返回 |
| `job_list` | 查看当前所有者可见的 Job、kind、状态和 label |
| `job_kill` | 请求取消运行中的 Job |

结果回到模型有两条路径。主动 Pull 时，模型调用上述工具，结果作为普通 `tool/result` 进入当前或下一 Step。自动 Push 时，Job 完成且结果尚未被读取，系统生成一条来源为 `tool-jobs` 的 `user/message` 通知；所有者忙碌时注入下一步，空闲时唤醒新 Turn。输出过大时，通知只携带摘要并要求模型用 `job_output` 读取完整结果。

Job 按启动它的 Agent Session 隔离。Root Agent 看不到另一个无关 Session 的 Job。一个 Job 可以跨 Turn 运行，状态从 running / stopping 进入 completed、killed 或 failed；输出同时有面向用户的只读观察流和面向模型的消费式读取。

Job 不理解 Goal、Workflow 或 Subagent 的业务语义。后台测试完成只说明进程结束；Root 仍需读取输出并调用 `update_goal`。后台 Workflow 完成只说明脚本返回了 JSON；它也不会自动完成 Goal。

## 5. 一个组合例子

假设目标是“修复所有失败测试并交付报告”。Root 可以先创建一个 active Goal，然后 Goal Round Driver 在每轮空闲后继续推进。第一轮 Root 用 Workflow 并行审查三个模块，Workflow 启动三个 Subagent 并返回结构化发现；随后 Root 启动一个后台测试 Job，继续整理其他结果；测试完成后 Job 通知 Root，Root 合并 Workflow 和 Job 的证据，写出报告并显式把 Goal 标记为 complete。

这个例子中每个对象各自只做一件事：

```text
Goal
  管理长期目标是否完成

Goal Round Driver
  在空闲时开启下一轮 Turn

Workflow
  把多个 Subagent 按脚本组织起来

Job
  让测试在后台运行并通知结果
```

停止边界也需要分开处理。Goal 的 pause、complete 和 block 停止自动续行；取消 Workflow 会取消本次脚本及其 Child Agent；停止 Job 只请求后台任务结束；取消 Root Turn 不等于删除 Goal。源码把这些状态和事件分开保存，正是为了避免一次取消或失败同时破坏多个层级的语义。
