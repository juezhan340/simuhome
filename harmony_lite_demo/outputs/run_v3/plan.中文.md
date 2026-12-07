最后修改：2026-12-05 21:40（Asia/Shanghai）

第三轮运行前冻结；三个模式共享模型与协议，独立预期不进入提示，均使用不含答案的公共JSON结构约束。

```json
{
  "time": "2026-12-05 21:40",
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
    "pipeline.py": "10887bfd746a4dc413926c7bdf38658fe4b5176e399fd46cd74c05e132c943b6",
    "runtime.py": "c06af103d8328077614eea67f0e39e63b09e2b4562b02085e2471b19fc11c8ae",
    "run_demo.py": "f57f0df244fe2a50d35cbf8bfdee6b0289ef1643291f2aaae29d8af9fcb1ad97",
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
