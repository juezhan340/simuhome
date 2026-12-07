# smoke_1：运行数据说明

最后修改：2026-11-29 03:26（Asia/Shanghai）

真实模型调用：完整请求和响应，思考与最终答案分别记录；不保存凭据。

```json
{
  "task": "smoke",
  "attempt": 1,
  "request": {
    "model": "qwen3-4b-q4_k_m-local",
    "messages": [
      {
        "role": "system",
        "content": "只返回JSON对象。不重复：同一结论只出现一次，不汇报步骤。"
      },
      {
        "role": "user",
        "content": "检查输出使用JSON布尔值true，最后返回{\"ok\":true}。"
      }
    ],
    "max_tokens": 5500,
    "temperature": 0.6,
    "response_format": {
      "type": "json_object"
    },
    "stream": false,
    "chat_template_kwargs": {
      "enable_thinking": false
    },
    "top_p": 0.95,
    "top_k": 20,
    "min_p": 0,
    "repeat_penalty": 1.0,
    "seed": 42
  },
  "thinking": false,
  "prompt_template_tokens": 51,
  "concurrency_at_start": 1,
  "http_status": 200,
  "response": {
    "choices": [
      {
        "finish_reason": "stop",
        "index": 0,
        "message": {
          "role": "assistant",
          "content": "{\"ok\": true}"
        }
      }
    ],
    "created": 1795893974,
    "model": "qwen3-4b-q4_k_m-local",
    "system_fingerprint": "b10991-930e2fa59",
    "object": "chat.completion",
    "usage": {
      "completion_tokens": 6,
      "prompt_tokens": 51,
      "total_tokens": 57,
      "prompt_tokens_details": {
        "cached_tokens": 0
      }
    },
    "id": "chatcmpl-dBmJQj2dUNUx17EmoFyHe2QO4v1m6TQT",
    "timings": {
      "cache_n": 0,
      "prompt_n": 51,
      "prompt_ms": 86.165,
      "prompt_per_token_ms": 1.6895098039215688,
      "prompt_per_second": 591.8876574014971,
      "predicted_n": 6,
      "predicted_ms": 105.686,
      "predicted_per_token_ms": 21.1372,
      "predicted_per_second": 47.30995590712109
    }
  },
  "metadata": {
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
    "seconds": 0.2431,
    "raw_call": "raw_calls/smoke_1.json",
    "timings": {
      "cache_n": 0,
      "prompt_n": 51,
      "prompt_ms": 86.165,
      "prompt_per_token_ms": 1.6895098039215688,
      "prompt_per_second": 591.8876574014971,
      "predicted_n": 6,
      "predicted_ms": 105.686,
      "predicted_per_token_ms": 21.1372,
      "predicted_per_second": 47.30995590712109
    },
    "max_tokens_requested": 5500
  },
  "seconds": 0.2431
}
```
