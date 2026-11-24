# Step 返回值三种分支图说明

该图展示 React Agent Loop 在本地生成的三类 Step 控制结果，它们都不是模型直接输出的字段。第一类是 `null`：模型产生了 tool-call，但本地工具批次汇总为 `result.concluded === false`，运行器在同一 Turn 内开启下一 Step。第二类是 `{ kind: 'completed' }`：模型没有产生 tool-call 时本地直接返回；或者有 tool-call，且成功的工具结果显式带有 `concludesTurn` 标记，使工具批次汇总为 `result.concluded === true`。普通工具成功不代表自动结束 Step。第三类是 `{ kind: 'max-tokens' }`：Provider 返回的输出上限完成原因，由本地运行器转换成 Step 控制结果。后两类会检查 Inbox 是否存在 next-step，以及 Turn 停止钩子是否追加 steering；满足继续条件时仍开启下一 Step，否则结束 Turn。Turn 结束后，有 next-turn 时开启新 Turn，否则回到 idle。`step/end` 事件只保存 turn 和 step，不直接保存这些本地 Step 控制结果。
