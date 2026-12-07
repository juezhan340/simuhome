最后修改：2026-12-04 17:16（Asia/Shanghai）

只含在线可见的结构解析、实际RDF子图证据和检索统计，不含题目独立预期。

```json
{
  "intent": {
    "is_query": false,
    "goal_driven": true,
    "context_required": true,
    "target_explicit": false,
    "action_explicit": true,
    "target_types": [
      "ac",
      "purifier",
      "heater",
      "window",
      "blind"
    ],
    "room": "living",
    "goal": "改善空气和舒适度"
  },
  "predicted_category": "c",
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
        "focus": "living.tv"
      },
      "environment": {
        "outdoor_temperature": 22,
        "outdoor_pm10": 20
      }
    },
    "rules": [],
    "retrieval": {
      "hops": 0,
      "knowledge_enabled": false,
      "mode": "flat_device_catalogue",
      "room": "living"
    }
  }
}
```
