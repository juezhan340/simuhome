# evaluation_summary：运行数据说明

最后修改：2026-11-29 01:41（Asia/Shanghai）

本轮完整结果；截断及失败均计分，思考采样参数与原非思考50题不同，不能归因于单一开关。

```json
{
  "time": "2026-11-29 01:41",
  "dataset": "easy100",
  "model": "qwen3-0.6b-q4_0-local",
  "thinking": false,
  "workers": 5,
  "questions": 100,
  "first_passed": 14,
  "passed": 14,
  "accuracy": 0.14,
  "max_http_concurrency": 5,
  "formal_calls": 246,
  "calls_with_reasoning": 0,
  "length_limited_calls": 0,
  "http_errors": 0,
  "usage": {
    "completion_tokens": 42136,
    "prompt_tokens": 355331,
    "total_tokens": 397467
  },
  "wall_seconds": 187.399,
  "task_seconds_median": 9.4849,
  "task_seconds_max": 19.9128,
  "failed_ids": [
    "Q001",
    "Q003",
    "Q005",
    "Q006",
    "Q007",
    "Q009",
    "Q010",
    "Q011",
    "Q013",
    "Q014",
    "Q016",
    "Q017",
    "Q019",
    "Q021",
    "Q022",
    "Q023",
    "Q024",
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
    "Q040",
    "Q042",
    "Q043",
    "Q044",
    "Q045",
    "Q048",
    "Q049",
    "Q050",
    "Q051",
    "Q052",
    "Q053",
    "Q054",
    "Q055",
    "Q056",
    "Q057",
    "Q058",
    "Q059",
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
    "Q071",
    "Q072",
    "Q074",
    "Q075",
    "Q076",
    "Q077",
    "Q079",
    "Q080",
    "Q081",
    "Q082",
    "Q083",
    "Q084",
    "Q085",
    "Q086",
    "Q087",
    "Q088",
    "Q089",
    "Q090",
    "Q091",
    "Q092",
    "Q093",
    "Q094",
    "Q095",
    "Q096",
    "Q097",
    "Q098",
    "Q099",
    "Q100"
  ],
  "per_family": {
    "interval_weather": {
      "total": 10,
      "passed": 0
    },
    "mode_branch": {
      "total": 10,
      "passed": 2
    },
    "mode_group": {
      "total": 10,
      "passed": 0
    },
    "numeric_above": {
      "total": 10,
      "passed": 3
    },
    "numeric_below": {
      "total": 10,
      "passed": 4
    },
    "state_action": {
      "total": 10,
      "passed": 1
    },
    "state_gate": {
      "total": 10,
      "passed": 1
    },
    "time_mean": {
      "total": 10,
      "passed": 0
    },
    "time_pair": {
      "total": 10,
      "passed": 0
    },
    "time_single": {
      "total": 10,
      "passed": 3
    }
  },
  "scope": "旧50题保持历史评分缺陷；新100题不含持续计时/事件配对。均为模拟评测，未连接真实HA。"
}
```
