最后修改：2026-12-04 15:06（Asia/Shanghai）

# contract_checks：中文说明

原版触发函数与存储适配的真实独立检查，不调用模型、不表示任务准确率。

```json
{
  "sqlite_upsert_single_record": true,
  "cross_process_state_visible": true,
  "original_condition_edge_trigger": true,
  "same_true_not_retriggered": true,
  "false_then_true_rearms": true
}
```
