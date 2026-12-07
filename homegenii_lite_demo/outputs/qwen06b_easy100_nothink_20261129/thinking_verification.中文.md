# thinking_verification：运行数据说明

最后修改：2026-11-29 01:38（Asia/Shanghai）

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
    "model": "qwen3-0.6b-q4_0-local",
    "thinking_enabled": false,
    "reasoning_chars": 0,
    "finish_reason": "stop",
    "usage": {
      "completion_tokens": 10,
      "prompt_tokens": 51,
      "total_tokens": 61,
      "prompt_tokens_details": {
        "cached_tokens": 0
      }
    },
    "seconds": 0.1928,
    "raw_call": "raw_calls/smoke_1.json",
    "timings": {
      "cache_n": 0,
      "prompt_n": 51,
      "prompt_ms": 53.738,
      "prompt_per_token_ms": 1.053686274509804,
      "prompt_per_second": 949.0490900294019,
      "predicted_n": 10,
      "predicted_ms": 71.63,
      "predicted_per_token_ms": 7.958888888888889,
      "predicted_per_second": 125.64567918469916
    },
    "max_tokens_requested": 5500
  }
}
```
