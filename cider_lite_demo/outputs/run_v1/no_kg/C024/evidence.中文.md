最后修改：2026-12-04 17:11（Asia/Shanghai）

只含在线可见的结构解析、实际RDF子图证据和检索统计，不含题目独立预期。

```json
{
  "intent": {
    "is_query": true,
    "goal_driven": false,
    "context_required": true,
    "target_explicit": false,
    "action_explicit": true,
    "target_types": [],
    "room": "hall",
    "goal": "询问入口门当前状态"
  },
  "predicted_category": "e",
  "evidence": {
    "devices": [
      {
        "id": "hall.light",
        "type": "light",
        "room": "hall",
        "state": {
          "power": false,
          "brightness": 10,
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
        "id": "hall.camera",
        "type": "camera",
        "room": "hall",
        "state": {
          "power": false
        },
        "fields": {
          "power": "bool"
        }
      },
      {
        "id": "hall.lock",
        "type": "lock",
        "room": "hall",
        "state": {
          "locked": false
        },
        "fields": {
          "locked": "bool"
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
      "room": "hall"
    }
  }
}
```
