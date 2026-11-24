# Session 四类事件到模型请求图说明

最后修改：2026-11-18 17:04（Asia/Shanghai）

该图展示 Session 中四类事件的不同去向。消息表面事件通过 `deriveMessages()` 生成 Message History；请求元数据解析为工具 Schema 和模型配置；执行事件由 Agent Loop 控制 Turn、Step 与发送时机；业务状态事件按 Projection key 分发给具体消费者。Message History 与工具配置进入 Context Assembly，形成 Model Request。

图中同时区分了两条容易混淆的链路。Projection 根据业务事件生成 Todo、Goal、Workflow、Job 等当前状态，结果不会直接进入模型，只有变成新的 `tool/result`、`system/message` 或 `user/message` 后才能回流。Step 的 `null / completed / max-tokens` 由 React Agent Loop 在本地生成，Projection 不计算这些控制值；`concluded` 也只属于本地工具批次。
