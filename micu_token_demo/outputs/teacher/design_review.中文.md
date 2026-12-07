最后修改：2026-11-30 17:53（Asia/Shanghai）

# design_review：数据说明


DeepSeek辅助审查实验设计。其意见不能代替真实测试或修改冻结标准。

[完整JSON](design_review.json)

```json
{
  "review": {
    "blocking_issues": [],
    "limitations": [
      "latency_probe 的 generation_ms 来自 generate_batch 的 batch_seconds，而该函数按批计时；此处 batch_size=1，因此单请求成立，但字段名 batch_seconds 与单请求语义混用，若后续改批量会误读。",
      "prefill 测量使用 logits_to_keep=1，与 generate 内部 prefill 的 logits 计算路径不完全一致，prefill_ms 与 generation_ms 中的 prefill 分量不可直接相减。",
      "knowledge_probe 与主评测共用同一批新增 token 嵌入，且探针问法虽新但 token 本身在训练中已见；探针通过不能区分“token 编码了规格”与“模型从上下文推断”，仅作诊断。",
      "swapped 组仅交换同 family 内 token，若 family 内规格数值区间相近，answer_should_change 可能为 False，counterfactual 统计的分母被低估。",
      "trained_masked 组把 spec 替换为固定字符串 '[规格已移除]'，该字符串未在训练中出现，属于分布外输入，其失败不能直接归因于“依赖规格”。",
      "evaluate_group 每批覆盖写同一 group 文件，中断后仅保留最后一批，与注释“原始输出仍可核查”不完全一致。",
      "test 集 128 例、8 规格，按 family 分层的单格样本量小，by_family 准确率波动大，不宜做细粒度比较。",
      "base 组与 trained 组分别加载，tokenizer 新增 token 的 id 分配依赖加载顺序；代码用 assert 校验单 token，但未校验 base 与 trained 的 token id 一致，跨组 input_tokens 可比性依赖该一致性。"
    ],
    "suggested_interpretation": "该实验在已知 8 规格、新指令句式的设定下，用程序独立答案严格评分，完整/压缩/移除/交换四条件对照设计合理，未见答案泄漏或规格隐藏展开；主要结论应限定为“压缩 token 在已知规格上的任务准确率与输入长度权衡”，延迟数据仅支持单请求 prefill 与端到端生成的粗略对比，不应外推为吞吐或未知设备泛化。"
  },
  "meta": {
    "label": "experiment_design_review_v1",
    "seconds": 4.4951,
    "usage": {
      "prompt_tokens": 4865,
      "completion_tokens": 493,
      "total_tokens": 5358,
      "prompt_tokens_details": {
        "cached_tokens": 0
      },
      "prompt_cache_hit_tokens": 0,
      "prompt_cache_miss_tokens": 4865
    },
    "finish_reason": "stop"
  }
}
```
