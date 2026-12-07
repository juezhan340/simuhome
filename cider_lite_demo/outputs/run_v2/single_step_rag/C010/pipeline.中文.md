最后修改：2026-12-04 17:16（Asia/Shanghai）

全部候选被公开接口或知识规则拒绝；独立评分尚未参与，失败保留。

```json
{
  "mode": "single_step_rag",
  "question": "开一下。",
  "intent": {
    "room": "living",
    "target_types": [],
    "goal_driven": false
  },
  "predicted_category": null,
  "evidence": {
    "devices": [
      {
        "id": "living.light",
        "type": "light",
        "room": "living",
        "state": {
          "power": false,
          "brightness": 30,
          "color_temp": 4000
        },
        "fields": {
          "power": "bool",
          "brightness": [
            0,
            100
          ],
          "color_temp": [
            1500,
            6500
          ]
        }
      },
      {
        "id": "living.ac",
        "type": "ac",
        "room": "living",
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
      {
        "id": "living.heater",
        "type": "heater",
        "room": "living",
        "state": {
          "power": true
        },
        "fields": {
          "power": "bool"
        }
      },
      {
        "id": "living.window",
        "type": "window",
        "room": "living",
        "state": {
          "open": false
        },
        "fields": {
          "open": "bool"
        }
      },
      {
        "id": "living.blind",
        "type": "blind",
        "room": "living",
        "state": {
          "open": false
        },
        "fields": {
          "open": "bool"
        }
      },
      {
        "id": "living.purifier",
        "type": "purifier",
        "room": "living",
        "state": {
          "power": false
        },
        "fields": {
          "power": "bool"
        }
      },
      {
        "id": "living.tv",
        "type": "tv",
        "room": "living",
        "state": {
          "power": true,
          "volume": 25
        },
        "fields": {
          "power": "bool",
          "volume": [
            0,
            100
          ]
        }
      },
      {
        "id": "living.sensor",
        "type": "sensor",
        "room": "living",
        "state": {
          "temperature": 26,
          "pm10": 25
        },
        "fields": {
          "temperature": [
            -30,
            60
          ],
          "pm10": [
            0,
            1000
          ]
        }
      }
    ],
    "context": {
      "user": {
        "id": "demo_user",
        "room": "living",
        "focus": "living.blind"
      },
      "environment": {
        "outdoor_temperature": 22,
        "outdoor_pm10": 20
      },
      "preferences": {
        "normal_living_brightness": 37,
        "morning_living_temperature": 24,
        "last_study_brightness": 63,
        "relax": {
          "brightness": 25,
          "color_temp": 2700,
          "tv_volume": 12
        },
        "movie": {
          "brightness": 15,
          "blind_open": false
        },
        "energy_saving": true
      }
    },
    "rules": [
      {
        "id": "r1",
        "kind": "prohibit",
        "atoms": [
          {
            "type": "ac",
            "field": "power",
            "value": true
          },
          {
            "type": "window",
            "field": "open",
            "value": true
          }
        ],
        "same_room": true,
        "explanation": "空调运行时开窗会导致冷气或暖气外泄，增加能耗并降低温控效果。"
      },
      {
        "id": "r2",
        "kind": "prohibit",
        "atoms": [
          {
            "type": "ac",
            "field": "power",
            "value": true
          },
          {
            "type": "heater",
            "field": "power",
            "value": true
          }
        ],
        "same_room": true,
        "explanation": "空调与取暖器同时运行会相互抵消温度调节效果，造成能源浪费甚至设备过载。"
      },
      {
        "id": "r3",
        "kind": "prohibit",
        "atoms": [
          {
            "type": "purifier",
            "field": "power",
            "value": true
          },
          {
            "type": "window",
            "field": "open",
            "value": true
          }
        ],
        "same_room": true,
        "explanation": "开窗通风会引入室外颗粒物，削弱净化器效果并增加其负荷。"
      },
      {
        "id": "r5",
        "kind": "recommend",
        "atoms": [
          {
            "type": "light",
            "field": "power",
            "value": true
          },
          {
            "type": "blind",
            "field": "open",
            "value": true
          }
        ],
        "same_room": true,
        "explanation": "根据自然光强度联动调节百叶窗开合与灯光亮度，可兼顾采光与节能。"
      },
      {
        "id": "r6",
        "kind": "recommend",
        "atoms": [
          {
            "type": "sensor",
            "field": "temperature",
            "value": 22
          },
          {
            "type": "ac",
            "field": "power",
            "value": true
          }
        ],
        "same_room": true,
        "explanation": "温度传感器数据可用于自动调节空调温度设定，实现闭环温控。"
      }
    ],
    "retrieval": {
      "hops": 3,
      "seed_nodes": [
        "urn:cider-demo:living.blind"
      ],
      "visited_nodes": 30,
      "traversed_triples": 66,
      "full_graph_triples": 134,
      "room": "living",
      "selected_devices": 8,
      "knowledge_enabled": true
    }
  },
  "plans": [
    {
      "actions": [
        {
          "device": "living.light",
          "field": "power",
          "op": "set",
          "value": true
        },
        {
          "device": "living.blind",
          "field": "open",
          "op": "set",
          "value": false
        },
        {
          "device": "living.ac",
          "field": "power",
          "op": "set",
          "value": true
        },
        {
          "device": "living.sensor",
          "field": "temperature",
          "op": "set",
          "value": 22
        }
      ]
    }
  ],
  "candidates": [
    {
      "valid": false,
      "error_type": "ValueError",
      "error": "禁止规则命中：[{\"rule\": \"r2\", \"devices\": [\"living.ac\", \"living.heater\"]}]",
      "events": [
        {
          "device": "living.light",
          "field": "power",
          "before": false,
          "after": true
        },
        {
          "device": "living.blind",
          "field": "open",
          "before": false,
          "after": false
        }
      ],
      "observations": []
    }
  ],
  "selected_index": null,
  "result": null
}
```
