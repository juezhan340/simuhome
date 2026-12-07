# evaluation_summary：运行数据说明

最后修改：2026-11-28 19:41（Asia/Shanghai）

Qwen0.6B关闭thinking、五路并发的原50题评测；与DeepSeek原94%按同判据比较。

```json
{
  "time": "2026-11-28 19:41",
  "model": "Qwen3-0.6B",
  "quantization": "Q4_0 GGUF",
  "thinking": false,
  "workers": 5,
  "max_observed_http_concurrency": 5,
  "questions": 50,
  "first_passed": 5,
  "first_accuracy": 0.1,
  "after_static_repair_passed": 5,
  "after_static_repair_accuracy": 0.1,
  "per_family": {
    "threshold": {
      "total": 5,
      "first_passed": 0,
      "passed": 0
    },
    "schedule": {
      "total": 5,
      "first_passed": 4,
      "passed": 4
    },
    "mode_group": {
      "total": 5,
      "first_passed": 0,
      "passed": 0
    },
    "mode_branch": {
      "total": 5,
      "first_passed": 0,
      "passed": 0
    },
    "duration": {
      "total": 5,
      "first_passed": 0,
      "passed": 0
    },
    "cooldown": {
      "total": 5,
      "first_passed": 0,
      "passed": 0
    },
    "sequence": {
      "total": 5,
      "first_passed": 0,
      "passed": 0
    },
    "double_event": {
      "total": 5,
      "first_passed": 0,
      "passed": 0
    },
    "aggregate": {
      "total": 5,
      "first_passed": 1,
      "passed": 1
    },
    "power": {
      "total": 5,
      "first_passed": 0,
      "passed": 0
    }
  },
  "failed_ids": [
    "Q001",
    "Q002",
    "Q003",
    "Q004",
    "Q005",
    "Q010",
    "Q011",
    "Q012",
    "Q013",
    "Q014",
    "Q015",
    "Q016",
    "Q017",
    "Q018",
    "Q019",
    "Q020",
    "Q021",
    "Q022",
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
    "Q041",
    "Q042",
    "Q044",
    "Q045",
    "Q046",
    "Q047",
    "Q048",
    "Q049",
    "Q050"
  ],
  "all_prompts_match_baseline": true,
  "recorded_model_calls": 98,
  "calls_with_thinking_output": 0,
  "length_limited_calls": 2,
  "http_error_calls": 0,
  "evaluation_wall_seconds": 181.388,
  "per_task_seconds": {
    "median": 11.4744,
    "max": 115.5813
  },
  "deepseek_baseline": {
    "first_passed": 47,
    "after_static_repair_passed": 47,
    "questions": 50
  },
  "scope": "同一冻结50题/参考/家庭/提示/原271场景；本机RTX5060 Vulkan五槽并发，非手机或Jetson。没有行为反馈修正。"
}
```
