最后修改：2026-12-04 15:25（Asia/Shanghai）

# query_001：中文说明

MiniLM真实向量检索，数据来自原版用户历史，没有测试预期标签。

```json
{
  "query": "Does the user have any preferences for automating dining room lights based on fridge door opening, such as brightness level or timing?",
  "results": [
    {
      "text": "Instruction on 2023-08-04: Dim the lights in the living room.",
      "score": 0.4695966286737604
    },
    {
      "text": "Instruction on 2023-10-17: If I ask to turn the light on while the TV is on, turn on the light in the same room",
      "score": 0.41035305459277954
    },
    {
      "text": "Instruction on 2023-10-17: If I ask to turn the light on while the TV is on, turn on the light in the same room",
      "score": 0.41035305459277954
    },
    {
      "text": "Instruction on 2023-08-01: Just for reference, I really like dim, warm temperature light. Makes me feel snug.",
      "score": 0.365822524219928
    },
    {
      "text": "Instruction on 2023-08-01: Just for reference, I really like dim, warm temperature light. Makes me feel snug.",
      "score": 0.365822524219928
    }
  ]
}
```
