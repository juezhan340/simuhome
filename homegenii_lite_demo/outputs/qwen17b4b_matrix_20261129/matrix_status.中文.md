# matrix_status：运行数据说明

最后修改：2026-11-29 03:41（Asia/Shanghai）

八组实际执行进度；每组目录内保存完整原始调用、回答、服务配置和结果。

```json
{
  "time": "2026-11-29 03:41",
  "groups": 8,
  "question_instances": 600,
  "completed_groups": 8,
  "current": null,
  "error": null,
  "results": [
    {
      "id": "qwen17b_old50_nothink",
      "summary": {
        "time": "2026-11-29 02:52",
        "dataset": "old50",
        "model": "qwen3-1.7b-q8_0-local",
        "thinking": false,
        "workers": 3,
        "questions": 50,
        "first_passed": 27,
        "passed": 30,
        "accuracy": 0.6,
        "max_http_concurrency": 3,
        "formal_calls": 70,
        "calls_with_reasoning": 0,
        "length_limited_calls": 0,
        "http_errors": 0,
        "usage": {
          "completion_tokens": 19617,
          "prompt_tokens": 145486,
          "total_tokens": 165103
        },
        "wall_seconds": 118.03,
        "task_seconds_median": 5.1199,
        "task_seconds_max": 32.8129,
        "failed_ids": [
          "Q005",
          "Q011",
          "Q012",
          "Q013",
          "Q014",
          "Q015",
          "Q021",
          "Q022",
          "Q023",
          "Q024",
          "Q025",
          "Q027",
          "Q028",
          "Q029",
          "Q031",
          "Q032",
          "Q033",
          "Q034",
          "Q040",
          "Q047"
        ],
        "per_family": {
          "aggregate": {
            "total": 5,
            "passed": 5
          },
          "cooldown": {
            "total": 5,
            "passed": 2
          },
          "double_event": {
            "total": 5,
            "passed": 4
          },
          "duration": {
            "total": 5,
            "passed": 0
          },
          "mode_branch": {
            "total": 5,
            "passed": 5
          },
          "mode_group": {
            "total": 5,
            "passed": 0
          },
          "power": {
            "total": 5,
            "passed": 4
          },
          "schedule": {
            "total": 5,
            "passed": 5
          },
          "sequence": {
            "total": 5,
            "passed": 1
          },
          "threshold": {
            "total": 5,
            "passed": 4
          }
        },
        "scope": "旧50题保持历史评分缺陷；新100题不含持续计时/事件配对。均为模拟评测，未连接真实HA。"
      }
    },
    {
      "id": "qwen17b_old50_think",
      "summary": {
        "time": "2026-11-29 02:58",
        "dataset": "old50",
        "model": "qwen3-1.7b-q8_0-local",
        "thinking": true,
        "workers": 3,
        "questions": 50,
        "first_passed": 24,
        "passed": 26,
        "accuracy": 0.52,
        "max_http_concurrency": 3,
        "formal_calls": 71,
        "calls_with_reasoning": 71,
        "length_limited_calls": 1,
        "http_errors": 0,
        "usage": {
          "completion_tokens": 58625,
          "prompt_tokens": 144596,
          "total_tokens": 203221
        },
        "wall_seconds": 318.897,
        "task_seconds_median": 12.76295,
        "task_seconds_max": 112.7859,
        "failed_ids": [
          "Q002",
          "Q004",
          "Q011",
          "Q013",
          "Q015",
          "Q021",
          "Q022",
          "Q023",
          "Q024",
          "Q025",
          "Q027",
          "Q028",
          "Q029",
          "Q030",
          "Q031",
          "Q032",
          "Q033",
          "Q035",
          "Q037",
          "Q039",
          "Q040",
          "Q045",
          "Q047",
          "Q048"
        ],
        "per_family": {
          "aggregate": {
            "total": 5,
            "passed": 4
          },
          "cooldown": {
            "total": 5,
            "passed": 1
          },
          "double_event": {
            "total": 5,
            "passed": 2
          },
          "duration": {
            "total": 5,
            "passed": 0
          },
          "mode_branch": {
            "total": 5,
            "passed": 5
          },
          "mode_group": {
            "total": 5,
            "passed": 2
          },
          "power": {
            "total": 5,
            "passed": 3
          },
          "schedule": {
            "total": 5,
            "passed": 5
          },
          "sequence": {
            "total": 5,
            "passed": 1
          },
          "threshold": {
            "total": 5,
            "passed": 3
          }
        },
        "scope": "旧50题保持历史评分缺陷；新100题不含持续计时/事件配对。均为模拟评测，未连接真实HA。"
      }
    },
    {
      "id": "qwen17b_easy100_nothink",
      "summary": {
        "time": "2026-11-29 03:00",
        "dataset": "easy100",
        "model": "qwen3-1.7b-q8_0-local",
        "thinking": false,
        "workers": 3,
        "questions": 100,
        "first_passed": 92,
        "passed": 97,
        "accuracy": 0.97,
        "max_http_concurrency": 3,
        "formal_calls": 109,
        "calls_with_reasoning": 0,
        "length_limited_calls": 0,
        "http_errors": 0,
        "usage": {
          "completion_tokens": 20781,
          "prompt_tokens": 146967,
          "total_tokens": 167748
        },
        "wall_seconds": 136.196,
        "task_seconds_median": 3.70505,
        "task_seconds_max": 11.4391,
        "failed_ids": [
          "Q032",
          "Q051",
          "Q098"
        ],
        "per_family": {
          "interval_weather": {
            "total": 10,
            "passed": 10
          },
          "mode_branch": {
            "total": 10,
            "passed": 10
          },
          "mode_group": {
            "total": 10,
            "passed": 10
          },
          "numeric_above": {
            "total": 10,
            "passed": 10
          },
          "numeric_below": {
            "total": 10,
            "passed": 10
          },
          "state_action": {
            "total": 10,
            "passed": 10
          },
          "state_gate": {
            "total": 10,
            "passed": 9
          },
          "time_mean": {
            "total": 10,
            "passed": 9
          },
          "time_pair": {
            "total": 10,
            "passed": 9
          },
          "time_single": {
            "total": 10,
            "passed": 10
          }
        },
        "scope": "旧50题保持历史评分缺陷；新100题不含持续计时/事件配对。均为模拟评测，未连接真实HA。"
      }
    },
    {
      "id": "qwen17b_easy100_think",
      "summary": {
        "time": "2026-11-29 03:09",
        "dataset": "easy100",
        "model": "qwen3-1.7b-q8_0-local",
        "thinking": true,
        "workers": 3,
        "questions": 100,
        "first_passed": 77,
        "passed": 87,
        "accuracy": 0.87,
        "max_http_concurrency": 3,
        "formal_calls": 134,
        "calls_with_reasoning": 134,
        "length_limited_calls": 0,
        "http_errors": 0,
        "usage": {
          "completion_tokens": 92298,
          "prompt_tokens": 184862,
          "total_tokens": 277160
        },
        "wall_seconds": 490.657,
        "task_seconds_median": 10.7361,
        "task_seconds_max": 48.5825,
        "failed_ids": [
          "Q002",
          "Q005",
          "Q009",
          "Q017",
          "Q023",
          "Q028",
          "Q029",
          "Q031",
          "Q037",
          "Q038",
          "Q039",
          "Q045",
          "Q093"
        ],
        "per_family": {
          "interval_weather": {
            "total": 10,
            "passed": 10
          },
          "mode_branch": {
            "total": 10,
            "passed": 10
          },
          "mode_group": {
            "total": 10,
            "passed": 10
          },
          "numeric_above": {
            "total": 10,
            "passed": 7
          },
          "numeric_below": {
            "total": 10,
            "passed": 9
          },
          "state_action": {
            "total": 10,
            "passed": 7
          },
          "state_gate": {
            "total": 10,
            "passed": 6
          },
          "time_mean": {
            "total": 10,
            "passed": 9
          },
          "time_pair": {
            "total": 10,
            "passed": 10
          },
          "time_single": {
            "total": 10,
            "passed": 9
          }
        },
        "scope": "旧50题保持历史评分缺陷；新100题不含持续计时/事件配对。均为模拟评测，未连接真实HA。"
      }
    },
    {
      "id": "qwen4b_old50_nothink",
      "summary": {
        "time": "2026-11-29 03:13",
        "dataset": "old50",
        "model": "qwen3-4b-q4_k_m-local",
        "thinking": false,
        "workers": 3,
        "questions": 50,
        "first_passed": 29,
        "passed": 29,
        "accuracy": 0.58,
        "max_http_concurrency": 3,
        "formal_calls": 58,
        "calls_with_reasoning": 0,
        "length_limited_calls": 1,
        "http_errors": 0,
        "usage": {
          "completion_tokens": 19882,
          "prompt_tokens": 117165,
          "total_tokens": 137047
        },
        "wall_seconds": 231.161,
        "task_seconds_median": 8.276299999999999,
        "task_seconds_max": 122.0817,
        "failed_ids": [
          "Q006",
          "Q008",
          "Q010",
          "Q011",
          "Q013",
          "Q014",
          "Q015",
          "Q022",
          "Q027",
          "Q028",
          "Q029",
          "Q031",
          "Q032",
          "Q033",
          "Q034",
          "Q035",
          "Q036",
          "Q037",
          "Q038",
          "Q039",
          "Q040"
        ],
        "per_family": {
          "aggregate": {
            "total": 5,
            "passed": 5
          },
          "cooldown": {
            "total": 5,
            "passed": 2
          },
          "double_event": {
            "total": 5,
            "passed": 0
          },
          "duration": {
            "total": 5,
            "passed": 4
          },
          "mode_branch": {
            "total": 5,
            "passed": 5
          },
          "mode_group": {
            "total": 5,
            "passed": 1
          },
          "power": {
            "total": 5,
            "passed": 5
          },
          "schedule": {
            "total": 5,
            "passed": 2
          },
          "sequence": {
            "total": 5,
            "passed": 0
          },
          "threshold": {
            "total": 5,
            "passed": 5
          }
        },
        "scope": "旧50题保持历史评分缺陷；新100题不含持续计时/事件配对。均为模拟评测，未连接真实HA。"
      }
    },
    {
      "id": "qwen4b_old50_think",
      "summary": {
        "time": "2026-11-29 03:25",
        "dataset": "old50",
        "model": "qwen3-4b-q4_k_m-local",
        "thinking": true,
        "workers": 3,
        "questions": 50,
        "first_passed": 36,
        "passed": 36,
        "accuracy": 0.72,
        "max_http_concurrency": 3,
        "formal_calls": 53,
        "calls_with_reasoning": 53,
        "length_limited_calls": 0,
        "http_errors": 0,
        "usage": {
          "completion_tokens": 81789,
          "prompt_tokens": 104734,
          "total_tokens": 186523
        },
        "wall_seconds": 736.609,
        "task_seconds_median": 29.249650000000003,
        "task_seconds_max": 136.1298,
        "failed_ids": [
          "Q013",
          "Q014",
          "Q015",
          "Q023",
          "Q024",
          "Q027",
          "Q028",
          "Q029",
          "Q031",
          "Q033",
          "Q035",
          "Q040",
          "Q048",
          "Q049"
        ],
        "per_family": {
          "aggregate": {
            "total": 5,
            "passed": 5
          },
          "cooldown": {
            "total": 5,
            "passed": 2
          },
          "double_event": {
            "total": 5,
            "passed": 4
          },
          "duration": {
            "total": 5,
            "passed": 3
          },
          "mode_branch": {
            "total": 5,
            "passed": 5
          },
          "mode_group": {
            "total": 5,
            "passed": 2
          },
          "power": {
            "total": 5,
            "passed": 3
          },
          "schedule": {
            "total": 5,
            "passed": 5
          },
          "sequence": {
            "total": 5,
            "passed": 2
          },
          "threshold": {
            "total": 5,
            "passed": 5
          }
        },
        "scope": "旧50题保持历史评分缺陷；新100题不含持续计时/事件配对。均为模拟评测，未连接真实HA。"
      }
    },
    {
      "id": "qwen4b_easy100_nothink",
      "summary": {
        "time": "2026-11-29 03:29",
        "dataset": "easy100",
        "model": "qwen3-4b-q4_k_m-local",
        "thinking": false,
        "workers": 3,
        "questions": 100,
        "first_passed": 100,
        "passed": 100,
        "accuracy": 1.0,
        "max_http_concurrency": 3,
        "formal_calls": 100,
        "calls_with_reasoning": 0,
        "length_limited_calls": 0,
        "http_errors": 0,
        "usage": {
          "completion_tokens": 18581,
          "prompt_tokens": 133114,
          "total_tokens": 151695
        },
        "wall_seconds": 192.679,
        "task_seconds_median": 5.5543,
        "task_seconds_max": 7.9117,
        "failed_ids": [],
        "per_family": {
          "interval_weather": {
            "total": 10,
            "passed": 10
          },
          "mode_branch": {
            "total": 10,
            "passed": 10
          },
          "mode_group": {
            "total": 10,
            "passed": 10
          },
          "numeric_above": {
            "total": 10,
            "passed": 10
          },
          "numeric_below": {
            "total": 10,
            "passed": 10
          },
          "state_action": {
            "total": 10,
            "passed": 10
          },
          "state_gate": {
            "total": 10,
            "passed": 10
          },
          "time_mean": {
            "total": 10,
            "passed": 10
          },
          "time_pair": {
            "total": 10,
            "passed": 10
          },
          "time_single": {
            "total": 10,
            "passed": 10
          }
        },
        "scope": "旧50题保持历史评分缺陷；新100题不含持续计时/事件配对。均为模拟评测，未连接真实HA。"
      }
    },
    {
      "id": "qwen4b_easy100_think",
      "summary": {
        "time": "2026-11-29 03:41",
        "dataset": "easy100",
        "model": "qwen3-4b-q4_k_m-local",
        "thinking": true,
        "workers": 3,
        "questions": 100,
        "first_passed": 97,
        "passed": 97,
        "accuracy": 0.97,
        "max_http_concurrency": 3,
        "formal_calls": 101,
        "calls_with_reasoning": 101,
        "length_limited_calls": 0,
        "http_errors": 0,
        "usage": {
          "completion_tokens": 87390,
          "prompt_tokens": 134285,
          "total_tokens": 221675
        },
        "wall_seconds": 726.693,
        "task_seconds_median": 17.053,
        "task_seconds_max": 87.6723,
        "failed_ids": [
          "Q001",
          "Q002",
          "Q018"
        ],
        "per_family": {
          "interval_weather": {
            "total": 10,
            "passed": 10
          },
          "mode_branch": {
            "total": 10,
            "passed": 10
          },
          "mode_group": {
            "total": 10,
            "passed": 10
          },
          "numeric_above": {
            "total": 10,
            "passed": 8
          },
          "numeric_below": {
            "total": 10,
            "passed": 9
          },
          "state_action": {
            "total": 10,
            "passed": 10
          },
          "state_gate": {
            "total": 10,
            "passed": 10
          },
          "time_mean": {
            "total": 10,
            "passed": 10
          },
          "time_pair": {
            "total": 10,
            "passed": 10
          },
          "time_single": {
            "total": 10,
            "passed": 10
          }
        },
        "scope": "旧50题保持历史评分缺陷；新100题不含持续计时/事件配对。均为模拟评测，未连接真实HA。"
      }
    }
  ]
}
```
