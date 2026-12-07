# evaluation_summary：运行数据说明

最后修改：2026-11-29 03:09（Asia/Shanghai）

本轮完整结果；截断及失败均计分，思考采样参数与原非思考50题不同，不能归因于单一开关。

```json
{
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
```
