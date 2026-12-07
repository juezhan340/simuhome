# 每分钟检查空气质量

最后修改：2026-11-27 21:45（Asia/Shanghai）

输入：家庭状态、devices、event及memory。输出：模拟服务调用及状态变化。

触发器：`{"kind": "interval", "seconds": 60}`。意图：每分钟检查PM10并在严重超标时提醒。

由runtime.py读取对应规则JSON中的script并解释执行。本文件用于审阅，不能直接作为完整HA python_script部署。
