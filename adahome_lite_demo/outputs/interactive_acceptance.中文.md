# interactive_acceptance：数据说明

最后修改：2026-11-29 21:58（Asia/Shanghai）

实际本地模型两次预览的验收：第一次不执行，模拟用户纠正后执行并学偏好；第二次复用已确认历史，拒绝后不执行且不写历史。与正式90题及72轮统计隔离。

[完整JSON](interactive_acceptance.json)

```json
{
  "first_preview": {
    "pending": "D:\\D_coderesource\\simuhome\\adahome_lite_demo\\outputs\\interactive_demo\\demo_1795960700618524200_pending.json",
    "action": {
      "living_room_light": {
        "status": "on"
      }
    },
    "executed": false
  },
  "first_model_plan": {
    "living_room_light": {
      "status": "on"
    }
  },
  "user_correction": {
    "decision": "correct",
    "executed": true,
    "action": {
      "living_room_television": {
        "status": "on"
      },
      "living_room_light": {
        "status": "off"
      }
    }
  },
  "actual_after_correction": {
    "living_room_light": {
      "status": "off"
    },
    "bedroom_light": {
      "status": "off"
    },
    "living_room_heater": {
      "status": "off"
    },
    "bedroom_heater": {
      "status": "off"
    },
    "living_room_ac": {
      "status": "off"
    },
    "bedroom_ac": {
      "status": "off"
    },
    "living_room_television": {
      "status": "on"
    },
    "coffee_maker": {
      "status": "off"
    },
    "air_purifier": {
      "status": "off"
    },
    "bedroom_blinds": {
      "status": "off"
    },
    "robot_vacuum": {
      "status": "off"
    },
    "front_door_lock": {
      "status": "off"
    }
  },
  "second_preview": {
    "pending": "D:\\D_coderesource\\simuhome\\adahome_lite_demo\\outputs\\interactive_demo\\demo_1795960718895988800_pending.json",
    "action": {
      "living_room_television": {
        "status": "on"
      },
      "living_room_light": {
        "status": "off"
      }
    },
    "executed": false
  },
  "second_uses_confirmed_memory": true,
  "second_rejected": {
    "decision": "reject",
    "executed": false,
    "action": null
  },
  "memory_feedback_rows": 1,
  "preview_did_not_execute": true,
  "reject_did_not_execute_or_learn": true,
  "passed": true
}
```
