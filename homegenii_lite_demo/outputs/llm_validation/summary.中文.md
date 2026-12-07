# 批量运行结果汇总

最后修改：2026-11-27 21:45（Asia/Shanghai）

同名JSON保存本次批量运行结果汇总。模型凭据不会写入此文件；fixture与真实LLM结果按provider区分。

```json
{
  "provider": "llm",
  "model": "deepseek-flash",
  "runs": [
    {
      "case": "air",
      "status": "approved_demo_rule",
      "behavior_passed": true,
      "attempts": 1,
      "seconds": 1.8242,
      "compression": {
        "raw_chars": 890,
        "compact_chars": 502,
        "saved_ratio": 0.436,
        "metric": "字符数，非真实token数",
        "ast_equivalence": true
      }
    },
    {
      "case": "night",
      "status": "approved_demo_rule",
      "behavior_passed": true,
      "attempts": 1,
      "seconds": 1.4141,
      "compression": {
        "raw_chars": 1062,
        "compact_chars": 637,
        "saved_ratio": 0.4002,
        "metric": "字符数，非真实token数",
        "ast_equivalence": true
      }
    },
    {
      "case": "average",
      "status": "approved_demo_rule",
      "behavior_passed": true,
      "attempts": 1,
      "seconds": 1.6157,
      "compression": {
        "raw_chars": 1028,
        "compact_chars": 601,
        "saved_ratio": 0.4154,
        "metric": "字符数，非真实token数",
        "ast_equivalence": true
      }
    }
  ],
  "approval": "scripted --approve",
  "passed": 3,
  "total": 3
}
```
