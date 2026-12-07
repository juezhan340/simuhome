# pref_cozy_stable_weighted_05_extract：数据说明

最后修改：2026-11-29 21:55（Asia/Shanghai）

真实API请求与响应；没有Authorization、密钥或隐藏标准答案反馈。耗时为实际HTTP请求墙钟时间。

[完整JSON](pref_cozy_stable_weighted_05_extract.json)

```json
{
  "backend": "local",
  "label": "pref_cozy_stable_weighted_05_extract",
  "request": {
    "model": "adahome-qwen3-1.7b-q8_0",
    "messages": [
      {
        "role": "system",
        "content": "不重复：同一个结论只说一次。不向用户反复汇报步骤，不输出emoji或无关总结。\nExtract the underlying core intent from the Chinese smart-home command in one or two English words. Normalize synonyms to the same intent, e.g. 电影之夜/看电影 -> movie night, 放松/休息一下 -> relax, 离家 -> leaving, 睡觉 -> bedtime. Return only {\"core_intent\":\"...\"}. Do not output devices, actions or commentary.\nReturn valid JSON."
      },
      {
        "role": "user",
        "content": "家里现在感觉不够温馨"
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
  "time": "2026-11-29 21:55",
  "http_status": 200,
  "response": {
    "choices": [
      {
        "finish_reason": "stop",
        "index": 0,
        "message": {
          "role": "assistant",
          "content": "{\"core_intent\":\"relax\"}"
        }
      }
    ],
    "created": 1795960517,
    "model": "adahome-qwen3-1.7b-q8_0",
    "system_fingerprint": "b10991-930e2fa59",
    "object": "chat.completion",
    "usage": {
      "completion_tokens": 8,
      "prompt_tokens": 126,
      "total_tokens": 134,
      "prompt_tokens_details": {
        "cached_tokens": 113
      }
    },
    "id": "chatcmpl-Z7zevFSTbizQxGQT6uulCzOenzHSTqHA",
    "timings": {
      "cache_n": 113,
      "prompt_n": 13,
      "prompt_ms": 30.849,
      "prompt_per_token_ms": 2.373,
      "prompt_per_second": 421.4075010535188,
      "predicted_n": 8,
      "predicted_ms": 190.18,
      "predicted_per_token_ms": 27.16857142857143,
      "predicted_per_second": 36.80723525081501
    }
  },
  "seconds": 0.2528
}
```
