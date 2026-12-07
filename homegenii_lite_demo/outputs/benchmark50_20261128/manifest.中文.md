# manifest：运行数据说明

最后修改：2026-11-28 18:34（Asia/Shanghai）

在解题之前冻结的数据集与哈希；后续不得按生成结果修改题目或判据。

```json
{
  "time": "2026-11-28 18:34",
  "model": "deepseek-flash",
  "thinking": "disabled",
  "references": 50,
  "questions": 50,
  "family_counts": {
    "threshold": 5,
    "schedule": 5,
    "mode_group": 5,
    "mode_branch": 5,
    "duration": 5,
    "cooldown": 5,
    "sequence": 5,
    "double_event": 5,
    "aggregate": 5,
    "power": 5
  },
  "hashes": {
    "reference_library.json": "c786f097e399476b9af7f93ee95cda39862de4b601d274afd2f11160be14f1d7",
    "questions.json": "2812a215465bcbb798607454eac8983a98b2ac87a990267c3f0ec2c20a656847",
    "worlds.json": "07fc021fa400c112e7f41ed39369345d3a1d41072e8c1a97c75269fc41d921e0"
  },
  "code_hashes": {
    "benchmark_contracts.py": "fe89a7dee80b544f8f18cabb6e4c885389bd0c36196f50e76dc0f0d67faeae14",
    "runtime.py": "dddfc28464cc6f95dca8161bcaac56aecf8dddefa9b7bd4984467a15b0b963f1",
    "core.py": "a188cbf02a16e2786d4612982effca2f129d83dd431c3981816652be6f578175"
  },
  "construction_method": "框架预先定义任务规格与分离参数；DeepSeek独立生成参考源码及完整中文提问。独立状态机按规格构造判据。",
  "construction_revision": "构建期间移除非通知任务的无关通知元数据，并补齐None身份比较；历史失败API返回保留，正式评测尚未开始。",
  "leakage_control": "参考与题目分开发请求，实体ID和参数不同；解题请求不含contract、requirements、tests、期望动作或参考答案。",
  "scope": "合成受控模拟评测；非独立真实用户数据，也非50题真实HA部署。"
}
```
