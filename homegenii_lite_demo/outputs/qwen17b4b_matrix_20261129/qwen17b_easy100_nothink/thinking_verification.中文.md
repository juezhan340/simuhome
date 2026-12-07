# thinking_verification：运行数据说明

最后修改：2026-11-29 02:58（Asia/Shanghai）

实际模板及响应的思考开关验证，smoke不计入正式成绩。

```json
{
  "thinking": false,
  "longest_prompt_tokens": 1439,
  "template_assistant_suffix": "\n<think>\n\n</think>\n\n",
  "max_tokens": 5500,
  "reasoning_budget": 0,
  "smoke_response": {
    "ok": true
  },
  "smoke_metadata": {
    "provider": "local",
    "model": "qwen3-1.7b-q8_0-local",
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
    "seconds": 0.1342,
    "raw_call": "raw_calls/smoke_1.json",
    "timings": {
      "cache_n": 0,
      "prompt_n": 51,
      "prompt_ms": 45.347,
      "prompt_per_token_ms": 0.8891568627450981,
      "prompt_per_second": 1124.6609478025007,
      "predicted_n": 6,
      "predicted_ms": 57.52,
      "predicted_per_token_ms": 11.504000000000001,
      "predicted_per_second": 86.92628650904032
    },
    "max_tokens_requested": 5500
  }
}
```
