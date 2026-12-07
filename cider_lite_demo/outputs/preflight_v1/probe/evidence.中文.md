最后修改：2026-12-04 17:07（Asia/Shanghai）

只含在线可见的结构解析、实际RDF子图证据和检索统计，不含题目独立预期。

```json
{
  "intent": {
    "is_query": false,
    "goal_driven": false,
    "context_required": true,
    "target_explicit": true,
    "action_explicit": true,
    "target_types": [
      "light"
    ],
    "room": "bedroom",
    "goal": "查询卧室灯的色温数值"
  },
  "predicted_category": "d",
  "evidence": {
    "devices": [
      {
        "id": "bedroom.light",
        "type": "light",
        "room": "bedroom",
        "state": {
          "power": true,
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
        "room": "living",
        "focus": "living.tv"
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
      }
    ],
    "retrieval": {
      "hops": 3,
      "seed_nodes": [
        "urn:cider-demo:bedroom.light"
      ],
      "visited_nodes": 27,
      "traversed_triples": 68,
      "full_graph_triples": 134,
      "room": "bedroom",
      "selected_devices": 3,
      "knowledge_enabled": true
    }
  }
}
```
