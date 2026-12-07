# thinking_verification：运行数据说明

最后修改：2026-11-29 01:29（Asia/Shanghai）

实际模板及响应的思考开关验证，smoke不计入正式成绩。

```json
{
  "thinking": true,
  "longest_prompt_tokens": 2156,
  "template_assistant_suffix": "\n",
  "max_tokens": 5500,
  "reasoning_budget": 3072,
  "smoke_response": {
    "answer": 391
  },
  "smoke_metadata": {
    "provider": "local",
    "model": "qwen3-0.6b-q4_0-local",
    "thinking_enabled": true,
    "reasoning_chars": 238,
    "finish_reason": "stop",
    "usage": {
      "completion_tokens": 166,
      "prompt_tokens": 47,
      "total_tokens": 213,
      "prompt_tokens_details": {
        "cached_tokens": 0
      }
    },
    "seconds": 1.3091,
    "raw_call": "raw_calls/smoke_1.json",
    "timings": {
      "cache_n": 0,
      "prompt_n": 47,
      "prompt_ms": 63.767,
      "prompt_per_token_ms": 1.356744680851064,
      "prompt_per_second": 737.0583530666332,
      "predicted_n": 166,
      "predicted_ms": 1194.173,
      "predicted_per_token_ms": 7.237412121212121,
      "predicted_per_second": 138.17093503202634
    },
    "max_tokens_requested": 5500
  }
}
```
