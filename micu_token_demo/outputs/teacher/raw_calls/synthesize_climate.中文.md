最后修改：2026-11-30 17:53（Asia/Shanghai）

# synthesize_climate：数据说明


真实API请求与响应；没有Authorization、密钥或隐藏标准答案反馈。耗时为实际HTTP请求墙钟时间。

[完整JSON](synthesize_climate.json)

```json
{
  "backend": "deepseek",
  "label": "synthesize_climate",
  "request": {
    "model": "deepseek-flash",
    "messages": [
      {
        "role": "system",
        "content": "不重复：同一个结论只说一次。不向用户反复汇报步骤，不输出emoji或无关总结。\n你是智能家居训练数据助手。只返回JSON。不重复：同一个结论只说一次。不汇报步骤、不输出emoji、不要附加总结。每条指令必须语义明确。"
      },
      {
        "role": "user",
        "content": "{\"task\":\"为固定设备能力生成中文规格说明和多样指令，严格遵守给定动作及范围，不发明能力。\",\"family\":{\"family\":\"climate\",\"name\":\"空调\",\"action\":\"temperature\",\"ranges\":[[16,30],[18,26]],\"label\":\"温度\"},\"description_requirements\":\"为两个ranges分别生成100到160字中文说明，含动作英文名、精确数值上下限、power布尔开关；不要写型号、房间、当前状态。\",\"phrase_requirements\":\"每条含原样占位符{room}和设备名称。min为调到最低、max最高、mid上下限中间值、off关闭。min/max/mid不要写具体数值、百分比或单位换算，不要用相对增减。不同split必须用不同句式。\",\"sizes_per_intent\":{\"train\":10,\"validation\":2,\"test\":4},\"output_schema\":{\"descriptions\":[\"第一个范围规格说明\",\"第二个范围规格说明\"],\"phrases\":{\"train\":{\"min\":[\"...\"],\"max\":[\"...\"],\"mid\":[\"...\"],\"off\":[\"...\"]},\"validation\":{\"min\":[\"...\"],\"max\":[\"...\"],\"mid\":[\"...\"],\"off\":[\"...\"]},\"test\":{\"min\":[\"...\"],\"max\":[\"...\"],\"mid\":[\"...\"],\"off\":[\"...\"]}}}}"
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
    "id": "b346bd7f-34ad-4131-92d9-08329907455d",
    "object": "chat.completion",
    "created": 1796029368,
    "model": "deepseek-flash",
    "choices": [
      {
        "index": 0,
        "message": {
          "role": "assistant",
          "content": "{\"descriptions\":[\"空调温度动作（temperature）的规格说明：该能力支持将目标温度设定在16至30之间，上下限均为精确整数值，设定值不得低于16、不得高于30。设备同时提供power布尔开关，用于控制空调的开启与关闭；power为真时设备处于通电可调状态，为假时设备停止运行。温度调节与power开关相互独立，调节温度不改变power状态，切换power也不改变已设定的温度值。\",\"空调温度动作（temperature）的规格说明：该能力支持将目标温度设定在18至26之间，上下限均为精确整数值，设定值不得低于18、不得高于26。设备同时提供power布尔开关，用于控制空调的开启与关闭；power为真时设备处于通电可调状态，为假时设备停止运行。温度调节与power开关相互独立，调节温度不改变power状态，切换power也不改变已设定的温度值。\"],\"phrases\":{\"train\":{\"min\":[\"把{room}的空调温度调到最低\",\"将{room}空调温度设为最低档\",\"{room}的空调，温度调至最低\",\"帮我把{room}空调温度降到最低\",\"{room}空调温度设置为最低值\",\"请把{room}的空调温度调至最低\",\"{room}的空调温度，调到最低\",\"把{room}空调温度设定为最低\",\"{room}空调，温度调到最低\",\"将{room}的空调温度设置为最低\"],\"max\":[\"把{room}的空调温度调到最高\",\"将{room}空调温度设为最高档\",\"{room}的空调，温度调至最高\",\"帮我把{room}空调温度升到最高\",\"{room}空调温度设置为最高值\",\"请把{room}的空调温度调至最高\",\"{room}的空调温度，调到最高\",\"把{room}空调温度设定为最高\",\"{room}空调，温度调到最高\",\"将{room}的空调温度设置为最高\"],\"mid\":[\"把{room}的空调温度调到上下限中间值\",\"将{room}空调温度设为上下限中间值\",\"{room}的空调，温度调至上下限中间值\",\"帮我把{room}空调温度设为上下限中间值\",\"{room}空调温度设置为上下限中间值\",\"请把{room}的空调温度调至上下限中间值\",\"{room}的空调温度，调到上下限中间值\",\"把{room}空调温度设定为上下限中间值\",\"{room}空调，温度调到上下限中间值\",\"将{room}的空调温度设置为上下限中间值\"],\"off\":[\"关闭{room}的空调\",\"把{room}空调关掉\",\"{room}的空调，请关闭\",\"帮我把{room}空调关闭\",\"{room}空调关闭电源\",\"请关闭{room}的空调\",\"{room}的空调关一下\",\"把{room}空调电源关掉\",\"{room}空调，关闭\",\"将{room}的空调关闭\"]},\"validation\":{\"min\":[\"{room}空调温度调至最低\",\"把{room}的空调温度设到最低\"],\"max\":[\"{room}空调温度调至最高\",\"把{room}的空调温度设到最高\"],\"mid\":[\"{room}空调温度调至上下限中间值\",\"把{room}的空调温度设到上下限中间值\"],\"off\":[\"{room}空调关闭\",\"把{room}的空调关掉\"]},\"test\":{\"min\":[\"{room}的空调温度调到最低\",\"将{room}空调温度设为最低\",\"{room}空调，温度调至最低\",\"把{room}空调温度降到最低\"],\"max\":[\"{room}的空调温度调到最高\",\"将{room}空调温度设为最高\",\"{room}空调，温度调至最高\",\"把{room}空调温度升到最高\"],\"mid\":[\"{room}的空调温度调到上下限中间值\",\"将{room}空调温度设为上下限中间值\",\"{room}空调，温度调至上下限中间值\",\"把{room}空调温度设为上下限中间值\"],\"off\":[\"{room}的空调关闭\",\"把{room}空调关掉\",\"{room}空调，请关闭\",\"将{room}的空调关闭\"]}}}"
        },
        "logprobs": null,
        "finish_reason": "stop"
      }
    ],
    "usage": {
      "prompt_tokens": 361,
      "completion_tokens": 907,
      "total_tokens": 1268,
      "prompt_tokens_details": {
        "cached_tokens": 0
      },
      "prompt_cache_hit_tokens": 0,
      "prompt_cache_miss_tokens": 361
    },
    "system_fingerprint": "bc19ba97cbe016479903222bb1578db6"
  },
  "seconds": 4.2415
}
```
