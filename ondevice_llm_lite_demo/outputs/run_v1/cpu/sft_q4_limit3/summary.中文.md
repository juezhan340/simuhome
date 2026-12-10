最后修改：2026-12-09 22:56（Asia/Shanghai）

# summary

固定模型在纯CPU上的题型分组结果；合成变体有关联，all只供运行汇总。RSS另见server_evidence。

```json
{
  "group": "sft_q4",
  "threads": 4,
  "model_sha256": "f3625fabac3510249324d090071669010d9927fd252f550fccb560c8af8a746e",
  "model_bytes": 381565664,
  "data_sha256": "2825bba908091dd970ea9a70a0763ac12e68c748e04a5c5913267dfd6421a1c4",
  "metrics": {
    "all": {
      "n": 3,
      "action_correct": 1,
      "valid_json": 3,
      "schema_ok": 3,
      "reply_nonempty": 3,
      "rouge_l_mean": 0.4471380471380471,
      "distinct_replies": 3,
      "p50_seconds": 1.63773059999221,
      "p95_seconds": 3.650824400014244,
      "mean_seconds": 2.2703848333330825,
      "mean_output_tokens": 26.333333333333332
    },
    "synthetic": {
      "n": 3,
      "action_correct": 1,
      "valid_json": 3,
      "schema_ok": 3,
      "reply_nonempty": 3,
      "rouge_l_mean": 0.4471380471380471,
      "distinct_replies": 3,
      "p50_seconds": 1.63773059999221,
      "p95_seconds": 3.650824400014244,
      "mean_seconds": 2.2703848333330825,
      "mean_output_tokens": 26.333333333333332
    }
  }
}
```
