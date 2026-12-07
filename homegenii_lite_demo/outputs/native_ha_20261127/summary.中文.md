# 原生HA端到端运行汇总

最后修改：2026-11-27 23:03（Asia/Shanghai）

同名JSON保存本次原生HA端到端运行汇总。模型凭据不会写入此文件；fixture与真实LLM结果按provider区分。

```json
{
  "time": "2026-11-27 23:03",
  "model": {
    "provider": "llm",
    "model": "deepseek-flash",
    "seconds": 2.6195,
    "usage": {
      "prompt_tokens": 1560,
      "completion_tokens": 692,
      "total_tokens": 2252,
      "prompt_tokens_details": {
        "cached_tokens": 768
      },
      "prompt_cache_hit_tokens": 768,
      "prompt_cache_miss_tokens": 792
    }
  },
  "generation_attempts": 2,
  "deployment": {
    "ha_version": "2026.6.4",
    "official_integration": "python_script",
    "script_service": "python_script.homegenii_native_night",
    "script_path": "D:\\homeassistant\\config\\python_scripts\\homegenii_native_night.py",
    "automation_config_id": "homegenii_native_night_v1",
    "automation_entity": "automation.ye_jian_ke_ting_she_bei_yu_kong_qi_jing_hua_kong_zhi",
    "initial_state": "off",
    "script_sha256": "5d4c51263f025fb9e01497920cc7f9ba15c5964ac6f2fa433f3539aefbb7f4cd",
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
  },
  "verification_passed": true,
  "native_event_runs": 4,
  "native_clock_passed": true
}
```
