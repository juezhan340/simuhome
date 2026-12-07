# smoke_1：运行数据说明

最后修改：2026-11-28 19:38（Asia/Shanghai）

本机Qwen原始请求、未裁剪响应、finish_reason、token与耗时。没有云端回退。

```json
{
  "task": "smoke",
  "attempt": 1,
  "request": {
    "model": "qwen3-0.6b-q4_0-local",
    "messages": [
      {
        "role": "system",
        "content": "只输出JSON对象，不输出其他信息。"
      },
      {
        "role": "user",
        "content": "返回{\"ok\":true}"
      }
    ],
    "temperature": 0,
    "max_tokens": 2200,
    "response_format": {
      "type": "json_object"
    },
    "chat_template_kwargs": {
      "enable_thinking": false
    },
    "top_p": 1.0,
    "top_k": 0,
    "min_p": 0.0,
    "repeat_penalty": 1.0,
    "seed": 42,
    "stream": false
  },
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
    "created": 1795865884,
    "model": "qwen3-0.6b-q4_0-local",
    "system_fingerprint": "b10991-930e2fa59",
    "object": "chat.completion",
    "usage": {
      "completion_tokens": 10,
      "prompt_tokens": 33,
      "total_tokens": 43,
      "prompt_tokens_details": {
        "cached_tokens": 0
      }
    },
    "id": "chatcmpl-lHljPpbwtbFPPUJBU7W8G1QffWaSB8Gr",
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
  },
  "metadata": {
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
  },
  "seconds": 2.2932
}
```
