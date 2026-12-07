最后修改：2026-12-04 15:28（Asia/Shanghai）

# query_001：中文说明

MiniLM真实向量检索，数据来自原版用户历史，没有测试预期标签。

```json
{
  "query": "Does the user have any preferences for dimming lights near the fireplace, such as preferred brightness levels or device names?",
  "results": [
    {
      "text": "Instruction on 2023-08-04: Dim the lights in the living room.",
      "score": 0.5122630112319118
    },
    {
      "text": "Instruction on 2023-08-01: Just for reference, I really like dim, warm temperature light. Makes me feel snug.",
      "score": 0.44829065618162633
    },
    {
      "text": "Instruction on 2023-08-01: Just for reference, I really like dim, warm temperature light. Makes me feel snug.",
      "score": 0.44829065618162633
    },
    {
      "text": "Instruction on 2023-08-09: Dim the lights and play some relaxing music.",
      "score": 0.3610437575970698
    },
    {
      "text": "Instruction on 2023-10-17: If I ask to turn the light on while the TV is on, turn on the light in the same room",
      "score": 0.3482820194386601
    }
  ]
}
```
