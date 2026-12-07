# failure_analysis：运行数据说明

最后修改：2026-11-28 19:44（Asia/Shanghai）

本轮静态与行为失败分解及额外覆盖核对

```json
{
  "time": "2026-11-28T19:44:42.424518+08:00",
  "static_first_passed": 26,
  "static_final_passed": 26,
  "final_static_failed": 24,
  "behavior_failed_after_static": 21,
  "final_static_error_counts": {
    "ValueError: 触发器实体不存在": 18,
    "ValueError: 阈值必须是有限数值": 1,
    "ValueError: 规则必须包含且仅包含name/trigger/script/intent/plan": 4,
    "ValueError: 脚本引用不存在的实体：binary_sensor.ref_motion": 1
  },
  "passed_ids": [
    "Q006",
    "Q007",
    "Q008",
    "Q009",
    "Q043"
  ],
  "transport_error_calls": 0,
  "max_actual_prompt_tokens": 2520,
  "extra_checks_new_failures": [],
  "feedback_policy": "最多三次生成，只反馈静态错误；行为失败不回送判据。",
  "sampling": "温度0，max_tokens2200；JSON对象格式约束，与原DeepSeek相同。",
  "scope": "Q4_0量化、本机笔记本GPU与既有长提示/RAG组合；不代表所有0.6B模型或优化后上限。"
}
```
