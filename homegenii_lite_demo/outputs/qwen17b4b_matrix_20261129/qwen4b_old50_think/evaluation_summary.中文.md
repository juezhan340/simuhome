# evaluation_summary：运行数据说明

最后修改：2026-11-29 03:25（Asia/Shanghai）

本轮完整结果；截断及失败均计分，思考采样参数与原非思考50题不同，不能归因于单一开关。

```json
{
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
```
