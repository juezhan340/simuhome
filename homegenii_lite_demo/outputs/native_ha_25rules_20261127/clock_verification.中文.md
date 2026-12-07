# HA真实时钟调度与双端设备验收

最后修改：2026-11-27 23:15（Asia/Shanghai）

同名JSON保存本次HA真实时钟调度与双端设备验收。模型凭据不会写入此文件；fixture与真实LLM结果按provider区分。

```json
{
  "passed": true,
  "before": {
    "switch.simuhome_living_room_tv": {
      "ha": "on",
      "simuhome": true
    },
    "switch.simuhome_living_room_main_light": {
      "ha": "on",
      "simuhome": true
    },
    "switch.simuhome_living_room_side_light": {
      "ha": "on",
      "simuhome": true
    },
    "switch.simuhome_living_room_purifier": {
      "ha": "on",
      "simuhome": true
    }
  },
  "restored": {
    "switch.simuhome_living_room_tv": {
      "ha": "on",
      "simuhome": true
    },
    "switch.simuhome_living_room_main_light": {
      "ha": "on",
      "simuhome": true
    },
    "switch.simuhome_living_room_side_light": {
      "ha": "on",
      "simuhome": true
    },
    "switch.simuhome_living_room_purifier": {
      "ha": "on",
      "simuhome": true
    }
  },
  "trigger_method": "HA真实time触发器；不发送触发事件，不调用automation.trigger",
  "baseline": {
    "switch.simuhome_living_room_tv": {
      "ha": "on",
      "simuhome": true
    },
    "switch.simuhome_living_room_main_light": {
      "ha": "on",
      "simuhome": true
    },
    "switch.simuhome_living_room_side_light": {
      "ha": "off",
      "simuhome": false
    },
    "switch.simuhome_living_room_purifier": {
      "ha": "on",
      "simuhome": true
    }
  },
  "scheduled_local": "2026-11-27T23:15:00+08:00",
  "completed_event": {
    "event_type": "homegenii_native_completed",
    "data": {
      "run_id": "scheduled",
      "result": {
        "pm10": 25.0,
        "threshold": 75.0,
        "purifier_service": "turn_off"
      }
    },
    "origin": "LOCAL",
    "time_fired": "2026-11-27T15:15:00.289330+00:00",
    "context": {
      "id": "01M8ES5XHEBZ9HTCKMVBS44Y6P",
      "parent_id": null,
      "user_id": null
    }
  },
  "after": {
    "switch.simuhome_living_room_tv": {
      "ha": "off",
      "simuhome": false
    },
    "switch.simuhome_living_room_main_light": {
      "ha": "off",
      "simuhome": false
    },
    "switch.simuhome_living_room_side_light": {
      "ha": "on",
      "simuhome": true
    },
    "switch.simuhome_living_room_purifier": {
      "ha": "off",
      "simuhome": false
    }
  },
  "automation_triggered": {
    "entity_id": "automation.ye_jian_ke_ting_she_bei_yu_kong_qi_jing_hua_kong_zhi",
    "state": "on",
    "attributes": {
      "id": "homegenii_native_night_v1",
      "last_triggered": "2026-11-27T15:15:00.271382+00:00",
      "mode": "single",
      "current": 0,
      "friendly_name": "夜间客厅设备与空气净化控制"
    },
    "last_changed": "2026-11-27T15:14:49.878559+00:00",
    "last_reported": "2026-11-27T15:15:00.289648+00:00",
    "last_updated": "2026-11-27T15:15:00.289648+00:00",
    "context": {
      "id": "01M8ES5XHEBZ9HTCKMVBS44Y6P",
      "parent_id": null,
      "user_id": null
    }
  },
  "restored_automation": {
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
  },
  "automation_final": {
    "entity_id": "automation.ye_jian_ke_ting_she_bei_yu_kong_qi_jing_hua_kong_zhi",
    "state": "off",
    "attributes": {
      "id": "homegenii_native_night_v1",
      "last_triggered": "2026-11-27T15:15:00.271382+00:00",
      "mode": "single",
      "current": 0,
      "friendly_name": "夜间客厅设备与空气净化控制"
    },
    "last_changed": "2026-11-27T15:15:01.362830+00:00",
    "last_reported": "2026-11-27T15:15:01.362830+00:00",
    "last_updated": "2026-11-27T15:15:01.362830+00:00",
    "context": {
      "id": "01M8ES5YKJ1EYDQGW2X3F2NQP7",
      "parent_id": null,
      "user_id": null
    }
  }
}
```
