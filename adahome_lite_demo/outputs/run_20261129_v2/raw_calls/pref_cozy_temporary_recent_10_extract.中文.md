# pref_cozy_temporary_recent_10_extract：数据说明

最后修改：2026-11-29 21:55（Asia/Shanghai）

真实API请求与响应；没有Authorization、密钥或隐藏标准答案反馈。耗时为实际HTTP请求墙钟时间。

[完整JSON](pref_cozy_temporary_recent_10_extract.json)

```json
{
  "backend": "local",
  "label": "pref_cozy_temporary_recent_10_extract",
  "request": {
    "model": "adahome-qwen3-1.7b-q8_0",
    "messages": [
      {
        "role": "system",
        "content": "不重复：同一个结论只说一次。不向用户反复汇报步骤，不输出emoji或无关总结。\nExtract the underlying core intent from the Chinese smart-home command in one or two English words. Normalize synonyms to the same intent, e.g. 电影之夜/看电影 -> movie night, 放松/休息一下 -> relax, 离家 -> leaving, 睡觉 -> bedtime. Return only {\"core_intent\":\"...\"}. Do not output devices, actions or commentary.\nReturn valid JSON."
      },
      {
        "role": "user",
        "content": "把家里弄得温馨舒适些"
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
          "content": "{\"core_intent\":\"create_a_warm_and_comfortable_home\"}"
        }
      }
    ],
    "created": 1795960527,
    "model": "adahome-qwen3-1.7b-q8_0",
    "system_fingerprint": "b10991-930e2fa59",
    "object": "chat.completion",
    "usage": {
      "completion_tokens": 15,
      "prompt_tokens": 127,
      "total_tokens": 142,
      "prompt_tokens_details": {
        "cached_tokens": 112
      }
    },
    "id": "chatcmpl-eBfK3GHtxnzMgfrVcd9YjEWBL1ZgXOpG",
    "timings": {
      "cache_n": 112,
      "prompt_n": 15,
      "prompt_ms": 55.201,
      "prompt_per_token_ms": 3.680066666666667,
      "prompt_per_second": 271.7342077136284,
      "predicted_n": 15,
      "predicted_ms": 331.36,
      "predicted_per_token_ms": 23.66857142857143,
      "predicted_per_second": 42.25012071463061
    }
  },
  "seconds": 0.4272
}
```
