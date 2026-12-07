最后修改：2026-12-04 15:28（Asia/Shanghai）

# query_001：中文说明

MiniLM真实向量检索，数据来自原版用户历史，没有测试预期标签。

```json
{
  "query": "How does Amal prefer to control TV volume in relation to lights? Does 'by the light' refer to a specific room, light device, or volume level?",
  "results": [
    {
      "text": "Instruction on 2023-08-05: Dim the lights in the living room.",
      "score": 0.4626666957610598
    },
    {
      "text": "Instruction on 2023-08-08: Usually red light gives me a better sleep quality.",
      "score": 0.31591961123022266
    },
    {
      "text": "Instruction on 2023-08-08: Usually red light gives me a better sleep quality.",
      "score": 0.31591961123022266
    },
    {
      "text": "Instruction on 2023-08-06: Turn off all the lights in the house.",
      "score": 0.3081506933695598
    },
    {
      "text": "Instruction on 2023-08-08: I have a hard time sleeping in the dark.",
      "score": 0.2193307236400672
    }
  ]
}
```
