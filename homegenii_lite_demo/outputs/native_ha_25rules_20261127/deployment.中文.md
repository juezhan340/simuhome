# HA原生双产物部署与服务发现证据

最后修改：2026-11-27 23:14（Asia/Shanghai）

同名JSON保存本次HA原生双产物部署与服务发现证据。模型凭据不会写入此文件；fixture与真实LLM结果按provider区分。

```json
{
  "ha_version": "2026.6.4",
  "official_integration": "python_script",
  "script_service": "python_script.homegenii_native_night",
  "script_path": "D:\\homeassistant\\config\\python_scripts\\homegenii_native_night.py",
  "automation_config_id": "homegenii_native_night_v1",
  "automation_entity": "automation.ye_jian_ke_ting_she_bei_yu_kong_qi_jing_hua_kong_zhi",
  "initial_state": "off",
  "script_sha256": "c711aeba7bd476c56dbd70c1fef5117dade3360bb7e3d873bb5ed8feeec70efe",
  "automation_readback": {
    "id": "homegenii_native_night_v1",
    "alias": "夜间客厅设备与空气净化控制",
    "triggers": [
      {
        "trigger": "time",
        "at": "23:00:00"
      },
      {
        "trigger": "event",
        "event_type": "homegenii_native_request"
      }
    ],
    "conditions": [],
    "actions": [
      {
        "action": "python_script.homegenii_native_night",
        "data": {
          "threshold": "{{ trigger.event.data.threshold | default(75) if trigger.platform == 'event' else 75 }}"
        },
        "response_variable": "native_result"
      },
      {
        "event": "homegenii_native_completed",
        "event_data": {
          "run_id": "{{ trigger.event.data.run_id | default('scheduled') if trigger.platform == 'event' else 'scheduled' }}",
          "result": "{{ native_result }}"
        }
      }
    ],
    "mode": "single",
    "initial_state": false
  }
}
```
