# 从 Sandbox 概念到 DSH 运行机制

最后修改：2026-11-20 18:22（Asia/Shanghai）

“Sandbox”在计算机里是一组关于隔离边界的承诺，并没有统一的实现。有人把它理解为“随便改，最后恢复”；有人把它理解为“只能在某个目录里写”；也有人把它理解为容器、虚拟机或受限进程。它们都叫 Sandbox，但能做什么、会留下什么、如何恢复并不相同。本文先把这个概念讲清楚，再说明 DSH Agent Harness 当前实现的到底是哪一类，以及它怎样阻止 Agent 影响工作区之外的文件。

## 1. Sandbox 到底是什么

可以把 Sandbox 先理解成一个限制影响范围的边界。真正需要追问的是下面四个问题：

```text
它限制什么资源？
  文件 / 进程 / 网络 / 设备 / 工具能力

它怎么形成隔离？
  副本 / 快照 / 容器 / 虚拟机 / 路径检查 / 受限进程

哪些修改会保留？
  工作区 / 挂载卷 / 临时目录 / 远端机器

失败后怎么恢复？
  自动回滚 / Git / 备份 / 丢弃副本 / 手工修复
```

不同技术经常共用一个名字：

| 例子 | 这个 Sandbox 实际在做什么 | 是否自动回滚 |
|---|---|---|
| 测试虚拟机 | Agent 在整台虚拟机的副本里运行，完成后销毁整机 | 配置快照时可以 |
| 一次性容器 | 容器的可写层与宿主分离；结束容器时该层可以丢弃 | 挂载卷和工作区不一定回滚 |
| 浏览器进程 Sandbox | 限制网页进程读取任意本地文件和启动进程的能力 | 它主要防越权，不负责撤销网页里的修改 |
| Agent Harness 文件 Sandbox | 只允许工具修改工作区或临时目录，拒绝越界写入 | 工作区内修改会真实保留 |
| 远端执行环境 | 命令在远端机器执行，本地文件不直接受影响 | 远端机器上的修改仍可能保留 |

你原先的理解适用于第一类，也就是**临时副本或事务型 Sandbox**：

```text
原始环境
  → 建立副本或快照
  → Agent 在副本里修改、运行、失败
  → 提交需要的差异，或者丢弃整份副本

结果是：
  失败尝试可以整体消失
```

DSH 当前实现的主要是另一类，也就是**权限围栏或进程隔离型 Sandbox**：

```text
真实 Session 工作区
  → 允许创建、修改和删除文件
  → 工作区外的写入被路径检查或操作系统后端拒绝

结果是：
  越界写入没有发生
  工作区内已经发生的修改会真实保留
```

所以“Sandbox”这个词本身不保证回滚。是否回滚取决于是否另有快照、Git、挂载方式或一次性工作区。

![副本型 Sandbox 与权限型 Sandbox 的区别](assets/11_Sandbox概念与工作区示例.svg)

## 2. Agent Harness 中的 Sandbox 在保护什么

Agent 的任务通常同时涉及项目文件和宿主系统。以“修改 `D:\project\config.json`，然后运行测试”为例，工作区内的 `config.json`、测试缓存和工作区临时文件属于允许修改的范围；`D:\other\config.json`、用户主目录中的其他项目以及 `C:\Windows` 属于工作区外部，应被当前文件写入边界拦住。这里的 Session 工作区就是 Session Header 记录的 `cwd`，它指向宿主上的真实目录。两个 Session 可以共享同一个 cwd，因此它们在 `workspace-write` 下看到并修改的是同一批真实文件。

DSH 用三种模式表达文件效果范围。`read-only` 保留读取能力，拒绝文件和目录变更；`workspace-write` 允许修改 Session 工作区、显式额外授权目录和后端临时区域；`danger-full-access` 绕过文件 Sandbox，直接使用 Harness 进程及其宿主用户的权限。`workspace-write` 并不会阻止读取工作区外当前用户可读的文件，也不限制网络；这些能力需要单独的安全机制。

| 模式 | 工作区内 | 工作区外 | 是否自动回滚 |
|---|---|---|---|
| `read-only` | 可读，不可写 | 可读，不可写 | 没有写入，因此无需靠回滚防越界 |
| `workspace-write` | 可读可写，修改会保留 | 通常可读，不可写 | 不自动回滚 |
| `danger-full-access` | 可读写 | 按宿主用户权限读写 | 不自动回滚 |

Agent Scope 与这一层需要分开理解。Scope 和 Tool Registry 决定当前 Agent 是否看得见 `pwsh`、`write`、`edit` 等工具；Sandbox Policy 决定这些工具成功发起调用后能产生哪些文件效果。Scope 不能代替路径围栏，Sandbox 也不会让一个不可见的工具重新出现在 Tool Schema 中。这层关系在 [8_DSH_AgentScope作用域与真实会话剖析.md](8_DSH_AgentScope作用域与真实会话剖析.md) 中有单独分析。

因此 DSH Sandbox 提供的容错空间是“工作区外写入不会发生”和“隔离后端不可用时失败关闭”，它不负责工作区内的撤销。Agent 把 `config.json` 改坏后，文件已经真实改变，需要利用 Git diff、备份或人工修改恢复；要让整个尝试都便于丢弃，应把一次性工作区副本设为 Session cwd，再在副本里使用 `workspace-write`。任务失败时丢弃整份副本即可。

## 3. DSH 如何实现 Sandbox

DSH 当前使用同宿主文件效果策略。受限命令仍与 Harness 共享宿主内核，大部分文件系统仍可读；文件写入范围根据当前 Session 的策略被收窄。Sandbox 在 DSH 中属于横切执行能力，并非与 Agent、Session 并列的运行对象：Agent Scope 先限定工具可见性，工具层再解析当前 Session 的 Sandbox Policy，文件工具与命令执行器随后走各自的强制路径，结果最终写回 Session。

![DSH Sandbox 从 Scope 到两类执行](assets/11_DSH_Sandbox实现关系_执行分叉.svg)

| 组件 | 负责什么 | 不负责什么 |
|---|---|---|
| Agent Scope | 当前 Agent 的局部工具、提示词、监听器和生命周期 | 不保存 Sandbox mode、工作区根或批准结果 |
| Tool Registry | 沿 Scope 链合并并限制工具，生成模型可见工具集合 | 不包装命令，不检查文件路径 |
| Sandbox Policy | 合并一次性批准模式、Session 模式和部署默认值，并确定工作区根 | 不执行文件操作 |
| Shell 或文件工具 | 校验参数、解析逐调用策略、渲染结果 | 不自行提升权限 |
| Sandbox Provider | 把命令 argv 包装成平台隔离方式 | 不决定用户是否批准 |
| Approval | 对一次更宽权限请求作操作级批准 | 不改变长期 Session 模式 |
| Permission Preset | 组合长期 Sandbox mode 与 Approval policy | 不拥有执行逻辑 |

Sandbox Policy 的优先级是一次性批准模式高于 Session 最后一条 `sandbox/mode` 事件，后者高于部署默认值。工作区根通常来自 Session 创建时记录的不可变 cwd；切换 Session 模式后，下一次受限调用会重新解析并应用新策略，已经运行中的进程不会被追溯修改。

所有进入这条执行路径的有副作用工具都会先解析一份 standing policy，不会在每次普通执行前先询问是否批准。Session 的模式、用户选择的 Preset 和部署默认值共同形成这份标准策略；没有更宽请求时，工具直接按标准策略执行。只有模型在收到拒绝后明确请求严格更宽的 `sandbox_permissions` 时，Approval 才介入；批准得到的是当前调用的一次性覆盖，之后该覆盖被消费，Session 的长期模式不会改变。用户提前选择的长期权限则属于 Preset 与 Session mode，走另一条路径。

命令执行路径会先把原始 `bash -c` 或 PowerShell argv 交给进程 Sandbox Provider，runner 完成隔离环境准备后再 spawn。命令运行期间，系统内核对它及其派生进程的文件访问持续检查，不需要每一步都停下等待用户批准。Linux 主要使用 bubblewrap，必要时使用 Landlock；macOS 使用 Seatbelt；Windows 使用受限令牌和 ACL 写入授权；远端执行器在远端主机验证路径。每次执行还会报告 `full` 或 `partial` 强制执行，以及本次是否发生拒绝或 runner 故障。没有可用后端时，受限模式必须失败关闭。

| 后端 | 主要限制方式 | 需要保留的边界说明 |
|---|---|---|
| Linux | 只读宿主根、可写绑定、必要时 Landlock | 旧 Landlock ABI 可能只能部分执行 |
| macOS | Seatbelt 允许读取并用写入规则限制文件效果 | 依赖系统提供的策略引擎 |
| Windows | 复制并降级子进程令牌，交叉检查工作区写入 SID/ACL | 硬链接等场景属于部分强制执行 |
| 远端 | 在远端机器执行命令并验证远端路径 | 本地不直接受影响，远端修改仍可能保留 |

文件系统 Sandbox 单独处理写、编辑、补丁、删除和移动。它并不跳过策略：变更目标会先重新解析规范化路径，检查是否位于工作区、额外可写根或临时区域，然后才执行这一次文件操作；移动操作同时检查源和目标。读取和列目录保持可用。该层是 Harness 可信代码对模型提供路径做包含性检查，适合围栏文件工具，运行任意不可信代码仍需依赖进程 Sandbox、容器或虚拟机。

Sandbox 拒绝和 Approval 是两个相邻但独立的机制。Sandbox 拒绝表示当前模式不允许某个文件效果；模型只有在真实拒绝后才可以用最窄的更宽模式和解释理由请求一次重试，只有 `allowed-once` 会放行。长期 UI 选择通过 Permission Preset 同时写入 `sandbox/mode` 与 `approval/policy`；一次性批准只覆盖当前调用，不延长为 Session 的长期权限。

## 4. DSH 真实会话中的故障与批准

本机 Session `session-352f99c3-dcdc-40b4-b49b-a7e38351e537` 提供了真实的 Windows ACL 故障链。会话一开始使用 `workspace-write`，但 Windows ACL runner 在准备写入授权时失败，第一条 `pwsh` 命令没有 spawn。模型随后加载平台诊断技能，再以 `danger-full-access` 和中文理由请求一次修复执行，用户批准后脚本才运行。

![DSH 真实 Sandbox 故障、批准与模式切换](assets/11_DSH_Sandbox真实故障时序.svg)

| Turn / Step | 实际发生 | 对应机制 |
|---|---|---|
| Step 1 | `pwsh` 返回 `SetNamedSecurityInfoW failed ... grantWrite(...)` | runner 准备失败，命令没有运行，也没有退化成完整权限直通 |
| Step 2 | 模型加载 `diagnose-windows-sandbox-acl` | Harness 提供针对该平台故障的诊断流程 |
| Step 4 | 模型请求 `danger-full-access` 并解释原因 | 修复 ACL 需要受限令牌无法完成的权限 |
| 执行前 | `approval/asked seq 46`、`approval/decided seq 47` | 用户只批准这一条修复命令 |
| 修复执行 | `command/run seq 49`、`tool/result seq 56` | 一次性升权被消费，脚本产生真实修改与报告 |
| 同一时间段 | `permission/preset seq 50`、`sandbox/mode seq 51`、`approval/policy seq 52` | 用户另行改变了 Session 长期模式 |
| Step 5 | 列工作区和 Git 检查成功 | 后续调用进入新的长期策略 |

这份日志展示的是 runner 准备失败，不能解释成路径被 Sandbox 正常拦截。策略拒绝表示隔离层运行并阻止了某个文件效果，runner 失败表示隔离环境没有建立成功，普通命令失败则表示 Sandbox 允许执行但命令自身返回非零退出码。截至本次检索，本机 36 个 DSH Session 日志中没有找到面向模型的真实 `[sandbox: file access denied under ...]` 或 `FS_SANDBOX_DENIED` 策略拒绝记录。

## 5. 对端侧 Agent 的设计启示

对手机、Jetson 或智能家居 Agent，最清楚的设计方式是把能力、边界、批准和恢复分开。Agent Scope 决定当前角色有没有文件、命令、网络和设备控制工具；Sandbox Policy 决定这些工具执行时允许影响哪些文件、设备和进程；Approval 决定某一次更敏感的操作是否放行；Git、备份、一次性工作区和设备影子状态负责失败后的恢复。四层可以组合，职责不能互相替代。

```text
Scope       决定“能不能发起”
Sandbox     决定“能碰到什么”
Approval    决定“这一次要不要放行”
Git / 快照  决定“坏了怎么回来”
```

我们的端侧 Sandbox 首先应阻止 Agent 误改系统目录、其他项目和无关设备。允许模型大胆尝试时，再把任务放进一次性工作区、设备影子状态或可回滚快照；仅靠当前 DSH 文件 Sandbox 无法提供“所有修改最终都能撤销”的事务语义。

论文和系统说明还需要准确写出边界：DSH Sandbox 当前约束文件写入效果，网络和读取隔离不在同一个承诺内；Windows ACL 与旧 Landlock 可能只是部分强制执行；真实工作区内的修改会持久保留。失败关闭保证的是不悄悄越过隔离，恢复能力需要由外层持久化机制承担。
