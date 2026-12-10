最后修改：2026-12-09 22:56（Asia/Shanghai）

# summary

固定模型在纯CPU上的题型分组结果；合成变体有关联，all只供运行汇总。RSS另见server_evidence。

```json
{
  "group": "base_f16",
  "threads": 4,
  "model_sha256": "1a8b20a0f3462eee98f43f06ee0e7506009d47089a0af4312c5742f7d0adc2b6",
  "model_bytes": 1198182112,
  "data_sha256": "2825bba908091dd970ea9a70a0763ac12e68c748e04a5c5913267dfd6421a1c4",
  "metrics": {
    "all": {
      "n": 189,
      "action_correct": 0,
      "valid_json": 185,
      "schema_ok": 185,
      "reply_nonempty": 185,
      "rouge_l_mean": 0.11671480471667214,
      "distinct_replies": 104,
      "p50_seconds": 2.0302732000127435,
      "p95_seconds": 4.10127330000978,
      "mean_seconds": 2.2540871544966534,
      "mean_output_tokens": 30.264550264550266
    },
    "synthetic": {
      "n": 128,
      "action_correct": 0,
      "valid_json": 124,
      "schema_ok": 124,
      "reply_nonempty": 124,
      "rouge_l_mean": 0.1059840894399718,
      "distinct_replies": 69,
      "p50_seconds": 2.013048250009888,
      "p95_seconds": 4.3736923999967985,
      "mean_seconds": 2.301029722655585,
      "mean_output_tokens": 30.2578125
    },
    "noisy": {
      "n": 32,
      "action_correct": 0,
      "valid_json": 32,
      "schema_ok": 32,
      "reply_nonempty": 32,
      "rouge_l_mean": 0.10014724858474858,
      "distinct_replies": 21,
      "p50_seconds": 2.123705650010379,
      "p95_seconds": 4.10127330000978,
      "mean_seconds": 2.271793053127112,
      "mean_output_tokens": 30.09375
    },
    "paraphrase": {
      "n": 29,
      "action_correct": 0,
      "valid_json": 29,
      "schema_ok": 29,
      "reply_nonempty": 29,
      "rouge_l_mean": 0.18235940304905823,
      "distinct_replies": 22,
      "p50_seconds": 1.938900500012096,
      "p95_seconds": 2.4834637999883853,
      "mean_seconds": 2.027354827582242,
      "mean_output_tokens": 30.482758620689655
    }
  }
}
```
