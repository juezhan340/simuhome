最后修改：2026-11-30 17:53（Asia/Shanghai）

# validation_decision：数据说明


验证通过后直接测试，不修改训练参数或从测试分数挑检查点。唯一预检修正是显式锁定实际贪心生成参数，详见evaluation_generation_fix。

[完整JSON](validation_decision.json)

```json
{
  "time": "2026-11-30 17:41",
  "validation": {
    "trained_full": {
      "passed": 64,
      "total": 64,
      "accuracy": 1.0,
      "mean_input_tokens": 398.359375,
      "mean_output_tokens": 18.5,
      "length_caps": 0,
      "by_family": {
        "climate": {
          "passed": 16,
          "total": 16
        },
        "fan": {
          "passed": 16,
          "total": 16
        },
        "humidifier": {
          "passed": 16,
          "total": 16
        },
        "light": {
          "passed": 16,
          "total": 16
        }
      }
    },
    "trained_compressed": {
      "passed": 64,
      "total": 64,
      "accuracy": 1.0,
      "mean_input_tokens": 175.109375,
      "mean_output_tokens": 18.5,
      "length_caps": 0,
      "by_family": {
        "climate": {
          "passed": 16,
          "total": 16
        },
        "fan": {
          "passed": 16,
          "total": 16
        },
        "humidifier": {
          "passed": 16,
          "total": 16
        },
        "light": {
          "passed": 16,
          "total": 16
        }
      }
    }
  },
  "knowledge_probe": [
    8,
    8
  ],
  "decision": "继续使用预先固定的最终检查点进行正式测试",
  "training_parameters_changed": false,
  "checkpoint_selected_by_test": false
}
```
