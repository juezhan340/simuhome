# smolagents 对象关系图说明

最后修改：2026-11-19 22:21（Asia/Shanghai）

图中 `MultiStepAgent` 是唯一的运行主体，用大框表示它对 Model、Memory、Tool Registry、循环控制和 `RunResult` 的直接持有与协调关系。下方 `ToolCallingAgent` 与 `CodeAgent` 共享同一个循环，仅替换模型动作的解释和执行方式。
