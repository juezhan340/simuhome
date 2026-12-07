最后修改：2026-12-05 21:40（Asia/Shanghai）

实际一轮输入、三个模块输出、执行前后状态与独立预期比较；段内保留记忆，失败不反馈给模型。

```json
{
  "id": "M02_2",
  "episode": "M02",
  "category": "preference",
  "mode": "flat",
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
      "recent": [
        {
          "event": {
            "source": "user",
            "text": "记住：我喜欢客厅灯的亮度是73，现在别调灯。"
          },
          "reason": "用户明确表示喜欢客厅灯的亮度是73，且要求不要调整灯的亮度。",
          "execution": {
            "valid": true,
            "commands": [],
            "decision": "remember"
          }
        }
      ],
      "preferences": {
        "living.brightness": 73
      },
      "rules": [],
      "pending": null
    },
    "seen": []
  },
  "answer": {
    "trace": {},
    "output": {
      "decision": "act",
      "reason": "用户明确要求调整客厅灯的亮度，且只修改亮度。",
      "preference": {
        "room": "living",
        "field": "brightness",
        "value": 73
      },
      "rule": null,
      "question": "",
      "commands": [
        {
          "device": "living.light",
          "field": "brightness",
          "value": 73
        }
      ]
    },
    "execution": {
      "valid": true,
      "commands": [
        {
          "device": "living.light",
          "field": "brightness",
          "value": 73
        }
      ],
      "decision": "act"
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
            "brightness": 73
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
            "text": "记住：我喜欢客厅灯的亮度是73，现在别调灯。"
          },
          "reason": "用户明确表示喜欢客厅灯的亮度是73，且要求不要调整灯的亮度。",
          "execution": {
            "valid": true,
            "commands": [],
            "decision": "remember"
          }
        },
        {
          "event": {
            "source": "user",
            "text": "把客厅灯调到我喜欢的亮度，只改亮度。"
          },
          "reason": "用户明确要求调整客厅灯的亮度，且只修改亮度。",
          "execution": {
            "valid": true,
            "commands": [
              {
                "device": "living.light",
                "field": "brightness",
                "value": 73
              }
            ],
            "decision": "act"
          }
        }
      ],
      "preferences": {
        "living.brightness": 73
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
        "value": 73
      }
    ]
  },
  "seconds": 1.7188
}
```
