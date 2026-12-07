最后修改：2026-11-30 17:53（Asia/Shanghai）

# results_analysis_v1：数据说明


真实API请求与响应；没有Authorization、密钥或隐藏标准答案反馈。耗时为实际HTTP请求墙钟时间。

[完整JSON](results_analysis_v1.json)

```json
{
  "backend": "deepseek",
  "label": "results_analysis_v1",
  "request": {
    "model": "deepseek-flash",
    "messages": [
      {
        "role": "system",
        "content": "不重复：同一个结论只说一次。不向用户反复汇报步骤，不输出emoji或无关总结。\n你是实验分析助手。只输出JSON，不重复同一结论，不输出emoji或空泛总结。围绕给出的例题解释token压缩是否可行，分清训练收益和压缩收益。交换token后要按交换后答案判断，不能把对原答案56/128说成退化。不能从未知规格外推泛化；延迟尚未完成，不能编造。返回{\"supported_findings\":[],\"example_explanation\":\"...\",\"limitations\":[],\"unsupported_claims_to_avoid\":[]}。"
      },
      {
        "role": "user",
        "content": "{\"protocol\":\"8个已知静态规格，924训练题，64验证题，128测试题，指令句式精确去重。LoRA+新增token，映射→问答→完整与压缩混合任务训练。一个训练后模型比较完整与压缩输入。未做未知规格泛化或真实HA执行。\",\"groups\":{\"base_full\":{\"passed_original\":48,\"total\":128,\"valid_json\":128},\"base_compressed\":{\"passed_original\":2,\"total\":128,\"valid_json\":121},\"trained_full\":{\"passed_original\":128,\"total\":128,\"valid_json\":128},\"trained_compressed\":{\"passed_original\":128,\"total\":128,\"valid_json\":128},\"trained_masked\":{\"passed_original\":94,\"total\":128,\"valid_json\":128},\"trained_swapped\":{\"passed_original\":56,\"total\":128,\"valid_json\":128,\"passed_counterfactual\":128,\"changed_count\":72,\"followed_change\":72}},\"input_token_counts\":{\"full_mean\":398.3359375,\"compressed_mean\":175.0859375,\"input_reduction\":0.56045658697315,\"all_spec_tokens_single_token\":true},\"example\":{\"id\":\"test_light_max_00_1\",\"family\":\"light\",\"command\":\"客厅的阅读灯，亮度调到最高\",\"phrase_template\":\"{room}的阅读灯，亮度调到最高\",\"target_room\":\"客厅\",\"intent\":\"max\",\"devices\":[{\"id\":\"dev_624\",\"room\":\"书房\",\"name\":\"阅读灯\",\"state\":{\"power\":true,\"brightness\":1},\"spec_id\":\"light_0\"},{\"id\":\"dev_905\",\"room\":\"客厅\",\"name\":\"阅读灯\",\"state\":{\"power\":false,\"brightness\":6},\"spec_id\":\"light_1\"}],\"expected\":{\"device\":\"dev_905\",\"action\":\"brightness\",\"value\":10}},\"outputs\":[{\"group\":\"base_full\",\"expected_original\":{\"device\":\"dev_905\",\"action\":\"brightness\",\"value\":10},\"output\":\"{\\\"device\\\":\\\"dev_624\\\",\\\"action\\\":\\\"brightness\\\",\\\"value\\\":100}\",\"swapped_expected\":null},{\"group\":\"base_compressed\",\"expected_original\":{\"device\":\"dev_905\",\"action\":\"brightness\",\"value\":10},\"output\":\"{\\\"device\\\": \\\"dev_905\\\", \\\"action\\\": \\\"brightness\\\", \\\"value\\\": 6}\",\"swapped_expected\":null},{\"group\":\"trained_full\",\"expected_original\":{\"device\":\"dev_905\",\"action\":\"brightness\",\"value\":10},\"output\":\"{\\\"device\\\":\\\"dev_905\\\",\\\"action\\\":\\\"brightness\\\",\\\"value\\\":10}\",\"swapped_expected\":null},{\"group\":\"trained_compressed\",\"expected_original\":{\"device\":\"dev_905\",\"action\":\"brightness\",\"value\":10},\"output\":\"{\\\"device\\\":\\\"dev_905\\\",\\\"action\\\":\\\"brightness\\\",\\\"value\\\":10}\",\"swapped_expected\":null},{\"group\":\"trained_masked\",\"expected_original\":{\"device\":\"dev_905\",\"action\":\"brightness\",\"value\":10},\"output\":\"{\\\"device\\\":\\\"dev_905\\\",\\\"action\\\":\\\"brightness\\\",\\\"value\\\":10}\",\"swapped_expected\":null},{\"group\":\"trained_swapped\",\"expected_original\":{\"device\":\"dev_905\",\"action\":\"brightness\",\"value\":10},\"output\":\"{\\\"device\\\":\\\"dev_905\\\",\\\"action\\\":\\\"brightness\\\",\\\"value\\\":100}\",\"swapped_expected\":{\"device\":\"dev_905\",\"action\":\"brightness\",\"value\":100}}]}"
      }
    ],
    "temperature": 0,
    "max_tokens": 1800,
    "stream": false,
    "response_format": {
      "type": "json_object"
    },
    "thinking": {
      "type": "disabled"
    }
  },
  "time": "2026-11-30 17:49",
  "http_status": 200,
  "response": {
    "id": "6a57f89e-28df-4284-b5b0-81d3666a6833",
    "object": "chat.completion",
    "created": 1796032173,
    "model": "deepseek-flash",
    "choices": [
      {
        "index": 0,
        "message": {
          "role": "assistant",
          "content": "{\"supported_findings\":[\"训练后模型在完整输入与压缩输入上均达到128/128通过，压缩输入平均token数175.09，较完整输入398.34减少56.05%，说明在该8规格静态任务上token压缩可行且无精度损失。\",\"base_full为48/128、base_compressed为2/128，压缩输入在未训练基座上显著退化，但训练后恢复至128/128，表明压缩收益需依赖训练适配。\",\"trained_swapped的passed_original为56/128，但passed_counterfactual为128/128、changed_count与followed_change均为72，说明交换token后模型按交换后答案判断，56/128反映的是对原答案的匹配率，不能解释为退化。\",\"trained_masked为94/128，低于trained_full与trained_compressed的128/128，说明掩码条件带来额外损失。\",\"所有规格token均映射为单token，压缩主要来自规格token合并而非指令文本删减。\"],\"example_explanation\":\"例题test_light_max_00_1中，客厅阅读灯dev_905的期望为亮度调到10。base_full错误选中书房dev_624并输出value=100；base_compressed选中正确设备但输出当前亮度6，未执行max到10；trained_full、trained_compressed、trained_masked均正确输出dev_905/brightness/10。trained_swapped输出value=100，与其swapped_expected一致，因此该样本在交换后判定为正确，不能把trained_swapped的56/128原答案匹配率说成模型退化。该例支持压缩输入在训练后可达到与完整输入相同的正确性。\",\"limitations\":[\"仅覆盖8个已知静态规格，未验证未知规格泛化。\",\"未进行真实HA执行，结论限于JSON动作生成层面。\",\"延迟指标尚未完成，不能给出压缩对推理延迟的收益结论。\",\"trained_swapped的56/128仅表示对原答案的匹配，交换后正确性为128/128，二者不可混用。\",\"压缩收益来自训练适配后的输入token减少，不能等同于训练收益；训练收益体现为完整与压缩输入均达128/128。\"],\"unsupported_claims_to_avoid\":[\"不得声称模型可泛化到未知规格或真实设备环境。\",\"不得声称压缩降低了推理延迟或端到端时延。\",\"不得将trained_swapped的56/128解释为交换后性能退化。\",\"不得将base_compressed的2/128外推为训练后压缩输入仍会退化。\",\"不得声称压缩收益独立于训练，或训练收益等同于token压缩收益。\"]}"
        },
        "logprobs": null,
        "finish_reason": "stop"
      }
    ],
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
    "system_fingerprint": "bc19ba97cbe016479903222bb1578db6"
  },
  "seconds": 4.5473
}
```
