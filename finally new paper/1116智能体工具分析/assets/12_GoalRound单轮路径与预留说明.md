# 单轮 Goal Round 路径与预留说明图

该图细化一次 Goal Round 如何进入模型执行。Driver 在 Goal 为 active、armed、仍有 Round 预算时，等待 Agent idle、后代结束和竞争输入清空，然后预留下一 Round。它生成带 Goal 来源、revision 和 Round 编号的 goal-round 用户消息，写入 Inbox 的 next-turn。ReactLoopAgent 认领后进行准入检查；通过后消息进入历史并推进 Round 计数，随后开启新的 Turn。Turn 内 Step 数量仍由正常 Agent Loop 决定。准入失败时 Round 不消耗，Driver 等下一次 idle 再判断。

左侧侧栏补充 Round 预留逻辑：Driver 每次只预留下一轮一个候选，不会预测并排队五轮。`maxGoalRounds = 5` 表示最多允许五个自动 Goal Round；第二轮就完成目标时会立即停止。一个 Round 开启一个 Turn，Turn 内可以包含多个 Step。

图底部补充实际分工：模型在 Turn 结束前读取真实工具结果，必要时调用 `get_goal`，再调用 `update_goal` 标记 complete、blocked，或保持 active。Turn 结束后 Driver 只机械读取 phase、activation、Round 预算和 revision，并据此停止或继续。模型仅在文本里声称完成而没更新 Goal 时，Goal 仍可能保持 active。
