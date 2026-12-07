# pref_movie_night_temporary_recent_01_extract：数据说明

最后修改：2026-11-29 21:50（Asia/Shanghai）

真实API请求与响应；没有Authorization、密钥或隐藏标准答案反馈。耗时为实际HTTP请求墙钟时间。

[完整JSON](pref_movie_night_temporary_recent_01_extract.json)

```json
{
  "backend": "local",
  "label": "pref_movie_night_temporary_recent_01_extract",
  "request": {
    "model": "adahome-qwen3-1.7b-q8_0",
    "messages": [
      {
        "role": "system",
        "content": "不重复：同一个结论只说一次。不向用户反复汇报步骤，不输出emoji或无关总结。\nExtract the underlying core intent from the Chinese smart-home command in one or two English words. Normalize synonyms to the same intent, e.g. 电影之夜/看电影 -> movie night, 放松/休息一下 -> relax, 离家 -> leaving, 睡觉 -> bedtime. Return only {\"core_intent\":\"...\"}. Do not output devices, actions or commentary.\nReturn valid JSON."
      },
      {
        "role": "user",
        "content": "把灯光调暗一点"
      }
    ],
    "temperature": 0,
    "max_tokens": 100,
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
          "content": "{\"core_intent\":\"dim\"}"
        }
      }
    ],
    "created": 1795960255,
    "model": "adahome-qwen3-1.7b-q8_0",
    "system_fingerprint": "b10991-930e2fa59",
    "object": "chat.completion",
    "usage": {
      "completion_tokens": 7,
      "prompt_tokens": 126,
      "total_tokens": 133,
      "prompt_tokens_details": {
        "cached_tokens": 112
      }
    },
    "id": "chatcmpl-MuoaDOD8scDHnJCSaKRYJ8Z9TeQgarwv",
    "timings": {
      "cache_n": 112,
      "prompt_n": 14,
      "prompt_ms": 49.247,
      "prompt_per_token_ms": 3.517642857142857,
      "prompt_per_second": 284.28127601681325,
      "predicted_n": 7,
      "predicted_ms": 74.611,
      "predicted_per_token_ms": 12.435166666666667,
      "predicted_per_second": 80.41709667475305
    }
  },
  "seconds": 0.1955
}
```
