# 读取 config.yaml 的两次 Step 循环图说明

最后修改：2026-11-18 17:16（Asia/Shanghai）

该图用具体请求“读取 config.yaml，告诉我设置了哪些模型”说明最小运行闭环。第一次 Step Loop 中，Agent Loop 组装用户消息、系统提示词和工具表，模型返回 `read(config.yaml)`；工具读取文件并把 `tool/result` 写回 Session，本 Step 的控制结果为 `null`，因此同一个 Turn 进入第二次 Step Loop。

第二次 Step Loop 重新组装上下文，这次包含上一 Step 的 `tool/result`。模型读取配置内容并返回可见答案，`assistant/message` 写回 Session，本地 Step 控制结果为 `{ kind: 'completed' }`。没有 next-step 时退出内层 Step Loop，进入 Turn 停止判断并写 `turn/end`。

图底的外层 Turn 容器负责包住这组 Step：本次请求没有 next-turn，写入 `turn/end` 后回到 idle。如果 Inbox 还有 next-turn，同一套 Step Loop 会在新的 Turn 中重新执行。两个 Step 使用相同的循环结构，区别只在第二次上下文多了一份 `tool/result`。
