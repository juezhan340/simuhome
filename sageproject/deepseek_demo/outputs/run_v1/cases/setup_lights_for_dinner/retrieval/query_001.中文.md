最后修改：2026-12-04 15:29（Asia/Shanghai）

# query_001：中文说明

MiniLM真实向量检索，数据来自原版用户历史，没有测试预期标签。

```json
{
  "query": "What are Dmitriy's preferences for lighting during dinner, such as brightness, color, or which rooms/lights to set?",
  "results": [
    {
      "text": "Instruction on 2023-08-09: Dim the lights in the living room.",
      "score": 0.48691948823447384
    },
    {
      "text": "Instruction on 2023-08-09: Yay! Its sunny outside. Turn the bedroom lights to yellow. I want my room to match the outside.",
      "score": 0.44612989225323685
    },
    {
      "text": "Instruction on 2023-08-09: Yay! Its sunny outside. Turn the bedroom lights to yellow. I want my room to match the outside.",
      "score": 0.44612989225323685
    },
    {
      "text": "Instruction on 2023-08-02: Dim the lights and play Barry Lyndon on the TV.",
      "score": 0.38745070311376
    },
    {
      "text": "Instruction on 2023-08-04: Turn off all the lights in the house.",
      "score": 0.3829136321341252
    }
  ]
}
```
