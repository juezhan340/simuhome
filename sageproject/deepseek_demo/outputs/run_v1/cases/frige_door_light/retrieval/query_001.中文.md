最后修改：2026-12-04 15:30（Asia/Shanghai）

# query_001：中文说明

MiniLM真实向量检索，数据来自原版用户历史，没有测试预期标签。

```json
{
  "query": "Does the user have any preferences for dining room lighting or fridge-related automations?",
  "results": [
    {
      "text": "Instruction on 2023-08-04: Dim the lights in the living room.",
      "score": 0.48444939966892103
    },
    {
      "text": "Instruction on 2023-10-17: If I ask to turn the light on while the TV is on, turn on the light in the same room",
      "score": 0.4414632152842727
    },
    {
      "text": "Instruction on 2023-10-17: If I ask to turn the light on while the TV is on, turn on the light in the same room",
      "score": 0.4414632152842727
    },
    {
      "text": "Instruction on 2023-08-09: Dim the lights and play some relaxing music.",
      "score": 0.37460524205359524
    },
    {
      "text": "Instruction on 2023-08-01: Just for reference, I really like dim, warm temperature light. Makes me feel snug.",
      "score": 0.34593775845501895
    }
  ]
}
```
