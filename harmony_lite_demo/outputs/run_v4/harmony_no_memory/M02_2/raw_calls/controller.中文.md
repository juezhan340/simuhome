最后修改：2026-12-05 21:46（Asia/Shanghai）

真实模型请求与响应；不含密钥或认证头，包含完整messages、usage及耗时。

```json
{
  "time": "2026-12-05 21:46",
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
        "content": "{\"devices\": [{\"id\": \"living.light\", \"room\": \"living\", \"kind\": \"light\", \"fields\": {\"power\": \"bool\", \"brightness\": [0, 100]}}, {\"id\": \"bedroom.light\", \"room\": \"bedroom\", \"kind\": \"light\", \"fields\": {\"power\": \"bool\", \"brightness\": [0, 100]}}, {\"id\": \"bathroom.light\", \"room\": \"bathroom\", \"kind\": \"light\", \"fields\": {\"power\": \"bool\", \"brightness\": [0, 100]}}, {\"id\": \"bedroom.ac\", \"room\": \"bedroom\", \"kind\": \"ac\", \"fields\": {\"power\": \"bool\", \"temperature\": [16, 30]}}, {\"id\": \"living.curtain\", \"room\": \"living\", \"kind\": \"curtain\", \"fields\": {\"position\": [0, 100]}}], \"decision\": \"act\", \"plan\": [{\"room\": \"living\", \"kind\": \"light\", \"field\": \"brightness\", \"value\": 50}], \"final_instruction\": \"你是本地智能家居系统的Controller。忠实绑定plan每一项执行，不得改参数、漏动作或照抄样例。布尔开关开=true、关=false。plan中每个动作都要落实，不额外添加默认主动动作。已登记规则匹配时严格只执行规则动作。缺设备或缺房间不执行，转clarify。\\n只输出commands字段，数组每项恰含device/field/value。空plan必须输出空数组。不要复述reason或其他字段。\"}"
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
          "content": "{\n  \"commands\": [\n    {\n      \"device\": \"living.light\",\n      \"field\": \"brightness\",\n      \"value\": 50\n    },\n    {\n      \"device\": \"bedroom.light\",\n      \"field\": \"brightness\",\n      \"value\": 50\n    },\n    {\n      \"device\": \"bathroom.light\",\n      \"field\": \"brightness\",\n      \"value\": 50\n    },\n    {\n      \"device\": \"bedroom.ac\",\n      \"field\": \"power\",\n      \"value\": true\n    },\n    {\n      \"device\": \"living.curtain\",\n      \"field\": \"position\",\n      \"value\": 50\n    }\n  ]\n}"
        }
      }
    ],
    "created": 1796478388,
    "model": "harmony-qwen3-1.7b-q8_0",
    "system_fingerprint": "b10991-930e2fa59",
    "object": "chat.completion",
    "usage": {
      "completion_tokens": 152,
      "prompt_tokens": 494,
      "total_tokens": 646,
      "prompt_tokens_details": {
        "cached_tokens": 349
      }
    },
    "id": "chatcmpl-HEDVyKR7zrHenwpJw6BwjmsuCDyJRPQP",
    "timings": {
      "cache_n": 349,
      "prompt_n": 145,
      "prompt_ms": 50.525,
      "prompt_per_token_ms": 0.34844827586206895,
      "prompt_per_second": 2869.8664027709056,
      "predicted_n": 152,
      "predicted_ms": 2054.884,
      "predicted_per_token_ms": 13.608503311258279,
      "predicted_per_second": 73.48346670663648
    }
  },
  "seconds": 2.2886,
  "transport_retry": 0
}
```
