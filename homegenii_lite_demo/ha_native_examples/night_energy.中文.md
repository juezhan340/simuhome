# 夜间控制的具体Python脚本

最后修改：2026-11-27 23:03（Asia/Shanghai）

职责：关闭客厅电视与主灯、开启侧灯，并按客厅PM10是否大于75开启或关闭净化器。使用的四个开关与PM10传感器已通过当前HA的实体列表确认存在。

输入：由HA官方Python Scripts注入的hass和logger；不需要data参数。输出：四次设备服务调用；读数缺失时只有前三次，并记录日志。阈值75仅为控制逻辑示例，不表示健康建议。

这个手写讲解版仅保存在项目目录，没有安装为night_energy服务。当前HA已启用python_script，实际安装并通过原生验收的是outputs/native_ha_20261127/script.py对应的homegenii_native_night服务。实际部署后由python_script.night_energy调用，运行时依赖HA提供的上下文，不能直接python night_energy.py执行。

与night_energy_automation.yaml配合时，每天23点只检查一次PM10，之后数值变化不会自动唤醒此时间规则。示例假定有效读数可转为数字，生产实现还需按传感器实际类型补充异常策略。
