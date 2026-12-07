最后修改：2026-11-30 17:53（Asia/Shanghai）

# completion_integrity：数据说明


训练结束后对比开始时哈希，确认训练过程中没有改写源代码、训练题或测试题。

[完整JSON](completion_integrity.json)

```json
{
  "time": "2026-11-30 17:38",
  "training_source_unchanged": true,
  "source_checks": {
    "build_data.py": true,
    "common.py": true,
    "evaluate.py": true,
    "test_core.py": true,
    "train.py": true
  },
  "frozen_data_unchanged": true,
  "data_checks": {
    "deduplication.json": true,
    "manifest.json": true,
    "mapping.json": true,
    "qa.json": true,
    "specs.json": true,
    "task_train.json": true,
    "teacher_materials.json": true,
    "test.json": true,
    "train.json": true,
    "validation.json": true
  },
  "added_after_start": [
    "demo.py：独立推理入口，不参与训练"
  ]
}
```
