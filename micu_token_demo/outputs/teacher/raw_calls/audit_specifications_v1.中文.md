最后修改：2026-11-30 17:53（Asia/Shanghai）

# audit_specifications_v1：数据说明


真实API请求与响应；没有Authorization、密钥或隐藏标准答案反馈。耗时为实际HTTP请求墙钟时间。

[完整JSON](audit_specifications_v1.json)

```json
{
  "backend": "deepseek",
  "label": "audit_specifications_v1",
  "request": {
    "model": "deepseek-flash",
    "messages": [
      {
        "role": "system",
        "content": "不重复：同一个结论只说一次。不向用户反复汇报步骤，不输出emoji或无关总结。\n你是设备规格审核助手。只返回JSON，不重复同一个结论，不输出总结或emoji。按给定family中的动作、范围、设备名称重写规格。每种规格支持power布尔开关与一个数值动作。设置数值仅更新目标设定值，不受当前power影响，不改变power。不得发明模式、条件、额外动作或状态联动。每段90至130字，保留英文动作名和精确上下限；不要写房间、型号、当前状态。返回{\"specifications\":[{\"family\":\"...\",\"descriptions\":[\"范围一规格\",\"范围二规格\"]}]}，包含全部四类。"
      },
      {
        "role": "user",
        "content": "[{\"family\":{\"family\":\"light\",\"name\":\"阅读灯\",\"action\":\"brightness\",\"ranges\":[[1,100],[1,10]],\"label\":\"亮度\"},\"descriptions\":[\"该阅读灯亮度动作英文名为brightness，支持亮度调节范围下限1、上限100，数值为整数。设备具备power布尔开关，用于控制通断。亮度设定须落在1至100区间内，超出范围不生效。power为true时允许调节亮度，power为false时亮度调节不执行。规格仅描述固定能力，不涉及型号、房间或当前状态。\",\"该阅读灯亮度动作英文名为brightness，另设精细亮度区间下限1、上限10，数值为整数。设备具备power布尔开关，用于控制通断。精细亮度设定须落在1至10区间内，超出范围不生效。power为true时允许调节亮度，power为false时亮度调节不执行。规格仅描述固定能力，不涉及型号、房间或当前状态。\"]},{\"family\":{\"family\":\"climate\",\"name\":\"空调\",\"action\":\"temperature\",\"ranges\":[[16,30],[18,26]],\"label\":\"温度\"},\"descriptions\":[\"空调温度动作（temperature）的规格说明：该能力支持将目标温度设定在16至30之间，上下限均为精确整数值，设定值不得低于16、不得高于30。设备同时提供power布尔开关，用于控制空调的开启与关闭；power为真时设备处于通电可调状态，为假时设备停止运行。温度调节与power开关相互独立，调节温度不改变power状态，切换power也不改变已设定的温度值。\",\"空调温度动作（temperature）的规格说明：该能力支持将目标温度设定在18至26之间，上下限均为精确整数值，设定值不得低于18、不得高于26。设备同时提供power布尔开关，用于控制空调的开启与关闭；power为真时设备处于通电可调状态，为假时设备停止运行。温度调节与power开关相互独立，调节温度不改变power状态，切换power也不改变已设定的温度值。\"]},{\"family\":{\"family\":\"humidifier\",\"name\":\"加湿器\",\"action\":\"humidity\",\"ranges\":[[30,80],[40,70]],\"label\":\"目标湿度\"},\"descriptions\":[\"加湿器湿度控制规格：动作 humidity，目标湿度可调范围下限 30、上限 80，power 为布尔开关，控制加湿器启停。\",\"加湿器湿度控制规格：动作 humidity，目标湿度可调范围下限 40、上限 70，power 为布尔开关，控制加湿器启停。\"]},{\"family\":{\"family\":\"fan\",\"name\":\"风扇\",\"action\":\"speed\",\"ranges\":[[1,3],[1,5]],\"label\":\"风速档位\"},\"descriptions\":[\"风扇风速档位动作英文名为speed，power为布尔开关，用于控制风扇电源的通断。该范围风速档位下限为1档，上限为3档，共3个档位，取值须为1至3之间的整数。调节时通过speed动作设定目标档位，power开启时风扇按所设档位运行，power关闭时风扇停止运行。\",\"风扇风速档位动作英文名为speed，power为布尔开关，用于控制风扇电源的通断。该范围风速档位下限为1档，上限为5档，共5个档位，取值须为1至5之间的整数。调节时通过speed动作设定目标档位，power开启时风扇按所设档位运行，power关闭时风扇停止运行。\"]}]"
      }
    ],
    "temperature": 0,
    "max_tokens": 2400,
    "stream": false,
    "response_format": {
      "type": "json_object"
    },
    "thinking": {
      "type": "disabled"
    }
  },
  "time": "2026-11-30 17:06",
  "http_status": 200,
  "response": {
    "id": "6b3b3343-ffb4-4d21-aa0e-d56ac34d6944",
    "object": "chat.completion",
    "created": 1796029573,
    "model": "deepseek-flash",
    "choices": [
      {
        "index": 0,
        "message": {
          "role": "assistant",
          "content": "{\"specifications\":[{\"family\":\"light\",\"descriptions\":[\"阅读灯亮度动作英文名为brightness，支持亮度调节范围下限1、上限100，数值为整数。设备具备power布尔开关，用于控制通断。亮度设定须落在1至100区间内，超出范围不生效。power为true时允许调节亮度，power为false时亮度调节不执行。规格仅描述固定能力，不涉及型号、房间或当前状态。\",\"阅读灯亮度动作英文名为brightness，另设精细亮度区间下限1、上限10，数值为整数。设备具备power布尔开关，用于控制通断。精细亮度设定须落在1至10区间内，超出范围不生效。power为true时允许调节亮度，power为false时亮度调节不执行。规格仅描述固定能力，不涉及型号、房间或当前状态。\"]},{\"family\":\"climate\",\"descriptions\":[\"空调温度动作英文名为temperature，支持将目标温度设定在16至30之间，上下限均为精确整数值，设定值不得低于16、不得高于30。设备具备power布尔开关，用于控制通断。温度设定须落在16至30区间内，超出范围不生效。power为true时允许调节温度，power为false时温度调节不执行。规格仅描述固定能力，不涉及型号、房间或当前状态。\",\"空调温度动作英文名为temperature，另设温度区间下限18、上限26，上下限均为精确整数值，设定值不得低于18、不得高于26。设备具备power布尔开关，用于控制通断。温度设定须落在18至26区间内，超出范围不生效。power为true时允许调节温度，power为false时温度调节不执行。规格仅描述固定能力，不涉及型号、房间或当前状态。\"]},{\"family\":\"humidifier\",\"descriptions\":[\"加湿器目标湿度动作英文名为humidity，支持目标湿度调节范围下限30、上限80，数值为整数。设备具备power布尔开关，用于控制通断。目标湿度设定须落在30至80区间内，超出范围不生效。power为true时允许调节目标湿度，power为false时目标湿度调节不执行。规格仅描述固定能力，不涉及型号、房间或当前状态。\",\"加湿器目标湿度动作英文名为humidity，另设目标湿度区间下限40、上限70，数值为整数。设备具备power布尔开关，用于控制通断。目标湿度设定须落在40至70区间内，超出范围不生效。power为true时允许调节目标湿度，power为false时目标湿度调节不执行。规格仅描述固定能力，不涉及型号、房间或当前状态。\"]},{\"family\":\"fan\",\"descriptions\":[\"风扇风速档位动作英文名为speed，支持风速档位调节范围下限1、上限3，共3个档位，取值须为1至3之间的整数。设备具备power布尔开关，用于控制通断。风速档位设定须落在1至3区间内，超出范围不生效。power为true时允许调节风速档位，power为false时风速档位调节不执行。规格仅描述固定能力，不涉及型号、房间或当前状态。\",\"风扇风速档位动作英文名为speed，另设风速档位区间下限1、上限5，共5个档位，取值须为1至5之间的整数。设备具备power布尔开关，用于控制通断。风速档位设定须落在1至5区间内，超出范围不生效。power为true时允许调节风速档位，power为false时风速档位调节不执行。规格仅描述固定能力，不涉及型号、房间或当前状态。\"]}]}"
        },
        "logprobs": null,
        "finish_reason": "stop"
      }
    ],
    "usage": {
      "prompt_tokens": 938,
      "completion_tokens": 774,
      "total_tokens": 1712,
      "prompt_tokens_details": {
        "cached_tokens": 0
      },
      "prompt_cache_hit_tokens": 0,
      "prompt_cache_miss_tokens": 938
    },
    "system_fingerprint": "bc19ba97cbe016479903222bb1578db6"
  },
  "seconds": 3.2923
}
```
