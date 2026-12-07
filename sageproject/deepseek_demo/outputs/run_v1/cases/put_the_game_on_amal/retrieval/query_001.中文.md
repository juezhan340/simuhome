最后修改：2026-12-04 15:29（Asia/Shanghai）

# query_001：中文说明

MiniLM真实向量检索，数据来自原版用户历史，没有测试预期标签。

```json
{
  "query": "Which TV is located by the credenza, and what sport or team does the user mean by 'the game'?",
  "results": [
    {
      "text": "Instruction on 2023-08-07: Can you suggest a basketball or soccer game for me to watch?",
      "score": 0.42806791190085186
    },
    {
      "text": "Instruction on 2023-08-07: Who is playing in the next soccer match?",
      "score": 0.4009669219334284
    },
    {
      "text": "Instruction on 2023-08-01: Can you find me a basketball game to watch featuring my favorite team, Barcelona?",
      "score": 0.40079235041429273
    },
    {
      "text": "Instruction on 2023-08-03: Turn on the TV and switch to channel ESPN.",
      "score": 0.3900542462223211
    },
    {
      "text": "Instruction on 2023-08-07: Set a reminder for the next soccer match I want to watch.",
      "score": 0.38112071794719227
    }
  ]
}
```
