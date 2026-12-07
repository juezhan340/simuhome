# 扩充25条后的覆盖、回归与原生执行证据

最后修改：2026-11-27 23:19（Asia/Shanghai）

同名JSON保存本次扩充25条后的覆盖、回归与原生执行证据。模型凭据不会写入此文件；fixture与真实LLM结果按provider区分。

```json
{
  "time": "2026-11-27 23:19",
  "library_size": 25,
  "taxonomy_counts": {
    "safety": 6,
    "efficiency": 7,
    "health": 6,
    "personalization": 6
  },
  "pattern_count": 5,
  "rules_per_pattern": 5,
  "fixture_cases_passed": 25,
  "pytest_passed": 64,
  "pytest_seconds": 3.98,
  "actual_retrieval": {
    "library_size": 25,
    "cluster_count": 4,
    "selected_clusters": [
      1,
      0,
      3
    ],
    "probabilities": {
      "0": 0.30135,
      "1": 0.43086,
      "2": 0.09435,
      "3": 0.17345
    },
    "rules": [
      {
        "id": "air",
        "cluster": 1,
        "score": 0.12665
      },
      {
        "id": "poll",
        "cluster": 1,
        "score": 0.07702
      }
    ]
  },
  "native_event_runs_passed": 4,
  "native_clock_passed": true,
  "scope": "25条是参考库和模拟器验收数量；当前实际HA原生部署仅一个完整夜间任务。"
}
```
