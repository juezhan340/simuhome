# away的完整生成与执行记录

最后修改：2026-11-27 21:46（Asia/Shanghai）

同名JSON保存本次away的完整生成与执行记录。模型凭据不会写入此文件；fixture与真实LLM结果按provider区分。

```json
{
  "id": "15cede223f34",
  "query": "家庭模式切换到离家时记录away状态，并关闭非必要设备。",
  "case": "away",
  "provider": "llm",
  "status": "approved_demo_rule",
  "rule": {
    "name": "away_mode_off",
    "trigger": {
      "kind": "state",
      "entity_id": "input_select.demo_home_mode",
      "to": "away"
    },
    "script": "memory['mode'] = 'away'\nfor item in devices:\n    if 'nonessential' in item['tags']:\n        hass.services.call(item['domain'], 'turn_off', {'entity_id': item['entity_id']})",
    "intent": "家庭模式切换到离家时记录away状态并关闭非必要设备。",
    "plan": [
      "监听家庭模式实体切换到away",
      "将mode写入memory为away",
      "遍历设备并关闭带nonessential标签的设备"
    ]
  },
  "retrieval": {
    "selected_clusters": [
      1,
      0,
      3
    ],
    "probabilities": {
      "0": 0.35834,
      "1": 0.38682,
      "2": 0.12612,
      "3": 0.12872
    },
    "rules": [
      {
        "id": "away",
        "cluster": 1,
        "score": 0.23054
      },
      {
        "id": "night",
        "cluster": 1,
        "score": 0.04253
      }
    ]
  },
  "context": {
    "entities": [
      {
        "name": "客厅净化器 purifier",
        "state": "off",
        "tags": [
          "air"
        ],
        "attributes": {},
        "domain": "switch",
        "entity_id": "switch.simuhome_living_room_purifier"
      },
      {
        "name": "卧室风扇 fan",
        "state": "off",
        "tags": [
          "comfort"
        ],
        "attributes": {},
        "domain": "switch",
        "entity_id": "switch.demo_fan"
      },
      {
        "name": "电视 television",
        "state": "on",
        "tags": [
          "nonessential"
        ],
        "attributes": {},
        "domain": "switch",
        "entity_id": "switch.demo_tv"
      },
      {
        "name": "咖啡机 coffee maker",
        "state": "on",
        "tags": [
          "nonessential"
        ],
        "attributes": {},
        "domain": "switch",
        "entity_id": "switch.demo_coffee"
      },
      {
        "name": "夜灯 night light",
        "state": "off",
        "tags": [
          "essential"
        ],
        "attributes": {},
        "domain": "light",
        "entity_id": "light.demo_night"
      },
      {
        "name": "安防摄像头 security camera",
        "state": "off",
        "tags": [
          "essential"
        ],
        "attributes": {},
        "domain": "switch",
        "entity_id": "switch.demo_camera"
      },
      {
        "name": "花园浇水 irrigation",
        "state": "on",
        "tags": [
          "irrigation"
        ],
        "attributes": {},
        "domain": "switch",
        "entity_id": "switch.demo_irrigation"
      },
      {
        "name": "门传感器 door",
        "state": "off",
        "tags": [],
        "attributes": {},
        "domain": "binary_sensor",
        "entity_id": "binary_sensor.demo_door"
      },
      {
        "name": "运动传感器 motion",
        "state": "off",
        "tags": [],
        "attributes": {},
        "domain": "binary_sensor",
        "entity_id": "binary_sensor.demo_motion"
      },
      {
        "name": "家庭模式 home away",
        "state": "home",
        "tags": [],
        "attributes": {},
        "domain": "input_select",
        "entity_id": "input_select.demo_home_mode"
      }
    ],
    "services": {
      "switch/light": {
        "turn_on/turn_off": {
          "entity_id": "string"
        }
      },
      "notify.demo": {
        "message": "string"
      }
    },
    "weather_adapter": {
      "returns": {
        "rain": "bool"
      },
      "source": "demo_fixture"
    }
  },
  "compression": {
    "raw_chars": 1044,
    "compact_chars": 627,
    "saved_ratio": 0.3994,
    "metric": "字符数，非真实token数",
    "ast_equivalence": true
  },
  "prompt": {
    "system": "你是增强TAP规则生成器，只返回JSON对象，不加Markdown。\n不重复：同一个结论只说一次。不向用户反复汇报步骤，不输出emoji或无关总结。\n字段严格为name(短名称)、trigger(对象)、script(Python脚本字符串)、intent(一句话)、plan(字符串列表)。\n触发器kind只可选time/state/numeric_state/interval。\ntime包含at=HH:MM；state包含entity_id(字符串或列表)、to，可选from与for_seconds；\nnumeric_state包含entity_id、above或below，可选for_seconds；interval包含seconds。\nscript不定义函数，不import、不while、不用列表推导、lambda、异常或动态执行；使用赋值、if/elif/else、for遍历devices即可。\n可用API：hass.states.get(entity_id).state是字符串；hass.services.call(domain,service,dict)。\n已开放switch/light的turn_on/turn_off，参数只能有entity_id；notify.demo的参数只能有字符串message。\ndevices是全部设备的字典列表，字段entity_id/domain/tags/state/name；不要凭空假设标签。\nhome.weather()返回本地演示天气{rain:bool,source:demo_fixture}。\nmemory是每条规则持久化的字典，读可用memory.get(key,default)，写用memory[key]=value。\nevent包含entity_id、time(虚拟秒)，状态事件还含old_state/new_state。\n可调用float/int/str/len/sum/min/max/abs/round；可用列表、字典、运算和比较。\n使用环境里真实存在的实体和服务；只执行用户要求的操作，保留无关设备。\n查询/例子经压缩仅供参考，用户原需求为准；不要把专家例子直接照抄。\n",
    "user": "用户原始需求：家庭模式切换到离家时记录away状态，并关闭非必要设备。\n专家示例（压缩）：[{\"id\":\"away\",\"trigger\":{\"kind\":\"state\",\"entity_id\":\"input_select.demo_home_mode\",\"to\":\"away\"},\"script\":\"memory['mode'] = 'away'\\nfor item in devices:\\n    if 'nonessential' in item['tags']:\\n        hass.services.call(item['domain'], 'turn_off', {'entity_id': item['entity_id']})\"},{\"id\":\"night\",\"trigger\":{\"kind\":\"time\",\"at\":\"23:00\"},\"script\":\"for item in devices:\\n    if 'nonessential' in item['tags']:\\n        hass.services.call(item['domain'], 'turn_off', {'entity_id': item['entity_id']})\\n    elif 'essential' in item['tags']:\\n        hass.services.call(item['domain'], 'turn_on', {'entity_id': item['entity_id']})\"}]\n家庭上下文：{\"entities\": [{\"name\": \"客厅净化器 purifier\", \"state\": \"off\", \"tags\": [\"air\"], \"attributes\": {}, \"domain\": \"switch\", \"entity_id\": \"switch.simuhome_living_room_purifier\"}, {\"name\": \"卧室风扇 fan\", \"state\": \"off\", \"tags\": [\"comfort\"], \"attributes\": {}, \"domain\": \"switch\", \"entity_id\": \"switch.demo_fan\"}, {\"name\": \"电视 television\", \"state\": \"on\", \"tags\": [\"nonessential\"], \"attributes\": {}, \"domain\": \"switch\", \"entity_id\": \"switch.demo_tv\"}, {\"name\": \"咖啡机 coffee maker\", \"state\": \"on\", \"tags\": [\"nonessential\"], \"attributes\": {}, \"domain\": \"switch\", \"entity_id\": \"switch.demo_coffee\"}, {\"name\": \"夜灯 night light\", \"state\": \"off\", \"tags\": [\"essential\"], \"attributes\": {}, \"domain\": \"light\", \"entity_id\": \"light.demo_night\"}, {\"name\": \"安防摄像头 security camera\", \"state\": \"off\", \"tags\": [\"essential\"], \"attributes\": {}, \"domain\": \"switch\", \"entity_id\": \"switch.demo_camera\"}, {\"name\": \"花园浇水 irrigation\", \"state\": \"on\", \"tags\": [\"irrigation\"], \"attributes\": {}, \"domain\": \"switch\", \"entity_id\": \"switch.demo_irrigation\"}, {\"name\": \"门传感器 door\", \"state\": \"off\", \"tags\": [], \"attributes\": {}, \"domain\": \"binary_sensor\", \"entity_id\": \"binary_sensor.demo_door\"}, {\"name\": \"运动传感器 motion\", \"state\": \"off\", \"tags\": [], \"attributes\": {}, \"domain\": \"binary_sensor\", \"entity_id\": \"binary_sensor.demo_motion\"}, {\"name\": \"家庭模式 home away\", \"state\": \"home\", \"tags\": [], \"attributes\": {}, \"domain\": \"input_select\", \"entity_id\": \"input_select.demo_home_mode\"}], \"services\": {\"switch/light\": {\"turn_on/turn_off\": {\"entity_id\": \"string\"}}, \"notify.demo\": {\"message\": \"string\"}}, \"weather_adapter\": {\"returns\": {\"rain\": \"bool\"}, \"source\": \"demo_fixture\"}}"
  },
  "attempts": [
    {
      "attempt": 1,
      "candidate": {
        "name": "away_mode_off",
        "trigger": {
          "kind": "state",
          "entity_id": "input_select.demo_home_mode",
          "to": "away"
        },
        "script": "memory['mode'] = 'away'\nfor item in devices:\n    if 'nonessential' in item['tags']:\n        hass.services.call(item['domain'], 'turn_off', {'entity_id': item['entity_id']})",
        "intent": "家庭模式切换到离家时记录away状态并关闭非必要设备。",
        "plan": [
          "监听家庭模式实体切换到away",
          "将mode写入memory为away",
          "遍历设备并关闭带nonessential标签的设备"
        ]
      },
      "model": {
        "provider": "llm",
        "model": "deepseek-flash",
        "seconds": 3.9314,
        "usage": {
          "prompt_tokens": 1091,
          "completion_tokens": 129,
          "total_tokens": 1220,
          "prompt_tokens_details": {
            "cached_tokens": 256
          },
          "prompt_cache_hit_tokens": 256,
          "prompt_cache_miss_tokens": 835
        }
      },
      "fault_injected": false,
      "validation": {
        "schema": "passed",
        "entity_references": "passed",
        "syntax": "passed"
      },
      "behavior_test": {
        "passed": true,
        "states_ok": true,
        "call_count_ok": true,
        "unexpected_changes": []
      }
    }
  ],
  "behavior_test": {
    "passed": true,
    "states_ok": true,
    "call_count_ok": true,
    "unexpected_changes": [],
    "calls": [
      {
        "domain": "switch",
        "service": "turn_off",
        "data": {
          "entity_id": "switch.demo_tv"
        }
      },
      {
        "domain": "switch",
        "service": "turn_off",
        "data": {
          "entity_id": "switch.demo_coffee"
        }
      }
    ],
    "context_calls": [],
    "trace": [
      {
        "time": 1,
        "event": {
          "entity_id": "input_select.demo_home_mode",
          "old_state": "home",
          "new_state": "away",
          "time": 1
        },
        "calls": [
          {
            "domain": "switch",
            "service": "turn_off",
            "data": {
              "entity_id": "switch.demo_tv"
            }
          },
          {
            "domain": "switch",
            "service": "turn_off",
            "data": {
              "entity_id": "switch.demo_coffee"
            }
          }
        ],
        "budget_left": 4876
      }
    ],
    "final_states": {
      "sensor.simuhome_living_room_pm10": "25",
      "switch.simuhome_living_room_purifier": "off",
      "switch.demo_fan": "off",
      "sensor.demo_bedroom_temperature": "30",
      "sensor.demo_study_temperature": "29",
      "switch.demo_tv": "off",
      "switch.demo_coffee": "off",
      "light.demo_night": "off",
      "switch.demo_camera": "off",
      "switch.demo_irrigation": "on",
      "binary_sensor.demo_door": "off",
      "binary_sensor.demo_motion": "off",
      "input_select.demo_home_mode": "away"
    },
    "memory": {
      "mode": "away"
    }
  },
  "pipeline_seconds": 3.9465,
  "approval": {
    "approved": true,
    "source": "CLI --approve"
  }
}
```
