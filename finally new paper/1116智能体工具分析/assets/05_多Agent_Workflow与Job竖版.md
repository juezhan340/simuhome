# Subagent、Workflow 与 Job 扩展图说明

最后修改：2026-11-18 17:45（Asia/Shanghai）

该图展示 Root Agent Loop 通过 Subagent 创建独立 Child Agent Loop，通过 WorkflowRun 编排多条 Subagent Loop，并在右侧通过独立竖框接入 Job。Job 可承载后台命令或后台 Workflow，当前 Turn 结束后仍可继续运行；完成时可向忙碌 Agent 的下一 Step 注入通知，或唤醒空闲 Agent 开启新的 Turn。

Job 的运行范围可以跨越 Turn，仍受所属 Agent / Session 的生命周期约束。源码中的 Job Registry 记录 owner，并在 Agent scope 销毁或 Session 被归档时取消该所有者拥有的运行中 Job。因此 Job 是跨 Turn 的旁路容器，并不脱离 Agent / Session 的最终所有权。
