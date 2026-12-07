# evaluation_summary：运行数据说明

最后修改：2026-11-29 01:37（Asia/Shanghai）

本轮完整结果；截断及失败均计分，思考采样参数与原非思考50题不同，不能归因于单一开关。

```json
{
  "time": "2026-11-29 01:37",
  "dataset": "easy100",
  "model": "deepseek-flash",
  "thinking": false,
  "workers": 5,
  "questions": 100,
  "first_passed": 91,
  "passed": 100,
  "accuracy": 1.0,
  "max_http_concurrency": 5,
  "formal_calls": 109,
  "calls_with_reasoning": 0,
  "length_limited_calls": 0,
  "http_errors": 0,
  "usage": {
    "prompt_tokens": 151401,
    "completion_tokens": 17460,
    "total_tokens": 168861,
    "prompt_cache_hit_tokens": 37248,
    "prompt_cache_miss_tokens": 114153
  },
  "wall_seconds": 56.366,
  "task_seconds_median": 2.56285,
  "task_seconds_max": 5.3897,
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
```
