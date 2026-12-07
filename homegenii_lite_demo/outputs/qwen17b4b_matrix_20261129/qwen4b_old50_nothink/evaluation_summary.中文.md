# evaluation_summary：运行数据说明

最后修改：2026-11-29 03:13（Asia/Shanghai）

本轮完整结果；截断及失败均计分，思考采样参数与原非思考50题不同，不能归因于单一开关。

```json
{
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
```
