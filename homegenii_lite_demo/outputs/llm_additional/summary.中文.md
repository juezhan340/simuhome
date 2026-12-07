# 批量运行结果汇总

最后修改：2026-11-27 21:46（Asia/Shanghai）

同名JSON保存本次批量运行结果汇总。模型凭据不会写入此文件；fixture与真实LLM结果按provider区分。

```json
{
  "provider": "llm",
  "model": "deepseek-flash",
  "runs": [
    {
      "case": "sequence",
      "status": "pending_review",
      "behavior_passed": false,
      "attempts": 1,
      "seconds": 3.0876,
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
      "seconds": 2.041,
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
      "seconds": 3.7209,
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
      "seconds": 3.9465,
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
      "seconds": 1.6617,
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
  "passed": 4,
  "total": 5
}
```
