最后修改：2026-12-05 21:39（Asia/Shanghai）

真实模型请求与响应；不含密钥或认证头，包含完整messages、usage及耗时。

```json
{
  "time": "2026-12-05 21:39",
  "provider": "local_qwen17b",
  "request": {
    "model": "harmony-qwen3-1.7b-q8_0",
    "temperature": 0,
    "max_tokens": 32,
    "stream": false,
    "messages": [
      {
        "role": "system",
        "content": "只给请求的信息。同一结论只说一次，不汇报进度，不加emoji、寒暄或额外列表。只输出一个JSON对象。\n只输出{\"ready\":true}。"
      },
      {
        "role": "user",
        "content": "{\"check\": \"network\"}"
      }
    ],
    "chat_template_kwargs": {
      "enable_thinking": false
    },
    "seed": 42
  },
  "response": {
    "choices": [
      {
        "finish_reason": "stop",
        "index": 0,
        "message": {
          "role": "assistant",
          "content": "{\"ready\":true}"
        }
      }
    ],
    "created": 1796477943,
    "model": "harmony-qwen3-1.7b-q8_0",
    "system_fingerprint": "b10991-930e2fa59",
    "object": "chat.completion",
    "usage": {
      "completion_tokens": 6,
      "prompt_tokens": 62,
      "total_tokens": 68,
      "prompt_tokens_details": {
        "cached_tokens": 0
      }
    },
    "id": "chatcmpl-NTZIokmvr5S3HRS3xiOfXZVROqC4Q6aA",
    "timings": {
      "cache_n": 0,
      "prompt_n": 62,
      "prompt_ms": 41.704,
      "prompt_per_token_ms": 0.6726451612903226,
      "prompt_per_second": 1486.6679455208134,
      "predicted_n": 6,
      "predicted_ms": 51.679,
      "predicted_per_token_ms": 10.3358,
      "predicted_per_second": 96.75109812496372
    }
  },
  "seconds": 0.1314,
  "transport_retry": 0
}
```
