最后修改：2026-12-05 21:36（Asia/Shanghai）

真实模型请求与响应；不含密钥或认证头，包含完整messages、usage及耗时。

```json
{
  "time": "2026-12-05 21:36",
  "provider": "local_qwen17b",
  "request": {
    "model": "harmony-qwen3-1.7b-q8_0",
    "temperature": 0,
    "max_tokens": 330,
    "stream": false,
    "messages": [
      {
        "role": "system",
        "content": "只给请求的信息。同一结论只说一次，不汇报进度，不加emoji、寒暄或额外列表。只输出一个JSON对象。\n你是Controller，忠实将plan绑定为设备命令。不得新增、删改计划中的动作与参数。依据room和kind查目录。输出{\"commands\":[{\"device\":\"living.light\",\"field\":\"power\",\"value\":true}]}。plan为空时commands必须为空。"
      },
      {
        "role": "user",
        "content": "{\"decision\": \"act\", \"plan\": [{\"room\": \"bedroom\", \"kind\": \"light\", \"field\": \"power\", \"value\": true}], \"devices\": [{\"id\": \"living.light\", \"room\": \"living\", \"kind\": \"light\", \"fields\": {\"power\": \"bool\", \"brightness\": [0, 100]}}, {\"id\": \"bedroom.light\", \"room\": \"bedroom\", \"kind\": \"light\", \"fields\": {\"power\": \"bool\", \"brightness\": [0, 100]}}, {\"id\": \"bathroom.light\", \"room\": \"bathroom\", \"kind\": \"light\", \"fields\": {\"power\": \"bool\", \"brightness\": [0, 100]}}, {\"id\": \"bedroom.ac\", \"room\": \"bedroom\", \"kind\": \"ac\", \"fields\": {\"power\": \"bool\", \"temperature\": [16, 30]}}, {\"id\": \"living.curtain\", \"room\": \"living\", \"kind\": \"curtain\", \"fields\": {\"position\": [0, 100]}}]}"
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
          "content": "```json\n{\n  \"commands\": [\n    {\n      \"device\": \"living.light\",\n      \"field\": \"power\",\n      \"value\": true\n    }\n  ]\n}\n```"
        }
      }
    ],
    "created": 1796477797,
    "model": "harmony-qwen3-1.7b-q8_0",
    "system_fingerprint": "b10991-930e2fa59",
    "object": "chat.completion",
    "usage": {
      "completion_tokens": 39,
      "prompt_tokens": 343,
      "total_tokens": 382,
      "prompt_tokens_details": {
        "cached_tokens": 34
      }
    },
    "id": "chatcmpl-uXEheOyQwrzpNoNxHfLWII7U1ElVyweK",
    "timings": {
      "cache_n": 34,
      "prompt_n": 309,
      "prompt_ms": 101.992,
      "prompt_per_token_ms": 0.33007119741100327,
      "prompt_per_second": 3029.6493842654327,
      "predicted_n": 39,
      "predicted_ms": 350.903,
      "predicted_per_token_ms": 9.23428947368421,
      "predicted_per_second": 108.29203512081685
    }
  },
  "seconds": 0.7098,
  "transport_retry": 0
}
```
