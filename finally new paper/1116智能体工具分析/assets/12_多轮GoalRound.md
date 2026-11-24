# 多轮 Goal Round 图说明

该图展示连续 Round。Round 1 的 goal-round 用户消息进入 Inbox 并开启 Turn 1；模型在 Turn 结束前根据真实结果调用 `update_goal` 或保持 active。Turn 完成后 Agent 回到 idle，Driver 只机械读取 Goal 状态。若 Goal 仍 active、armed 且预算有余量，就启动 Round 2。Round 3 用省略号表示，因为实际轮数由每轮结果动态决定。停止条件包括 complete、paused、blocked、disarmed、Round 上限、取消、持久化失败或 max-token。工作语义是否完成由模型判断，Workflow 成功、Job 完成或模型口头声称都不会自动完成 Goal。
