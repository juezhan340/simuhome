最后修改：2026-12-05 21:40（Asia/Shanghai）

实际一轮输入、三个模块输出、执行前后状态与独立预期比较；段内保留记忆，失败不反馈给模型。

```json
{
  "id": "M01_2",
  "episode": "M01",
  "category": "preference",
  "mode": "harmony_no_memory",
  "event": {
    "source": "user",
    "text": "把客厅灯调到我喜欢的亮度，只改亮度。"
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
      "preferences": {
        "living.brightness": 37
      },
      "rules": [],
      "pending": null
    },
    "seen": []
  },
  "answer": {
    "trace": {
      "handler": {
        "urgency": "low",
        "situation": "用户要求调整客厅灯的亮度，但未提供具体亮度值。",
        "request": "把客厅灯调到我喜欢的亮度，只改亮度。",
        "needs_clarification": true
      },
      "agent": {
        "decision": "remember",
        "reason": "用户要求调整客厅灯的亮度，但未提供具体亮度值。",
        "preference": {
          "room": "living",
          "field": "brightness",
          "value": 50
        },
        "rule": null,
        "question": "哪个房间"
      },
      "controller": {
        "commands": []
      },
      "binding_postprocess": {
        "raw_commands": [],
        "compiled_commands": [],
        "repaired": false
      }
    },
    "output": {
      "decision": "remember",
      "reason": "用户要求调整客厅灯的亮度，但未提供具体亮度值。",
      "preference": {
        "room": "living",
        "field": "brightness",
        "value": 50
      },
      "rule": null,
      "question": "哪个房间",
      "commands": []
    },
    "execution": {
      "valid": true,
      "commands": [],
      "decision": "remember"
    }
  },
  "grading": {
    "passed": false,
    "reasons": [
      "commands",
      "decision",
      "extra_memory:preferences",
      "state:living.light.brightness"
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
      "preferences": {
        "living.brightness": 50
      },
      "rules": [],
      "pending": null
    },
    "seen": []
  },
  "expected": {
    "decision": "act",
    "commands": [
      {
        "device": "living.light",
        "field": "brightness",
        "value": 37
      }
    ]
  },
  "seconds": 2.7003
}
```
