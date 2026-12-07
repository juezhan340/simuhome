# evaluation_summary：运行数据说明

最后修改：2026-11-28 18:36（Asia/Shanghai）

50题真实模型执行评测汇总；参考规则自身正确不计入此准确率。

```json
{
  "time": "2026-11-28 18:36",
  "model": "deepseek-flash",
  "thinking": "disabled",
  "questions": 50,
  "first_passed": 47,
  "first_accuracy": 0.94,
  "after_static_repair_passed": 47,
  "after_static_repair_accuracy": 0.94,
  "semantic_repair": false,
  "per_family": {
    "threshold": {
      "total": 5,
      "first_passed": 5,
      "passed": 5
    },
    "schedule": {
      "total": 5,
      "first_passed": 5,
      "passed": 5
    },
    "mode_group": {
      "total": 5,
      "first_passed": 3,
      "passed": 3
    },
    "mode_branch": {
      "total": 5,
      "first_passed": 5,
      "passed": 5
    },
    "duration": {
      "total": 5,
      "first_passed": 5,
      "passed": 5
    },
    "cooldown": {
      "total": 5,
      "first_passed": 5,
      "passed": 5
    },
    "sequence": {
      "total": 5,
      "first_passed": 4,
      "passed": 4
    },
    "double_event": {
      "total": 5,
      "first_passed": 5,
      "passed": 5
    },
    "aggregate": {
      "total": 5,
      "first_passed": 5,
      "passed": 5
    },
    "power": {
      "total": 5,
      "first_passed": 5,
      "passed": 5
    }
  },
  "failed_ids": [
    "Q011",
    "Q014",
    "Q031"
  ],
  "latency_seconds": {
    "median": 2.57735,
    "max": 3.4561
  },
  "total_model_calls": 50,
  "total_usage": {
    "prompt_tokens": 101092,
    "completion_tokens": 11038,
    "total_tokens": 112130
  },
  "scope": "50题全部计入；与参考同模型合成、同任务族的受控模拟先导实验，不能外推真实家庭泛化或端侧准确率。"
}
```
