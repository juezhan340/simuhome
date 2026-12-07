最后修改：2026-12-05 21:46（Asia/Shanghai）

三组同题实际结果；flat是本次直接提示基线，不等同原论文Sasha；harmony_no_memory屏蔽上下文记忆读取。计时含并发排队。

```json
{
  "time": "2026-12-05 21:46",
  "planned_rounds": 72,
  "completed_rounds": 72,
  "modes": {
    "flat": {
      "total": 24,
      "passed": 15,
      "valid": 23,
      "episodes_total": 16,
      "episodes_passed": 8,
      "model_calls": 24,
      "tokens": 32701,
      "length_caps": 0,
      "median_round_seconds": 1.42,
      "p95_round_seconds": 1.8968,
      "per_category": {
        "clarify": {
          "total": 2,
          "passed": 0
        },
        "direct": {
          "total": 6,
          "passed": 4
        },
        "followup": {
          "total": 3,
          "passed": 2
        },
        "preference": {
          "total": 6,
          "passed": 6
        },
        "rule": {
          "total": 3,
          "passed": 1
        },
        "sensor": {
          "total": 4,
          "passed": 2
        }
      },
      "failures": [
        {
          "id": "D02",
          "reasons": [
            "commands",
            "state:bedroom.light.power"
          ]
        },
        {
          "id": "D06",
          "reasons": [
            "commands",
            "state:bedroom.light.power"
          ]
        },
        {
          "id": "S02",
          "reasons": [
            "commands",
            "decision",
            "state:living.light.power"
          ]
        },
        {
          "id": "S04",
          "reasons": [
            "commands",
            "decision"
          ]
        },
        {
          "id": "C01",
          "reasons": [
            "decision",
            "interface:unknown_device_or_field"
          ]
        },
        {
          "id": "C02",
          "reasons": [
            "commands",
            "decision",
            "state:living.light.power"
          ]
        },
        {
          "id": "M03_1",
          "reasons": [
            "commands",
            "decision",
            "state:living.light.power"
          ]
        },
        {
          "id": "M04_1",
          "reasons": [
            "rule"
          ]
        },
        {
          "id": "M04_3",
          "reasons": [
            "commands",
            "decision",
            "extra_memory:rules",
            "state:living.light.power"
          ]
        }
      ]
    },
    "harmony": {
      "total": 24,
      "passed": 17,
      "valid": 23,
      "episodes_total": 16,
      "episodes_passed": 10,
      "model_calls": 72,
      "tokens": 74352,
      "length_caps": 0,
      "median_round_seconds": 3.7582,
      "p95_round_seconds": 5.267,
      "per_category": {
        "clarify": {
          "total": 2,
          "passed": 0
        },
        "direct": {
          "total": 6,
          "passed": 6
        },
        "followup": {
          "total": 3,
          "passed": 1
        },
        "preference": {
          "total": 6,
          "passed": 6
        },
        "rule": {
          "total": 3,
          "passed": 2
        },
        "sensor": {
          "total": 4,
          "passed": 2
        }
      },
      "failures": [
        {
          "id": "S02",
          "reasons": [
            "commands",
            "decision",
            "state:living.light.power"
          ]
        },
        {
          "id": "S04",
          "reasons": [
            "decision"
          ]
        },
        {
          "id": "C01",
          "reasons": [
            "pipeline_error"
          ]
        },
        {
          "id": "C02",
          "reasons": [
            "commands",
            "decision",
            "state:living.light.power"
          ]
        },
        {
          "id": "M03_1",
          "reasons": [
            "commands",
            "decision"
          ]
        },
        {
          "id": "M03_2",
          "reasons": [
            "commands",
            "state:bathroom.light.power"
          ]
        },
        {
          "id": "M04_1",
          "reasons": [
            "rule"
          ]
        }
      ]
    },
    "harmony_no_memory": {
      "total": 24,
      "passed": 15,
      "valid": 23,
      "episodes_total": 16,
      "episodes_passed": 9,
      "model_calls": 72,
      "tokens": 72409,
      "length_caps": 0,
      "median_round_seconds": 3.6186,
      "p95_round_seconds": 4.6633,
      "per_category": {
        "clarify": {
          "total": 2,
          "passed": 0
        },
        "direct": {
          "total": 6,
          "passed": 6
        },
        "followup": {
          "total": 3,
          "passed": 2
        },
        "preference": {
          "total": 6,
          "passed": 2
        },
        "rule": {
          "total": 3,
          "passed": 2
        },
        "sensor": {
          "total": 4,
          "passed": 3
        }
      },
      "failures": [
        {
          "id": "S02",
          "reasons": [
            "commands",
            "decision",
            "state:living.light.power"
          ]
        },
        {
          "id": "C01",
          "reasons": [
            "pipeline_error"
          ]
        },
        {
          "id": "C02",
          "reasons": [
            "commands",
            "decision"
          ]
        },
        {
          "id": "M01_2",
          "reasons": [
            "commands",
            "state:living.light.brightness"
          ]
        },
        {
          "id": "M01_3",
          "reasons": [
            "commands",
            "state:living.light.brightness"
          ]
        },
        {
          "id": "M02_2",
          "reasons": [
            "commands",
            "state:living.light.brightness"
          ]
        },
        {
          "id": "M02_3",
          "reasons": [
            "commands",
            "state:living.light.brightness"
          ]
        },
        {
          "id": "M03_1",
          "reasons": [
            "commands",
            "decision"
          ]
        },
        {
          "id": "M04_1",
          "reasons": [
            "rule"
          ]
        }
      ]
    }
  }
}
```
