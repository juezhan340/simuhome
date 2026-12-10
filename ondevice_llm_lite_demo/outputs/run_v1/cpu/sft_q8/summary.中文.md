最后修改：2026-12-09 22:56（Asia/Shanghai）

# summary

固定模型在纯CPU上的题型分组结果；合成变体有关联，all只供运行汇总。RSS另见server_evidence。

```json
{
  "group": "sft_q8",
  "threads": 4,
  "model_sha256": "35f6522d1d7d586c1526b1d639812fdd7f3960401842eeea11401d10b9fde3c8",
  "model_bytes": 639446752,
  "data_sha256": "2825bba908091dd970ea9a70a0763ac12e68c748e04a5c5913267dfd6421a1c4",
  "metrics": {
    "all": {
      "n": 189,
      "action_correct": 149,
      "valid_json": 189,
      "schema_ok": 189,
      "reply_nonempty": 189,
      "rouge_l_mean": 0.35480407496722793,
      "distinct_replies": 107,
      "p50_seconds": 1.2899129999859724,
      "p95_seconds": 1.5531651000201236,
      "mean_seconds": 1.3063026216945477,
      "mean_output_tokens": 26.82010582010582
    },
    "synthetic": {
      "n": 128,
      "action_correct": 107,
      "valid_json": 128,
      "schema_ok": 128,
      "reply_nonempty": 128,
      "rouge_l_mean": 0.3637862462722176,
      "distinct_replies": 81,
      "p50_seconds": 1.2499752000003355,
      "p95_seconds": 1.523821799986763,
      "mean_seconds": 1.2745718859398494,
      "mean_output_tokens": 27.1640625
    },
    "noisy": {
      "n": 32,
      "action_correct": 21,
      "valid_json": 32,
      "schema_ok": 32,
      "reply_nonempty": 32,
      "rouge_l_mean": 0.3414864649239649,
      "distinct_replies": 21,
      "p50_seconds": 1.300154799988377,
      "p95_seconds": 1.5531651000201236,
      "mean_seconds": 1.3222280843747285,
      "mean_output_tokens": 26.28125
    },
    "paraphrase": {
      "n": 29,
      "action_correct": 21,
      "valid_json": 29,
      "schema_ok": 29,
      "reply_nonempty": 29,
      "rouge_l_mean": 0.32985392304811545,
      "distinct_replies": 26,
      "p50_seconds": 1.4015170999919064,
      "p95_seconds": 1.6447558000218123,
      "mean_seconds": 1.428782599999224,
      "mean_output_tokens": 25.896551724137932
    }
  }
}
```
