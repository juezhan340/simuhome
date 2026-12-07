# pref_movie_night_stable_none_12_classify1：数据说明

最后修改：2026-11-29 21:55（Asia/Shanghai）

真实API请求与响应；没有Authorization、密钥或隐藏标准答案反馈。耗时为实际HTTP请求墙钟时间。

[完整JSON](pref_movie_night_stable_none_12_classify1.json)

```json
{
  "backend": "local",
  "label": "pref_movie_night_stable_none_12_classify1",
  "request": {
    "model": "adahome-qwen3-1.7b-q8_0",
    "messages": [
      {
        "role": "system",
        "content": "不重复：同一个结论只说一次。不向用户反复汇报步骤，不输出emoji或无关总结。\nYou classify a smart-home request. Return only {\"category\":\"DIRECT|INDIRECT|AMBIGUOUS\"}.\nDIRECT: explicit target device and action, e.g. turn on bedroom light.\nINDIRECT: implied goal resolvable from current context, e.g. room is too hot.\nAMBIGUOUS: subjective, preference-dependent or routine-like request with several valid interpretations, e.g. I want to relax.\nChoose exactly one category. Do not generate actions.\nReturn valid JSON."
      },
      {
        "role": "user",
        "content": "营造观影氛围，让家里适合电影之夜。"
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
  "time": "2026-11-29 21:55",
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
    "created": 1795960502,
    "model": "adahome-qwen3-1.7b-q8_0",
    "system_fingerprint": "b10991-930e2fa59",
    "object": "chat.completion",
    "usage": {
      "completion_tokens": 7,
      "prompt_tokens": 148,
      "total_tokens": 155,
      "prompt_tokens_details": {
        "cached_tokens": 135
      }
    },
    "id": "chatcmpl-wn3O0u9nGzfHQRH4g5ZYXZqrRRnHCPiN",
    "timings": {
      "cache_n": 135,
      "prompt_n": 13,
      "prompt_ms": 54.728,
      "prompt_per_token_ms": 4.209846153846154,
      "prompt_per_second": 237.53837158310188,
      "predicted_n": 7,
      "predicted_ms": 70.729,
      "predicted_per_token_ms": 11.788166666666667,
      "predicted_per_second": 84.83083318016656
    }
  },
  "seconds": 0.1884
}
```
