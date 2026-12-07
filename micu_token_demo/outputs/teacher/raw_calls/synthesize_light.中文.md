最后修改：2026-11-30 17:53（Asia/Shanghai）

# synthesize_light：数据说明


真实API请求与响应；没有Authorization、密钥或隐藏标准答案反馈。耗时为实际HTTP请求墙钟时间。

[完整JSON](synthesize_light.json)

```json
{
  "backend": "deepseek",
  "label": "synthesize_light",
  "request": {
    "model": "deepseek-flash",
    "messages": [
      {
        "role": "system",
        "content": "不重复：同一个结论只说一次。不向用户反复汇报步骤，不输出emoji或无关总结。\n你是智能家居训练数据助手。只返回JSON。不重复：同一个结论只说一次。不汇报步骤、不输出emoji、不要附加总结。每条指令必须语义明确。"
      },
      {
        "role": "user",
        "content": "{\"task\":\"为固定设备能力生成中文规格说明和多样指令，严格遵守给定动作及范围，不发明能力。\",\"family\":{\"family\":\"light\",\"name\":\"阅读灯\",\"action\":\"brightness\",\"ranges\":[[1,100],[1,10]],\"label\":\"亮度\"},\"description_requirements\":\"为两个ranges分别生成100到160字中文说明，含动作英文名、精确数值上下限、power布尔开关；不要写型号、房间、当前状态。\",\"phrase_requirements\":\"每条含原样占位符{room}和设备名称。min为调到最低、max最高、mid上下限中间值、off关闭。min/max/mid不要写具体数值、百分比或单位换算，不要用相对增减。不同split必须用不同句式。\",\"sizes_per_intent\":{\"train\":10,\"validation\":2,\"test\":4},\"output_schema\":{\"descriptions\":[\"第一个范围规格说明\",\"第二个范围规格说明\"],\"phrases\":{\"train\":{\"min\":[\"...\"],\"max\":[\"...\"],\"mid\":[\"...\"],\"off\":[\"...\"]},\"validation\":{\"min\":[\"...\"],\"max\":[\"...\"],\"mid\":[\"...\"],\"off\":[\"...\"]},\"test\":{\"min\":[\"...\"],\"max\":[\"...\"],\"mid\":[\"...\"],\"off\":[\"...\"]}}}}"
      }
    ],
    "temperature": 0,
    "max_tokens": 5500,
    "stream": false,
    "response_format": {
      "type": "json_object"
    },
    "thinking": {
      "type": "disabled"
    }
  },
  "time": "2026-11-30 17:02",
  "http_status": 200,
  "response": {
    "id": "048bab07-54e6-4c32-ae9e-3522029303c7",
    "object": "chat.completion",
    "created": 1796029368,
    "model": "deepseek-flash",
    "choices": [
      {
        "index": 0,
        "message": {
          "role": "assistant",
          "content": "{\"descriptions\":[\"该阅读灯亮度动作英文名为brightness，支持亮度调节范围下限1、上限100，数值为整数。设备具备power布尔开关，用于控制通断。亮度设定须落在1至100区间内，超出范围不生效。power为true时允许调节亮度，power为false时亮度调节不执行。规格仅描述固定能力，不涉及型号、房间或当前状态。\",\"该阅读灯亮度动作英文名为brightness，另设精细亮度区间下限1、上限10，数值为整数。设备具备power布尔开关，用于控制通断。精细亮度设定须落在1至10区间内，超出范围不生效。power为true时允许调节亮度，power为false时亮度调节不执行。规格仅描述固定能力，不涉及型号、房间或当前状态。\"],\"phrases\":{\"train\":{\"min\":[\"把{room}的阅读灯亮度调到最低\",\"将{room}阅读灯亮度调至最低档\",\"{room}的阅读灯，亮度请设为最低\",\"帮我把{room}阅读灯亮度降到最低\",\"{room}阅读灯亮度调整到最低水平\",\"请让{room}的阅读灯亮度处于最低\",\"{room}阅读灯，亮度设定为最低值\",\"把{room}阅读灯的亮度直接调到最低\",\"{room}的阅读灯亮度请调至最低\",\"将{room}阅读灯亮度设为最低档位\"],\"max\":[\"把{room}的阅读灯亮度调到最高\",\"将{room}阅读灯亮度调至最高档\",\"{room}的阅读灯，亮度请设为最高\",\"帮我把{room}阅读灯亮度升到最高\",\"{room}阅读灯亮度调整到最高水平\",\"请让{room}的阅读灯亮度处于最高\",\"{room}阅读灯，亮度设定为最高值\",\"把{room}阅读灯的亮度直接调到最高\",\"{room}的阅读灯亮度请调至最高\",\"将{room}阅读灯亮度设为最高档位\"],\"mid\":[\"把{room}的阅读灯亮度调到上下限中间值\",\"将{room}阅读灯亮度调至上下限中间值\",\"{room}的阅读灯，亮度请设为上下限中间值\",\"帮我把{room}阅读灯亮度调到上下限中间值\",\"{room}阅读灯亮度调整到上下限中间值\",\"请让{room}的阅读灯亮度处于上下限中间值\",\"{room}阅读灯，亮度设定为上下限中间值\",\"把{room}阅读灯的亮度直接调到上下限中间值\",\"{room}的阅读灯亮度请调至上下限中间值\",\"将{room}阅读灯亮度设为上下限中间值\"],\"off\":[\"关闭{room}的阅读灯\",\"把{room}阅读灯关掉\",\"{room}的阅读灯请关闭\",\"帮我关闭{room}阅读灯\",\"将{room}阅读灯关闭\",\"请把{room}的阅读灯关掉\",\"{room}阅读灯，关闭\",\"关闭{room}阅读灯电源\",\"把{room}的阅读灯电源关掉\",\"{room}的阅读灯请关掉\"]},\"validation\":{\"min\":[\"{room}阅读灯亮度需要调到最低\",\"请将{room}的阅读灯亮度置于最低\"],\"max\":[\"{room}阅读灯亮度需要调到最高\",\"请将{room}的阅读灯亮度置于最高\"],\"mid\":[\"{room}阅读灯亮度需要调到上下限中间值\",\"请将{room}的阅读灯亮度置于上下限中间值\"],\"off\":[\"{room}阅读灯需要关闭\",\"请将{room}的阅读灯关闭\"]},\"test\":{\"min\":[\"{room}的阅读灯，亮度调到最低\",\"把{room}阅读灯亮度调至最低\"],\"max\":[\"{room}的阅读灯，亮度调到最高\",\"把{room}阅读灯亮度调至最高\"],\"mid\":[\"{room}的阅读灯，亮度调到上下限中间值\",\"把{room}阅读灯亮度调至上下限中间值\"],\"off\":[\"{room}的阅读灯，关闭\",\"把{room}阅读灯关掉\"]}}}"
        },
        "logprobs": null,
        "finish_reason": "stop"
      }
    ],
    "usage": {
      "prompt_tokens": 363,
      "completion_tokens": 876,
      "total_tokens": 1239,
      "prompt_tokens_details": {
        "cached_tokens": 0
      },
      "prompt_cache_hit_tokens": 0,
      "prompt_cache_miss_tokens": 363
    },
    "system_fingerprint": "bc19ba97cbe016479903222bb1578db6"
  },
  "seconds": 4.4378
}
```
