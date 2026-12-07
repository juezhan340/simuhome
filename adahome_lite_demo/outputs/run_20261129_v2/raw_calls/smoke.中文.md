# smoke：数据说明

最后修改：2026-11-29 21:54（Asia/Shanghai）

真实API请求与响应；没有Authorization、密钥或隐藏标准答案反馈。耗时为实际HTTP请求墙钟时间。

[完整JSON](smoke.json)

```json
{
  "backend": "local",
  "label": "smoke",
  "request": {
    "model": "adahome-qwen3-1.7b-q8_0",
    "messages": [
      {
        "role": "system",
        "content": "不重复：同一个结论只说一次。不向用户反复汇报步骤，不输出emoji或无关总结。\nReturn only {\"ok\":true}.\nReturn valid JSON."
      },
      {
        "role": "user",
        "content": "Respond now."
      }
    ],
    "temperature": 0,
    "max_tokens": 40,
    "stream": false,
    "response_format": {
      "type": "json_object"
    },
    "chat_template_kwargs": {
      "enable_thinking": false
    },
    "seed": 42,
    "top_p": 1,
    "top_k": 1
  },
  "time": "2026-11-29 21:54",
  "http_status": 200,
  "response": {
    "choices": [
      {
        "finish_reason": "stop",
        "index": 0,
        "message": {
          "role": "assistant",
          "content": "{\"ok\":true}"
        }
      }
    ],
    "created": 1795960494,
    "model": "adahome-qwen3-1.7b-q8_0",
    "system_fingerprint": "b10991-930e2fa59",
    "object": "chat.completion",
    "usage": {
      "completion_tokens": 6,
      "prompt_tokens": 54,
      "total_tokens": 60,
      "prompt_tokens_details": {
        "cached_tokens": 0
      }
    },
    "id": "chatcmpl-TB8sXtfjZVCfqst5Efm1YB2nYcCPiQiS",
    "timings": {
      "cache_n": 0,
      "prompt_n": 54,
      "prompt_ms": 38.467,
      "prompt_per_token_ms": 0.7123518518518518,
      "prompt_per_second": 1403.8006603062365,
      "predicted_n": 6,
      "predicted_ms": 53.12,
      "predicted_per_token_ms": 10.623999999999999,
      "predicted_per_second": 94.1265060240964
    }
  },
  "seconds": 0.1394
}
```
