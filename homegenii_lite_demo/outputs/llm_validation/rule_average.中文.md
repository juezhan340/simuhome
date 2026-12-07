# 卧室风扇温控

最后修改：2026-11-27 21:45（Asia/Shanghai）

输入：家庭状态、devices、event及memory。输出：模拟服务调用及状态变化。

触发器：`{"kind": "time", "at": "20:00"}`。意图：每天20点计算卧室和书房平均温度，高于28度打开卧室风扇，否则关闭。。

由runtime.py读取对应规则JSON中的script并解释执行。本文件用于审阅，不能直接作为完整HA python_script部署。
