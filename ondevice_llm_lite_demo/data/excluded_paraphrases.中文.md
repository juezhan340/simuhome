最后修改：2026-12-09 22:56（Asia/Shanghai）

# excluded_paraphrases

教师改写与冻结基础数据或先前改写重复时剔除，与学生模型成绩无关。

```json
[
  {
    "command": "switch off the pool table light now",
    "expected": {
      "service": "light.turn_off",
      "device": "light.pool_table_light",
      "assistant": "i'll switch off the light for you."
    },
    "source_file": "home_assistant_train.jsonl",
    "source_line": 2146,
    "id": "P053",
    "family": "paraphrase",
    "parent_id": "T053"
  },
  {
    "command": "Raise the carport door.",
    "expected": {
      "service": "cover.open_cover",
      "device": "cover.carport",
      "assistant": "opening carport door now"
    },
    "source_file": "home_assistant_train.jsonl",
    "source_line": 3723,
    "id": "P062",
    "family": "paraphrase",
    "parent_id": "T062"
  },
  {
    "command": "turn on the stairway lights",
    "expected": {
      "service": "switch.turn_on",
      "device": "switch.stairway_lights",
      "assistant": "turning on the switch for you."
    },
    "source_file": "home_assistant_train.jsonl",
    "source_line": 4990,
    "id": "P118",
    "family": "paraphrase",
    "parent_id": "T118"
  }
]
```
