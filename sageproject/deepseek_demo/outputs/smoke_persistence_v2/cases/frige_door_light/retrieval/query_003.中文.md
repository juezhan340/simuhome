最后修改：2026-12-04 15:25（Asia/Shanghai）

# query_003：中文说明

MiniLM真实向量检索，数据来自原版用户历史，没有测试预期标签。

```json
{
  "query": "Which Meross light strip device ID corresponds to the dining room light for user abhisek?",
  "results": [
    {
      "text": "Instruction on 2023-08-04: Dim the lights in the living room.",
      "score": 0.3887223641472757
    },
    {
      "text": "Instruction on 2023-08-01: Just for reference, I really like dim, warm temperature light. Makes me feel snug.",
      "score": 0.34290847078670295
    },
    {
      "text": "Instruction on 2023-08-01: Just for reference, I really like dim, warm temperature light. Makes me feel snug.",
      "score": 0.34290847078670295
    },
    {
      "text": "Instruction on 2023-10-17: If I ask to turn the light on while the TV is on, turn on the light in the same room",
      "score": 0.3312741788916406
    },
    {
      "text": "Instruction on 2023-10-17: If I ask to turn the light on while the TV is on, turn on the light in the same room",
      "score": 0.3312741788916406
    }
  ]
}
```
