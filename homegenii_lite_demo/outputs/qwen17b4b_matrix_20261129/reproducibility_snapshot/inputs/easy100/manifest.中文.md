# manifest：运行数据说明

最后修改：2026-11-29 01:36（Asia/Shanghai）

新数据和判据冻结清单，三组实验前后均核对哈希。

```json
{
  "time": "2026-11-29 01:36",
  "version": "easy_moderate_v2",
  "references": 50,
  "questions": 100,
  "scenarios": 420,
  "families": {
    "numeric_above": "上穿阈值与状态门控",
    "numeric_below": "下穿阈值与状态门控",
    "state_action": "单个状态事件控制",
    "state_gate": "状态事件加一个条件",
    "time_single": "定时单设备控制",
    "time_pair": "定时两个设备控制",
    "mode_group": "模式切换控制一个分组",
    "mode_branch": "模式切换加读数分支",
    "interval_weather": "定期检查天气控制",
    "time_mean": "定时计算两个读数平均值"
  },
  "question_semantic_reviews": 100,
  "reference_execution_checks": 50,
  "construction_model": "deepseek-flash",
  "difficulty": "每题一个触发器、最多一个附加条件或一次两数平均、最多两个受控设备；无持续计时/冷却/事件配对/优先级",
  "hashes": {
    "reference_library.json": "6519ab08f641b71152560721bb85b30624c3fb5d16fac6706434c5e123e2ff59",
    "questions.json": "90ede31642dace1fb231a5c0602afcbd7faedfc5f76af768c81d6227a828ff94",
    "worlds.json": "b95094570d6b7fb1de3e42ab7e5710e79d953a7f20f8bca79f3c31c77b65e3b6",
    "prompts.json": "0658eb8bb6ca2637b105a1f7beba79c2f13a518b68a1e7daa3b15d63ea7c29b5",
    "retrievals.json": "b939a3e225d1c6f66015827664f81809416dcf3b3db3bb5ea1fd81b013345984"
  },
  "code_hashes": {
    "benchmark_easy100.py": "4badea99c1f183d04c0577953caa24fe1ba7e91cec01bd2a0c7aa5308ef94508",
    "runtime.py": "dddfc28464cc6f95dca8161bcaac56aecf8dddefa9b7bd4984467a15b0b963f1",
    "core.py": "a188cbf02a16e2786d4612982effca2f129d83dd431c3981816652be6f578175"
  },
  "scope": "同一DeepSeek合成并审阅，非独立真实用户数据；保留RAG固定宿主流程，模拟后端执行，不部署HA。"
}
```
