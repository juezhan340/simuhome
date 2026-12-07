最后修改：2026-11-30 17:53（Asia/Shanghai）

# specs：数据说明


8种静态规格，4类各两种范围；每种规格对应独立单token。当前状态不压缩。

[完整JSON](specs.json)

```json
[
  {
    "id": "light_0",
    "family": "light",
    "action": "brightness",
    "low": 1,
    "high": 100,
    "token": "<spec_token_1>",
    "description": "阅读灯亮度动作英文名为brightness，支持亮度调节范围下限1、上限100，数值为整数。设备具备power布尔开关，用于控制通断。亮度设定须落在1至100区间内，超出范围不生效。power为true时允许调节亮度，power为false时亮度调节不执行。规格仅描述固定能力，不涉及型号、房间或当前状态。\n唯一允许的动作及约束：{\"power\":\"boolean\",\"brightness\":{\"type\":\"integer\",\"min\":1,\"max\":100}}"
  },
  {
    "id": "light_1",
    "family": "light",
    "action": "brightness",
    "low": 1,
    "high": 10,
    "token": "<spec_token_7>",
    "description": "阅读灯亮度动作英文名为brightness，另设精细亮度区间下限1、上限10，数值为整数。设备具备power布尔开关，用于控制通断。精细亮度设定须落在1至10区间内，超出范围不生效。power为true时允许调节亮度，power为false时亮度调节不执行。规格仅描述固定能力，不涉及型号、房间或当前状态。\n唯一允许的动作及约束：{\"power\":\"boolean\",\"brightness\":{\"type\":\"integer\",\"min\":1,\"max\":10}}"
  },
  {
    "id": "climate_0",
    "family": "climate",
    "action": "temperature",
    "low": 16,
    "high": 30,
    "token": "<spec_token_2>",
    "description": "空调温度动作英文名为temperature，支持将目标温度设定在16至30之间，上下限均为精确整数值，设定值不得低于16、不得高于30。设备具备power布尔开关，用于控制通断。温度设定须落在16至30区间内，超出范围不生效。power为true时允许调节温度，power为false时温度调节不执行。规格仅描述固定能力，不涉及型号、房间或当前状态。\n唯一允许的动作及约束：{\"power\":\"boolean\",\"temperature\":{\"type\":\"integer\",\"min\":16,\"max\":30}}"
  },
  {
    "id": "climate_1",
    "family": "climate",
    "action": "temperature",
    "low": 18,
    "high": 26,
    "token": "<spec_token_3>",
    "description": "空调温度动作英文名为temperature，另设温度区间下限18、上限26，上下限均为精确整数值，设定值不得低于18、不得高于26。设备具备power布尔开关，用于控制通断。温度设定须落在18至26区间内，超出范围不生效。power为true时允许调节温度，power为false时温度调节不执行。规格仅描述固定能力，不涉及型号、房间或当前状态。\n唯一允许的动作及约束：{\"power\":\"boolean\",\"temperature\":{\"type\":\"integer\",\"min\":18,\"max\":26}}"
  },
  {
    "id": "humidifier_0",
    "family": "humidifier",
    "action": "humidity",
    "low": 30,
    "high": 80,
    "token": "<spec_token_4>",
    "description": "加湿器目标湿度动作英文名为humidity，支持目标湿度调节范围下限30、上限80，数值为整数。设备具备power布尔开关，用于控制通断。目标湿度设定须落在30至80区间内，超出范围不生效。power为true时允许调节目标湿度，power为false时目标湿度调节不执行。规格仅描述固定能力，不涉及型号、房间或当前状态。\n唯一允许的动作及约束：{\"power\":\"boolean\",\"humidity\":{\"type\":\"integer\",\"min\":30,\"max\":80}}"
  },
  {
    "id": "humidifier_1",
    "family": "humidifier",
    "action": "humidity",
    "low": 40,
    "high": 70,
    "token": "<spec_token_5>",
    "description": "加湿器目标湿度动作英文名为humidity，另设目标湿度区间下限40、上限70，数值为整数。设备具备power布尔开关，用于控制通断。目标湿度设定须落在40至70区间内，超出范围不生效。power为true时允许调节目标湿度，power为false时目标湿度调节不执行。规格仅描述固定能力，不涉及型号、房间或当前状态。\n唯一允许的动作及约束：{\"power\":\"boolean\",\"humidity\":{\"type\":\"integer\",\"min\":40,\"max\":70}}"
  },
  {
    "id": "fan_0",
    "family": "fan",
    "action": "speed",
    "low": 1,
    "high": 3,
    "token": "<spec_token_8>",
    "description": "风扇风速档位动作英文名为speed，支持风速档位调节范围下限1、上限3，共3个档位，取值须为1至3之间的整数。设备具备power布尔开关，用于控制通断。风速档位设定须落在1至3区间内，超出范围不生效。power为true时允许调节风速档位，power为false时风速档位调节不执行。规格仅描述固定能力，不涉及型号、房间或当前状态。\n唯一允许的动作及约束：{\"power\":\"boolean\",\"speed\":{\"type\":\"integer\",\"min\":1,\"max\":3}}"
  },
  {
    "id": "fan_1",
    "family": "fan",
    "action": "speed",
    "low": 1,
    "high": 5,
    "token": "<spec_token_6>",
    "description": "风扇风速档位动作英文名为speed，另设风速档位区间下限1、上限5，共5个档位，取值须为1至5之间的整数。设备具备power布尔开关，用于控制通断。风速档位设定须落在1至5区间内，超出范围不生效。power为true时允许调节风速档位，power为false时风速档位调节不执行。规格仅描述固定能力，不涉及型号、房间或当前状态。\n唯一允许的动作及约束：{\"power\":\"boolean\",\"speed\":{\"type\":\"integer\",\"min\":1,\"max\":5}}"
  }
]
```
