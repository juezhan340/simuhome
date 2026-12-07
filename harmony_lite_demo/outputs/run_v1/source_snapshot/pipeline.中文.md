最后修改：2026-12-05 21:35（Asia/Shanghai）

# pipeline：中文说明

职责：实现flat直接提示、harmony三角色和屏蔽记忆读取的消融。Handler解释当前事件；Agent读取家庭、记忆与匹配规则后规划；Controller真实调用同一个Qwen将房间和类别绑定为设备JSON；宿主验证并执行。宿主固定调用顺序，无自主工具循环。输入只有事件、家庭与当前记忆，不读取expected或题目ID。执行摘要由宿主回写，保留最近4轮。
