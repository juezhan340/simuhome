# evaluation_summary：运行数据说明

最后修改：2026-11-29 02:58（Asia/Shanghai）

本轮完整结果；截断及失败均计分，思考采样参数与原非思考50题不同，不能归因于单一开关。

```json
{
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
```
