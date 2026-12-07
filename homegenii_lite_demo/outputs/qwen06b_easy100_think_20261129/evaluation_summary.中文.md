# evaluation_summary：运行数据说明

最后修改：2026-11-29 01:49（Asia/Shanghai）

本轮完整结果；截断及失败均计分，思考采样参数与原非思考50题不同，不能归因于单一开关。

```json
{
  "time": "2026-11-29 01:49",
  "dataset": "easy100",
  "model": "qwen3-0.6b-q4_0-local",
  "thinking": true,
  "workers": 5,
  "questions": 100,
  "first_passed": 27,
  "passed": 40,
  "accuracy": 0.4,
  "max_http_concurrency": 5,
  "formal_calls": 216,
  "calls_with_reasoning": 216,
  "length_limited_calls": 0,
  "http_errors": 0,
  "usage": {
    "completion_tokens": 142188,
    "prompt_tokens": 311846,
    "total_tokens": 454034
  },
  "wall_seconds": 460.721,
  "task_seconds_median": 24.106,
  "task_seconds_max": 72.2072,
  "failed_ids": [
    "Q002",
    "Q003",
    "Q004",
    "Q005",
    "Q006",
    "Q007",
    "Q008",
    "Q009",
    "Q010",
    "Q011",
    "Q013",
    "Q021",
    "Q022",
    "Q023",
    "Q024",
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
    "Q039",
    "Q040",
    "Q043",
    "Q045",
    "Q046",
    "Q047",
    "Q048",
    "Q050",
    "Q055",
    "Q056",
    "Q057",
    "Q060",
    "Q061",
    "Q062",
    "Q063",
    "Q064",
    "Q065",
    "Q066",
    "Q067",
    "Q068",
    "Q069",
    "Q070",
    "Q072",
    "Q073",
    "Q074",
    "Q078",
    "Q079",
    "Q081",
    "Q084",
    "Q087",
    "Q092",
    "Q095",
    "Q096",
    "Q097",
    "Q099"
  ],
  "per_family": {
    "interval_weather": {
      "total": 10,
      "passed": 7
    },
    "mode_branch": {
      "total": 10,
      "passed": 5
    },
    "mode_group": {
      "total": 10,
      "passed": 0
    },
    "numeric_above": {
      "total": 10,
      "passed": 1
    },
    "numeric_below": {
      "total": 10,
      "passed": 8
    },
    "state_action": {
      "total": 10,
      "passed": 3
    },
    "state_gate": {
      "total": 10,
      "passed": 1
    },
    "time_mean": {
      "total": 10,
      "passed": 5
    },
    "time_pair": {
      "total": 10,
      "passed": 6
    },
    "time_single": {
      "total": 10,
      "passed": 4
    }
  },
  "scope": "旧50题保持历史评分缺陷；新100题不含持续计时/事件配对。均为模拟评测，未连接真实HA。"
}
```
