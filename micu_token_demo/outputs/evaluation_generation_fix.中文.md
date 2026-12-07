最后修改：2026-11-30 17:53（Asia/Shanghai）

# evaluation_generation_fix：数据说明


预检问题与修正记录。原评测源码快照保留；正式验证和测试使用修正版。训练结束的代码完整性审计先于本次修正。

[完整JSON](evaluation_generation_fix.json)

```json
{
  "time": "2026-11-30 17:39",
  "discarded_preflight": "validation_sampling_preflight",
  "reason": "Transformers4.57模型默认do_sample=True覆盖了GenerationConfig中的全局默认False；发现日志后停止。",
  "fix": "use_model_defaults=False并在generate显式传do_sample=False；保存解析后的实际do_sample。",
  "training_changed": false,
  "original_evaluation_sha256": "61fc1be9d24b25769a917283563d97096b5af096057e7e50353e4882760d37a7",
  "fixed_evaluation_sha256": "676cfd0540adff5282748ff861ba5834241face37b60e7c7ce03f39422babd76"
}
```
