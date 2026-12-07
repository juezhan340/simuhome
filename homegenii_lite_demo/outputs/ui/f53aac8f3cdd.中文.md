# 批准后触发执行记录

最后修改：2026-11-27 21:51（Asia/Shanghai）

同名JSON保存本次批准后触发执行记录。模型凭据不会写入此文件；fixture与真实LLM结果按provider区分。

```json
{
  "id": "f53aac8f3cdd",
  "query": "每天晚上23点关闭所有非必要设备，但保持夜灯和安防设备开启。",
  "case": "night",
  "provider": "fixture",
  "status": "approved_demo_rule",
  "rule": {
    "name": "夜间节能并保留必要设备",
    "trigger": {
      "kind": "time",
      "at": "23:00"
    },
    "script": "for item in devices:\n    if \"nonessential\" in item[\"tags\"]:\n        hass.services.call(item[\"domain\"], \"turn_off\", {\"entity_id\": item[\"entity_id\"]})\n    elif \"essential\" in item[\"tags\"]:\n        hass.services.call(item[\"domain\"], \"turn_on\", {\"entity_id\": item[\"entity_id\"]})",
    "intent": "23点关闭非必要设备，保留夜灯和安防",
    "plan": [
      "每天23点触发",
      "遍历设备标签",
      "分别开关两个设备集合"
    ]
  },
  "retrieval": {
    "selected_clusters": [
      0,
      1,
      3
    ],
    "probabilities": {
      "0": 0.37065,
      "1": 0.36893,
      "2": 0.12897,
      "3": 0.13145
    },
    "rules": [
      {
        "id": "night",
        "cluster": 1,
        "score": 0.14146
      },
      {
        "id": "air",
        "cluster": 0,
        "score": 0.0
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
    "raw_chars": 1062,
    "compact_chars": 637,
    "saved_ratio": 0.4002,
    "metric": "字符数，非真实token数",
    "ast_equivalence": true
  },
  "prompt": {
    "system": "你是增强TAP规则生成器，只返回JSON对象，不加Markdown。\n不重复：同一个结论只说一次。不向用户反复汇报步骤，不输出emoji或无关总结。\n字段严格为name(短名称)、trigger(对象)、script(Python脚本字符串)、intent(一句话)、plan(字符串列表)。\n触发器kind只可选time/state/numeric_state/interval。\ntime包含at=HH:MM；state包含entity_id(字符串或列表)、to，可选from与for_seconds；\nnumeric_state包含entity_id、above或below，可选for_seconds；interval包含seconds。\nscript不定义函数，不import、不while、不用列表推导、lambda、异常或动态执行；使用赋值、if/elif/else、for遍历devices即可。\n可用API：hass.states.get(entity_id).state是字符串；hass.services.call(domain,service,dict)。\n已开放switch/light的turn_on/turn_off，参数只能有entity_id；notify.demo的参数只能有字符串message。\ndevices是全部设备的字典列表，字段entity_id/domain/tags/state/name；不要凭空假设标签。\nhome.weather()返回本地演示天气{rain:bool,source:demo_fixture}。\nmemory是每条规则持久化的字典，读可用memory.get(key,default)，写用memory[key]=value。\nevent包含entity_id、time(虚拟秒)，状态事件还含old_state/new_state。\n可调用float/int/str/len/sum/min/max/abs/round；可用列表、字典、运算和比较。\n使用环境里真实存在的实体和服务；只执行用户要求的操作，保留无关设备。\n查询/例子经压缩仅供参考，用户原需求为准；不要把专家例子直接照抄。\n",
    "user": "用户原始需求：每天晚上23点关闭所有非必要设备，但保持夜灯和安防设备开启。\n专家示例（压缩）：[{\"id\":\"night\",\"trigger\":{\"kind\":\"time\",\"at\":\"23:00\"},\"script\":\"for item in devices:\\n    if 'nonessential' in item['tags']:\\n        hass.services.call(item['domain'], 'turn_off', {'entity_id': item['entity_id']})\\n    elif 'essential' in item['tags']:\\n        hass.services.call(item['domain'], 'turn_on', {'entity_id': item['entity_id']})\"},{\"id\":\"air\",\"trigger\":{\"kind\":\"numeric_state\",\"entity_id\":\"sensor.simuhome_living_room_pm10\",\"above\":75},\"script\":\"if hass.states.get('switch.simuhome_living_room_purifier').state == 'off':\\n    hass.services.call('switch', 'turn_on', {'entity_id': 'switch.simuhome_living_room_purifier'})\"}]\n家庭上下文：{\"entities\": [{\"name\": \"客厅净化器 purifier\", \"state\": \"off\", \"tags\": [\"air\"], \"attributes\": {}, \"domain\": \"switch\", \"entity_id\": \"switch.simuhome_living_room_purifier\"}, {\"name\": \"卧室风扇 fan\", \"state\": \"off\", \"tags\": [\"comfort\"], \"attributes\": {}, \"domain\": \"switch\", \"entity_id\": \"switch.demo_fan\"}, {\"name\": \"电视 television\", \"state\": \"on\", \"tags\": [\"nonessential\"], \"attributes\": {}, \"domain\": \"switch\", \"entity_id\": \"switch.demo_tv\"}, {\"name\": \"咖啡机 coffee maker\", \"state\": \"on\", \"tags\": [\"nonessential\"], \"attributes\": {}, \"domain\": \"switch\", \"entity_id\": \"switch.demo_coffee\"}, {\"name\": \"夜灯 night light\", \"state\": \"off\", \"tags\": [\"essential\"], \"attributes\": {}, \"domain\": \"light\", \"entity_id\": \"light.demo_night\"}, {\"name\": \"安防摄像头 security camera\", \"state\": \"off\", \"tags\": [\"essential\"], \"attributes\": {}, \"domain\": \"switch\", \"entity_id\": \"switch.demo_camera\"}, {\"name\": \"花园浇水 irrigation\", \"state\": \"on\", \"tags\": [\"irrigation\"], \"attributes\": {}, \"domain\": \"switch\", \"entity_id\": \"switch.demo_irrigation\"}, {\"name\": \"门传感器 door\", \"state\": \"off\", \"tags\": [], \"attributes\": {}, \"domain\": \"binary_sensor\", \"entity_id\": \"binary_sensor.demo_door\"}, {\"name\": \"家庭模式 home away\", \"state\": \"home\", \"tags\": [], \"attributes\": {}, \"domain\": \"input_select\", \"entity_id\": \"input_select.demo_home_mode\"}], \"services\": {\"switch/light\": {\"turn_on/turn_off\": {\"entity_id\": \"string\"}}, \"notify.demo\": {\"message\": \"string\"}}, \"weather_adapter\": {\"returns\": {\"rain\": \"bool\"}, \"source\": \"demo_fixture\"}}"
  },
  "attempts": [
    {
      "attempt": 1,
      "candidate": {
        "name": "夜间节能并保留必要设备",
        "trigger": {
          "kind": "time",
          "at": "23:00"
        },
        "script": "for item in devices:\n    if \"nonessential\" in item[\"tags\"]:\n        hass.services.call(item[\"domain\"], \"turn_off\", {\"entity_id\": item[\"entity_id\"]})\n    elif \"essential\" in item[\"tags\"]:\n        hass.services.call(item[\"domain\"], \"turn_on\", {\"entity_id\": item[\"entity_id\"]})\nhass.services.call(\"switch\", \"nonexistent\", {\"entity_id\": \"switch.simuhome_living_room_purifier\"})",
        "intent": "23点关闭非必要设备，保留夜灯和安防",
        "plan": [
          "每天23点触发",
          "遍历设备标签",
          "分别开关两个设备集合"
        ]
      },
      "model": {
        "provider": "fixture",
        "model": "offline-fixture-not-llm",
        "seconds": 0,
        "usage": {}
      },
      "fault_injected": true,
      "error": "ValueError: 不存在的服务：switch.nonexistent"
    },
    {
      "attempt": 2,
      "candidate": {
        "name": "夜间节能并保留必要设备",
        "trigger": {
          "kind": "time",
          "at": "23:00"
        },
        "script": "for item in devices:\n    if \"nonessential\" in item[\"tags\"]:\n        hass.services.call(item[\"domain\"], \"turn_off\", {\"entity_id\": item[\"entity_id\"]})\n    elif \"essential\" in item[\"tags\"]:\n        hass.services.call(item[\"domain\"], \"turn_on\", {\"entity_id\": item[\"entity_id\"]})",
        "intent": "23点关闭非必要设备，保留夜灯和安防",
        "plan": [
          "每天23点触发",
          "遍历设备标签",
          "分别开关两个设备集合"
        ]
      },
      "model": {
        "provider": "fixture",
        "model": "offline-fixture-not-llm",
        "seconds": 0,
        "usage": {}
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
      },
      {
        "domain": "light",
        "service": "turn_on",
        "data": {
          "entity_id": "light.demo_night"
        }
      },
      {
        "domain": "switch",
        "service": "turn_on",
        "data": {
          "entity_id": "switch.demo_camera"
        }
      }
    ],
    "context_calls": [],
    "trace": [
      {
        "time": 82800,
        "event": {
          "entity_id": null,
          "time": 82800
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
          },
          {
            "domain": "light",
            "service": "turn_on",
            "data": {
              "entity_id": "light.demo_night"
            }
          },
          {
            "domain": "switch",
            "service": "turn_on",
            "data": {
              "entity_id": "switch.demo_camera"
            }
          }
        ],
        "budget_left": 4785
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
      "light.demo_night": "on",
      "switch.demo_camera": "on",
      "switch.demo_irrigation": "on",
      "binary_sensor.demo_door": "off",
      "binary_sensor.demo_motion": "off",
      "input_select.demo_home_mode": "home"
    },
    "memory": {}
  },
  "pipeline_seconds": 0.0196,
  "approval": {
    "approved": true,
    "source": "local UI button"
  },
  "approved_execution": {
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
      },
      {
        "domain": "light",
        "service": "turn_on",
        "data": {
          "entity_id": "light.demo_night"
        }
      },
      {
        "domain": "switch",
        "service": "turn_on",
        "data": {
          "entity_id": "switch.demo_camera"
        }
      }
    ],
    "context_calls": [],
    "trace": [
      {
        "time": 82800,
        "event": {
          "entity_id": null,
          "time": 82800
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
          },
          {
            "domain": "light",
            "service": "turn_on",
            "data": {
              "entity_id": "light.demo_night"
            }
          },
          {
            "domain": "switch",
            "service": "turn_on",
            "data": {
              "entity_id": "switch.demo_camera"
            }
          }
        ],
        "budget_left": 4785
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
      "light.demo_night": "on",
      "switch.demo_camera": "on",
      "switch.demo_irrigation": "on",
      "binary_sensor.demo_door": "off",
      "binary_sensor.demo_motion": "off",
      "input_select.demo_home_mode": "home"
    },
    "memory": {}
  }
}
```
