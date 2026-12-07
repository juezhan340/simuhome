# evaluation_summary：运行数据说明

最后修改：2026-11-29 01:36（Asia/Shanghai）

本轮完整结果；截断及失败均计分，思考采样参数与原非思考50题不同，不能归因于单一开关。

```json
{
  "time": "2026-11-29 01:36",
  "dataset": "old50",
  "model": "qwen3-0.6b-q4_0-local",
  "thinking": true,
  "workers": 5,
  "questions": 50,
  "first_passed": 8,
  "passed": 11,
  "accuracy": 0.22,
  "max_http_concurrency": 5,
  "formal_calls": 107,
  "calls_with_reasoning": 107,
  "length_limited_calls": 1,
  "http_errors": 0,
  "usage": {
    "completion_tokens": 80649,
    "prompt_tokens": 226792,
    "total_tokens": 307441
  },
  "wall_seconds": 417.217,
  "task_seconds_median": 34.64385,
  "task_seconds_max": 210.7431,
  "failed_ids": [
    "Q002",
    "Q003",
    "Q004",
    "Q005",
    "Q006",
    "Q007",
    "Q010",
    "Q011",
    "Q012",
    "Q013",
    "Q014",
    "Q015",
    "Q017",
    "Q019",
    "Q020",
    "Q021",
    "Q023",
    "Q024",
    "Q025",
    "Q026",
    "Q027",
    "Q028",
    "Q029",
    "Q030",
    "Q031",
    "Q032",
    "Q033",
    "Q034",
    "Q035",
    "Q036",
    "Q037",
    "Q038",
    "Q039",
    "Q040",
    "Q042",
    "Q046",
    "Q047",
    "Q048",
    "Q050"
  ],
  "per_family": {
    "aggregate": {
      "total": 5,
      "passed": 4
    },
    "cooldown": {
      "total": 5,
      "passed": 0
    },
    "double_event": {
      "total": 5,
      "passed": 0
    },
    "duration": {
      "total": 5,
      "passed": 1
    },
    "mode_branch": {
      "total": 5,
      "passed": 2
    },
    "mode_group": {
      "total": 5,
      "passed": 0
    },
    "power": {
      "total": 5,
      "passed": 1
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
      "passed": 1
    }
  },
  "scope": "旧50题保持历史评分缺陷；新100题不含持续计时/事件配对。均为模拟评测，未连接真实HA。"
}
```
