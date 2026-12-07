# dataset_review：运行数据说明

最后修改：2026-11-28 18:35（Asia/Shanghai）

正式解题前的数据完整性与人工核对记录

```json
{
  "time": "2026-11-28T18:35:34.744805+08:00",
  "questions_reviewed": 50,
  "unique_questions": 50,
  "reference_count": 50,
  "test_scenarios": 271,
  "review": "逐题核对现有中文提问与规格的触发、数值、取消、顺序、消费及无关设备约束；未发现需要改写行为要求的题目。",
  "limitations": [
    "问题较明确，部分直接包含实体ID与标签，不代表自然用户模糊表达。",
    "同模型合成与解题、同任务族参数化分离。",
    "严格动作轨迹评分，要求调用次数及时间符合任务规格。"
  ],
  "frozen_hashes_verified": true
}
```
