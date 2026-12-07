最后修改：2026-12-05 21:36（Asia/Shanghai）

实际一轮输入、三个模块输出、执行前后状态与独立预期比较；段内保留记忆，失败不反馈给模型。

```json
{
  "id": "D06",
  "episode": "D06",
  "category": "direct",
  "mode": "flat",
  "event": {
    "source": "user",
    "text": "执行睡觉场景：关卧室灯，打开卧室空调，温度调到24度。"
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
    "trace": {},
    "output": {
      "decision": "act",
      "reason": "用户明确执行睡觉场景，需要关卧室灯、开卧室空调并调温度到24度。",
      "preference": null,
      "rule": null,
      "question": "",
      "commands": [
        {
          "device": "bedroom.ac",
          "field": "power",
          "value": true
        },
        {
          "device": "bedroom.light",
          "field": "power",
          "value": true
        },
        {
          "device": "bedroom.ac",
          "field": "temperature",
          "value": 24
        }
      ]
    },
    "execution": {
      "valid": true,
      "commands": [
        {
          "device": "bedroom.ac",
          "field": "power",
          "value": true
        },
        {
          "device": "bedroom.light",
          "field": "power",
          "value": true
        },
        {
          "device": "bedroom.ac",
          "field": "temperature",
          "value": 24
        }
      ],
      "decision": "act"
    }
  },
  "grading": {
    "passed": false,
    "reasons": [
      "commands",
      "state:bedroom.light.power"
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
            "power": true,
            "temperature": 24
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
            "text": "执行睡觉场景：关卧室灯，打开卧室空调，温度调到24度。"
          },
          "reason": "用户明确执行睡觉场景，需要关卧室灯、开卧室空调并调温度到24度。",
          "execution": {
            "valid": true,
            "commands": [
              {
                "device": "bedroom.ac",
                "field": "power",
                "value": true
              },
              {
                "device": "bedroom.light",
                "field": "power",
                "value": true
              },
              {
                "device": "bedroom.ac",
                "field": "temperature",
                "value": 24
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
        "device": "bedroom.light",
        "field": "power",
        "value": false
      },
      {
        "device": "bedroom.ac",
        "field": "power",
        "value": true
      },
      {
        "device": "bedroom.ac",
        "field": "temperature",
        "value": 24
      }
    ]
  },
  "seconds": 1.9604
}
```
