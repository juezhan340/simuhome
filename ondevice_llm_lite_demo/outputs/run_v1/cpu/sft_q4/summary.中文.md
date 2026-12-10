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
      "n": 189,
      "action_correct": 120,
      "valid_json": 186,
      "schema_ok": 186,
      "reply_nonempty": 186,
      "rouge_l_mean": 0.31866526019432795,
      "distinct_replies": 134,
      "p50_seconds": 0.9114274999883492,
      "p95_seconds": 1.5646836999803782,
      "mean_seconds": 0.976940894179587,
      "mean_output_tokens": 27.005291005291006
    },
    "synthetic": {
      "n": 128,
      "action_correct": 87,
      "valid_json": 126,
      "schema_ok": 126,
      "reply_nonempty": 126,
      "rouge_l_mean": 0.32866627078846505,
      "distinct_replies": 100,
      "p50_seconds": 0.9116506499849493,
      "p95_seconds": 1.7410604000033345,
      "mean_seconds": 1.0094759718754176,
      "mean_output_tokens": 27.15625
    },
    "noisy": {
      "n": 32,
      "action_correct": 16,
      "valid_json": 32,
      "schema_ok": 32,
      "reply_nonempty": 32,
      "rouge_l_mean": 0.27970602212330153,
      "distinct_replies": 29,
      "p50_seconds": 0.8808998000022257,
      "p95_seconds": 1.1649317999836057,
      "mean_seconds": 0.9199285249987952,
      "mean_output_tokens": 26.71875
    },
    "paraphrase": {
      "n": 29,
      "action_correct": 17,
      "valid_json": 28,
      "schema_ok": 28,
      "reply_nonempty": 28,
      "rouge_l_mean": 0.31751237268478644,
      "distinct_replies": 27,
      "p50_seconds": 0.9211840000061784,
      "p95_seconds": 1.0842121999885421,
      "mean_seconds": 0.8962479931009323,
      "mean_output_tokens": 26.655172413793103
    }
  }
}
```
