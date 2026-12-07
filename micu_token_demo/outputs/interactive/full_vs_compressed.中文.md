最后修改：2026-11-30 17:53（Asia/Shanghai）

# full_vs_compressed：数据说明


单题真实生成演示。自定义command不沿用例题标准答案，不把JSON可解析当作满足用户需求。首轮包含模型预热，不用于正式延迟统计。

[完整JSON](full_vs_compressed.json)

```json
{
  "case_id": "test_light_max_00_1",
  "command": "客厅的阅读灯，亮度调到最高",
  "custom_command": false,
  "records": [
    {
      "mode": "full",
      "messages": [
        {
          "role": "system",
          "content": "你是设备控制解析器。根据需求和设备规格选择一个设备、动作和参数。只输出JSON，字段严格为device、action、value；value为数字或布尔值。最大、最小和中间值必须遵守该设备规格，中间值取上下限平均后向下取整。不重复：同一个结论只说一次。不输出解释、总结或emoji。"
        },
        {
          "role": "user",
          "content": "需求：客厅的阅读灯，亮度调到最高\n设备：[{\"id\":\"dev_624\",\"room\":\"书房\",\"name\":\"阅读灯\",\"state\":{\"power\":true,\"brightness\":1},\"spec\":\"阅读灯亮度动作英文名为brightness，支持亮度调节范围下限1、上限100，数值为整数。设备具备power布尔开关，用于控制通断。亮度设定须落在1至100区间内，超出范围不生效。关闭电源不妨碍更新目标值。规格仅描述固定能力，不涉及型号、房间或当前状态。\\n唯一允许的动作及约束：{\\\"power\\\":\\\"boolean\\\",\\\"brightness\\\":{\\\"type\\\":\\\"integer\\\",\\\"min\\\":1,\\\"max\\\":100}}\"},{\"id\":\"dev_905\",\"room\":\"客厅\",\"name\":\"阅读灯\",\"state\":{\"power\":false,\"brightness\":6},\"spec\":\"阅读灯亮度动作英文名为brightness，另设精细亮度区间下限1、上限10，数值为整数。设备具备power布尔开关，用于控制通断。精细亮度设定须落在1至10区间内，超出范围不生效。关闭电源不妨碍更新目标值。规格仅描述固定能力，不涉及型号、房间或当前状态。\\n唯一允许的动作及约束：{\\\"power\\\":\\\"boolean\\\",\\\"brightness\\\":{\\\"type\\\":\\\"integer\\\",\\\"min\\\":1,\\\"max\\\":10}}\"}]"
        }
      ],
      "generation": {
        "text": "{\"device\":\"dev_905\",\"action\":\"brightness\",\"value\":10}",
        "input_tokens": 382,
        "output_tokens": 19,
        "hit_length_cap": false,
        "resolved_do_sample": false,
        "batch_seconds": 5.469096500019077,
        "batch_size": 1
      },
      "expected": {
        "device": "dev_905",
        "action": "brightness",
        "value": 10
      },
      "evaluation": {
        "passed": true,
        "valid_json": true,
        "valid_fields": true,
        "parsed": {
          "device": "dev_905",
          "action": "brightness",
          "value": 10
        },
        "reason": "完全匹配"
      }
    },
    {
      "mode": "compressed",
      "messages": [
        {
          "role": "system",
          "content": "你是设备控制解析器。根据需求和设备规格选择一个设备、动作和参数。只输出JSON，字段严格为device、action、value；value为数字或布尔值。最大、最小和中间值必须遵守该设备规格，中间值取上下限平均后向下取整。不重复：同一个结论只说一次。不输出解释、总结或emoji。"
        },
        {
          "role": "user",
          "content": "需求：客厅的阅读灯，亮度调到最高\n设备：[{\"id\":\"dev_624\",\"room\":\"书房\",\"name\":\"阅读灯\",\"state\":{\"power\":true,\"brightness\":1},\"spec\":\"<spec_token_1>\"},{\"id\":\"dev_905\",\"room\":\"客厅\",\"name\":\"阅读灯\",\"state\":{\"power\":false,\"brightness\":6},\"spec\":\"<spec_token_7>\"}]"
        }
      ],
      "generation": {
        "text": "{\"device\":\"dev_905\",\"action\":\"brightness\",\"value\":10}",
        "input_tokens": 175,
        "output_tokens": 19,
        "hit_length_cap": false,
        "resolved_do_sample": false,
        "batch_seconds": 4.172078899980988,
        "batch_size": 1
      },
      "expected": {
        "device": "dev_905",
        "action": "brightness",
        "value": 10
      },
      "evaluation": {
        "passed": true,
        "valid_json": true,
        "valid_fields": true,
        "parsed": {
          "device": "dev_905",
          "action": "brightness",
          "value": 10
        },
        "reason": "完全匹配"
      }
    }
  ]
}
```
