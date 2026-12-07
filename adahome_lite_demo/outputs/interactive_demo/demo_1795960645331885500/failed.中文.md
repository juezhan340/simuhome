# failed：数据说明

最后修改：2026-11-29 21:57（Asia/Shanghai）

模型未能生成符合约束的提议，没有执行动作。

[完整JSON](failed.json)

```json
{
  "strategy": "adaptive",
  "category": "AMBIGUOUS",
  "cod": true,
  "route_attempts": [
    {
      "text": "{\"category\":\"AMBIGUOUS\"}",
      "meta": {
        "label": "demo_1795960645331885500_classify1",
        "seconds": 0.1508,
        "usage": {
          "completion_tokens": 9,
          "prompt_tokens": 142,
          "total_tokens": 151,
          "prompt_tokens_details": {
            "cached_tokens": 26
          }
        },
        "finish_reason": "stop"
      },
      "category": "AMBIGUOUS"
    }
  ],
  "plan_attempts": [
    {
      "text": "Draft: {\"living_room_television\":{\"status\":\"on\"}}",
      "meta": {
        "label": "demo_1795960645331885500_plan1",
        "seconds": 0.241,
        "usage": {
          "completion_tokens": 13,
          "prompt_tokens": 403,
          "total_tokens": 416,
          "prompt_tokens_details": {
            "cached_tokens": 0
          }
        },
        "finish_reason": "stop"
      },
      "error": "必须使用Draft:短草稿 换行 Action:JSON格式"
    },
    {
      "text": "Draft: {\"living_room_television\":{\"status\":\"on\"}}",
      "meta": {
        "label": "demo_1795960645331885500_plan2",
        "seconds": 0.1674,
        "usage": {
          "completion_tokens": 13,
          "prompt_tokens": 452,
          "total_tokens": 465,
          "prompt_tokens_details": {
            "cached_tokens": 399
          }
        },
        "finish_reason": "stop"
      },
      "error": "必须使用Draft:短草稿 换行 Action:JSON格式"
    }
  ],
  "plan": null,
  "error": "planning_constraints_failed",
  "seconds": 0.5592,
  "calls": 3,
  "usage": {
    "prompt_tokens": 997,
    "completion_tokens": 35,
    "total_tokens": 1032
  }
}
```
