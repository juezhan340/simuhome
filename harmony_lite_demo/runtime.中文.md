最后修改：2026-12-05 21:47（Asia/Shanghai）

# runtime：当前实现说明

职责：可重置内存家庭、段内记忆、规则匹配、计划绑定和独立评分。
输入：模型生成的命令、记忆或规则；评分时另读冻结预期。
输出：接口合法性、原子更新后的状态、验收结果。
数据：5设备，recent最近4轮、preferences、rules、pending。
接口：session新建隔离环境；validate_command核验能力；compile_plan只按Agent计划唯一绑定；execute检查后整批提交；grade比较决定、精确动作、所有设备状态及记忆效果。
边界：无真实HA/MQTT/SimuHome连接；compile_plan不读取原句或expected，不改Agent错误参数。
