# 夜间关闭非必要设备

最后修改：2026-11-27 21:45（Asia/Shanghai）

输入：家庭状态、devices、event及memory。输出：模拟服务调用及状态变化。

触发器：`{"kind": "time", "at": "23:00"}`。意图：每天23点关闭所有非必要设备，同时保持夜灯和安防设备开启。。

由runtime.py读取对应规则JSON中的script并解释执行。本文件用于审阅，不能直接作为完整HA python_script部署。
