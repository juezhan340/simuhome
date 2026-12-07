最后修改：2026-12-04 17:09（Asia/Shanghai）

只含在线可见的结构解析、实际RDF子图证据和检索统计，不含题目独立预期。

```json
{
  "intent": {
    "is_query": false,
    "goal_driven": false,
    "context_required": false,
    "target_explicit": true,
    "action_explicit": true,
    "target_types": [
      "light"
    ],
    "room": "study",
    "goal": "将书房灯的亮度调到40。"
  },
  "predicted_category": "a",
  "evidence": {
    "devices": [
      {
        "id": "study.light",
        "type": "light",
        "room": "study",
        "state": {
          "power": false,
          "brightness": 20,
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
    "rules": [],
    "retrieval": {
      "hops": 3,
      "seed_nodes": [
        "urn:cider-demo:study.light"
      ],
      "visited_nodes": 25,
      "traversed_triples": 58,
      "full_graph_triples": 134,
      "room": "study",
      "selected_devices": 1,
      "knowledge_enabled": true
    }
  }
}
```
