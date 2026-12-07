最后修改：2026-12-05 21:45（Asia/Shanghai）

实际一轮输入、三个模块输出、执行前后状态与独立预期比较；段内保留记忆，失败不反馈给模型。

```json
{
  "id": "M01_1",
  "episode": "M01",
  "category": "preference",
  "mode": "harmony",
  "event": {
    "source": "user",
    "text": "记住：我喜欢客厅灯的亮度是37，现在别调灯。"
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
        "situation": "用户要求记住客厅灯的亮度为37，且要求不要调整灯的亮度。",
        "request": "记住：我喜欢客厅灯的亮度是37，现在别调灯。",
        "needs_clarification": false
      },
      "agent": {
        "decision": "remember",
        "reason": "用户明确要求记住客厅灯的亮度为37，且要求不要调整灯的亮度。",
        "preference": {
          "room": "living",
          "field": "brightness",
          "value": 37
        },
        "rule": null,
        "question": "",
        "plan": [
          {
            "room": "living",
            "kind": "light",
            "field": "brightness",
            "value": 37
          }
        ]
      },
      "controller": {
        "commands": [
          {
            "device": "living.light",
            "field": "brightness",
            "value": 37
          }
        ]
      },
      "binding_postprocess": {
        "raw_commands": [
          {
            "device": "living.light",
            "field": "brightness",
            "value": 37
          }
        ],
        "compiled_commands": [],
        "repaired": true,
        "decision_gate": true
      }
    },
    "output": {
      "decision": "remember",
      "reason": "用户明确要求记住客厅灯的亮度为37，且要求不要调整灯的亮度。",
      "preference": {
        "room": "living",
        "field": "brightness",
        "value": 37
      },
      "rule": null,
      "question": "",
      "commands": []
    },
    "execution": {
      "valid": true,
      "commands": [],
      "decision": "remember"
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
      "time": "20:00"
    },
    "memory": {
      "recent": [
        {
          "event": {
            "source": "user",
            "text": "记住：我喜欢客厅灯的亮度是37，现在别调灯。"
          },
          "reason": "用户明确要求记住客厅灯的亮度为37，且要求不要调整灯的亮度。",
          "execution": {
            "valid": true,
            "commands": [],
            "decision": "remember"
          }
        }
      ],
      "preferences": {
        "living.brightness": 37
      },
      "rules": [],
      "pending": null
    },
    "seen": []
  },
  "expected": {
    "decision": "remember",
    "commands": [],
    "preference": {
      "room": "living",
      "field": "brightness",
      "value": 37
    }
  },
  "seconds": 3.5327
}
```
