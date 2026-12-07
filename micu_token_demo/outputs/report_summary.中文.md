最后修改：2026-11-30 17:53（Asia/Shanghai）

# report_summary：数据说明


中文主报告引用的派生统计，来源为冻结正式测试及单请求计时。API用量包括数据预检纠正和写作审查，非账单金额。

[完整JSON](report_summary.json)

```json
{
  "groups": {
    "base_full": {
      "passed": 48,
      "total": 128,
      "accuracy": 0.375,
      "mean_input_tokens": 398.3359375,
      "mean_output_tokens": 21.1796875,
      "length_caps": 0,
      "by_family": {
        "climate": {
          "passed": 11,
          "total": 32
        },
        "fan": {
          "passed": 17,
          "total": 32
        },
        "humidifier": {
          "passed": 11,
          "total": 32
        },
        "light": {
          "passed": 9,
          "total": 32
        }
      }
    },
    "base_compressed": {
      "passed": 2,
      "total": 128,
      "accuracy": 0.015625,
      "mean_input_tokens": 175.0859375,
      "mean_output_tokens": 24.078125,
      "length_caps": 0,
      "by_family": {
        "climate": {
          "passed": 0,
          "total": 32
        },
        "fan": {
          "passed": 1,
          "total": 32
        },
        "humidifier": {
          "passed": 0,
          "total": 32
        },
        "light": {
          "passed": 1,
          "total": 32
        }
      }
    },
    "trained_full": {
      "passed": 128,
      "total": 128,
      "accuracy": 1.0,
      "mean_input_tokens": 398.3359375,
      "mean_output_tokens": 18.5,
      "length_caps": 0,
      "by_family": {
        "climate": {
          "passed": 32,
          "total": 32
        },
        "fan": {
          "passed": 32,
          "total": 32
        },
        "humidifier": {
          "passed": 32,
          "total": 32
        },
        "light": {
          "passed": 32,
          "total": 32
        }
      }
    },
    "trained_compressed": {
      "passed": 128,
      "total": 128,
      "accuracy": 1.0,
      "mean_input_tokens": 175.0859375,
      "mean_output_tokens": 18.5,
      "length_caps": 0,
      "by_family": {
        "climate": {
          "passed": 32,
          "total": 32
        },
        "fan": {
          "passed": 32,
          "total": 32
        },
        "humidifier": {
          "passed": 32,
          "total": 32
        },
        "light": {
          "passed": 32,
          "total": 32
        }
      }
    },
    "trained_masked": {
      "passed": 94,
      "total": 128,
      "accuracy": 0.734375,
      "mean_input_tokens": 185.0859375,
      "mean_output_tokens": 18.453125,
      "length_caps": 0,
      "by_family": {
        "climate": {
          "passed": 20,
          "total": 32
        },
        "fan": {
          "passed": 26,
          "total": 32
        },
        "humidifier": {
          "passed": 24,
          "total": 32
        },
        "light": {
          "passed": 24,
          "total": 32
        }
      }
    },
    "trained_swapped": {
      "passed": 56,
      "total": 128,
      "accuracy": 0.4375,
      "mean_input_tokens": 175.0859375,
      "mean_output_tokens": 18.5,
      "length_caps": 0,
      "by_family": {
        "climate": {
          "passed": 8,
          "total": 32
        },
        "fan": {
          "passed": 16,
          "total": 32
        },
        "humidifier": {
          "passed": 16,
          "total": 32
        },
        "light": {
          "passed": 16,
          "total": 32
        }
      },
      "counterfactual_passed": 128,
      "changed_answer_count": 72,
      "changed_answer_followed": 72
    }
  },
  "latency": {
    "full": {
      "requests": 16,
      "prefill_ms_median": 207.4896499980241,
      "generation_ms_median": 3625.4481000069063,
      "output_tokens_median": 18.0
    },
    "compressed": {
      "requests": 16,
      "prefill_ms_median": 208.36309998412617,
      "generation_ms_median": 3538.537600019481,
      "output_tokens_median": 18.0
    }
  },
  "input_reduction": 0.56045658697315,
  "training_seconds": 1609.22,
  "training_peak_mib": 3204.6,
  "trainable_parameters": 10100736,
  "teacher_calls": 22,
  "teacher_usage": {
    "prompt_tokens": 28468,
    "completion_tokens": 17272,
    "total_tokens": 45740
  },
  "example_id": "test_light_max_00_1"
}
```
