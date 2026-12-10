最后修改：2026-12-09 22:56（Asia/Shanghai）

# summary

同一训练题与测试题上的简版SVC基线；不同于原文分类划分与单项准确率。

```json
{
  "metrics": {
    "all": {
      "n": 189,
      "action_correct": 132,
      "valid_json": 189,
      "schema_ok": 189,
      "reply_nonempty": 189,
      "rouge_l_mean": 0.0,
      "distinct_replies": 1,
      "p50_seconds": 0.0011932999768760055,
      "p95_seconds": 0.0023876999912317842,
      "mean_seconds": 0.0013630666670564405,
      "mean_output_tokens": 0.0
    },
    "synthetic": {
      "n": 128,
      "action_correct": 94,
      "valid_json": 128,
      "schema_ok": 128,
      "reply_nonempty": 128,
      "rouge_l_mean": 0.0,
      "distinct_replies": 1,
      "p50_seconds": 0.001193699994473718,
      "p95_seconds": 0.0023876999912317842,
      "mean_seconds": 0.0013648242199906235,
      "mean_output_tokens": 0.0
    },
    "noisy": {
      "n": 32,
      "action_correct": 23,
      "valid_json": 32,
      "schema_ok": 32,
      "reply_nonempty": 32,
      "rouge_l_mean": 0.0,
      "distinct_replies": 1,
      "p50_seconds": 0.0012454499810701236,
      "p95_seconds": 0.002903799992054701,
      "mean_seconds": 0.0014382812478288542,
      "mean_output_tokens": 0.0
    },
    "paraphrase": {
      "n": 29,
      "action_correct": 15,
      "valid_json": 29,
      "schema_ok": 29,
      "reply_nonempty": 29,
      "rouge_l_mean": 0.0,
      "distinct_replies": 1,
      "p50_seconds": 0.0010977000056300312,
      "p95_seconds": 0.0021687999833375216,
      "mean_seconds": 0.0012723137925635896,
      "mean_output_tokens": 0.0
    }
  },
  "fit_seconds": 1.745149099995615
}
```
