# DSH 与 Codex：模型真正拿到的工具有哪些

本文只统计“框架通过模型请求暴露给模型的工具”，也就是模型在每一轮真正看到的 `name`、`description` 和参数 schema，以及调用后返回什么。CLI 斜杠命令、宿主内部服务、UI 按钮、后台调度器本身都不算工具。

核验时间：2026-10-27。

```text
DSH
  repo   deepseek-ai/deepseek-harness
  branch master
  commit 22ddee3792402c3e70ec5f86a63c3e3e895a2f60

Codex
  repo   openai/codex
  branch main
  commit 2cab11ca40aad193382348a7bda46da2fc47596a
```

两套框架都允许部署继续叠加 MCP、插件、连接器和动态工具，因此不存在一份跨部署永远不变的工具表。下面的 DSH 基线取 shipped `standard` preset；Codex 基线取 `codex-core` 的工具注册与路由规则，并明确标出需要配置或模型能力才出现的工具。

## 1. 核心判断

```text
DSH
├─ 工具首先是一份可执行 Definition
├─ 文件、搜索、任务、目标、Web 都有独立 JSON 工具
├─ 每个 Agent 按 preset 装配自己的 ToolSet
└─ 可切换 Native 执行器或 PTC：由一个 run_code 统一嵌套调用其他工具

Codex
├─ 工具首先是一个 ToolSpec 和可执行 Runtime
├─ 主操作面收得很窄：持久 shell + freeform apply_patch
├─ MCP 和插件工具可进入 Deferred，由 tool_search 按需发现
└─ Exposure 决定工具直接可见、延迟可见、只在 Code Mode 可见或完全隐藏
```

最直观的差别在文件操作：

```text
DSH 的模型
  glob → grep → read → edit / write
  每次看到的是独立 JSON Schema

Codex 的模型
  exec_command 中运行 rg / sed / cat 等命令
  修改文件调用 freeform apply_patch
```

DSH 把通用 coding-agent 能力拆成更细的模型工具；Codex 把读文件和搜索合并进 shell，把修改文件单独提炼成 grammar 约束的补丁工具。两者都能完成同类任务，但模型的动作空间和 token 成本结构不同。

## 2. “模型可见工具”到底包含什么

DSH 的 `ToolDefinition` 同时包含模型字段和执行字段，但发给模型前只保留白名单字段：

```text
ToolDefinition
├─ name                 → 模型可见
├─ description          → 模型可见
├─ parameters           → 模型可见 JSON Schema
├─ output.schema        → 执行器校验，不直接发送
├─ execute              → 宿主函数，不发送
├─ render               → 执行后转成模型内容，不发送
├─ timeoutMs            → 宿主策略，不发送
└─ isConcurrencySafe    → 调度策略，不发送
```

对应入口是 `agent_program/dsh/packages/core/tools/src/index.ts` 的 `schemas()`，它把当前 ToolSet 投影成模型请求里的 `ToolSchema[]`。

Codex 用 `ToolSpec` 描述模型可见项，用 `ToolExecutor` 描述执行项：

```text
ToolSpec
├─ Function     普通 JSON function tool
├─ Namespace    命名空间下的多个 function/custom tool
├─ Freeform     由语法而非 JSON 约束输入
├─ ToolSearch   搜索延迟加载的工具元数据
└─ WebSearch    由模型服务托管执行的 Web Search 工具

ToolExecutor
├─ spec()                 返回模型可见定义
├─ tool_name()            返回稳定身份
├─ exposure()             返回曝光面
└─ handle()               执行调用
```

对应入口是 `agent_program/codex/codex-rs/tools/src/tool_spec.rs` 与 `agent_program/codex/codex-rs/tools/src/tool_executor.rs`。

## 3. DSH 的模型工具面

### 3.1 从插件到模型请求

```text
agent preset
   ↓ 选择 persona、文件、shell、web、subagent、todo 等插件
各插件调用 ctx.tools.register(ToolDefinition)
   ↓
ToolRegistry 按 Agent scope 合并工具
   ↓ 应用 allow / deny restriction
   ↓ 应用 each-step when 条件
ResolvedToolSet
   ↓ schemas()
模型请求 tools: [name, description, parameters]
   ↓ 模型返回 tool call
Native executor
或
PTC executor 的 run_code 程序
   ↓
canonical JSON value → render → 模型可见结果
```

DSH 的 tool catalog 当前收录 70 个唯一模型可见工具名。它们不代表每个 Agent 同时拿到 70 个；preset、scope、条件、服务是否挂载都会裁剪。

### 3.2 `standard` preset 的主要工具

| 能力组 | 模型可见名称 | 关键参数 | 调用与返回语义 |
| --- | --- | --- | --- |
| Shell | Unix 为 `bash`，Windows 为 `pwsh` | `description`、`command`、`workdir?`、`timeoutMs?`、`run_in_background?` | 每次调用新进程执行，返回 stdout/stderr；超时可转后台 job。 |
| 文件 | `read`、`write`、`edit`、`read_image` | `file_path`；编辑还需 `old_string`、`new_string`、`replace_all?` | `read` 返回带行号文本，`read_image` 返回图片内容，`write` 整体覆盖，`edit` 做唯一字面量替换。 |
| 搜索 | `glob`、`grep` | `pattern`、`path?`；`grep` 另有 `include?` | 使用随包 ripgrep，不经过 shell；`grep` 最多返回 250 条匹配。 |
| 后台任务 | `job_output`、`job_list`、`job_kill` | job id；`job_output` 可设置 `wait` 与 `timeout_ms` | 后台 shell、终端发送、工作流共用同一套 job 控制面。 |
| Web | `web_search`、`web_fetch` | 搜索为 `queries[1..4]`；抓取为 `url` | 搜索返回摘要与来源 URL，抓取返回解码后的 HTTP(S) 文本。 |
| 会话规划 | `todo_write` | 完整 `todos[]`，每项含 `content`、`status` | 每次提交替换完整任务列表，属于当前 Session 状态。 |
| Goal | `create_goal`、`get_goal`、`update_goal` | objective、goal id、revision、action 等 | 支持跨自动续轮持续工作；修改和结束受调用权限约束。 |
| 计划模式 | `exit_plan_mode` | `plan` Markdown 全文 | 只在 plan mode 接受执行；用户可批准或要求继续修改。 |
| 定时任务 | `schedule_create`、`schedule_update`、`schedule_delete`、`schedule_list` | 时间表达式、任务内容、schedule id | 到期消息恢复原 Session，属于 Agent 的持久调度状态。 |
| Skill | `skill` | `name` | 按目录中的精确名称加载完整 skill 说明。 |
| 委派 | `list_subagent_models`、`subagent`、`subagent_fork` | 通常为 `description`、`prompt`、`cwd?`；可带模型选择 | 立即返回 child id；`subagent` 使用 fresh context，`subagent_fork` 继承父级已完成历史。 |
| 子 Agent 控制 | `list_agents`、`send_message`、`interrupt_agent` | `agent_id`，可选 `scope` 或 `message` | `send_message` 可引导运行中的子 Agent，也可启动或恢复空闲子 Agent。 |
| 批量编排 | `workflow` | `script`、`meta`、`args?`、`run_in_background?` | 模型写 JavaScript 编排大量子 Agent；脚本本身没有文件、网络和 Node API。 |
| 用户交互 | `ask_user_question` | `questions[1..3]`，每题可带 2 至 3 个选项 | 阻塞等待用户选择或自由输入。 |
| 交付物 | `present` | `files[]`，每次通常 1 至 2 个，最多 4 个 | 将已有文件声明为最终交付物，宿主在轮次结束时展示。 |
| 插件管理 | `plugin_manager` | action、target、enabled、版本与风险字段 | Web/Desktop 具备 profile context 时才公开；变更影响同一 profile 的全部会话。 |

### 3.3 MCP 和可切换执行器

配置 MCP server 后，DSH 增加两类表面：

```text
共享资源工具
├─ list_mcp_resources
├─ list_mcp_resource_templates
└─ read_mcp_resource

MCP server 自有工具
└─ mcp__<serverName>__<rawToolName>
```

没有配置 MCP server 时，这些工具和对应提示词区段都不出现。MCP 工具保留远端输入 schema，调用结果可以投影文本和受支持图片；远端 `isError` 会形成真实失败，不会伪装成成功。

PTC 模式改变执行器而不改变业务能力：

```text
Native 模式
模型直接调用 read / grep / web_search / ...

PTC 模式
模型只调用 run_code(code, description)
程序内使用 await tools.read(...) 等绑定
```

因此 `run_code` 的价值是让模型少发多轮工具调用、把循环和并行编排写进程序；底层工具仍走同一 ToolRegistry 和策略流水线。

## 4. Codex 的模型工具面

### 4.1 从 Registry 到模型请求

```text
Session + TurnContext + ModelInfo
   ↓ build_tool_router()
Core Sources
├─ shell
├─ MCP resources
├─ utility tools
└─ collaboration tools
   ↓
MCP tools
Extension tools
Dynamic tools
   ↓ 分配 Exposure
Direct / Deferred / CodeModeOnly / Hidden
   ↓ build_model_visible_specs()
模型请求 ToolSpec[]
   ↓ 模型调用
ToolRouter → Runtime → ToolOutput
```

Codex 将“工具已经注册”和“模型当前看得见”彻底分开。这个区分比单纯的 tool list 更关键：

```text
Direct
  首轮 model request 就声明

Deferred
  不出现在首轮 tools，通过 tool_search 搜索后才进入下一次请求

CodeModeOnly
  只允许模型在 exec 程序里调用，不进入普通 function list

Hidden
  可被内部派发，但对模型完全不可见
```

### 4.2 主要核心工具

| 能力组 | 模型可见名称 | 关键参数 | 调用与返回语义 |
| --- | --- | --- | --- |
| 持久 Shell | `exec_command` | `cmd`、`workdir?`、`tty?`、`yield_time_ms?`、`max_output_tokens?`、`shell?`、`login?` | 在 PTY 或普通管道中启动命令；未结束时返回 `session_id`。 |
| Session 输入 | `write_stdin` | `session_id`、`chars?`、`yield_time_ms?`、`max_output_tokens?` | 向已有 exec session 写输入；空 `chars` 等于轮询新输出。 |
| 文件修改 | `apply_patch` | Freeform Lark grammar，不接收 JSON 对象 | 用 `*** Begin Patch` 等语法增加、删除、更新文件；比普通文本替换拥有更强结构约束。 |
| 计划 | `update_plan` | `explanation?`、`plan[]`；每项有 `step`、`status` | 更新任务清单；同一时刻最多一项 `in_progress`。由配置决定是否注册。 |
| 用户输入 | `request_user_input` | `questions[1..3]`，每题含 id、header、question、options | 仅特定模式可用；等待用户选择后继续。 |
| 权限 | `request_permissions` | `permissions`、`reason?`、`environment_id?` | 请求文件或网络权限；是否注册由 feature 和托管策略决定。 |
| 图片 | `view_image` | `path`；部分模型另有 `detail: high / original` | 读取本地图片并返回 data URL 或图片内容。 |
| Web | `web_search` | 无本地 JSON function schema；由 Responses API 托管 | 搜索模式控制 cached、indexed、live；模型服务返回搜索结果与引用。 |
| MCP 资源 | `list_mcp_resources`、`list_mcp_resource_templates`、`read_mcp_resource` | server、cursor、uri | 仅在存在 MCP server 或 Code Mode Only 时注册；优先读资源，不先走 Web。 |
| 工具发现 | `tool_search` | `query`、`limit?` | 用 BM25 搜索 Deferred 工具元数据；命中的工具在下一轮模型请求出现。 |
| 子 Agent V1 | `spawn_agent`、`send_input`、`resume_agent`、`wait_agent`、`close_agent` | 目标 agent、任务、消息、等待时长等 | 位于 `multi_agent_v1` namespace；用于创建和操作子线程。 |
| 子 Agent V2 | `spawn_agent`、`send_message`、`followup_task`、`wait_agent`、`interrupt_agent`、`list_agents` | 任务名、消息、目标、超时 | 部署启用 V2 时改为扁平函数面；支持发送、续跑、中断和发现。 |

### 4.3 Deferred MCP 与动态工具

Codex 的 MCP server 可以向模型贡献工具，也可以在 server 或 App 配置中省略某些 exposure：

```text
MCP server
├─ Direct
│    └─ 首轮直接声明函数或 namespace
├─ Deferred
│    └─ 只保留搜索元数据
│       tool_search("calendar create event")
│       → 下一轮出现 calendar.create_event
└─ Omit
     └─ 该曝光面不提供
```

当模型支持 search tool 且存在可发现工具时，Codex 才加入 `tool_search`。这条路径主要解决连接器和大型 MCP server 的工具目录膨胀问题。DSH 当前的核心策略是直接注册 scoped tools 或走 PTC；其 MCP 文档没有采用同样的统一 Deferred + BM25 搜索机制。

### 4.4 Code Mode

Codex 还有一套实验性的 `Code Mode`：

```text
普通模式
模型逐个调用 exec_command / apply_patch / MCP tools

Code Mode
模型调用 exec(source)
程序内嵌套调用允许的工具
长任务返回 cell_id
之后调用 wait(cell_id)
```

当前模型可见入口是：

```text
exec
  输入为 JavaScript 源码，可带 // @exec: 控制行
wait
  参数为 cell_id、yield_time_ms、max_tokens、terminate
```

它与 DSH PTC 的研究方向相同：把多步工具调用移入程序。但 Codex 的 Code Mode 标记为 under-development，默认 feature 关闭；DSH PTC 也属于可切换执行器，不是所有 preset 的默认路径。

### 4.5 条件性辅助工具

核心路由还会按 feature、model catalog 和会话类型加入少量辅助工具：

| 模型可见名称 | 出现条件 | 作用 |
| --- | --- | --- |
| `sleep` | `sleep_tool` feature 与时间配置同时满足 | 主动等待一段时间。 |
| `clock` | 当前时间提醒或模型 catalog 声明支持 | 获取当前时间。 |
| `new_context_window` | `TokenBudget` feature | 请求建立新上下文窗口。 |
| `get_context_remaining` | `TokenBudget` feature | 查询剩余上下文预算。 |
| `request_plugin_install` | Apps、Plugins、Tool Suggest 同时启用 | 请求安装能解决当前任务的插件。 |
| `list_available_plugins_to_install` | 使用 list presentation 的插件建议路径 | 列出候选插件。 |
| `image_gen.imagegen` | 图片生成后端与当前模型满足条件 | 生成图片。 |

这些工具属于产品能力和会话状态控制，不应与 shell、文件、MCP 等通用执行工具放在同一层比较。

## 5. 逐类对照

| 语义能力 | DSH | Codex | 实际差异 |
| --- | --- | --- | --- |
| 命令执行 | `bash` 或 `pwsh` | `exec_command`，配合 `write_stdin` | DSH 每次新进程；Codex 默认持久 exec session，可持续轮询和写入。 |
| 文本读取 | `read` | `exec_command` 内运行 `cat`、`sed`、`rg` | DSH 有稳定结构化 schema；Codex 依赖 shell 命令和提示词约束。 |
| 文件创建/覆盖 | `write` | `apply_patch` 或 shell 重定向 | DSH 的 whole-file 写入更直接；Codex 主路径强调可审阅补丁。 |
| 文件编辑 | `edit` | `apply_patch` | DSH 是 JSON 字面量替换；Codex 是带 Lark 语法的 freeform 补丁。 |
| 文件发现 | `glob` | `exec_command("rg --files ...")` 等 | DSH 工具结果有明确上限和溢出文件；Codex 由 shell 输出和 executor 截断策略处理。 |
| 内容搜索 | `grep` | `exec_command("rg ...")` | DSH 最多 250 条并可按文件分组；Codex 完全交给 shell 与 rg。 |
| 图片查看 | `read_image` | `view_image` | 两边都把图片作为模型内容返回；Codex 可请求原始分辨率。 |
| Web | `web_search` + `web_fetch` | 托管 `web_search` | DSH 的 fetch 是独立客户端工具；Codex 核心没有通用 `web_fetch` function。 |
| 任务清单 | `todo_write` | `update_plan` | DSH 每次提交完整 todo 列表；Codex 用 pending/in_progress/completed 三态计划。 |
| 计划审批 | `exit_plan_mode` | 无同名核心工具 | DSH 把计划提交作为工具调用；Codex 的 Plan mode 由会话交互控制。 |
| 长期目标 | `create_goal/get_goal/update_goal` | 无同名核心工具 | DSH 支持自动续轮；Codex 主要依赖 thread/task 生命周期。 |
| 定时任务 | `schedule_*` | 核心 registry 无同名工具 | DSH 将调度作为标准 preset 工具面；Codex App 的 automations 属于上层产品能力。 |
| 用户提问 | `ask_user_question` | `request_user_input` | 两者都是阻塞式结构化问答，字段写法不同。 |
| 权限升级 | shell 参数与工具策略 | `request_permissions` + shell approval | Codex 把权限请求单列为工具；DSH 的批准链路主要挂在具体执行器与策略上。 |
| Subagent | fresh `subagent`、继承历史 `subagent_fork` | V1 namespace 或 V2 扁平工具 | 两边都支持创建、等待、消息、中断；DSH 额外提供 workflow 脚本批量编排。 |
| MCP | 直接注册 scoped MCP tool | Direct 或 Deferred，可经 `tool_search` | DSH 工具名前缀固定为 `mcp__server__tool`；Codex 允许 namespace 化与延迟发现。 |
| 程序化编排 | `run_code` PTC | `exec` / `wait` Code Mode | 目标相近，默认启用状态都依赖配置。 |
| 交付物 | `present` | 无同名核心工具 | DSH 显式声明最终文件；Codex 通常直接在回复中链接或由上层产品展示。 |

## 6. 三个具体调用例子

### 6.1 定位并修改一个函数

```text
DSH
glob(pattern="**/*.ts")
  → grep(pattern="buildToolRouter", include="*.ts")
  → read(file_path="/repo/src/router.ts", offset=120, limit=80)
  → edit(file_path=..., old_string=..., new_string=...)

Codex
exec_command(cmd="rg -n 'build_tool_router' .")
  → exec_command(cmd="sed -n '1180,1380p' codex-rs/core/src/tools/spec_plan.rs")
  → apply_patch(*** Begin Patch ... *** End Patch)
```

DSH 为每一步提供了可解析的字段和结果上限；Codex 把多项操作收进 shell，模型需要根据命令输出自行决定下一步。

### 6.2 接入智能家居 MCP

```text
DSH 配置 home MCP server 后
模型直接看到：
  mcp__home__observe_home
  mcp__home__control_device
  mcp__home__get_device_state

Codex 将 home MCP 设为 Deferred 后
模型先看到：
  tool_search
调用：
  tool_search(query="smart home observe device control")
下一轮才看到命中的 home 工具
```

DSH 的路径适合固定、可信、每次都需要的工作接口；Codex 的路径适合大量连接器和选择性加载。智能家居 benchmark 若只允许少量核心工具，可以借鉴 DSH 的显式 domain tools；若允许安装大量连接器，则 Codex 的 `tool_search` 更能控制首轮 schema token。

### 6.3 委派独立检查

```text
DSH
subagent(description="Review protocol layer", prompt="...")
  → 返回 agent_id
send_message(agent_id="...", message="优先检查 MCP error path")
interrupt_agent(agent_id="...")

Codex V1
multi_agent_v1.spawn_agent(...)
multi_agent_v1.send_input(...)
multi_agent_v1.wait_agent(...)

Codex V2
spawn_agent(task_name="protocol_review", message="...")
send_message(target="protocol_review", message="...")
interrupt_agent(target="protocol_review")
```

三者都把子代理当作独立会话。DSH 明确区分 fresh 与 fork；Codex 的 V1/V2 则主要区分 namespace、续跑和消息语义。

## 7. 对 SimuHome 智能体接口的直接启发

第一，把宿主能力与领域能力分层。DSH 和 Codex 的内置工具都只解决 shell、文件、Web、MCP、子代理等通用动作；智能家居的 `observe_home`、`control_device`、`inspect_room` 应继续通过 MCP tools 或插件注册，不能塞进框架核心。

第二，核心 benchmark 应优先暴露有 schema 的领域工具。若模型拿到 shell，它可以通过 `curl` 绕开 Home Assistant MCP 的语义、审批和日志，最终得分无法证明“工具选择能力”。DSH 的 `glob/grep/read` 与 Codex 的 `apply_patch` 说明：稳定动作应尽量有稳定 schema；Codex 虽以 shell 为中心，也用 `apply_patch` 对高风险写操作做了专门收口。

第三，工具结果需要区分 canonical value 与模型文本。DSH 已把完整 JSON 值、模型内容、展示元数据分开；Codex 也把 `ToolOutput` 与模型投影分开。SimuHome 的温度、设备状态和事件时间线若只返回一行自然语言，后续 RL 与回放无法可靠校验；应保留结构化状态，再生成简短模型视图。

第四，动态工具加载应作为评测变量。DSH 的 per-agent preset 与 Codex 的 `tool_search` 会改变模型在第一轮可见的 schema。比较不同模型时，需要固定工具集合、曝光方式和 schema 版本；否则同一条任务可能因为 MCP 工具被 Direct 或 Deferred，出现不同的上下文长度和工具选择难度。

## 8. 源码依据

| 结论 | 源码位置 |
| --- | --- |
| DSH 模型字段白名单与 ToolRegistry | `agent_program/dsh/packages/core/tools/src/index.ts` |
| DSH ToolDefinition 执行、输出与策略字段 | `agent_program/dsh/docs/subsystems/tools.zh.md` |
| DSH shipped standard preset 的插件集合 | `agent_program/dsh/packages/bundle/web-app/presets/standard.patch.yml` |
| DSH 通用 base 的 shell、文件、Web、Goal、Subagent 配置 | `agent_program/dsh/packages/bundle/base/cordis.patch.yml` |
| DSH 70 个已发布工具名及 JSON Schema | `agent_program/dsh/docs/tool-catalog.zh.md` |
| DSH MCP 工具命名与注册语义 | `agent_program/dsh/packages/mcp/mcp-client/README.md` |
| Codex ToolSpec 的 Function、Namespace、Freeform、ToolSearch、WebSearch | `agent_program/codex/codex-rs/tools/src/tool_spec.rs` |
| Codex Direct、Deferred、CodeModeOnly、Hidden 曝光面 | `agent_program/codex/codex-rs/tools/src/tool_executor.rs` |
| Codex core、MCP、extension、dynamic 工具装配 | `agent_program/codex/codex-rs/core/src/tools/spec_plan.rs` |
| Codex shell 工具 schema | `agent_program/codex/codex-rs/core/src/tools/handlers/shell_spec.rs` |
| Codex freeform apply_patch grammar | `agent_program/codex/codex-rs/core/src/tools/handlers/apply_patch_spec.rs` |
| Codex 托管 Web Search 定义 | `agent_program/codex/codex-rs/core/src/tools/hosted_spec.rs` |
| Codex tool_search 定义 | `agent_program/codex/codex-rs/core/src/tools/handlers/tool_search_spec.rs` |
| Codex Code Mode 的 exec 与 wait | `agent_program/codex/codex-rs/core/src/tools/code_mode/execute_spec.rs`、`wait_spec.rs` |
| Codex 多 Agent 工具组 | `agent_program/codex/codex-rs/core/src/tools/handlers/multi_agents_spec.rs` |

## 9. 边界

本文验证的是主分支源码中的工具定义与装配规则，没有启动两套完整产品并逐项调用全部工具。真实部署仍可能因模型能力、用户配置、MCP server、插件、权限策略和 feature flag 改变实际工具表；尤其是 Codex 的 Direct/Deferred 选择与 DSH 的 per-agent preset，必须以具体会话的首次模型请求为准。
