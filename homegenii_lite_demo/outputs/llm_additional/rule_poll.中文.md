# PM10超限提醒

最后修改：2026-11-27 21:46（Asia/Shanghai）

输入：家庭状态、devices、event及memory。输出：模拟服务调用及状态变化。

触发器：`{"kind": "interval", "seconds": 60}`。意图：每60秒检查客厅PM10，超过150时发送提醒。。

由runtime.py读取对应规则JSON中的script并解释执行。本文件用于审阅，不能直接作为完整HA python_script部署。
