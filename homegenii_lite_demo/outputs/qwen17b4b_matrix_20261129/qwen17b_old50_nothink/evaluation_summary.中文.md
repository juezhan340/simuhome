# evaluation_summary：运行数据说明

最后修改：2026-11-29 02:52（Asia/Shanghai）

本轮完整结果；截断及失败均计分，思考采样参数与原非思考50题不同，不能归因于单一开关。

```json
{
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
```
