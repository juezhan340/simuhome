# DSH 工具管理层级

分析对象为本地 DSH `master` 快照 `39163dd30f70`。这里的“管理层级”区分业务目标、执行控制、计划状态、编排方式和执行单元；同一对象在不同层出现时，只按它实际拥有的控制权归类。

## 1. 总层级

```text
L0 业务目标         Goal：最终完成什么，是否 active/paused/blocked/complete，已用多少 Round
                        ↓ 由 goal-round-driver 判断是否继续
L1 执行控制         Root Agent：决定当前调用哪些工具、是否继续委派、是否更新 Goal
                        ├─ Todo：Root Agent 的计划清单，只有状态，没有执行权
                        ├─ Workflow：一次子 Agent 编排运行，控制并发、pipeline、parallel 和结果汇总
                        ├─ Job：后台命令或后台 Workflow 的运行生命周期
                        └─ Team Task：Team mode 下多 Agent 共享的任务板
                                 ↓
L2 执行单元         Subagent：独立 Session 和工作上下文，执行被委派的任务
                        ↓
L3 具体能力         read / write / edit / bash / web / job 等工具
```

业务目标层最高的是 `Goal`，执行控制权最高的是 `Root Agent`。Goal 决定“为什么继续”，Root Agent 决定“现在做什么”；Goal 不直接调用 Todo、Workflow 或 Subagent。

## 2. 各层职责

| 层级 | 对象 | 管理职责 | 不负责 |
|---|---|---|---|
| L0 | `Goal` | 保存一个持久完成目标、phase、Round 预算、阻塞原因和自动续行资格 | 不执行工具，不维护计划清单，不编排 Subagent |
| L1 | `goal-round-driver` | 根据 Goal phase、activation、Round 剩余量和用户 steering 决定是否启动下一轮 Root Agent | 不选择具体工具 |
| L2 | `Root Agent` | 读取 Goal，调用 Todo、Workflow、Job、Subagent 和普通工具，最终判断 Goal 是否完成 | 不能绕过 Host 的沙箱、审批和工具限制 |
| L3 | `todo_write` | 保存当前 Agent 的完整计划列表及 `pending/in_progress/completed` 状态 | 不自动开始下一项，不更新 Goal，不共享给 Subagent |
| L3 | `workflow` | 执行一次 JavaScript 编排脚本，通过 `agent()` 启动 Subagent，返回最终 JSON | 不跨 turn 持久，不自动更新 Root Todo，不结束 Root Goal |
| L3 | `job_*` | 管理后台运行状态、增量输出、停止和失败 | 不判断业务目标是否完成 |
| L3 | `team_task_*` | Team mode 下保存共享任务的 owner、状态、依赖、写入范围和 revision | 不自动启动负责人，不替代 Todo 或 Goal |
| L4 | `Subagent` | 使用自己的 Session、上下文、Todo 和工具执行工作 | 不能创建或编辑 Root Goal，不能修改父 Agent 的 Todo |

Todo 和 Team Task 都只是状态记录；Workflow 是临时编排器；Job 是异步运行容器；Subagent 才是被编排的执行单元。Root Agent 是所有这些对象的实际调度中心。

## 3. 直接管理关系

| 发起者 | 控制动作 | 目标 | 关系 |
|---|---|---|---|
| Goal Round Driver | 发起下一轮 | Root Agent | 驱动续行 |
| Root Agent | 更新 | Todo | 直接管理 |
| Root Agent | 调用 | Workflow | 直接调用 |
| Root Agent | 启动 | Subagent | 直接委派 |
| Root Agent | 启动、读取、停止 | Job | 直接管理运行生命周期 |
| Workflow | `agent()` | Subagent | 直接启动、等待、清理 |
| Root / Team Agent | 创建、领取、完成 | Team Task | 共享状态管理 |

不存在以下直接关系：`Goal → Todo`、`Goal → Workflow`、`Todo → Workflow`、`Workflow → Root Todo`、`Subagent → Root Goal`。这些跨层对象通过 Root Agent 协调，彼此之间没有自动同步。

## 4. 四种容易混淆的“阶段”

| 概念 | 产生方式 | 持久性 | 是否控制继续 |
|---|---|---|---|
| Goal Round | `goal-round-driver` 为持久 Goal 发起的新 Root Agent 轮次 | 跨 turn、resume、fork、重启 | 是，受 `maxGoalRounds` 和 activation 限制 |
| Todo status | 模型调用 `todo_write` 提交整份列表 | 保存为 Session 状态 | 否，只表示计划状态 |
| Workflow phase | 脚本调用 `phase(title)` | 只在当前 workflow run/观察事件中 | 否，只是进度标签 |
| Pipeline stage | 脚本向 `pipeline(items, ...stages)` 传入阶段函数 | 只在当前脚本执行中 | 是否继续由 JavaScript 数据流决定 |

`workflow.meta.phases` 与 `phase()` 只用于 UI 和观察者；Workflow 真正等待全部结果的位置是 `await parallel(...)` 或 `await pipeline(...)`。

## 5. 一个完整任务的管理链

用户要求“完成全仓设备映射迁移并通过全量测试”时，各层按以下方式配合。

```text
Goal
  objective = 完成全仓迁移并通过全量测试
  maxGoalRounds = 8
        ↓
Goal Round Driver
  启动第 1 个 Goal Round
        ↓
Root Agent
  todo_write([
    扫描映射调用点       in_progress
    迁移 mapping schema  pending
    更新测试             pending
    运行全量测试         pending
  ])
        ↓
Root Agent 调用 Workflow
  phase("扫描")
  pipeline(files, file => agent("审查 " + file))
  phase("汇总")
  return agent("汇总所有扫描结果")
        ↓
Workflow 直接启动多个 Subagent
  每个 Subagent 审查一个文件并返回结果
        ↓
Workflow 返回最终 JSON
        ↓
Root Agent 更新 Todo
  扫描完成、迁移进行中
        ↓
Root Agent 启动后台 Job
  bash("pytest", run_in_background=true) → jobId
  job_output(jobId, wait=true)
        ↓
Root Agent 验证测试结果、更新 Todo
        ↓
Root Agent 调用 update_goal(action="complete")
```

这条链中，Workflow 成功只说明本次编排完成；Todo 全部完成只说明清单被标记完成；Job 完成只说明后台进程结束。三者都不会自动结束 Goal。Goal 完成需要 Root Agent 根据实际验收结果显式更新。

## 6. 权限与边界

| 对象 | 拥有的权限 | 关键边界 |
|---|---|---|
| Goal | 保存目标状态并触发持久续行资格 | 不执行工具；创建、编辑、暂停、恢复要求直接人类输入 |
| Root Agent | 调用 Root Session 可见工具，创建子 Agent，更新 Goal | 受 Session 沙箱、审批策略、工具限制和 Host 控制 |
| Subagent | 使用自己 Agent scope 内的工具和 Session | 权限范围在启动时固定；不能自行扩权，需要审批的操作自动拒绝 |
| Workflow | 控制自身启动的 Subagent 和运行资源 | 不能修改 Root Goal 或 Root Todo；不持久化脚本状态 |
| Job | 控制后台运行和停止 | 不携带业务目标语义 |
| Todo / Team Task | 保存计划或协作状态 | 不启动 Agent，不代替 Goal |

Goal 的直接人类权限由 `packages/goal/tool-goal/src/authority.ts` 检查：当前调用者必须是 Registry 中的 exact live Agent、处于 running 状态、是当前 initiator、存在 open turn，并且 `Session.origin !== "subagent"`，当前 Root turn 中还要有 `source.kind="user"` 的消息。因此普通 Subagent 不能创建或编辑 Root Goal。

工具可见性由 `Agent.ctx` 和 `ctx.tools.restrict()` 按 Agent 作用域控制；多个 restriction 取交集，scope 内注册的工具不受全局 restriction 遮蔽。Subagent 的权限 scope 在启动时固定，不能从内部扩大。沙箱和审批由 Session 级 `read-only`、`workspace-write`、`danger-full-access` 与 approval preset 另行限制，Root Agent 也不是无条件管理员。

## 7. 没有 Goal 的情况

Goal 是长期任务才启用的最高业务层。普通单轮任务直接从 Root Agent 开始：

```text
Root Agent
  ├─ Todo
  ├─ Workflow
  ├─ Job
  └─ 普通工具
```

只有需要跨多个模型 turn 持续推进时，才加入 `Goal → Goal Round Driver → Root Agent`。无论有没有 Goal，实际工具调用和委派都由 Root Agent 发起。

## 8. 结论

```text
Goal               最终目的地
Goal Round Driver  决定是否继续走
Root Agent         总调度员
Todo               当前路线清单
Workflow           一次批量委派方案
Subagent           执行工人
Job                后台运行容器
Team Task          多 Agent 共享工单
```

完整管理主线是 `Goal → Goal Round Driver → Root Agent → Todo / Workflow / Job / Team Task → Subagent → 具体工具`。Goal 是业务方向的最高层，Root Agent 是执行控制的最高层，两者不能混为同一个概念。
