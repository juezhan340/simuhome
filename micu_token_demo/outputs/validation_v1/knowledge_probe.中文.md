最后修改：2026-11-30 17:53（Asia/Shanghai）

# knowledge_probe：数据说明


额外规格探针，使用新问法；仅诊断，不用于训练或选参。严格匹配三字段JSON。

[完整JSON](knowledge_probe.json)

```json
[
  {
    "spec_id": "light_0",
    "token": "<spec_token_1>",
    "expected": {
      "action": "brightness",
      "min": 1,
      "max": 100
    },
    "generation": {
      "text": "{\"action\":\"brightness\",\"min\":1,\"max\":100}",
      "input_tokens": 67,
      "output_tokens": 16,
      "hit_length_cap": false,
      "resolved_do_sample": false,
      "batch_seconds": 3.8782599000260234,
      "batch_size": 8
    },
    "passed": true
  },
  {
    "spec_id": "light_1",
    "token": "<spec_token_7>",
    "expected": {
      "action": "brightness",
      "min": 1,
      "max": 10
    },
    "generation": {
      "text": "{\"action\":\"brightness\",\"min\":1,\"max\":10}",
      "input_tokens": 67,
      "output_tokens": 15,
      "hit_length_cap": false,
      "resolved_do_sample": false,
      "batch_seconds": 3.8782599000260234,
      "batch_size": 8
    },
    "passed": true
  },
  {
    "spec_id": "climate_0",
    "token": "<spec_token_2>",
    "expected": {
      "action": "temperature",
      "min": 16,
      "max": 30
    },
    "generation": {
      "text": "{\"action\":\"temperature\",\"min\":16,\"max\":30}",
      "input_tokens": 67,
      "output_tokens": 16,
      "hit_length_cap": false,
      "resolved_do_sample": false,
      "batch_seconds": 3.8782599000260234,
      "batch_size": 8
    },
    "passed": true
  },
  {
    "spec_id": "climate_1",
    "token": "<spec_token_3>",
    "expected": {
      "action": "temperature",
      "min": 18,
      "max": 26
    },
    "generation": {
      "text": "{\"action\":\"temperature\",\"min\":18,\"max\":26}",
      "input_tokens": 67,
      "output_tokens": 16,
      "hit_length_cap": false,
      "resolved_do_sample": false,
      "batch_seconds": 3.8782599000260234,
      "batch_size": 8
    },
    "passed": true
  },
  {
    "spec_id": "humidifier_0",
    "token": "<spec_token_4>",
    "expected": {
      "action": "humidity",
      "min": 30,
      "max": 80
    },
    "generation": {
      "text": "{\"action\":\"humidity\",\"min\":30,\"max\":80}",
      "input_tokens": 67,
      "output_tokens": 16,
      "hit_length_cap": false,
      "resolved_do_sample": false,
      "batch_seconds": 3.8782599000260234,
      "batch_size": 8
    },
    "passed": true
  },
  {
    "spec_id": "humidifier_1",
    "token": "<spec_token_5>",
    "expected": {
      "action": "humidity",
      "min": 40,
      "max": 70
    },
    "generation": {
      "text": "{\"action\":\"humidity\",\"min\":40,\"max\":70}",
      "input_tokens": 67,
      "output_tokens": 16,
      "hit_length_cap": false,
      "resolved_do_sample": false,
      "batch_seconds": 3.8782599000260234,
      "batch_size": 8
    },
    "passed": true
  },
  {
    "spec_id": "fan_0",
    "token": "<spec_token_8>",
    "expected": {
      "action": "speed",
      "min": 1,
      "max": 3
    },
    "generation": {
      "text": "{\"action\":\"speed\",\"min\":1,\"max\":3}",
      "input_tokens": 67,
      "output_tokens": 14,
      "hit_length_cap": false,
      "resolved_do_sample": false,
      "batch_seconds": 3.8782599000260234,
      "batch_size": 8
    },
    "passed": true
  },
  {
    "spec_id": "fan_1",
    "token": "<spec_token_6>",
    "expected": {
      "action": "speed",
      "min": 1,
      "max": 5
    },
    "generation": {
      "text": "{\"action\":\"speed\",\"min\":1,\"max\":5}",
      "input_tokens": 67,
      "output_tokens": 14,
      "hit_length_cap": false,
      "resolved_do_sample": false,
      "batch_seconds": 3.8782599000260234,
      "batch_size": 8
    },
    "passed": true
  }
]
```
