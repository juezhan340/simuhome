最后修改：2026-11-30 17:53（Asia/Shanghai）

# results_analysis：数据说明


DeepSeek对实际冻结结果的辅助分析，只用于写作核对；所有主指标仍由本地程序独立计算。

[完整JSON](results_analysis.json)

```json
{
  "analysis": {
    "supported_findings": [
      "训练后模型在完整输入与压缩输入上均达到128/128通过，压缩输入平均token数175.09，较完整输入398.34减少56.05%，说明在该8规格静态任务上token压缩可行且无精度损失。",
      "base_full为48/128、base_compressed为2/128，压缩输入在未训练基座上显著退化，但训练后恢复至128/128，表明压缩收益需依赖训练适配。",
      "trained_swapped的passed_original为56/128，但passed_counterfactual为128/128、changed_count与followed_change均为72，说明交换token后模型按交换后答案判断，56/128反映的是对原答案的匹配率，不能解释为退化。",
      "trained_masked为94/128，低于trained_full与trained_compressed的128/128，说明掩码条件带来额外损失。",
      "所有规格token均映射为单token，压缩主要来自规格token合并而非指令文本删减。"
    ],
    "example_explanation": "例题test_light_max_00_1中，客厅阅读灯dev_905的期望为亮度调到10。base_full错误选中书房dev_624并输出value=100；base_compressed选中正确设备但输出当前亮度6，未执行max到10；trained_full、trained_compressed、trained_masked均正确输出dev_905/brightness/10。trained_swapped输出value=100，与其swapped_expected一致，因此该样本在交换后判定为正确，不能把trained_swapped的56/128原答案匹配率说成模型退化。该例支持压缩输入在训练后可达到与完整输入相同的正确性。",
    "limitations": [
      "仅覆盖8个已知静态规格，未验证未知规格泛化。",
      "未进行真实HA执行，结论限于JSON动作生成层面。",
      "延迟指标尚未完成，不能给出压缩对推理延迟的收益结论。",
      "trained_swapped的56/128仅表示对原答案的匹配，交换后正确性为128/128，二者不可混用。",
      "压缩收益来自训练适配后的输入token减少，不能等同于训练收益；训练收益体现为完整与压缩输入均达128/128。"
    ],
    "unsupported_claims_to_avoid": [
      "不得声称模型可泛化到未知规格或真实设备环境。",
      "不得声称压缩降低了推理延迟或端到端时延。",
      "不得将trained_swapped的56/128解释为交换后性能退化。",
      "不得将base_compressed的2/128外推为训练后压缩输入仍会退化。",
      "不得声称压缩收益独立于训练，或训练收益等同于token压缩收益。"
    ]
  },
  "meta": {
    "label": "results_analysis_v1",
    "seconds": 4.5473,
    "usage": {
      "prompt_tokens": 929,
      "completion_tokens": 582,
      "total_tokens": 1511,
      "prompt_tokens_details": {
        "cached_tokens": 0
      },
      "prompt_cache_hit_tokens": 0,
      "prompt_cache_miss_tokens": 929
    },
    "finish_reason": "stop"
  }
}
```
