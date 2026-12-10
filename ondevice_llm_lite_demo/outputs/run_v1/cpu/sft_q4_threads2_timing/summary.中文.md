最后修改：2026-12-09 22:56（Asia/Shanghai）

# summary

固定模型在纯CPU上的题型分组结果；合成变体有关联，all只供运行汇总。RSS另见server_evidence。

```json
{
  "group": "sft_q4",
  "threads": 2,
  "model_sha256": "f3625fabac3510249324d090071669010d9927fd252f550fccb560c8af8a746e",
  "model_bytes": 381565664,
  "data_sha256": "2825bba908091dd970ea9a70a0763ac12e68c748e04a5c5913267dfd6421a1c4",
  "metrics": {
    "all": {
      "n": 12,
      "action_correct": 5,
      "valid_json": 12,
      "schema_ok": 12,
      "reply_nonempty": 12,
      "rouge_l_mean": 0.3994529299676359,
      "distinct_replies": 12,
      "p50_seconds": 1.4562515000143321,
      "p95_seconds": 1.8848287000146229,
      "mean_seconds": 1.5352455833320466,
      "mean_output_tokens": 26.833333333333332
    },
    "synthetic": {
      "n": 12,
      "action_correct": 5,
      "valid_json": 12,
      "schema_ok": 12,
      "reply_nonempty": 12,
      "rouge_l_mean": 0.3994529299676359,
      "distinct_replies": 12,
      "p50_seconds": 1.4562515000143321,
      "p95_seconds": 1.8848287000146229,
      "mean_seconds": 1.5352455833320466,
      "mean_output_tokens": 26.833333333333332
    }
  }
}
```
