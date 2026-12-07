最后修改：2026-12-06 22:29（Asia/Shanghai）

# warmup

使用提取请求预热一次，不计入正式五轮。

```json
{
  "wall_seconds": 0.15990580001380295,
  "request": {
    "model": "adahome-qwen3-1.7b-q8_0",
    "messages": [
      {
        "role": "system",
        "content": "不重复：同一个结论只说一次。不向用户反复汇报步骤，不输出emoji或无关总结。\nExtract the underlying core intent from the Chinese smart-home command in one or two English words. Normalize synonyms to the same intent, e.g. 电影之夜/看电影 -> movie night, 放松/休息一下 -> relax, 离家 -> leaving, 睡觉 -> bedtime. Return only {\"core_intent\":\"...\"}. Do not output devices, actions or commentary.\nReturn valid JSON."
      },
      {
        "role": "user",
        "content": "我想准备看电影了，帮我弄一下。"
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
    "top_k": 1,
    "cache_prompt": false,
    "id_slot": 0
  },
  "response": {
    "choices": [
      {
        "finish_reason": "stop",
        "index": 0,
        "message": {
          "role": "assistant",
          "content": "{\"core_intent\":\"movie night\"}"
        }
      }
    ],
    "created": 1796567373,
    "model": "adahome-qwen3-1.7b-q8_0",
    "system_fingerprint": "b10991-930e2fa59",
    "object": "chat.completion",
    "usage": {
      "completion_tokens": 8,
      "prompt_tokens": 130,
      "total_tokens": 138,
      "prompt_tokens_details": {
        "cached_tokens": 0
      }
    },
    "id": "chatcmpl-3hygokO7QlNtfcNmTPvvOtL2MAhasLoX",
    "timings": {
      "cache_n": 0,
      "prompt_n": 130,
      "prompt_ms": 60.74,
      "prompt_per_token_ms": 0.4672307692307692,
      "prompt_per_second": 2140.270003292723,
      "predicted_n": 8,
      "predicted_ms": 72.355,
      "predicted_per_token_ms": 10.336428571428572,
      "predicted_per_second": 96.74521456706516
    }
  }
}
```
