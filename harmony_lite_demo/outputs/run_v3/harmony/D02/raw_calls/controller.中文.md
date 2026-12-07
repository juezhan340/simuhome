最后修改：2026-12-05 21:41（Asia/Shanghai）

真实模型请求与响应；不含密钥或认证头，包含完整messages、usage及耗时。

```json
{
  "time": "2026-12-05 21:41",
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
        "content": "{\"devices\": [{\"id\": \"living.light\", \"room\": \"living\", \"kind\": \"light\", \"fields\": {\"power\": \"bool\", \"brightness\": [0, 100]}}, {\"id\": \"bedroom.light\", \"room\": \"bedroom\", \"kind\": \"light\", \"fields\": {\"power\": \"bool\", \"brightness\": [0, 100]}}, {\"id\": \"bathroom.light\", \"room\": \"bathroom\", \"kind\": \"light\", \"fields\": {\"power\": \"bool\", \"brightness\": [0, 100]}}, {\"id\": \"bedroom.ac\", \"room\": \"bedroom\", \"kind\": \"ac\", \"fields\": {\"power\": \"bool\", \"temperature\": [16, 30]}}, {\"id\": \"living.curtain\", \"room\": \"living\", \"kind\": \"curtain\", \"fields\": {\"position\": [0, 100]}}], \"decision\": \"act\", \"plan\": [{\"room\": \"bedroom\", \"kind\": \"light\", \"field\": \"power\", \"value\": false}], \"final_instruction\": \"你是本地智能家居系统的Controller。忠实绑定plan每一项执行，不得改参数、漏动作或照抄样例。布尔开关开=true、关=false。plan中每个动作都要落实，不额外添加默认主动动作。已登记规则匹配时严格只执行规则动作。缺设备或缺房间不执行，转clarify。\\n只输出commands字段，数组每项恰含device/field/value。空plan必须输出空数组。不要复述reason或其他字段。\"}"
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
          "content": "{\n  \"commands\": [\n    {\n      \"device\": \"bedroom.ac\",\n      \"field\": \"power\",\n      \"value\": false\n    },\n    {\n      \"device\": \"bedroom.light\",\n      \"field\": \"power\",\n      \"value\": false\n    },\n    {\n      \"device\": \"bathroom.light\",\n      \"field\": \"power\",\n      \"value\": false\n    },\n    {\n      \"device\": \"living.curtain\",\n      \"field\": \"position\",\n      \"value\": 0\n    },\n    {\n      \"device\": \"living.light\",\n      \"field\": \"power\",\n      \"value\": false\n    }\n  ]\n}"
        }
      }
    ],
    "created": 1796478066,
    "model": "harmony-qwen3-1.7b-q8_0",
    "system_fingerprint": "b10991-930e2fa59",
    "object": "chat.completion",
    "usage": {
      "completion_tokens": 145,
      "prompt_tokens": 493,
      "total_tokens": 638,
      "prompt_tokens_details": {
        "cached_tokens": 34
      }
    },
    "id": "chatcmpl-HLEaHU3W5jbnyMH4yzio6mxUIS3JPXgi",
    "timings": {
      "cache_n": 34,
      "prompt_n": 459,
      "prompt_ms": 149.525,
      "prompt_per_token_ms": 0.3257625272331155,
      "prompt_per_second": 3069.7207824778466,
      "predicted_n": 145,
      "predicted_ms": 1926.626,
      "predicted_per_token_ms": 13.379347222222222,
      "predicted_per_second": 74.74206202968298
    }
  },
  "seconds": 2.3095,
  "transport_retry": 0
}
```
