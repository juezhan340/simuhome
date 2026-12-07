最后修改：2026-12-05 21:45（Asia/Shanghai）

真实模型请求与响应；不含密钥或认证头，包含完整messages、usage及耗时。

```json
{
  "time": "2026-12-05 21:45",
  "provider": "local_qwen17b",
  "request": {
    "model": "harmony-qwen3-1.7b-q8_0",
    "temperature": 0,
    "max_tokens": 400,
    "stream": false,
    "messages": [
      {
        "role": "system",
        "content": "只给请求的信息。同一结论只说一次，不汇报进度，不加emoji、寒暄或额外列表。只输出一个JSON对象。\n你是本地智能家居系统的Controller。忠实绑定plan每一项执行，不得改参数、漏动作或照抄样例。布尔开关开=true、关=false。plan中每个动作都要落实，不额外添加默认主动动作。已登记规则匹配时严格只执行规则动作。缺设备或缺房间不执行，转clarify。\n只输出commands字段，数组每项恰含device/field/value。空plan必须输出空数组。不要复述reason或其他字段。"
      },
      {
        "role": "user",
        "content": "{\"devices\": [{\"id\": \"living.light\", \"room\": \"living\", \"kind\": \"light\", \"fields\": {\"power\": \"bool\", \"brightness\": [0, 100]}}, {\"id\": \"bedroom.light\", \"room\": \"bedroom\", \"kind\": \"light\", \"fields\": {\"power\": \"bool\", \"brightness\": [0, 100]}}, {\"id\": \"bathroom.light\", \"room\": \"bathroom\", \"kind\": \"light\", \"fields\": {\"power\": \"bool\", \"brightness\": [0, 100]}}, {\"id\": \"bedroom.ac\", \"room\": \"bedroom\", \"kind\": \"ac\", \"fields\": {\"power\": \"bool\", \"temperature\": [16, 30]}}, {\"id\": \"living.curtain\", \"room\": \"living\", \"kind\": \"curtain\", \"fields\": {\"position\": [0, 100]}}], \"decision\": \"act\", \"plan\": [{\"room\": \"bedroom\", \"kind\": \"light\", \"field\": \"power\", \"value\": false}, {\"room\": \"bedroom\", \"kind\": \"ac\", \"field\": \"power\", \"value\": true}, {\"room\": \"bedroom\", \"kind\": \"ac\", \"field\": \"temperature\", \"value\": 24}], \"final_instruction\": \"你是本地智能家居系统的Controller。忠实绑定plan每一项执行，不得改参数、漏动作或照抄样例。布尔开关开=true、关=false。plan中每个动作都要落实，不额外添加默认主动动作。已登记规则匹配时严格只执行规则动作。缺设备或缺房间不执行，转clarify。\\n只输出commands字段，数组每项恰含device/field/value。空plan必须输出空数组。不要复述reason或其他字段。\"}"
      }
    ],
    "chat_template_kwargs": {
      "enable_thinking": false
    },
    "seed": 42,
    "response_format": {
      "type": "json_object",
      "schema": {
        "type": "object",
        "properties": {
          "commands": {
            "type": "array",
            "items": {
              "type": "object",
              "properties": {
                "device": {
                  "type": "string",
                  "enum": [
                    "living.light",
                    "bedroom.light",
                    "bathroom.light",
                    "bedroom.ac",
                    "living.curtain"
                  ]
                },
                "field": {
                  "type": "string",
                  "enum": [
                    "power",
                    "brightness",
                    "temperature",
                    "position"
                  ]
                },
                "value": {
                  "anyOf": [
                    {
                      "type": "boolean"
                    },
                    {
                      "type": "integer"
                    }
                  ]
                }
              },
              "required": [
                "device",
                "field",
                "value"
              ],
              "additionalProperties": false
            },
            "maxItems": 6
          }
        },
        "required": [
          "commands"
        ],
        "additionalProperties": false
      }
    }
  },
  "response": {
    "choices": [
      {
        "finish_reason": "stop",
        "index": 0,
        "message": {
          "role": "assistant",
          "content": "{\n  \"commands\": [\n    {\"device\": \"bedroom.light\", \"field\": \"power\", \"value\": false},\n    {\"device\": \"bedroom.ac\", \"field\": \"power\", \"value\": true},\n    {\"device\": \"bedroom.ac\", \"field\": \"temperature\", \"value\": 24}\n  ]\n}"
        }
      }
    ],
    "created": 1796478325,
    "model": "harmony-qwen3-1.7b-q8_0",
    "system_fingerprint": "b10991-930e2fa59",
    "object": "chat.completion",
    "usage": {
      "completion_tokens": 76,
      "prompt_tokens": 543,
      "total_tokens": 619,
      "prompt_tokens_details": {
        "cached_tokens": 358
      }
    },
    "id": "chatcmpl-yihgZzp7Xon0Mow2hQ3VDpmt3R407Gto",
    "timings": {
      "cache_n": 358,
      "prompt_n": 185,
      "prompt_ms": 52.752,
      "prompt_per_token_ms": 0.28514594594594594,
      "prompt_per_second": 3506.9760388231725,
      "predicted_n": 76,
      "predicted_ms": 1121.954,
      "predicted_per_token_ms": 14.959386666666665,
      "predicted_per_second": 66.84766042101548
    }
  },
  "seconds": 1.3447,
  "transport_retry": 0
}
```
