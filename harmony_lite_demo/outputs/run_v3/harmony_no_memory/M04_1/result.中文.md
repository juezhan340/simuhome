最后修改：2026-12-05 21:42（Asia/Shanghai）

实际一轮输入、三个模块输出、执行前后状态与独立预期比较；段内保留记忆，失败不反馈给模型。

```json
{
  "id": "M04_1",
  "episode": "M04",
  "category": "rule",
  "mode": "harmony_no_memory",
  "event": {
    "source": "user",
    "text": "以后客厅检测到运动就把客厅灯打开。只登记规则，现在别开灯。"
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
      "rules": [],
      "pending": null
    },
    "seen": []
  },
  "answer": {
    "trace": {
      "handler": {
        "urgency": "normal",
        "situation": "用户要求登记规则，同时明确表示不要开灯。",
        "request": "以后客厅检测到运动就把客厅灯打开。只登记规则，现在别开灯。",
        "needs_clarification": false
      },
      "agent": {
        "decision": "rule",
        "reason": "用户明确要求登记规则，且不执行当前动作。",
        "preference": null,
        "rule": {
          "room": "living",
          "event_field": "motion",
          "event_value": true,
          "target_room": "living",
          "kind": "light",
          "field": "brightness",
          "value": 50
        },
        "question": "",
        "plan": [
          {
            "room": "living",
            "kind": "light",
            "field": "brightness",
            "value": 50
          }
        ]
      },
      "controller": {
        "commands": [
          {
            "device": "living.light",
            "field": "brightness",
            "value": 50
          }
        ]
      },
      "binding_postprocess": {
        "raw_commands": [
          {
            "device": "living.light",
            "field": "brightness",
            "value": 50
          }
        ],
        "compiled_commands": [
          {
            "device": "living.light",
            "field": "brightness",
            "value": 50
          }
        ],
        "repaired": false
      }
    },
    "output": {
      "decision": "rule",
      "reason": "用户明确要求登记规则，且不执行当前动作。",
      "preference": null,
      "rule": {
        "room": "living",
        "event_field": "motion",
        "event_value": true,
        "target_room": "living",
        "kind": "light",
        "field": "brightness",
        "value": 50
      },
      "question": "",
      "commands": [
        {
          "device": "living.light",
          "field": "brightness",
          "value": 50
        }
      ]
    },
    "execution": {
      "valid": false,
      "error": "unexpected_commands",
      "commands": []
    }
  },
  "grading": {
    "passed": false,
    "reasons": [
      "decision",
      "interface:unexpected_commands",
      "rule"
    ]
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
      "time": "20:00"
    },
    "memory": {
      "recent": [],
      "preferences": {},
      "rules": [],
      "pending": null
    },
    "seen": []
  },
  "expected": {
    "decision": "rule",
    "commands": [],
    "rule": {
      "room": "living",
      "event_field": "motion",
      "event_value": true,
      "target_room": "living",
      "kind": "light",
      "field": "power",
      "value": true
    }
  },
  "seconds": 3.5985
}
```
