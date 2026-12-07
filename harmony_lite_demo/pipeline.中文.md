最后修改：2026-12-05 21:47（Asia/Shanghai）

# pipeline：当前实现说明

职责：组织flat、harmony、harmony_no_memory三个模式。
输入：真实事件、家庭状态、段内记忆；函数不接收题目ID或expected。
流程：Handler解释；Agent结合设备与记忆生成plan；Controller调用同一Qwen转换命令；宿主按plan绑定实体并验证。
写入：只有act可写设备；remember仅写偏好，rule仅存规则，clarify保存pending，ignore不写设备；宿主追加结构化交互摘要。
Controller原始命令、规则绑定结果及决定门控是否生效分开记录。harmony_no_memory保留真实设备当前状态，但所有模型请求屏蔽recent/preferences/rules/pending。
当前使用DeepSeek离线辅助提示和公共JSON结构约束，固定宿主调用顺序，无自主工具循环。原始模型plan仍可能与decision冲突，门控处理后仍保留原输出。
