# 门开超时提醒

最后修改：2026-11-27 21:46（Asia/Shanghai）

输入：家庭状态、devices、event及memory。输出：模拟服务调用及状态变化。

触发器：`{"kind": "state", "entity_id": "binary_sensor.demo_door", "to": "on", "for_seconds": 120}`。意图：门持续打开120秒后发送提醒，中途关闭则因状态未保持而自动取消。。

由runtime.py读取对应规则JSON中的script并解释执行。本文件用于审阅，不能直接作为完整HA python_script部署。
