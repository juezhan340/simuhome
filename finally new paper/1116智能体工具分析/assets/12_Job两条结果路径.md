# Job 两条结果路径图说明

该图先说明模型如何启动 Job：DSH 没有通用 job_start 工具，模型是在生产方工具中传 `run_in_background: true`。bash 返回 `started background job <id>`，workflow 返回 background、jobId 和 runId，这些启动确认作为 tool/result 进入模型上下文。

之后只有两条结果回传路径。路径 A 是模型主动 pull：调用 job_output、job_list 或 job_kill，结果通过 tool/result 进入当前或下一 Step。路径 B 是 Job 完成时自动 push：如果模型尚未收走结算，系统生成一条来源为 tool-jobs 的 user/message 通知；所有者忙碌时注入下一步，空闲时 followup 唤醒新 Turn。输出太大时，通知会要求模型使用 job_output 读取。Job 可以跨 Turn，但不理解 Goal、Workflow 或 Todo。
