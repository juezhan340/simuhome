最后修改：2026-12-05 21:38（Asia/Shanghai）

# runtime：中文说明

职责：管理可重置的5设备家庭与每段对话独立的记忆。输入：模型决定、命令、偏好或自动化规则。输出：接口检查结果、原子状态更新与独立验收。接口：session/execute/grade/matching_rules。非法命令整批拒绝；偏好与规则仅由对应决定写入；评分检查精确动作和全部最终设备字段。这里只是内存执行器，没有连接真实HA或SimuHome。

第二轮新增compile_plan：按Agent给出的room/kind/field/value查目录，唯一绑定实体并验证类型范围。函数不读用户原句和expected，不替Agent修正错误计划。
