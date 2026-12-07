# thinking_verification：运行数据说明

最后修改：2026-11-29 01:41（Asia/Shanghai）

实际模板及响应的思考开关验证，smoke不计入正式成绩。

```json
{
  "thinking": true,
  "longest_prompt_tokens": 1435,
  "template_assistant_suffix": "\n",
  "max_tokens": 5500,
  "reasoning_budget": 3072,
  "smoke_response": {
    "ok": true
  },
  "smoke_metadata": {
    "provider": "local",
    "model": "qwen3-0.6b-q4_0-local",
    "thinking_enabled": true,
    "reasoning_chars": 341,
    "finish_reason": "stop",
    "usage": {
      "completion_tokens": 194,
      "prompt_tokens": 47,
      "total_tokens": 241,
      "prompt_tokens_details": {
        "cached_tokens": 0
      }
    },
    "seconds": 1.3426,
    "raw_call": "raw_calls/smoke_1.json",
    "timings": {
      "cache_n": 0,
      "prompt_n": 47,
      "prompt_ms": 46.344,
      "prompt_per_token_ms": 0.9860425531914894,
      "prompt_per_second": 1014.1550146728811,
      "predicted_n": 194,
      "predicted_ms": 1253.994,
      "predicted_per_token_ms": 6.497378238341969,
      "predicted_per_second": 153.9082324157851
    },
    "max_tokens_requested": 5500
  }
}
```
