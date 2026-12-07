# adaptive_D027_classify1：数据说明

最后修改：2026-11-29 21:50（Asia/Shanghai）

真实API请求与响应；没有Authorization、密钥或隐藏标准答案反馈。耗时为实际HTTP请求墙钟时间。

[完整JSON](adaptive_D027_classify1.json)

```json
{
  "backend": "local",
  "label": "adaptive_D027_classify1",
  "request": {
    "model": "adahome-qwen3-1.7b-q8_0",
    "messages": [
      {
        "role": "system",
        "content": "不重复：同一个结论只说一次。不向用户反复汇报步骤，不输出emoji或无关总结。\nYou classify a smart-home request. Return only {\"category\":\"DIRECT|INDIRECT|AMBIGUOUS\"}.\nDIRECT: explicit target device and action, e.g. turn on bedroom light.\nINDIRECT: implied goal resolvable from current context, e.g. room is too hot.\nAMBIGUOUS: subjective, preference-dependent or routine-like request with several valid interpretations, e.g. I want to relax.\nChoose exactly one category. Do not generate actions.\nReturn valid JSON."
      },
      {
        "role": "user",
        "content": "打开客厅取暖器"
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
          "content": "{\"category\":\"DIRECT\"}"
        }
      }
    ],
    "created": 1795960232,
    "model": "adahome-qwen3-1.7b-q8_0",
    "system_fingerprint": "b10991-930e2fa59",
    "object": "chat.completion",
    "usage": {
      "completion_tokens": 6,
      "prompt_tokens": 142,
      "total_tokens": 148,
      "prompt_tokens_details": {
        "cached_tokens": 129
      }
    },
    "id": "chatcmpl-lXwI0WimtMuJwo6eXNewr1OuRTfAzUDF",
    "timings": {
      "cache_n": 129,
      "prompt_n": 13,
      "prompt_ms": 53.333,
      "prompt_per_token_ms": 4.102538461538462,
      "prompt_per_second": 243.75152344702155,
      "predicted_n": 6,
      "predicted_ms": 66.535,
      "predicted_per_token_ms": 13.306999999999999,
      "predicted_per_second": 75.14841812579846
    }
  },
  "seconds": 0.3244
}
```
