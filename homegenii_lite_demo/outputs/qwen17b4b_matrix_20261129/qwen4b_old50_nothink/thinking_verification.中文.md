# thinking_verification：运行数据说明

最后修改：2026-11-29 03:09（Asia/Shanghai）

实际模板及响应的思考开关验证，smoke不计入正式成绩。

```json
{
  "thinking": false,
  "longest_prompt_tokens": 2160,
  "template_assistant_suffix": "\n<think>\n\n</think>\n\n",
  "max_tokens": 5500,
  "reasoning_budget": 0,
  "smoke_response": {
    "ok": true
  },
  "smoke_metadata": {
    "provider": "local",
    "model": "qwen3-4b-q4_k_m-local",
    "thinking_enabled": false,
    "reasoning_chars": 0,
    "finish_reason": "stop",
    "usage": {
      "completion_tokens": 6,
      "prompt_tokens": 51,
      "total_tokens": 57,
      "prompt_tokens_details": {
        "cached_tokens": 0
      }
    },
    "seconds": 0.2015,
    "raw_call": "raw_calls/smoke_1.json",
    "timings": {
      "cache_n": 0,
      "prompt_n": 51,
      "prompt_ms": 70.439,
      "prompt_per_token_ms": 1.3811568627450979,
      "prompt_per_second": 724.030721617286,
      "predicted_n": 6,
      "predicted_ms": 84.114,
      "predicted_per_token_ms": 16.8228,
      "predicted_per_second": 59.44313669543714
    },
    "max_tokens_requested": 5500
  }
}
```
