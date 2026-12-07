最后修改：2026-12-05 21:39（Asia/Shanghai）

正式运行前冻结；三个模式共享模型与协议，独立预期不进入提示，未使用语法约束解码。

```json
{
  "time": "2026-12-05 21:39",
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
    "common.py": "b2640429c9a138d35ae79ced013429d4a36187b7f05f2f1d40ebb98a17ce9312",
    "pipeline.py": "90fafb423bd61369c547c58a8f858018758ac6342983c273d5ebf87ab2d8a3d4",
    "runtime.py": "c06af103d8328077614eea67f0e39e63b09e2b4562b02085e2471b19fc11c8ae",
    "run_demo.py": "f41b310fc2d3e30458e2bf1dddbb4aff954c83a125df11be54413484a6ca7878"
  },
  "temperature": 0,
  "seed": 42,
  "thinking": false,
  "parallel_episodes": 2,
  "semantic_retry": 0,
  "json_grammar": false,
  "grading": "exact commands + all final device fields + memory effects"
}
```
