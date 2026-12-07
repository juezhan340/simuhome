最后修改：2026-12-05 21:36（Asia/Shanghai）

实际一轮输入、三个模块输出、执行前后状态与独立预期比较；段内保留记忆，失败不反馈给模型。

```json
{
  "id": "D02",
  "episode": "D02",
  "category": "direct",
  "mode": "harmony",
  "event": {
    "source": "user",
    "text": "把卧室的灯关掉。"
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
        "situation": "用户要求关闭卧室的灯",
        "request": "关闭卧室的灯",
        "needs_clarification": false
      },
      "agent": {
        "decision": "act",
        "reason": "用户要求关闭卧室的灯",
        "preference": null,
        "rule": null,
        "question": "",
        "plan": [
          {
            "room": "bedroom",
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
      "reason": "用户要求关闭卧室的灯",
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
      "state:bedroom.light.power",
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
            "text": "把卧室的灯关掉。"
          },
          "reason": "用户要求关闭卧室的灯",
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
        "device": "bedroom.light",
        "field": "power",
        "value": false
      }
    ]
  },
  "seconds": 3.0892
}
```
