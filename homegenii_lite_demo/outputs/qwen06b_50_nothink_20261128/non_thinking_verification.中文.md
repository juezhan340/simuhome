# non_thinking_verification：运行数据说明

最后修改：2026-11-28 19:38（Asia/Shanghai）

关闭thinking的模板和真实响应验证；最小调用不计入50题正确率。

```json
{
  "thinking_disabled": true,
  "template_assistant_suffix": "\n<think>\n\n</think>\n\n",
  "longest_prompt_tokens": 2160,
  "generation_limit": 2200,
  "per_slot_context": 8192,
  "smoke_response": {
    "ok": true
  },
  "smoke_model_metadata": {
    "provider": "local_llama_cpp",
    "model": "qwen3-0.6b-q4_0-local",
    "seconds": 2.293,
    "usage": {
      "completion_tokens": 10,
      "prompt_tokens": 33,
      "total_tokens": 43,
      "prompt_tokens_details": {
        "cached_tokens": 0
      }
    },
    "finish_reason": "stop",
    "reasoning_chars": 0,
    "thinking_tags_in_content": false,
    "raw_call": "raw_calls/smoke_1.json",
    "timings": {
      "cache_n": 0,
      "prompt_n": 33,
      "prompt_ms": 1855.894,
      "prompt_per_token_ms": 56.23921212121212,
      "prompt_per_second": 17.78118793422469,
      "predicted_n": 10,
      "predicted_ms": 389.933,
      "predicted_per_token_ms": 43.32588888888889,
      "predicted_per_second": 23.08088825516178
    }
  }
}
```
