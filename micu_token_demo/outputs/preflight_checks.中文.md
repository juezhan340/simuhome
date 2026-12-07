最后修改：2026-11-30 17:53（Asia/Shanghai）

# preflight_checks：数据说明


数据契约六项已通过；另验证严格类型、拒绝多余字段，及预检检查点重载向量哈希一致。

[完整JSON](preflight_checks.json)

```json
{
  "data_contract_tests": 6,
  "passed": 6,
  "grading_type_and_field_checks": [
    true,
    true,
    true
  ],
  "checkpoint_reload_embeddings_identical": true
}
```
