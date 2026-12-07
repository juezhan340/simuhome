# pref_cozy_temporary_weighted_03_classify1：数据说明

最后修改：2026-11-29 21:55（Asia/Shanghai）

真实API请求与响应；没有Authorization、密钥或隐藏标准答案反馈。耗时为实际HTTP请求墙钟时间。

[完整JSON](pref_cozy_temporary_weighted_03_classify1.json)

```json
{
  "backend": "local",
  "label": "pref_cozy_temporary_weighted_03_classify1",
  "request": {
    "model": "adahome-qwen3-1.7b-q8_0",
    "messages": [
      {
        "role": "system",
        "content": "不重复：同一个结论只说一次。不向用户反复汇报步骤，不输出emoji或无关总结。\nYou classify a smart-home request. Return only {\"category\":\"DIRECT|INDIRECT|AMBIGUOUS\"}.\nDIRECT: explicit target device and action, e.g. turn on bedroom light.\nINDIRECT: implied goal resolvable from current context, e.g. room is too hot.\nAMBIGUOUS: subjective, preference-dependent or routine-like request with several valid interpretations, e.g. I want to relax.\nChoose exactly one category. Do not generate actions.\nReturn valid JSON."
      },
      {
        "role": "user",
        "content": "把家里调得舒适一点"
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
    "created": 1795960524,
    "model": "adahome-qwen3-1.7b-q8_0",
    "system_fingerprint": "b10991-930e2fa59",
    "object": "chat.completion",
    "usage": {
      "completion_tokens": 7,
      "prompt_tokens": 144,
      "total_tokens": 151,
      "prompt_tokens_details": {
        "cached_tokens": 129
      }
    },
    "id": "chatcmpl-lrOUTVCqXL6q0pNSVzKXo69W7DoIjohd",
    "timings": {
      "cache_n": 129,
      "prompt_n": 15,
      "prompt_ms": 54.358,
      "prompt_per_token_ms": 3.6238666666666663,
      "prompt_per_second": 275.94834247028956,
      "predicted_n": 7,
      "predicted_ms": 86.828,
      "predicted_per_token_ms": 14.471333333333334,
      "predicted_per_second": 69.1021329525038
    }
  },
  "seconds": 0.2364
}
```
