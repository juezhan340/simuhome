最后修改：2026-12-09 22:56（Asia/Shanghai）

# summary

固定模型在纯CPU上的题型分组结果；合成变体有关联，all只供运行汇总。RSS另见server_evidence。

```json
{
  "group": "sft_q8",
  "threads": 2,
  "model_sha256": "35f6522d1d7d586c1526b1d639812fdd7f3960401842eeea11401d10b9fde3c8",
  "model_bytes": 639446752,
  "data_sha256": "2825bba908091dd970ea9a70a0763ac12e68c748e04a5c5913267dfd6421a1c4",
  "metrics": {
    "all": {
      "n": 12,
      "action_correct": 10,
      "valid_json": 12,
      "schema_ok": 12,
      "reply_nonempty": 12,
      "rouge_l_mean": 0.5696375519904932,
      "distinct_replies": 12,
      "p50_seconds": 2.415675749987713,
      "p95_seconds": 2.8584955999976955,
      "mean_seconds": 2.4648384999939785,
      "mean_output_tokens": 27.583333333333332
    },
    "synthetic": {
      "n": 12,
      "action_correct": 10,
      "valid_json": 12,
      "schema_ok": 12,
      "reply_nonempty": 12,
      "rouge_l_mean": 0.5696375519904932,
      "distinct_replies": 12,
      "p50_seconds": 2.415675749987713,
      "p95_seconds": 2.8584955999976955,
      "mean_seconds": 2.4648384999939785,
      "mean_output_tokens": 27.583333333333332
    }
  }
}
```
