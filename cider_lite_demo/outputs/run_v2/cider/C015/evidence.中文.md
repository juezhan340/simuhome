最后修改：2026-12-04 17:17（Asia/Shanghai）

只含在线可见的结构解析、实际RDF子图证据和检索统计，不含题目独立预期。

```json
{
  "intent": {
    "is_query": false,
    "goal_driven": true,
    "context_required": false,
    "target_explicit": false,
    "action_explicit": true,
    "target_types": [
      "light",
      "ac",
      "heater",
      "window",
      "blind",
      "purifier",
      "tv"
    ],
    "room": "hall",
    "goal": "将入口布置成夜间看护环境"
  },
  "predicted_category": "c",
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
        "room": "hall",
        "focus": "hall.camera"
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
        "id": "r4",
        "kind": "recommend",
        "atoms": [
          {
            "type": "camera",
            "field": "power",
            "value": true
          },
          {
            "type": "light",
            "field": "power",
            "value": true
          }
        ],
        "same_room": true,
        "explanation": "摄像头与灯光协同可提升安防场景下的可视记录效果。"
      }
    ],
    "retrieval": {
      "hops": 3,
      "seed_nodes": [
        "urn:cider-demo:hall.light"
      ],
      "visited_nodes": 26,
      "traversed_triples": 65,
      "full_graph_triples": 134,
      "room": "hall",
      "selected_devices": 3,
      "knowledge_enabled": true
    }
  }
}
```
