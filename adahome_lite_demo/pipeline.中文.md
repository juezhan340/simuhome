# 3：提示式分类与短草稿规划

最后修改：2026-11-29 22:02（Asia/Shanghai）

分类输入只有用户指令，输出DIRECT、INDIRECT、AMBIGUOUS；模型独立做一次调用，无分类头训练。规划输入为设备状态与用户指令，不包含标准类别、评分规则或预期动作。DIRECT使用JSON动作提示，其余使用Draft与Action格式。两种规划共享设备能力、禁改要求、最多一次格式纠错。

短草稿要求为1至8个英文词，在同一次生成中接JSON动作。parse_plan保留原文，检查词数和设备状态，超长输出进入约束修正并仍保留失败原记录，不偷偷截断。generate保存分类和规划的每轮响应、总调用、实际耗时与token。native thinking始终关闭，不把reasoning_content当作短草稿。

extract将中文表达归一成1至2个英文核心意图，供宿主偏好检索；非法提取不会用题目隐藏标签替换，只能回退普通规划。确认与执行由world_memory处理，模型不能自行绕过确认，也不会获得script memory。
