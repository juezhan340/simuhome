# thinking_verification：运行数据说明

最后修改：2026-11-29 03:29（Asia/Shanghai）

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
    "model": "qwen3-4b-q4_k_m-local",
    "thinking_enabled": true,
    "reasoning_chars": 477,
    "finish_reason": "stop",
    "usage": {
      "completion_tokens": 264,
      "prompt_tokens": 47,
      "total_tokens": 311,
      "prompt_tokens_details": {
        "cached_tokens": 0
      }
    },
    "seconds": 3.3721,
    "raw_call": "raw_calls/smoke_1.json",
    "timings": {
      "cache_n": 0,
      "prompt_n": 47,
      "prompt_ms": 68.935,
      "prompt_per_token_ms": 1.4667021276595744,
      "prompt_per_second": 681.8016972510336,
      "predicted_n": 264,
      "predicted_ms": 3273.626,
      "predicted_per_token_ms": 12.447247148288975,
      "predicted_per_second": 80.33904911556787
    },
    "max_tokens_requested": 5500
  }
}
```
