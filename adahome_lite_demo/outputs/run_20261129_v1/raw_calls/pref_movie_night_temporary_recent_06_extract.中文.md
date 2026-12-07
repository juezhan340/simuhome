# pref_movie_night_temporary_recent_06_extract：数据说明

最后修改：2026-11-29 21:50（Asia/Shanghai）

真实API请求与响应；没有Authorization、密钥或隐藏标准答案反馈。耗时为实际HTTP请求墙钟时间。

[完整JSON](pref_movie_night_temporary_recent_06_extract.json)

```json
{
  "backend": "local",
  "label": "pref_movie_night_temporary_recent_06_extract",
  "request": {
    "model": "adahome-qwen3-1.7b-q8_0",
    "messages": [
      {
        "role": "system",
        "content": "不重复：同一个结论只说一次。不向用户反复汇报步骤，不输出emoji或无关总结。\nExtract the underlying core intent from the Chinese smart-home command in one or two English words. Normalize synonyms to the same intent, e.g. 电影之夜/看电影 -> movie night, 放松/休息一下 -> relax, 离家 -> leaving, 睡觉 -> bedtime. Return only {\"core_intent\":\"...\"}. Do not output devices, actions or commentary.\nReturn valid JSON."
      },
      {
        "role": "user",
        "content": "营造昏暗氛围"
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
          "content": "{\"core_intent\":\"create_a_dark_atmosphere\"}"
        }
      }
    ],
    "created": 1795960258,
    "model": "adahome-qwen3-1.7b-q8_0",
    "system_fingerprint": "b10991-930e2fa59",
    "object": "chat.completion",
    "usage": {
      "completion_tokens": 12,
      "prompt_tokens": 125,
      "total_tokens": 137,
      "prompt_tokens_details": {
        "cached_tokens": 112
      }
    },
    "id": "chatcmpl-eXLrhAaoMQY2sxIyoDNVHcqZT92EwzxU",
    "timings": {
      "cache_n": 112,
      "prompt_n": 13,
      "prompt_ms": 38.144,
      "prompt_per_token_ms": 2.934153846153846,
      "prompt_per_second": 340.81375838926175,
      "predicted_n": 12,
      "predicted_ms": 130.472,
      "predicted_per_token_ms": 11.86109090909091,
      "predicted_per_second": 84.30927708627138
    }
  },
  "seconds": 0.2574
}
```
