# smolagents 单步循环图说明

最后修改：2026-11-19 22:21（Asia/Shanghai）

这张图采用 07 文档的单向流程风格，展示一次 `Action Step` 的完整数据流。Agent 从 Memory 组装消息，模型生成动作，框架解析、校验并执行后，把 Observation 或 Error 写回 ActionStep。只有显式 `final_answer` 才成功结束 Run；达到 `max_steps` 时记录错误并额外请求一次兜底回答。
