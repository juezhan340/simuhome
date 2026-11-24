# DSH 模型请求、缓存与 Compact

最后修改：2026-11-20 20:07（Asia/Shanghai）

本文围绕三个问题展开：DSH 一次模型请求由什么组成，前缀缓存为什么能复用，以及 `compact` 如何改变模型可见历史并影响缓存。分析基于本地 DSH `master` 快照 `39163dd30f70`、真实会话缓存记录和 Provider 官方文档。

## 1. 模型请求与缓存基础

模型可见内容可以分成四部分：

| 内容 | 作用 | 进入请求的位置 |
|---|---|---|
| System Prompt | 身份、规则和工具使用说明 | messages / system |
| Message History | 用户、助手和工具结果等对话消息 | messages |
| Tool Schema | 工具名、参数和返回合同 | tools |
| Request Config | provider、model、effort、max tokens | 顶层请求参数 |

![Model Request 的组成部分](assets/09_模型请求的组成部分.svg)

Session Event Log 是消息和工具结果的事实来源；System Prompt Sources 经组装进入系统提示词；Tool Registry 负责生成当前 Agent 可见的工具 Schema；请求配置则决定模型、输出上限和推理参数。

### 1.1 Tool Schema 与缓存顺序

DSH 内部请求对象有 `messages`、工具历史和 `tools` 等部分，但真正发往 Provider 的 JSON 字段顺序，不等于模型内部的 Token 顺序。

Anthropic 官方给出的缓存前缀层级是：

```text
Tools
  → System Prompt
  → Messages
```

修改顶层 Tool Definitions 会使 Tools 之后的 System 和 Messages 缓存一并失效。DeepSeek 的兼容接口实现了 Messages 协议子集，但其公开缓存文档只规定“完整 Token 前缀匹配”，没有公开内部层级表。

因此应区分：

```text
不正确：
  把完整 Tool Schema 挪到消息历史末尾

正确：
  稳定工具定义保留在稳定前缀中
  新增能力通过延迟工具和消息追加完成激活
```

### 1.2 前缀缓存匹配

DeepSeek 上下文硬盘缓存按完整 Token 前缀匹配：

```text
请求 1：System + Tools + User 1
请求 2：System + Tools + User 1 + Assistant 1 + User 2
```

请求 2 可以直接复用请求 1 的旧前缀，只重新计算新增后缀。若重写早期 System、Tools 或 Message，变化点之后的缓存都不能继续完整匹配。

![前缀缓存命中与失效](assets/09_前缀缓存命中与失效.svg)

### 1.3 DSH 的缓存友好更新

DSH 在系统提示词和工具发生变化时，尽量减少对早期前缀的重写：

```text
System Prompt 局部更新
  → 保留头部系统提示词
  → 新 system 内容作为历史中的更新消息追加

新增工具
  → 稳定工具声明继续保留
  → 延迟工具和激活信息进入后续消息
```

![DSH 的缓存友好更新策略](assets/09_DSH缓存友好更新策略.svg)

真实父会话 `session-6314ae84-c292-49b2-aef4-bb9e76a6549b` 的连续请求显示了前缀复用：

| Event seq | 未命中输入 Token | 缓存读取 Token |
|---:|---:|---:|
| 27 | 965 | 8,576 |
| 33 | 943 | 9,600 |
| 45 | 1,147 | 10,752 |
| 53 | 197 | 12,160 |
| 61 | 6,550 | 12,928 |

每个 Step 都会在 DSH 内重新组装请求对象，但 Provider 仍会按完整 Token 前缀做缓存匹配。重新组装本身不会破坏缓存，真正破坏缓存的是请求前部的内容变化。

## 2. Compact 在 DSH 中的正确定位

DSH 的 `compact` 不是模型可调用的普通 Tool。源码能力清单明确写着：不存在面向模型的 Compact Tool。

```text
模型可见工具面
  没有 compact / compact_context

用户可以调用
  /compact

运行时可以触发
  自动 Token 压力压缩
  上下文溢出恢复

程序可以调用
  compactRegion()
```

![DSH Compact 的入口与执行链路](assets/09_Compact入口与执行链路.svg)

### 2.1 三个入口

`CompactionEngine` 对外提供三个操作：

| 操作 | 入口 | 用途 |
|---|---|---|
| `compactIfNeeded` | 自动压力或 Context Overflow | 只在需要时压缩 |
| `compactNow` | 用户 `/compact` | 空闲会话立即压缩一次 |
| `compactRegion` | 程序调用 | 压缩明确选中的历史范围 |

自动压缩在 `agent/pre-step` 中检查下一次请求的 Token 压力。Provider 返回 `CONTEXT_WINDOW_EXCEEDED` 后，`agent/request-error` 还会执行一次溢出恢复，再根据压缩是否真正改写 Surface 决定是否重试。

`/compact` 是用户命令，有自己的 `command/run`、`command/done` 生命周期。这些命令事件只进入 Session Log，不进入模型 Message History。命令只在 Agent 空闲时执行；运行期间提交的新提示词会排队，等压缩完成后再开始。

### 2.2 压缩预算

默认策略以模型窗口 `W`、输出预留 `O` 和额外余量 `B` 计算：

```text
B = 65,536 tokens

thresholdTokens
  = floor(min(W × 0.8, W - O - B))

retainTokens
  = floor((W - O) × 0.16)
```

![Compact 自动压力阈值计算示例](assets/09_Compact阈值计算示例.svg)

压缩选择最旧的平衡历史范围：

```text
System Prompt                        保留
最旧可压缩消息                        → 摘要
最近约 16% 消息                      保留原文
单个不可分割的超大 Tool Call          不切开
```

选区会向前调整，保证不会留下没有对应 Assistant Tool Call 的 Tool Result。System Prompt 永远不在压缩范围内。

### 2.3 先修剪 Tool Result，再摘要

可选的 `compaction-tool-result-pruner` 在摘要之前执行。默认规则：

![Compact 修剪摘要与 ABCDE 示例](assets/09_Compact修剪摘要与ABCDE示例.svg)

```text
超过 8,192 字符的 Tool Result
  → 前 4,096 字符
  → [... tool result middle pruned ...]
  → 后 1,024 字符
```

修剪不调用模型，可能直接把请求压回阈值以内，从而完全跳过摘要请求。原始 Tool Result 仍保留在 Session Log；新 Tool Result 通过 `sourceEventSeqs` 引用被遮蔽的原事件。

图像超预算时还有 `compaction-image-offload`：旧图片会永久替换成包含附件标识和只读路径的文本占位符。

### 2.4 摘要请求如何使用模型

超过压力阈值且修剪后仍需摘要时，DSH 发起一次独立模型请求：

它故意复用上一次请求的系统提示词、工具和旧消息前缀，使这次辅助请求也能利用热缓存。摘要模型默认是产生最新 Assistant Message 的模型，也可通过 `summarizationProvider` 和 `summarizationModel` 显式覆盖。

摘要请求失败、被取消或输出为空时不改写历史。摘要必须比被替换内容更小，并用 `<compacted-summary>` 标签框定；Reasoning 和 Tool Call 不进入检查点，只保留返回文本。

## 3. Compact 的事务、事件与模型视图

Compact 不是简单地说“把旧消息删掉”。它是一次有持久锁、稳定性检查和失败恢复的 Session 事务。

理解 Compact 前要先区分三个视图。Session Event Log 保存所有追加事件；当前 Surface 是应用 `append` 与 `replace` 后得到的可见消息节点序列；`deriveMessages()` 再从 Surface 生成模型请求中的 Message History。所谓“遮蔽”，指旧消息仍保留在 Event Log 中，但已经被 `surfaceOp.replace` 移出当前 Surface，因此不再进入后续模型消息。

![Surface 是 derive 之前的节点序列](assets/09_Surface是派生前的节点序列.svg)

![Checkpoint 前后上下文变化](assets/09_Checkpoint前后上下文变化.svg)

沿用 `System + A + B + C + D + E` 的例子：压缩前，`deriveMessages()` 把当前 Surface 中的全部消息打包进模型请求；摘要完成后，DSH 新增一条 `user/message` checkpoint，它的内容是摘要 `S`，`source.kind` 标记为 `compact-checkpoint`，`surfaceOp.replace` 指向 A 到 C 的 Surface 范围。此后 `deriveMessages()` 从新的 Surface 打包，模型请求变成 `System + S + D + E`。A+B+C 仍保留在 Event Log 中，只是不再经过当前 Surface。用户再发送 F 时，F 追加到尾部，下一请求为 `System + S + D + E + F`。

### 3.1 事件顺序

成功压缩的最小事件链是：

```text
compaction/start
  → [可选] compaction/prune + 新 tool/result
  → compaction/summary
  → 新 user/message：携带 checkpoint summary
  → compaction/end
```

各事件职责如下：

| 事件 | 模型是否直接看到 | 作用 |
|---|---|---|
| `compaction/start` | 否 | 获取持久压缩锁 |
| `compaction/prune` | 否 | 记录 Tool Result 缩写的影子价格 |
| `compaction/summary` | 否 | 记录原摘要、被遮蔽范围和摘要模型 |
| 新 `user/message` | 是 | 用 checkpoint 替换被遮蔽的历史节点 |
| `compaction/end` | 否 | 释放锁或记录失败 |

`compaction/start` 在摘要开始前同步写入。若进程在 `start` 与 `end` 之间崩溃，会留下可检测的未闭合锁；后续压缩报告 busy，而不是错误地假定上一次压缩成功。

### 3.2 模型实际看到什么

成功压缩后的模型上下文是：

```text
Checkpoint 前导说明
<compacted-summary>
结构化摘要
</compacted-summary>
最近保留的原文消息
```

被压缩的旧事件仍保留在原始 Session Log 中，只是从当前 Surface 中“遮蔽”。回放 Event Log 可以确定性地重建同一份压缩后 Model History，完整原始历史仍可审计。

摘要前导要求模型把这份 checkpoint 当作既定背景，不重复复述，也不向用户承认上下文被压缩。摘要通常保留 Primary Request、关键概念、文件和代码、错误与修复、待办、当前工作、下一步和关键约束。

### 3.3 锁、稳定性与失败

自动压缩要求整个 Surface 在异步摘要期间保持稳定；手动 `/compact` 只要求选中的历史范围稳定，因为压缩期间可能追加无关上下文。

```text
摘要完成
  → 重新验证选区
  → 摘要确实缩小内容
  → 写入 summary 与 replacement
  → 执行一次 compaction/end
```

若摘要失败、没有缩小、选区已变化或无法持久化，会记录失败的 `compaction/end`，不会伪造成功。Cancellation 在清理和持久化之后仍然拥有最终决定权。

### 3.4 与 Turn 的关系

自动压缩发生在仍在执行的 Step/Turn 中，属于一次内部恢复操作。手动 `/compact` 在 Turn 之外执行，因此其压缩事件使用 `turn: null`。

Compact 不是新的 Turn，也不是模型发起的新 Step。自动触发结束时回到原 Step；溢出恢复只有在 Surface Replacement 真正推进后才重试原请求。

## 4. Compact 与缓存、恢复及工具配对

Compact 节省未来上下文，但会主动改写历史，因此和缓存之间存在明确冲突。

### 4.1 对 KV Cache 的影响

```text
压缩前：
  旧 A + 旧 B + 旧 C + 最近消息

压缩后：
  Checkpoint Summary + 最近消息
```

Provider 的前缀复用会从第一个被改写的历史 Token 开始失效。摘要请求本身尽量复用上一请求前缀；但压缩完成后的正式对话会在 Checkpoint 处建立新前缀，后续请求再从新前缀向后复用。

Tool Result Pruner 同理：它先把旧结果改成“头部 + 中间省略 + 尾部”，缓存也从第一个被改写的 Tool Result 处失效。

### 4.2 对恢复和审计的影响

Session Log 保留：

```text
compaction/start
compaction/summary 中的原始摘要和模型调用信息
被遮蔽事件 seq
替换后的 user/message
compaction/end
```

因此压缩后的模型上下文和原始历史是两套视图：

```text
Event Log
  完整、追加式、可审计、可回放

Model History
  经过 Compact 投影后的精简视图
```

这正是 Compact 不同于“直接删除消息”的关键。它改变派生上下文，不销毁原始事实来源。

### 4.3 Tool Call 配对

压缩边界会调用 Tool Pairing 检查。边界不能切断：

```text
assistant/tool-call
  ↔ tool/result
```

新的压缩选区会向安全边界吸附。否则 Provider 会拒绝孤立的 Tool Result。Tool Result Pruner 只替换结果正文，保留 Tool Call、结果事件、Step 和元数据。

### 4.4 模型切换和溢出恢复

自动压缩会按目标模型的窗口、输出预留和压力策略重新测量历史。若切换到更小上下文模型，DSH 会在请求提交前先压缩。

Provider 已确认 Context Overflow 时：

```text
请求失败
  → 触发最大安全头部压缩
  → 若 Surface Replacement 推进
  → 重试原请求
  → 若没有推进
  → 保留原溢出错误
```

这避免把普通请求错误误判成压缩成功。

## 5. 证据边界与心智模型

### 5.1 已有明确证据

```text
DeepSeek 按完整 Token 前缀复用缓存
Anthropic 兼容协议的缓存层级为 Tools → System → Messages
DSH 支持历史中的 System 更新和增量工具激活
DSH Compact 不由模型工具触发
DSH 有自动压力、溢出恢复和 /compact 三个入口
DSH 先修剪 Tool Result，再决定是否摘要
DSH 用持久事件事务替换模型可见历史
```

### 5.2 仍未被公开确认

```text
DeepSeek Provider 内部把 Tools/System/Messages 转为 Token 的精确顺序
一次 Compact 对 Provider 缓存单元的精确失效粒度
Sliding Window Attention 下缓存边界的全部内部策略
```

### 5.3 最终心智模型

```text
缓存
  稳定前缀尽量不动
  动态内容尽量后置或追加

Compact
  不是删除原始历史
  而是在 Event Log 之上替换模型可见 Surface

触发
  自动压力 / Overflow / 用户 /compact / 程序范围

执行
  Tool Result Prune
    → 旧历史摘要
    → Checkpoint user/message
    → 保留近期原文

事务
  compaction/start
    → 摘要与 replacement
    → compaction/end

验证
  原始 Event Log 保留
  模型只看投影后的精简历史
  后续请求从新 Checkpoint 前缀重新建立缓存
```

### 5.4 参考资料

- 本地 DSH：`packages/compaction/*`
- 本地 DSH：`docs/subsystems/compaction.md`
- 本地 DSH：`docs/agent-lifecycle.md`
- DeepSeek 官方文档：[上下文硬盘缓存](https://api-docs.deepseek.com/zh-cn/guides/kv_cache)
- DeepSeek 官方文档：[使用 Anthropic API](https://api-docs.deepseek.com/zh-cn/guides/anthropic_api)
- Anthropic 官方文档：[Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)
