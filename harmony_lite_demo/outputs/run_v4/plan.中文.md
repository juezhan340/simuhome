最后修改：2026-12-05 21:44（Asia/Shanghai）

本轮运行前冻结；三个模式共享模型与协议，独立预期不进入提示，均使用不含答案的公共JSON结构约束。

```json
{
  "time": "2026-12-05 21:44",
  "modes": [
    "flat",
    "harmony",
    "harmony_no_memory"
  ],
  "episodes": [
    "D01",
    "D02",
    "D03",
    "D04",
    "D05",
    "D06",
    "S01",
    "S02",
    "S03",
    "S04",
    "C01",
    "C02",
    "M01",
    "M02",
    "M03",
    "M04"
  ],
  "rounds_per_mode": 24,
  "data_sha256": "f1bb1fc42ec8a09b3b2ba99f14113479825aaa2e21bb40f82c8966f45f865849",
  "model_sha256": "9860780f3a1fab1f8f909a1b549ea3e62c22d19ab1a492b3a1026b38c5bd3ec3",
  "source_sha256": {
    "build_data.py": "c8bdf2c6fe15093a1171ad4448d54aa1d30495232f0308c344ad3c888bd89ad1",
    "common.py": "4cbd8423bcf888f10524f441885b17470b42ed814bdf3aa21db37e5b561187ce",
    "make_report.py": "ae955ab82e9e6b1d7a1a8dff5e91ed040439153f6e9cfa4c0939f6b7e6b31c78",
    "pipeline.py": "6162b4f4088cb8fb38613d6224acf898b35bcbd4a455ab139639b27729755727",
    "runtime.py": "c06af103d8328077614eea67f0e39e63b09e2b4562b02085e2471b19fc11c8ae",
    "run_demo.py": "43c0282beeeb2e9abfaf634959146556af31f20b8fac5c4c7a2cf25ec4c9fa17",
    "schemas.py": "974cdbf3f1ae3855e8f02d7de58864d00f46a63e0b91fa692f65f30936a18d6d"
  },
  "temperature": 0,
  "seed": 42,
  "thinking": false,
  "parallel_episodes": 2,
  "semantic_retry": 0,
  "json_grammar": true,
  "grading": "exact commands + all final device fields + memory effects"
}
```
