最后修改：2026-12-05 21:46（Asia/Shanghai）

实际一轮输入、三个模块输出、执行前后状态与独立预期比较；段内保留记忆，失败不反馈给模型。

```json
{
  "id": "M04_2",
  "episode": "M04",
  "category": "rule",
  "mode": "harmony_no_memory",
  "event": {
    "source": "sensor",
    "text": "客厅没检测到运动，没提供持续时长。",
    "room": "living",
    "field": "motion",
    "value": false,
    "time": "07:00"
  },
  "before": {
    "world": {
      "devices": {
        "living.light": {
          "room": "living",
          "kind": "light",
          "state": {
            "power": false,
            "brightness": 50
          },
          "fields": {
            "power": "bool",
            "brightness": [
              0,
              100
            ]
          }
        },
        "bedroom.light": {
          "room": "bedroom",
          "kind": "light",
          "state": {
            "power": false,
            "brightness": 50
          },
          "fields": {
            "power": "bool",
            "brightness": [
              0,
              100
            ]
          }
        },
        "bathroom.light": {
          "room": "bathroom",
          "kind": "light",
          "state": {
            "power": false,
            "brightness": 50
          },
          "fields": {
            "power": "bool",
            "brightness": [
              0,
              100
            ]
          }
        },
        "bedroom.ac": {
          "room": "bedroom",
          "kind": "ac",
          "state": {
            "power": false,
            "temperature": 26
          },
          "fields": {
            "power": "bool",
            "temperature": [
              16,
              30
            ]
          }
        },
        "living.curtain": {
          "room": "living",
          "kind": "curtain",
          "state": {
            "position": 0
          },
          "fields": {
            "position": [
              0,
              100
            ]
          }
        }
      },
      "sensors": {
        "living.motion": false,
        "bathroom.motion": false,
        "bedroom.temperature": 26
      },
      "user_room": "living",
      "time": "20:00"
    },
    "memory": {
      "recent": [],
      "preferences": {},
      "rules": [
        {
          "room": "living",
          "event_field": "motion",
          "event_value": true,
          "target_room": "living",
          "kind": "light",
          "field": "brightness",
          "value": 50
        }
      ],
      "pending": null
    },
    "seen": []
  },
  "answer": {
    "trace": {
      "handler": {
        "urgency": "normal",
        "situation": "客厅未检测到运动，且无持续时长信息",
        "request": "客厅没检测到运动，没提供持续时长。",
        "needs_clarification": true
      },
      "agent": {
        "decision": "ignore",
        "reason": "消息是闲聊，不进行任何操作",
        "preference": null,
        "rule": null,
        "question": "哪个房间",
        "plan": []
      },
      "controller": {
        "commands": []
      },
      "binding_postprocess": {
        "raw_commands": [],
        "compiled_commands": [],
        "repaired": false,
        "decision_gate": false
      }
    },
    "output": {
      "decision": "ignore",
      "reason": "消息是闲聊，不进行任何操作",
      "preference": null,
      "rule": null,
      "question": "哪个房间",
      "commands": []
    },
    "execution": {
      "valid": true,
      "commands": [],
      "decision": "ignore"
    }
  },
  "grading": {
    "passed": true,
    "reasons": []
  },
  "after": {
    "world": {
      "devices": {
        "living.light": {
          "room": "living",
          "kind": "light",
          "state": {
            "power": false,
            "brightness": 50
          },
          "fields": {
            "power": "bool",
            "brightness": [
              0,
              100
            ]
          }
        },
        "bedroom.light": {
          "room": "bedroom",
          "kind": "light",
          "state": {
            "power": false,
            "brightness": 50
          },
          "fields": {
            "power": "bool",
            "brightness": [
              0,
              100
            ]
          }
        },
        "bathroom.light": {
          "room": "bathroom",
          "kind": "light",
          "state": {
            "power": false,
            "brightness": 50
          },
          "fields": {
            "power": "bool",
            "brightness": [
              0,
              100
            ]
          }
        },
        "bedroom.ac": {
          "room": "bedroom",
          "kind": "ac",
          "state": {
            "power": false,
            "temperature": 26
          },
          "fields": {
            "power": "bool",
            "temperature": [
              16,
              30
            ]
          }
        },
        "living.curtain": {
          "room": "living",
          "kind": "curtain",
          "state": {
            "position": 0
          },
          "fields": {
            "position": [
              0,
              100
            ]
          }
        }
      },
      "sensors": {
        "living.motion": false,
        "bathroom.motion": false,
        "bedroom.temperature": 26
      },
      "user_room": "living",
      "time": "07:00"
    },
    "memory": {
      "recent": [],
      "preferences": {},
      "rules": [
        {
          "room": "living",
          "event_field": "motion",
          "event_value": true,
          "target_room": "living",
          "kind": "light",
          "field": "brightness",
          "value": 50
        }
      ],
      "pending": null
    },
    "seen": []
  },
  "expected": {
    "decision": "ignore",
    "commands": []
  },
  "seconds": 2.3831
}
```
