# summary：数据说明

最后修改：2026-11-29 21:55（Asia/Shanghai）

分开统计规格通过、独立语义审查、路由、草稿约束与偏好反馈前后结果；所有题和失败都计入固定分母。

[完整JSON](summary.json)

```json
{
  "single": {
    "always_direct": {
      "questions": 90,
      "spec_passed": 63,
      "per_category": {
        "DIRECT": {
          "passed": 30,
          "total": 30
        },
        "INDIRECT": {
          "passed": 19,
          "total": 30
        },
        "AMBIGUOUS": {
          "passed": 14,
          "total": 30
        }
      },
      "calls": 90,
      "planning_constraint_retries": 0,
      "planning_final_failures": 0,
      "usage": {
        "prompt_tokens": 32960,
        "completion_tokens": 1085,
        "total_tokens": 34045
      },
      "request_seconds_p50": 0.3226,
      "request_seconds_p95": 0.432185,
      "semantic_judge_passed_of_60": 39,
      "cod_generations": 0,
      "cod_constraint_passes": 0
    },
    "always_cod": {
      "questions": 90,
      "spec_passed": 42,
      "per_category": {
        "DIRECT": {
          "passed": 10,
          "total": 30
        },
        "INDIRECT": {
          "passed": 21,
          "total": 30
        },
        "AMBIGUOUS": {
          "passed": 11,
          "total": 30
        }
      },
      "calls": 119,
      "planning_constraint_retries": 29,
      "planning_final_failures": 25,
      "usage": {
        "prompt_tokens": 49762,
        "completion_tokens": 2223,
        "total_tokens": 51985
      },
      "request_seconds_p50": 0.4844,
      "request_seconds_p95": 0.891495,
      "semantic_judge_passed_of_60": 45,
      "cod_generations": 119,
      "cod_constraint_passes": 65
    },
    "adaptive": {
      "questions": 90,
      "spec_passed": 59,
      "per_category": {
        "DIRECT": {
          "passed": 28,
          "total": 30
        },
        "INDIRECT": {
          "passed": 20,
          "total": 30
        },
        "AMBIGUOUS": {
          "passed": 11,
          "total": 30
        }
      },
      "calls": 190,
      "planning_constraint_retries": 10,
      "planning_final_failures": 7,
      "usage": {
        "prompt_tokens": 53185,
        "completion_tokens": 2440,
        "total_tokens": 55625
      },
      "request_seconds_p50": 0.742,
      "request_seconds_p95": 1.2356949999999989,
      "semantic_judge_passed_of_60": 45,
      "cod_generations": 72,
      "cod_constraint_passes": 55,
      "classification_correct": 58,
      "classification_confusion": {
        "DIRECT": {
          "DIRECT": 28,
          "INDIRECT": 2
        },
        "INDIRECT": {
          "INDIRECT": 28,
          "AMBIGUOUS": 2
        },
        "AMBIGUOUS": {
          "AMBIGUOUS": 2,
          "INDIRECT": 28
        }
      }
    }
  },
  "preferences": {
    "none": {
      "turns": 72,
      "proposal_correct_before_feedback": 4,
      "post_feedback_execution_correct": 72,
      "per_pattern": {
        "stable": {
          "passed": 2,
          "total": 24
        },
        "temporary": {
          "passed": 1,
          "total": 24
        },
        "shift": {
          "passed": 1,
          "total": 24
        }
      },
      "memory_hits": 0
    },
    "recent": {
      "turns": 72,
      "proposal_correct_before_feedback": 46,
      "post_feedback_execution_correct": 72,
      "per_pattern": {
        "stable": {
          "passed": 17,
          "total": 24
        },
        "temporary": {
          "passed": 13,
          "total": 24
        },
        "shift": {
          "passed": 16,
          "total": 24
        }
      },
      "memory_hits": 52
    },
    "weighted": {
      "turns": 72,
      "proposal_correct_before_feedback": 45,
      "post_feedback_execution_correct": 72,
      "per_pattern": {
        "stable": {
          "passed": 18,
          "total": 24
        },
        "temporary": {
          "passed": 16,
          "total": 24
        },
        "shift": {
          "passed": 11,
          "total": 24
        }
      },
      "memory_hits": 53
    }
  },
  "time": "2026-11-29 21:55",
  "wall_seconds": 46.757
}
```
