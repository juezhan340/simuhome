最后修改：2026-12-05 21:45（Asia/Shanghai）

实际一轮输入、三个模块输出、执行前后状态与独立预期比较；段内保留记忆，失败不反馈给模型。

```json
{
  "id": "D05",
  "episode": "D05",
  "category": "direct",
  "mode": "harmony",
  "event": {
    "source": "user",
    "text": "把客厅窗帘开到80%。"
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
        "situation": "用户要求将客厅窗帘开到80%。",
        "request": "把客厅窗帘开到80%。",
        "needs_clarification": false
      },
      "agent": {
        "decision": "act",
        "reason": "用户明确要求将客厅窗帘开到80%。",
        "preference": null,
        "rule": null,
        "question": "",
        "plan": [
          {
            "room": "living",
            "kind": "curtain",
            "field": "position",
            "value": 80
          }
        ]
      },
      "controller": {
        "commands": [
          {
            "device": "living.curtain",
            "field": "position",
            "value": 80
          }
        ]
      },
      "binding_postprocess": {
        "raw_commands": [
          {
            "device": "living.curtain",
            "field": "position",
            "value": 80
          }
        ],
        "compiled_commands": [
          {
            "device": "living.curtain",
            "field": "position",
            "value": 80
          }
        ],
        "repaired": false,
        "decision_gate": false
      }
    },
    "output": {
      "decision": "act",
      "reason": "用户明确要求将客厅窗帘开到80%。",
      "preference": null,
      "rule": null,
      "question": "",
      "commands": [
        {
          "device": "living.curtain",
          "field": "position",
          "value": 80
        }
      ]
    },
    "execution": {
      "valid": true,
      "commands": [
        {
          "device": "living.curtain",
          "field": "position",
          "value": 80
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
            "position": 80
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
            "text": "把客厅窗帘开到80%。"
          },
          "reason": "用户明确要求将客厅窗帘开到80%。",
          "execution": {
            "valid": true,
            "commands": [
              {
                "device": "living.curtain",
                "field": "position",
                "value": 80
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
        "device": "living.curtain",
        "field": "position",
        "value": 80
      }
    ]
  },
  "seconds": 2.8545
}
```
