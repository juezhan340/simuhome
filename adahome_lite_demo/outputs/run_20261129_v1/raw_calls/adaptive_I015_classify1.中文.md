# adaptive_I015_classify1：数据说明

最后修改：2026-11-29 21:50（Asia/Shanghai）

真实API请求与响应；没有Authorization、密钥或隐藏标准答案反馈。耗时为实际HTTP请求墙钟时间。

[完整JSON](adaptive_I015_classify1.json)

```json
{
  "backend": "local",
  "label": "adaptive_I015_classify1",
  "request": {
    "model": "adahome-qwen3-1.7b-q8_0",
    "messages": [
      {
        "role": "system",
        "content": "不重复：同一个结论只说一次。不向用户反复汇报步骤，不输出emoji或无关总结。\nYou classify a smart-home request. Return only {\"category\":\"DIRECT|INDIRECT|AMBIGUOUS\"}.\nDIRECT: explicit target device and action, e.g. turn on bedroom light.\nINDIRECT: implied goal resolvable from current context, e.g. room is too hot.\nAMBIGUOUS: subjective, preference-dependent or routine-like request with several valid interpretations, e.g. I want to relax.\nChoose exactly one category. Do not generate actions.\nReturn valid JSON."
      },
      {
        "role": "user",
        "content": "屋里空气里粉尘好多，呼吸起来不太舒服。"
      }
    ],
    "temperature": 0,
    "max_tokens": 110,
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
  "time": "2026-11-29 21:50",
  "http_status": 200,
  "response": {
    "choices": [
      {
        "finish_reason": "stop",
        "index": 0,
        "message": {
          "role": "assistant",
          "content": "{\"category\":\"INDIRECT\"}"
        }
      }
    ],
    "created": 1795960237,
    "model": "adahome-qwen3-1.7b-q8_0",
    "system_fingerprint": "b10991-930e2fa59",
    "object": "chat.completion",
    "usage": {
      "completion_tokens": 7,
      "prompt_tokens": 149,
      "total_tokens": 156,
      "prompt_tokens_details": {
        "cached_tokens": 131
      }
    },
    "id": "chatcmpl-AzTDg1IDBVuK4MVBHlRtxzXAtP14RpmU",
    "timings": {
      "cache_n": 131,
      "prompt_n": 18,
      "prompt_ms": 40.106,
      "prompt_per_token_ms": 2.228111111111111,
      "prompt_per_second": 448.81065177280203,
      "predicted_n": 7,
      "predicted_ms": 82.012,
      "predicted_per_token_ms": 13.668666666666667,
      "predicted_per_second": 73.16002536214212
    }
  },
  "seconds": 0.2303
}
```
