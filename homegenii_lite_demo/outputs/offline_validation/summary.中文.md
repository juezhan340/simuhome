# 批量运行结果汇总

最后修改：2026-11-27 21:45（Asia/Shanghai）

同名JSON保存本次批量运行结果汇总。模型凭据不会写入此文件；fixture与真实LLM结果按provider区分。

```json
{
  "provider": "fixture",
  "model": "offline-fixture-not-llm",
  "runs": [
    {
      "case": "air",
      "status": "approved_demo_rule",
      "behavior_passed": true,
      "attempts": 1,
      "seconds": 0.0131,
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
      "seconds": 0.0137,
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
      "seconds": 0.0094,
      "compression": {
        "raw_chars": 1028,
        "compact_chars": 601,
        "saved_ratio": 0.4154,
        "metric": "字符数，非真实token数",
        "ast_equivalence": true
      }
    },
    {
      "case": "sequence",
      "status": "approved_demo_rule",
      "behavior_passed": true,
      "attempts": 1,
      "seconds": 0.009,
      "compression": {
        "raw_chars": 773,
        "compact_chars": 395,
        "saved_ratio": 0.489,
        "metric": "字符数，非真实token数",
        "ast_equivalence": true
      }
    },
    {
      "case": "duration",
      "status": "approved_demo_rule",
      "behavior_passed": true,
      "attempts": 1,
      "seconds": 0.008,
      "compression": {
        "raw_chars": 945,
        "compact_chars": 530,
        "saved_ratio": 0.4392,
        "metric": "字符数，非真实token数",
        "ast_equivalence": true
      }
    },
    {
      "case": "weather",
      "status": "approved_demo_rule",
      "behavior_passed": true,
      "attempts": 1,
      "seconds": 0.0089,
      "compression": {
        "raw_chars": 1139,
        "compact_chars": 718,
        "saved_ratio": 0.3696,
        "metric": "字符数，非真实token数",
        "ast_equivalence": true
      }
    },
    {
      "case": "away",
      "status": "approved_demo_rule",
      "behavior_passed": true,
      "attempts": 1,
      "seconds": 0.0105,
      "compression": {
        "raw_chars": 1044,
        "compact_chars": 627,
        "saved_ratio": 0.3994,
        "metric": "字符数，非真实token数",
        "ast_equivalence": true
      }
    },
    {
      "case": "poll",
      "status": "approved_demo_rule",
      "behavior_passed": true,
      "attempts": 1,
      "seconds": 0.0076,
      "compression": {
        "raw_chars": 890,
        "compact_chars": 502,
        "saved_ratio": 0.436,
        "metric": "字符数，非真实token数",
        "ast_equivalence": true
      }
    }
  ],
  "approval": "scripted --approve",
  "passed": 8,
  "total": 8
}
```
