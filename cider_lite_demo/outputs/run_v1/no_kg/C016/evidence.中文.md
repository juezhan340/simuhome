最后修改：2026-12-04 17:10（Asia/Shanghai）

只含在线可见的结构解析、实际RDF子图证据和检索统计，不含题目独立预期。

```json
{
  "intent": {
    "is_query": false,
    "goal_driven": false,
    "context_required": true,
    "target_explicit": false,
    "action_explicit": true,
    "target_types": [
      "light"
    ],
    "room": "bedroom",
    "goal": "打开灯"
  },
  "predicted_category": "d",
  "evidence": {
    "devices": [
      {
        "id": "bedroom.light",
        "type": "light",
        "room": "bedroom",
        "state": {
          "power": false,
          "brightness": 60,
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
        "id": "bedroom.ac",
        "type": "ac",
        "room": "bedroom",
        "state": {
          "power": false,
          "temperature": 25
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
        "id": "bedroom.window",
        "type": "window",
        "room": "bedroom",
        "state": {
          "open": false
        },
        "fields": {
          "open": "bool"
        }
      }
    ],
    "context": {
      "user": {
        "id": "demo_user",
        "room": "bedroom",
        "focus": "bedroom.light"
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
      "room": "bedroom"
    }
  }
}
```
