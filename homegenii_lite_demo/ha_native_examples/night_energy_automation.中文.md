# 调用具体夜间脚本的HA自动化配置

最后修改：2026-11-27 22:35（Asia/Shanghai）

内容：每天23:00触发，actions调用HA官方Python Scripts注册的python_script.night_energy，mode为single。不传设备名单参数，设备和控制逻辑在同目录night_energy.py中明确写出。

这份YAML与脚本是两份独立产物，当前均未安装进HA。只有启用python_script并由HA发现night_energy.py后，脚本动作才可调用。
