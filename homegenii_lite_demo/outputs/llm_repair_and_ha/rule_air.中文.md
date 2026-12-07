# 客厅PM10高开启净化器

最后修改：2026-11-27 21:46（Asia/Shanghai）

输入：家庭状态、devices、event及memory。输出：模拟服务调用及状态变化。

触发器：`{"kind": "numeric_state", "entity_id": "sensor.simuhome_living_room_pm10", "above": 75}`。意图：客厅PM10进入大于75区间且净化器关闭时开启净化器。。

由runtime.py读取对应规则JSON中的script并解释执行。本文件用于审阅，不能直接作为完整HA python_script部署。
