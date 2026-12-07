# pref_cozy_temporary_recent_01_classify1：数据说明

最后修改：2026-11-29 21:51（Asia/Shanghai）

真实API请求与响应；没有Authorization、密钥或隐藏标准答案反馈。耗时为实际HTTP请求墙钟时间。

[完整JSON](pref_cozy_temporary_recent_01_classify1.json)

```json
{
  "backend": "local",
  "label": "pref_cozy_temporary_recent_01_classify1",
  "request": {
    "model": "adahome-qwen3-1.7b-q8_0",
    "messages": [
      {
        "role": "system",
        "content": "不重复：同一个结论只说一次。不向用户反复汇报步骤，不输出emoji或无关总结。\nYou classify a smart-home request. Return only {\"category\":\"DIRECT|INDIRECT|AMBIGUOUS\"}.\nDIRECT: explicit target device and action, e.g. turn on bedroom light.\nINDIRECT: implied goal resolvable from current context, e.g. room is too hot.\nAMBIGUOUS: subjective, preference-dependent or routine-like request with several valid interpretations, e.g. I want to relax.\nChoose exactly one category. Do not generate actions.\nReturn valid JSON."
      },
      {
        "role": "user",
        "content": "让家里更温馨一些"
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
  "time": "2026-11-29 21:51",
  "http_status": 200,
  "response": {
    "choices": [
      {
        "finish_reason": "stop",
        "index": 0,
        "message": {
          "role": "assistant",
          "content": "{\"category\":\"AMBIGUOUS\"}"
        }
      }
    ],
    "created": 1795960280,
    "model": "adahome-qwen3-1.7b-q8_0",
    "system_fingerprint": "b10991-930e2fa59",
    "object": "chat.completion",
    "usage": {
      "completion_tokens": 9,
      "prompt_tokens": 143,
      "total_tokens": 152,
      "prompt_tokens_details": {
        "cached_tokens": 142
      }
    },
    "id": "chatcmpl-rnOEnInQvMoznkeBKjqLhJEiV5rGj97z",
    "timings": {
      "cache_n": 142,
      "prompt_n": 1,
      "prompt_ms": 48.203,
      "prompt_per_token_ms": 48.203,
      "prompt_per_second": 20.745596747090428,
      "predicted_n": 9,
      "predicted_ms": 173.675,
      "predicted_per_token_ms": 21.709375,
      "predicted_per_second": 46.06304879804232
    }
  },
  "seconds": 0.2727
}
```
