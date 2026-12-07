# experiment_review：运行数据说明

最后修改：2026-11-28 18:41（Asia/Shanghai）

实验结果解释、三题人工复核、调用统计与范围

```json
{
  "primary_metric": "预先冻结271场景的严格任务通过率；一题全部场景通过才算正确。",
  "score": {
    "first": 47,
    "total": 50,
    "accuracy": 0.94,
    "after_static_repair": 47
  },
  "failures": [
    {
      "id": "Q011",
      "kind": "extra_action",
      "description": "设备状态达到目标，但新增未要求的notify.demo，严格动作轨迹不符。"
    },
    {
      "id": "Q014",
      "kind": "extra_action",
      "description": "设备状态达到目标，但新增未要求的notify.demo，严格动作轨迹不符。"
    },
    {
      "id": "Q031",
      "kind": "missing_event_state",
      "description": "只监听运动，没有监听和记录到家事件；读取未写入的presence_on_time，合法顺序不提醒。"
    }
  ],
  "construction_api_attempts": 159,
  "construction_usage": {
    "prompt_tokens": 231612,
    "completion_tokens": 36930,
    "total_tokens": 268542
  },
  "evaluation_api_attempts": 50,
  "evaluation_usage": {
    "prompt_tokens": 101092,
    "completion_tokens": 11038,
    "total_tokens": 112130
  },
  "additional_review": {
    "cases": 35,
    "combined_passed": 47,
    "new_failures": [],
    "posthoc": true
  },
  "no_answer_rewrite": true,
  "all_50_in_denominator": true,
  "query_style": "10个任务族各5个变体，规格明确；24题含实体ID，部分含标签和API名。",
  "limitations": [
    "同一模型参与构建和解题，属于合成受控先导实验。",
    "同任务族内参数与实体分离，不等于真实家庭泛化。",
    "没有无RAG基线，不可据此量化RAG贡献。",
    "没有开启thinking对照或端侧模型评测。",
    "全部为模拟器执行，不等于50题HA原生部署。"
  ],
  "latency_scope": "从API请求前到静态/执行验收完成；检索和压缩在计时前，不含真实设备动作。"
}
```
