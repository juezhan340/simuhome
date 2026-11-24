# DSH `read` 工具：从模型调用到下一轮上下文

分析对象：`D:\D_coderesource\simuhome\agent projects\dsh`。

源码快照：DSH `master` 分支，提交 `39163dd30f703a79079e2d2446545cff3c453738`。

## 0. 先给结论

你的理解大体成立：`read` 最终确实会把文件内容变成一条工具结果，再放进下一轮模型上下文。

完整主线如下：

```text
模型看到 read 工具和参数说明
  ↓
模型给出 file_path、offset、limit
  ↓
DSH 校验参数
  ↓
ctx.fs 解析路径，stat 一次
  ↓
根据文件大小选择整文件读取或流式读取
  ↓
扫描文本，只保留请求的行窗口
  ↓
给窗口加行号、截断提示和续读 footer
  ↓
记录这次读取到的文件版本
  ↓
统一工具管线校验并渲染结果
  ↓
结果写入 Session 的 tool/result
  ↓
下一轮请求用 deriveMessages() 把它投影成 tool 消息
  ↓
模型看到读取结果，决定继续读、编辑或回答
```

所以可以把它理解成：

```text
read
  = 文件读取
  + 路径与文件类型校验
  + 行窗口
  + 内容上限
  + 模型可读格式
  + Session 历史事件
```

它没有做 embedding、向量检索或文档切块。模型给出明确文件路径，`read` 返回该文件的受控窗口。

下面沿着一次真实调用，从第一步走到最后一步。

## 1. 模型先看到 `read` 是什么

`read` 在 DSH 中是一个正常注册的模型工具，入口在：

```text
packages/fs/tool-fs/src/read.ts
```

注册时，模型先看到三部分：

```text
工具名
  read

描述
  Read a UTF-8 text file and return line-numbered content.

参数
  file_path: string
  offset?: number
  limit?: number
```

参数含义：

| 参数 | 模型需要决定什么 |
|---|---|
| `file_path` | 读哪个文件 |
| `offset` | 从第几行开始，`1` 表示第一行 |
| `limit` | 这次最多返回多少行 |

这里没有“文档 ID”“语义搜索词”或“向量 top-k”。
模型需要先知道目标路径，`read` 才负责把文件内容取回来。

DSH 在工具命名和字段风格上参考了已有 Agent 的常见约定。仓库文档明确写到：

```text
参数使用 snake_case，与 Claude Code 和现有 harness 工具 schema 一致。
```

源码注释还明确把读取格式称为：

```text
OpenCode-style line-numbered text block
```

因此“后来的设计参考了已有工具”这个判断有直接源码证据。

## 2. 注册 `read` 时，系统提示词同时告诉模型怎样使用

只给一个工具 schema 还不够。DSH 还注入了一段读取指导：

```text
Use the read tool — not shell commands like cat, sed, head, or tail —
to inspect text files. Use offset and limit to read a line range or
continue a large file.
```

它要解决的问题是：

```text
文件当然可以用 cat 读
  ↓
但 cat 不提供统一下限、上限、行号、续读语义和结构化观察
  ↓
所以 Agent 被引导使用 read
```

这样模型的一次读取会进入统一的工具执行管线，而不是产生一段无法统一解释的 shell stdout。

## 3. 模型调用后，参数先被校验

模型给出参数后，`parseReadArgs()` 先做第一轮检查：

```text
file_path 不能是空白字符串
offset 必须是正整数
limit 必须是正整数
limit 不能超过部署配置的最大值
```

三个上限来自 `packages/fs/tool-fs/src/index.ts` 的默认配置：

| 配置 | 默认值 | 控制内容 |
|---|---:|---|
| `readLimit` | `2000` 行 | 一次返回的最大行数 |
| `readMaxLineLength` | `2000` 字符 | 任意一行最多保留多长 |
| `readMaxBytes` | `51200 bytes` | 返回行文本的合计字节上限 |
| `readStreamMinSize` | `10 MiB` | 达到该大小后改用流式读取 |

到了这一步，模型只是在请求一个文件窗口，文件还没有被读取。

## 4. `file_path` 先变成文件系统里的真实目标

下一步不是直接打开文件，而是先解析路径：

```text
模型给 file_path
  ↓
ctx.fs.resolve()
  ↓
按 Session 当前工作目录解析
  ↓
得到 FsTarget
```

随后执行一次 `stat`：

```text
ctx.fs.stat(target)
```

这次 `stat` 同时拿到三个关键信息：

```text
文件是否存在
文件类型是否为普通文件
文件大小和当前版本
```

失败路径在真正读取前就结束：

```text
文件不存在
  → 记录 fs/observed absent
  → 返回 FS_NOT_FOUND

目标是目录或其他非普通文件
  → FS_NOT_REGULAR_FILE

目标是普通文件
  → 继续读取
```

路径解析、沙箱许可和可访问目录由 `ctx.fs` 后端负责。
`read.ts` 不自己拼接绝对路径，也不自己判断某个目录是否允许访问。

到这里，模型要读的目标才真正确定。

## 5. 文件到手后，先决定整读还是流式读取

DSH 根据 `stat` 返回的大小选择读取方式：

```text
文件大小未知
  → streamText()

文件大于等于 10 MiB
  → streamText()

普通小文件
  → readText()
```

文件大小未知时也走流式路径，原因很直接：某个文件系统后端如果不返回 `size`，工具不能假想文件一定很小。

这一步的输出仍然是文本 chunk，还没有形成给模型的最终结果。

## 6. 文本 chunk 被扫描成一个有边界的行窗口

`buildWindow()` 位于：

```text
packages/fs/tool-fs/src/read-render.ts
```

它接收文件 chunk，逐段扫描换行：

```text
读取一个 chunk
  ↓
找其中的 \n
  ↓
把换行前的内容加入当前行
  ↓
当前行完成
  ↓
更新总行数
  ↓
判断该行是否落在 offset/limit 内
  ↓
检查单行长度和总字节上限
  ↓
保留或跳过
  ↓
继续扫描下一行
```

这里有三个经常被忽略的细节。

第一个细节是总行数。

即使已经达到输出字节上限，DSH 仍会继续扫描完剩余文件。这样 footer 可以告诉模型文件实际有多少行。

```text
输出已经满
  → 不再加入新的返回行
  → 继续计数 totalLines
```

第二个细节是单行长度。

如果文件里有一整段没有换行的巨型文本，当前行缓存最多只保留：

```text
readMaxLineLength + 1
```

默认是：

```text
2000 + 1 字符
```

这样既能判断这行确实超长，又不会因为一整段无换行内容把内存持续撑大。

模型最终会看到类似：

```text
... (line truncated to 2000 chars)
```

第三个细节是 CRLF。

如果输入行尾是 `\r`，读取时会把它去掉，所以 Windows 文件不会在模型输出中产生额外脏字符。

到这里，结果已经从“文件字节流”变成了：

```text
返回行窗口
每行带原始行号
文件总行数
是否因为字节上限而截断
```

这一步只生产结构化窗口，还没有生成最终模型文本。

## 7. 结构化窗口被格式化成模型可连续阅读的信封

`formatReadOutput()` 把上一步的窗口变成固定结构：

```text
<path>/absolute/path/to/file.ts</path>
<type>file</type>
<content>
101: const x = 1
102: const y = 2
103: console.log(x + y)

(Showing lines 101-103 of 5000. Use offset=104 to continue.)
</content>
```

这个格式同时解决了四件事：

```text
路径
  告诉模型读的是哪个文件

行号
  后续理解、编辑和引用都可以定位

窗口
  告诉模型这次实际看到了哪些行

footer
  告诉模型后面还有没有内容，以及下一次 offset 是多少
```

footer 有三个分支：

```text
还有后续行
  (Showing lines A-B of T. Use offset=B+1 to continue.)

达到字节上限
  (Output capped. Showing lines A-B. Use offset=B+1 to continue.)

已经到文件末尾
  (End of file - total T lines)
```

这里形成了连续阅读协议。
大文件不需要一次塞进上下文，模型可以按 footer 继续调用。

## 8. 文本格式化以后，工具还记录了本次文件版本

读取成功后，`read` 发出：

```text
ctx.emit('fs/observed', target, {
  kind: 'present',
  version: info.version
}, exec)
```

这一步指向后续修改流程。

如果部署启用了 `fs-observation-policy`，流程会变成：

```text
read 记录当前文件版本
  ↓
后续 write / edit 检查该文件是否已读
  ↓
再检查读取后文件是否已变化
  ↓
没有读过       → FS_NOT_OBSERVED
  ↓
版本已经变化   → FS_STALE_VERSION
  ↓
版本仍然一致   → 允许进入修改流程
```

DSH 当前 base 配置把该策略默认关闭。
代码仍然保留观察事件，因此开启策略时无需重写 `read`。

到这里，工具执行主体已经完成，接下来进入所有工具共用的输出管线。

## 9. canonical value 先经过统一输出校验

`execute()` 返回的是结构化 JSON：

```json
{
  "path": "/absolute/path/to/file.ts",
  "offset": 101,
  "lines": [
    { "number": 101, "text": "const x = 1" },
    { "number": 102, "text": "const y = 2" }
  ],
  "totalLines": 5000
}
```

DSH 把这个返回值称为工具输出契约中的 canonical value。

它不会立刻把任意对象交给模型，而是进入统一管线：

```text
execute() 返回 canonical JSON
  ↓
snapshotToolValue()
  拒绝不能无损 JSON 序列化的值
  ↓
validateJsonSchemaValue()
  按 output.schema 校验
  ↓
output.render()
  生成模型可读 ContentBlock[]
  ↓
output.presentationMeta()
  生成可回放的 UI 卡片数据
```

`read` 的 `output.render()` 调用的就是前一步的 `formatReadOutput()`。
因此结构化窗口与模型文本之间边界很清楚：

```text
canonical value
  执行语义使用

content
  模型读取使用

meta
  UI 回放和 read card 使用
```

`read` 的 meta 保存路径、行窗口、总行数和语言提示。
Web UI 回放时可以直接用这些结构化数据重建 read card，不需要重新读磁盘。

到这里，模型可读的 `content` 已经生成，但它仍在工具执行管线内。

## 10. 工具结果写入 Session

工具批处理完成后，`packages/core/tools/src/batch.ts` 写入：

```text
session.append('tool/result', {
  turn,
  step,
  message: createToolResultMessage({
    callId,
    content,
    isError,
  }),
  meta,
})
```

Session 记录的是：

```text
一条 tool/result 事件
  role = tool
  toolCallId = 对应的 read 调用
  content = 带行号和 footer 的模型文本
  meta = UI 回放用结构化窗口
```

前一步的 `tool/call` 记录模型给出的参数，这一步的 `tool/result` 记录读取结果。
两者通过 `callId` 配对。

到这里，工具结果已经持久化。
它还没有主动“推给模型”，模型会在下一轮请求组装时重新看到它。

## 11. 下一轮请求从 Session 重新派生上下文

Agent Loop 组装下一次模型请求时执行：

```text
const boundaryMessages = session.deriveMessages()

request = {
  ...model config,
  messages: boundaryMessages,
  tools: active tool schemas,
}
```

`deriveMessages()` 位于：

```text
packages/core/session/src/index.ts
```

它会按 Session surface 顺序把事件投影成模型消息：

```text
system/message
developer/message
user/message
assistant/message
tool/result
```

`read` 的结果就在最后的 `tool/result` 位置进入模型历史。

完整上下文路径是：

```text
read 参数
  → tool/call
  → read 执行
  → tool/result
  → deriveMessages()
  → Message[]
  → 下一次 LLM request
```

因此你的“塞进上下文”理解成立。
进入上下文的对象是一条与工具调用配对的 tool result 消息。

## 12. 结果进入上下文后，会持续占用后续请求

模型看到 read 结果后，可以：

```text
直接回答
继续读下一页
读取别的文件
执行 edit/write
运行命令
```

无论接下来做什么，这条成功的 `tool/result` 都会保留在 Session 历史中。

```text
第一次后续请求
  携带 read 调用和结果

第二次后续请求
  仍携带 read 调用和结果

之后的请求
  继续携带
```

直到上下文压缩、工具结果被替换，或者会话结束。

因此单次读取上限需要同时看成两类限制：

```text
执行边界
  一次调用最多读 2000 行、50 KiB 行文本

上下文边界
  读取结果会反复发送直到 compaction
```

`51200 bytes` 统计的是返回行文本与换行。
行号前缀、`<path>` 信封和 footer 还有少量固定开销。

这也解释了 DSH 为什么在 system prompt 中反对用 `cat` 全量读取：
任意 shell 输出缺少同样的窗口控制和结果契约。

## 13. 文本读取走主流程，图片在工具入口处分叉

DSH 没有把图片逻辑塞进文本 `read`。

模型工具面里有两个相邻入口：

```text
read
  UTF-8 文本
  行号窗口

read_image
  PNG / JPEG / WebP / GIF
  图片附件
```

`read_image` 的链路是：

```text
检查扩展名或文件签名
  ↓
检查当前模型是否声明 image input
  ↓
检查附件存储是否接受该媒体类型
  ↓
按字节上限读取
  ↓
持久化图片附件
  ↓
记录 fs/observed
  ↓
返回文本信封 + image block
```

如果当前模型不支持图片输入，工具会在附件写入前拒绝。
这个顺序避免先产生图片附件，再在模型路由处失败。

图片结果进入 Session 后，同样会在后续请求中反复计费。
内容寻址只能去重存储，不能减少每次请求的图像 token。

到这里，文本和图片两条读取链都完成了。

## 14. 为什么 `read` 可以并发

`read` 声明：

```text
isConcurrencySafe: () => true
```

原因是读取不会修改文件内容。
它唯一改变的状态是同步记录当前文件版本。

并发读取多个文件时，风险主要落在之后的写操作：

```text
多个 read 并发
  → 各自记录观察版本

read 与后续 guarded write 竞争
  → write 在目标锁内重新检查版本
  → 版本陈旧时拒绝并要求重新读取
```

并发安全依赖版本检查，而不是全局暂停所有读取。

## 15. 整条链里，模型能看见什么

DSH 对模型可见面和内部执行面做了严格分层。

```text
模型可见
  name
  description
  parameters

执行内部
  output schema
  render
  execute
  presentationMeta
  presentCall
  presentResult

运行时内部
  FsTarget
  文件版本
  AbortSignal
  tool execution token
```

工具注册表生成模型 schema 时，只发送前三项。
执行函数、输出 schema 和 UI presenter 不会进入模型工具表。

调用取消通过 `exec.signal` 传入 `stat`、`readText` 和 `streamText`。
工具必须观察或转发取消信号，并在已完成工作收敛后才结算。

## 16. 这条执行链解决了什么问题

| 设计 | 解决的问题 |
|---|---|
| 固定 schema | 模型不用猜怎样表达读取请求 |
| system guidance | 模型不会优先绕到 `cat`、`sed`、`head` |
| 路径统一解析 | 沙箱和 Session cwd 由文件系统后端统一处理 |
| 一次 `stat` | 同时完成类型检查、大小路由和版本记录 |
| 流式读取 | 大文件或未知大小文件不会整体进内存 |
| 行窗口 | 大文件可以连续分页阅读 |
| 单行缓存上限 | 无换行巨型文本不会持续撑大内存 |
| footer | 模型知道当前窗口和下一次 offset |
| canonical value 与 content 分离 | 程序、模型、UI 各取所需 |
| Session tool/result | 参数、结果和错误都能持久化与 replay |
| `fs/observed` | 可接入先读后改与版本防护 |
| 并发标记 | 多文件读取可以同时进行 |

## 17. 这条执行链的代价

| 代价 | 具体表现 |
|---|---|
| 总行数需要扫描完整个文件 | 即使只返回十行，也要得到准确总行数 |
| 信封有固定 token 开销 | 路径、类型、内容和 footer 都是额外文本 |
| 大文件需要多轮调用 | 模型要理解 `offset` 分页 |
| 结果会持续留在历史 | 每次后续请求都会重复发送 |
| 前端与模型各有一套投影 | `render` 与 `presentationMeta` 需要同步维护 |
| 观察策略默认关闭 | 当前发行配置下，先读后改版本防护需要另外开启 |

## 18. 对我们 smart-home MCP 的直接启发

我们的 `observe_home`、`inspect_room`、`inspect_device` 面对的是同一种上下文问题：

```text
工具结果进入模型上下文
  ↓
全屋快照会在后续请求中反复发送
  ↓
设备多、属性多时 token 很快膨胀
```

可以沿用 DSH 这条主线：

```text
模型给范围参数
  room_id / device_id / fields / offset / limit
  ↓
工具在统一后端解析并校验目标
  ↓
固定数据结构
  ↓
模型只看当前需要的状态窗口
  ↓
返回 continuation 或 next query 提示
  ↓
完整结构单独保存为 UI/replay meta
  ↓
tool/result 写入 Session
```

对智能家居最值得采用两点：

```text
1. observe_home 先返回房间和设备目录
   具体设备状态按需 inspect_device 展开

2. inspect_device 返回 observed_at 与版本
   execute_action 基于最新观察执行，再做状态回读
```

## 19. 源码索引

```text
主执行链
  packages/fs/tool-fs/src/read.ts
    第 15 行   READ_LIMIT = 2000
    第 21 行   STREAM_MIN_SIZE = 10 MiB
    第 69 行   注册 read guidance
    第 78 行   注册 read tool
    第 137 行  execute()
    第 141 行  resolveRegularReadTarget()
    第 148 行  buildWindow()
    第 163 行  emit fs/observed
    第 173 行  presentResult()

  packages/fs/tool-fs/src/read-render.ts
    第 11 行   READ_MAX_LINE_LENGTH
    第 14 行   READ_MAX_BYTES
    第 111 行  buildWindow()
    第 152 行  formatReadOutput()

  packages/fs/tool-fs/src/read-target.ts
    第 19 行   resolveRegularReadTarget()
    第 24 行   ctx.fs.resolve()
    第 25 行   ctx.fs.stat()

统一输出管线
  packages/core/tools/src/pipeline.ts
    第 560 行附近
      schema 校验、render、presentationMeta

写入 Session
  packages/core/tools/src/batch.ts
    第 256 行  session.append('tool/result')

下一轮上下文
  packages/core/session/src/index.ts
    第 1079 行 deriveMessages()

  packages/core/agent-loop/src/agent.ts
    第 734 行  boundaryMessages = session.deriveMessages()
    第 743 行  messages: boundaryMessages
```
