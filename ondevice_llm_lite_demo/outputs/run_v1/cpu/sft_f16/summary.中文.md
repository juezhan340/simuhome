最后修改：2026-12-09 22:56（Asia/Shanghai）

# summary

固定模型在纯CPU上的题型分组结果；合成变体有关联，all只供运行汇总。RSS另见server_evidence。

```json
{
  "group": "sft_f16",
  "threads": 4,
  "model_sha256": "ccb1922dfe1156ba53aa1696516ef5f0a52f9793a87922c9522f9d5a1406d867",
  "model_bytes": 1198182112,
  "data_sha256": "2825bba908091dd970ea9a70a0763ac12e68c748e04a5c5913267dfd6421a1c4",
  "metrics": {
    "all": {
      "n": 189,
      "action_correct": 149,
      "valid_json": 189,
      "schema_ok": 189,
      "reply_nonempty": 189,
      "rouge_l_mean": 0.34311610999195263,
      "distinct_replies": 103,
      "p50_seconds": 1.7549983999924734,
      "p95_seconds": 2.1614427999884356,
      "mean_seconds": 1.8072261290996465,
      "mean_output_tokens": 26.788359788359788
    },
    "synthetic": {
      "n": 128,
      "action_correct": 107,
      "valid_json": 128,
      "schema_ok": 128,
      "reply_nonempty": 128,
      "rouge_l_mean": 0.3517573950350064,
      "distinct_replies": 78,
      "p50_seconds": 1.776538949998212,
      "p95_seconds": 2.1620590000238735,
      "mean_seconds": 1.8316843437489752,
      "mean_output_tokens": 27.0859375
    },
    "noisy": {
      "n": 32,
      "action_correct": 21,
      "valid_json": 32,
      "schema_ok": 32,
      "reply_nonempty": 32,
      "rouge_l_mean": 0.3193950147075147,
      "distinct_replies": 21,
      "p50_seconds": 1.7765832000004593,
      "p95_seconds": 2.1542099000071175,
      "mean_seconds": 1.7881930218745765,
      "mean_output_tokens": 26.28125
    },
    "paraphrase": {
      "n": 29,
      "action_correct": 21,
      "valid_json": 29,
      "schema_ok": 29,
      "reply_nonempty": 29,
      "rouge_l_mean": 0.3311502673571639,
      "distinct_replies": 27,
      "p50_seconds": 1.7058933000080287,
      "p95_seconds": 1.9059777999937069,
      "mean_seconds": 1.7202746793095842,
      "mean_output_tokens": 26.03448275862069
    }
  }
}
```
