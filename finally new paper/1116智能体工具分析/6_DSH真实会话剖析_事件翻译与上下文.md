# DSH 真实会话剖析：事件翻译与模型上下文

最后修改：2026-11-17 17:50（Asia/Shanghai）

本文从本机会话 `a0cfb04d-9b49-4592-a097-4f730188d05e` 截取真实记录。为了便于阅读，下面把 JSON 日志翻译成“某一步发生了什么”，保留原始 `seq`、事件类型、工具名和核心内容，不展示完整 JSON 外壳。

## 1. 会话主线

```text
Step 1–20   配置 SSH、调查远端环境，由用户选择 HomeBench
Step 21     创建第一份 Todo，共 4 项；检查项目和传输工具
Step 22–26  阅读代码和依赖，写环境脚本，通过 scp 上传
Step 27     更新第二份 Todo，共 5 项；开始安装 conda 依赖
Step 28–39  查找并修正硬编码路径，生成并执行冒烟测试
Step 40     更新第三份 Todo，共 6 项；Turn 1 随后结束
Turn 2      用户打断安装，Todo Projection 清空
```

## 2. 各事件类型分别做了什么

### 2.1 `turn/start`：一次完整处理开始

```text
seq 4：Turn 1 开始。
```

这是 Event Log 的执行边界事件，表示 Agent Loop 开始处理一批已认领输入。它本身不会作为聊天消息进入模型上下文。

### 2.2 `step/start`：一轮模型交互开始

```text
seq 146：Turn 1 的 Step 21 开始。
```

一个 Step 通常对应一次模型请求，以及模型在该请求中产生的工具调用。Step 结束时，Loop 再根据最新 Session 历史决定继续下一步还是结束 Turn。

### 2.3 `system/message`：系统提示词

```text
seq 7：系统写入身份说明：
       “You are an AI agent powered by DeepSeek Harness.”
       后续内容规定文件读取、命令执行、工具使用和回复规则。
```

这一条就是完整的系统提示词，共 7,041 个字符。它既进入 Event Log，也会通过 `deriveMessages()` 派生为模型消息历史中的 system 消息。

### 2.4 `user/message`：用户输入

```text
seq 8：用户说：
       “ssh -p <port> root@<host>连接控制一下。”
```

原日志包含服务器地址和端口，这里已脱敏。该事件会派生为模型消息历史中的 user 消息。

### 2.5 `assistant/message`：模型回复与工具调用

```text
seq 147：模型回复“明白。目标是把 HomeBench 上传到远端并配好环境”，
        同时在同一条助手消息中提出两个工具调用：
        1. todo_write：创建四项任务计划
        2. pwsh：检查项目目录和 rsync / scp / tar
```

模型侧的工具调用保存在这条 `assistant/message` 的内容中，并会进入后续 Message History。

### 2.6 `request/header`：模型配置与工具表

```text
seq 10：记录本次请求使用 deepseek-official / deepseek-flash，
        并列出自定义工具、文件工具、后台任务工具和 todo_write 等
        共 27 个当前可见工具。
```

它不是聊天消息。这里保存了本次请求的模型路由、请求参数和 27 个工具的定义及参数 schema；模型请求会把这份工具表与系统提示词、Message History 一起装入 Context Assembly。

### 2.7 `tool/call`：工具真正被调用

```text
seq 148：工具执行层记录 todo_write 被调用，
        参数中包含第一版四项 Todo。
```

这是工具实际执行的事实记录，不直接成为一条独立的模型消息。模型能从 `assistant/message` 中看到自己提出了这个工具调用。

### 2.8 `todo/write`：Todo 快照写入 Session

```text
seq 149：Todo 工具写入第一份完整列表：
        进行中：检查 HomeBench 项目结构与依赖
        待处理：确认传输工具并上传代码
        待处理：创建 conda 环境并安装依赖
        待处理：跑通入口脚本并回报结果
```

这条事件属于 Event Log，供 Todo Projection、UI 和回放使用。它不会作为单独聊天消息进入模型。

### 2.9 `tool/result`：工具结果返回模型

```text
seq 150：Todo 工具返回：
        “Updated todo list: 3 pending, 1 in progress, 0 completed.”
```

这是消息表面事件。它会通过 `deriveMessages()` 进入下一轮 Message History，模型据此知道 Todo 已经成功写入。

## 3. 哪些事件进入模型上下文，哪些只是业务状态

![Event Log 的四类事件](assets/06_EventLog四类事件_中英说明.svg)

四类事件都先写入 Event Log，差别在消费者：消息表面事件进入 `deriveMessages()`，执行事件驱动 Agent Loop，请求元数据参与 Context Assembly，业务状态事件交给 Projection。`tool/call` 不会直接成为消息；模型看到的工具调用来自 `assistant/message` 内部的 tool-call 块。

![四类数据如何组装成模型请求](assets/06_四类数据组装成模型请求.svg)

第二张图强调直接与间接关系：Message History、工具表和请求配置直接进入 Context Assembly；执行事件控制何时发起请求；Projection 结果提供给运行时、工具和 UI，需要先变成 `tool/result`、系统消息或用户消息，才能回到模型历史。

## 4. 系统提示词里的工具说明与工具 Schema 的区别

同一个工具名称会同时出现在系统提示词和工具表里，但两者承担不同职责。以这段会话中的 `read` 为例。

### 4.1 系统提示词：告诉模型应该怎么使用

`seq 7` 中的系统提示词原文有一段：

```text
Use the read tool — not shell commands like cat — to inspect text files.
Results include line numbers. Use offset and limit to continue reading
large files.
```

这段是行为规则：需要看文件时使用 `read`，不要用 `cat`；返回内容带行号；可以继续传入 `offset` 和 `limit`。它帮助模型决定何时使用 `read`、为什么使用 `read`。

### 4.2 工具 Schema：告诉模型和运行时“怎么调用”

`seq 10` 的 `request/header.tools` 中，`read` 的 Schema 可以翻译为：

```text
工具名：read
用途：读取 UTF-8 文本文件，返回带行号的内容

必填参数：
  file_path：要读取的文件路径

可选参数：
  offset：从第几行开始，默认 1
  limit：最多返回多少行，默认 2000
```

Schema 是机器可解析的调用合同，规定参数名称、类型、必填项和默认值。系统提示词里的文字无法代替这些结构化定义。

### 4.3 两者在模型请求中的关系

```text
seq 7 system/message
  = 使用规则：何时读、为什么读、不要使用 cat

seq 10 request/header.tools[read]
  = 调用合同：file_path、offset、limit 分别是什么

两者一起进入 Model Request
  → 模型知道“应该用 read”
  → 也知道“read 应该怎样传参数”
```

同一模型请求会同时携带系统提示词和工具 Schema。系统提示词可能提到很多工具名称，但只有 `request/header.tools` 中提供的工具定义，才构成当前可调用工具的机器接口。

## 5. 从 Event Log 到模型请求

以 Step 21 到 Step 22 为例：

```text
Step 21
  模型在 assistant/message 中提出 todo_write 和 pwsh
  → tool/call 记录实际执行
  → todo/write 保存 Todo 快照
  → tool/result 保存工具返回结果

Step 22
  Session.deriveMessages()
    取出 system/message
    取出 user/message
    取出 assistant/message 中的工具调用
    取出 tool/result
  → 形成 Message History

request/header 提供模型配置和当前工具表
  → Context Assembly
  → 发出 Step 22 的 Model Request
```

真实日志显示 `seq 154` 开始 Step 22，随后 `seq 155` 的模型回复选择继续调用 `read` 和 `grep`。这说明模型在 Step 22 已经通过 Message History 看到了 Step 21 的工具结果。

```text
Event Log：保存全部事实
Message History：从消息表面事件派生，给模型阅读
Model Request：运行时组装出的临时请求
```

## 6. Todo 计划的变化

第一版在 Step 21 创建，共 4 项。Step 27 的第二版共 5 项，变化如下：

| 第一版任务 | 第二版变化 |
|---|---|
| 检查本地项目 | 标记为已完成 |
| 确认传输工具并上传代码 | 上传完成后标记已完成，文字缩短为“上传代码” |
| 创建 conda 环境并安装依赖 | 变为进行中 |
| 跑通入口脚本并回报结果 | 改写为“跑通冒烟测试” |
| 无 | 新增“修正硬编码路径” |

所以第一版 4 项都有语义对应项，数量增加来自“修正硬编码路径”一个新任务。Todo 没有固定任务 ID，每次更新都提交完整列表，任务文字可以合并、拆分或改写。

Step 40 写第三版，共 6 项：路径修正变为已完成，并新增“写部署说明文档”。Turn 1 结束时，conda 安装仍进行中，冒烟测试和部署文档仍待处理。

## 7. Projection 得到的当前状态

```text
seq 149 todo/write → 第一份 4 项列表
seq 192 todo/write → 第二份 5 项列表
seq 280 todo/write → 第三份 6 项列表
seq 285 turn/end   → 仍显示第三份列表
seq 287 turn/start → Projection = null
```

Projection 不调用模型，只按事件顺序执行确定性折叠。`seq 287` 清空的是“当前 Todo 视图”，Event Log 里的三次 `todo/write` 和全部执行记录仍然存在，可以按事件类型直接查找、回放和检查。规则来源见 [Todo Projection 源码](<D:/D_coderesource/simuhome/agent projects/dsh/packages/todo/tool-todo/src/index.ts:120>)。
