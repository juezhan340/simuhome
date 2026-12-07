最后修改：2026-11-30 17:53（Asia/Shanghai）

# synthesize_fan：数据说明


真实API请求与响应；没有Authorization、密钥或隐藏标准答案反馈。耗时为实际HTTP请求墙钟时间。

[完整JSON](synthesize_fan.json)

```json
{
  "backend": "deepseek",
  "label": "synthesize_fan",
  "request": {
    "model": "deepseek-flash",
    "messages": [
      {
        "role": "system",
        "content": "不重复：同一个结论只说一次。不向用户反复汇报步骤，不输出emoji或无关总结。\n你是智能家居训练数据助手。只返回JSON。不重复：同一个结论只说一次。不汇报步骤、不输出emoji、不要附加总结。每条指令必须语义明确。"
      },
      {
        "role": "user",
        "content": "{\"task\":\"为固定设备能力生成中文规格说明和多样指令，严格遵守给定动作及范围，不发明能力。\",\"family\":{\"family\":\"fan\",\"name\":\"风扇\",\"action\":\"speed\",\"ranges\":[[1,3],[1,5]],\"label\":\"风速档位\"},\"description_requirements\":\"为两个ranges分别生成100到160字中文说明，含动作英文名、精确数值上下限、power布尔开关；不要写型号、房间、当前状态。\",\"phrase_requirements\":\"每条含原样占位符{room}和设备名称。min为调到最低、max最高、mid上下限中间值、off关闭。min/max/mid不要写具体数值、百分比或单位换算，不要用相对增减。不同split必须用不同句式。\",\"sizes_per_intent\":{\"train\":10,\"validation\":2,\"test\":4},\"output_schema\":{\"descriptions\":[\"第一个范围规格说明\",\"第二个范围规格说明\"],\"phrases\":{\"train\":{\"min\":[\"...\"],\"max\":[\"...\"],\"mid\":[\"...\"],\"off\":[\"...\"]},\"validation\":{\"min\":[\"...\"],\"max\":[\"...\"],\"mid\":[\"...\"],\"off\":[\"...\"]},\"test\":{\"min\":[\"...\"],\"max\":[\"...\"],\"mid\":[\"...\"],\"off\":[\"...\"]}}}}"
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
    "id": "972ac2e4-6141-4d90-9fdd-b4cf59dac5fd",
    "object": "chat.completion",
    "created": 1796029372,
    "model": "deepseek-flash",
    "choices": [
      {
        "index": 0,
        "message": {
          "role": "assistant",
          "content": "{\"descriptions\":[\"风扇风速档位动作英文名为speed，power为布尔开关，用于控制风扇电源的通断。该范围风速档位下限为1档，上限为3档，共3个档位，取值须为1至3之间的整数。调节时通过speed动作设定目标档位，power开启时风扇按所设档位运行，power关闭时风扇停止运行。\",\"风扇风速档位动作英文名为speed，power为布尔开关，用于控制风扇电源的通断。该范围风速档位下限为1档，上限为5档，共5个档位，取值须为1至5之间的整数。调节时通过speed动作设定目标档位，power开启时风扇按所设档位运行，power关闭时风扇停止运行。\"],\"phrases\":{\"train\":{\"min\":[\"把{room}的风扇风速调到最低\",\"将{room}风扇风速调至最低档\",\"{room}的风扇风速设为最低\",\"把{room}风扇的风速降到最低档\"],\"max\":[\"把{room}的风扇风速调到最高\",\"将{room}风扇风速调至最高档\",\"{room}的风扇风速设为最高\",\"把{room}风扇的风速升到最高档\"],\"mid\":[\"把{room}的风扇风速调到上下限中间值\",\"将{room}风扇风速调至上下限中间档\",\"{room}的风扇风速设为上下限中间值\",\"把{room}风扇的风速调到上下限中间档\"],\"off\":[\"关闭{room}的风扇\",\"把{room}风扇关掉\",\"{room}的风扇请关闭\",\"将{room}风扇电源关闭\"]},\"validation\":{\"min\":[\"{room}风扇风速请调至最低档\",\"把{room}的风扇风速设置成最低\"],\"max\":[\"{room}风扇风速请调至最高档\",\"把{room}的风扇风速设置成最高\"],\"mid\":[\"{room}风扇风速请调至上下限中间值\",\"把{room}的风扇风速设置成上下限中间档\"],\"off\":[\"{room}风扇请关闭电源\",\"把{room}的风扇电源关掉\"]},\"test\":{\"min\":[\"请将{room}风扇的风速调到最低档\",\"{room}的风扇风速调为最低\"],\"max\":[\"请将{room}风扇的风速调到最高档\",\"{room}的风扇风速调为最高\"],\"mid\":[\"请将{room}风扇的风速调到上下限中间值\",\"{room}的风扇风速调为上下限中间档\"],\"off\":[\"请关闭{room}的风扇电源\",\"{room}的风扇请关掉\"]}}}"
        },
        "logprobs": null,
        "finish_reason": "stop"
      }
    ],
    "usage": {
      "prompt_tokens": 363,
      "completion_tokens": 567,
      "total_tokens": 930,
      "prompt_tokens_details": {
        "cached_tokens": 0
      },
      "prompt_cache_hit_tokens": 0,
      "prompt_cache_miss_tokens": 363
    },
    "system_fingerprint": "bc19ba97cbe016479903222bb1578db6"
  },
  "seconds": 3.0115
}
```
