最后修改：2026-11-30 17:53（Asia/Shanghai）

# manifest：数据说明


在训练和正式测试前冻结的数据规模、切分、训练超参数和对照组。

[完整JSON](manifest.json)

```json
{
  "split_counts": {
    "train": 924,
    "validation": 64,
    "test": 128
  },
  "exact_phrase_overlap": 0,
  "exact_command_overlap": 0,
  "answer_source": "冻结的规格、意图和目标房间，程序独立计算",
  "test_scope": "已知8种规格；未见过的指令句式、房间组合、ID、状态；不测未知设备规格",
  "seed": 1130,
  "specs": 8,
  "mapping_rows": 192,
  "qa_rows": 512,
  "task_rows": 1848,
  "teacher_backend": "实际配置的DeepSeek API；仅用于离线数据合成",
  "training": {
    "method": "LoRA r16 + 新增token嵌入可训练",
    "epochs": [
      3,
      3,
      2
    ],
    "batch_size": 2,
    "gradient_accumulation": 8,
    "learning_rates": [
      0.001,
      0.0005,
      0.0003
    ],
    "max_length": 896,
    "seed": 1130
  },
  "controls": [
    "base_full",
    "base_compressed",
    "trained_full",
    "trained_compressed",
    "trained_masked",
    "trained_swapped"
  ]
}
```
