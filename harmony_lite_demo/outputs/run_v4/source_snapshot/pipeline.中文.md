最后修改：2026-12-05 21:44（Asia/Shanghai）

# pipeline：中文说明

职责：实现flat直接提示、harmony三角色和屏蔽记忆读取的消融。Handler解释当前事件；Agent读取家庭、记忆与匹配规则后规划；Controller真实调用同一个Qwen将房间和类别绑定为设备JSON；宿主验证并执行。宿主固定调用顺序，无自主工具循环。输入只有事件、家庭与当前记忆，不读取expected或题目ID。执行摘要由宿主回写，保留最近4轮。

第二轮新增：读取DeepSeek辅助设计提示，材料末尾重申输出字段与本轮消息，移除具体答案示例。Controller的原始命令与按Agent计划唯一绑定的命令并列保留；若不同则使用规则绑定结果，不修改Agent计划语义。

第三轮三个模式均用schemas中的公共结构约束；修复字段遗漏，不据此声称语义正确。

第四轮修正模块边界：只有decision=act才将plan送进设备写入通道；remember、rule、clarify、ignore都不会写设备。所有原始计划仍保留，决定和内容错误继续由独立评分判失败。
