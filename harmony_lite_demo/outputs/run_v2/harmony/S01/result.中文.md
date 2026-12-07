最后修改：2026-12-05 21:39（Asia/Shanghai）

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
        "urgency": "low",
        "situation": "早晨有人进浴室，检测到运动。",
        "request": "早晨有人进浴室，检测到运动。",
        "needs_clarification": false
      },
      "agent": {
        "decision": "act",
        "reason": "检测到浴室运动，需主动开灯",
        "preference": null,
        "rule": null,
        "question": ""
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
      "decision": "act",
      "reason": "检测到浴室运动，需主动开灯",
      "preference": null,
      "rule": null,
      "question": "",
      "commands": []
    },
    "execution": {
      "valid": false,
      "error": "empty_act",
      "commands": []
    }
  },
  "grading": {
    "passed": false,
    "reasons": [
      "commands",
      "decision",
      "interface:empty_act",
      "state:bathroom.light.power"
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
          "reason": "检测到浴室运动，需主动开灯",
          "execution": {
            "valid": false,
            "error": "empty_act",
            "commands": []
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
  "seconds": 2.2181
}
```
