# 此前自动化备份

最后修改：2026-11-27 23:14（Asia/Shanghai）

同名JSON保存本次此前自动化备份。模型凭据不会写入此文件；fixture与真实LLM结果按provider区分。

```json
{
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
```
