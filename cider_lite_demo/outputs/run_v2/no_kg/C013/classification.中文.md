最后修改：2026-12-04 17:16（Asia/Shanghai）

语义模板及确定性类别单独保存；后续规划失败时不丢失分类结果。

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
  "predicted_category": "c"
}
```
