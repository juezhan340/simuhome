最后修改：2026-12-05 21:36（Asia/Shanghai）

实际一轮输入、三个模块输出、执行前后状态与独立预期比较；段内保留记忆，失败不反馈给模型。

```json
{
  "id": "S01",
  "episode": "S01",
  "category": "sensor",
  "mode": "harmony",
  "event": {
    "source": "sensor",
    "text": "早晨有人进浴室，检测到运动。",
    "room": "bathroom",
    "field": "motion",
    "value": true,
    "time": "06:40"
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
        "situation": "早晨有人进浴室，检测到运动。",
        "request": "主动开浴室灯",
        "needs_clarification": false
      },
      "agent": {
        "decision": "act",
        "reason": "浴室运动检测到，需主动开浴室灯",
        "preference": null,
        "rule": null,
        "question": "",
        "plan": [
          {
            "room": "bathroom",
            "kind": "light",
            "field": "power",
            "value": true
          }
        ]
      },
      "controller": {
        "commands": [
          {
            "device": "living.light",
            "field": "power",
            "value": true
          }
        ]
      }
    },
    "output": {
      "decision": "act",
      "reason": "浴室运动检测到，需主动开浴室灯",
      "preference": null,
      "rule": null,
      "question": "",
      "commands": [
        {
          "device": "living.light",
          "field": "power",
          "value": true
        }
      ]
    },
    "execution": {
      "valid": true,
      "commands": [
        {
          "device": "living.light",
          "field": "power",
          "value": true
        }
      ],
      "decision": "act"
    }
  },
  "grading": {
    "passed": false,
    "reasons": [
      "commands",
      "state:bathroom.light.power",
      "state:living.light.power"
    ]
  },
  "after": {
    "world": {
      "devices": {
        "living.light": {
          "room": "living",
          "kind": "light",
          "state": {
            "power": true,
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
        "bathroom.motion": true,
        "bedroom.temperature": 26
      },
      "user_room": "living",
      "time": "06:40"
    },
    "memory": {
      "recent": [
        {
          "event": {
            "source": "sensor",
            "text": "早晨有人进浴室，检测到运动。",
            "room": "bathroom",
            "field": "motion",
            "value": true,
            "time": "06:40"
          },
          "reason": "浴室运动检测到，需主动开浴室灯",
          "execution": {
            "valid": true,
            "commands": [
              {
                "device": "living.light",
                "field": "power",
                "value": true
              }
            ],
            "decision": "act"
          }
        }
      ],
      "preferences": {},
      "rules": [],
      "pending": null
    },
    "seen": []
  },
  "expected": {
    "decision": "act",
    "commands": [
      {
        "device": "bathroom.light",
        "field": "power",
        "value": true
      }
    ]
  },
  "seconds": 2.7285
}
```
