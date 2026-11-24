# Goal 单槽位状态机与 Disarmed 原因图说明

该图明确每个 Session 的 Goal 槽位只有 0 或 1 条 current Goal，没有并行 Goal、子 Goal 或 Goal Tree。Goal 状态记录包含目标内容、Phase、Round 进度、revision、blocker 和进程内 activation。

状态图把 active 放在中心，paused 和 blocked 分列左右，每条边单独表示 pause、resume、block 和 resume，避免箭头重叠。任何非 complete 阶段都可以进入 complete；空槽位或已经 complete 的 Goal 才允许 create / replace 为新的 active Goal。clear 不在状态图里硬拉多条线，而是明确表示：任意当前 Phase 都可以清空槽位，使 current Goal 变为 null，历史仍然保留。

图底部单独说明 disarmed 的原因。用户主动 pause、block、complete 或 clear 会停止续行；Session 恢复、fork 或新 Driver 装载会重新建立运行边界，使 active Goal 变成 disarmed；max-token、持久化失败、取消、Agent 卸载或运行时错误也会停用自动续行。很多情况下 Goal 仍为 active，只是 Driver 不再自行开启下一 Round，需用户明确 resume 后才重新 armed。
