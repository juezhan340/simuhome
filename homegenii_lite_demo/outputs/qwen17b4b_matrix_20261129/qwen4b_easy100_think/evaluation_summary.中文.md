# evaluation_summary：运行数据说明

最后修改：2026-11-29 03:41（Asia/Shanghai）

本轮完整结果；截断及失败均计分，思考采样参数与原非思考50题不同，不能归因于单一开关。

```json
{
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
```
