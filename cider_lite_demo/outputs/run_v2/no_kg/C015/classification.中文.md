最后修改：2026-12-04 17:17（Asia/Shanghai）

语义模板及确定性类别单独保存；后续规划失败时不丢失分类结果。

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
  "predicted_category": "c"
}
```
