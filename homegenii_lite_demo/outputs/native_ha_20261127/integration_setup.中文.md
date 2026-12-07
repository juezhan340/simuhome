# 首次补齐官方集成的操作记录

最后修改：2026-11-27 23:03（Asia/Shanghai）

同名JSON保存本次首次补齐官方集成的操作记录。模型凭据不会写入此文件；fixture与真实LLM结果按provider区分。

```json
{
  "time": "2026-11-27 23:03",
  "initial_enable_backup": "D:/homeassistant/config/configuration.yaml.homegenii_backup_20261127_225341",
  "initial_config_check": {
    "result": "valid",
    "errors": null,
    "warnings": null
  },
  "restart_container": "homeassistant",
  "loaded_component": "python_script",
  "discovered_service": "python_script.homegenii_native_night",
  "note": "首次启用动作先在本轮工具执行中完成；ensure_integration提供后续复跑的同等安装路径，integration.json记录该入口检查时已经加载。"
}
```
