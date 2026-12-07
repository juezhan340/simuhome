# poll的完整生成与执行记录

最后修改：2026-11-27 21:46（Asia/Shanghai）

同名JSON保存本次poll的完整生成与执行记录。模型凭据不会写入此文件；fixture与真实LLM结果按provider区分。

```json
{
  "id": "1936f08117bf",
  "query": "每60秒检查PM10，超过150时发送提醒。",
  "case": "poll",
  "provider": "llm",
  "status": "approved_demo_rule",
  "rule": {
    "name": "PM10超限提醒",
    "trigger": {
      "kind": "interval",
      "seconds": 60
    },
    "script": "pm10 = float(hass.states.get('sensor.simuhome_living_room_pm10').state)\nif pm10 > 150:\n    hass.services.call('notify', 'demo', {'message': 'PM10超过150，请检查空气质量'})",
    "intent": "每60秒检查客厅PM10，超过150时发送提醒。",
    "plan": [
      "每60秒触发一次",
      "读取sensor.simuhome_living_room_pm10的数值",
      "若大于150则调用notify.demo发送提醒"
    ]
  },
  "retrieval": {
    "selected_clusters": [
      0,
      1,
      3
    ],
    "probabilities": {
      "0": 0.412,
      "1": 0.32598,
      "2": 0.12836,
      "3": 0.13366
    },
    "rules": [
      {
        "id": "poll",
        "cluster": 0,
        "score": 0.15178
      },
      {
        "id": "air",
        "cluster": 0,
        "score": 0.0609
      }
    ]
  },
  "context": {
    "entities": [
      {
        "name": "客厅PM10空气质量 air quality",
        "state": "25",
        "tags": [],
        "attributes": {},
        "domain": "sensor",
        "entity_id": "sensor.simuhome_living_room_pm10"
      },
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
    "raw_chars": 890,
    "compact_chars": 502,
    "saved_ratio": 0.436,
    "metric": "字符数，非真实token数",
    "ast_equivalence": true
  },
  "prompt": {
    "system": "你是增强TAP规则生成器，只返回JSON对象，不加Markdown。\n不重复：同一个结论只说一次。不向用户反复汇报步骤，不输出emoji或无关总结。\n字段严格为name(短名称)、trigger(对象)、script(Python脚本字符串)、intent(一句话)、plan(字符串列表)。\n触发器kind只可选time/state/numeric_state/interval。\ntime包含at=HH:MM；state包含entity_id(字符串或列表)、to，可选from与for_seconds；\nnumeric_state包含entity_id、above或below，可选for_seconds；interval包含seconds。\nscript不定义函数，不import、不while、不用列表推导、lambda、异常或动态执行；使用赋值、if/elif/else、for遍历devices即可。\n可用API：hass.states.get(entity_id).state是字符串；hass.services.call(domain,service,dict)。\n已开放switch/light的turn_on/turn_off，参数只能有entity_id；notify.demo的参数只能有字符串message。\ndevices是全部设备的字典列表，字段entity_id/domain/tags/state/name；不要凭空假设标签。\nhome.weather()返回本地演示天气{rain:bool,source:demo_fixture}。\nmemory是每条规则持久化的字典，读可用memory.get(key,default)，写用memory[key]=value。\nevent包含entity_id、time(虚拟秒)，状态事件还含old_state/new_state。\n可调用float/int/str/len/sum/min/max/abs/round；可用列表、字典、运算和比较。\n使用环境里真实存在的实体和服务；只执行用户要求的操作，保留无关设备。\n查询/例子经压缩仅供参考，用户原需求为准；不要把专家例子直接照抄。\n",
    "user": "用户原始需求：每60秒检查PM10，超过150时发送提醒。\n专家示例（压缩）：[{\"id\":\"poll\",\"trigger\":{\"kind\":\"interval\",\"seconds\":60},\"script\":\"if float(hass.states.get('sensor.simuhome_living_room_pm10').state) > 150:\\n    hass.services.call('notify', 'demo', {'message': '请检查空气质量'})\"},{\"id\":\"air\",\"trigger\":{\"kind\":\"numeric_state\",\"entity_id\":\"sensor.simuhome_living_room_pm10\",\"above\":75},\"script\":\"if hass.states.get('switch.simuhome_living_room_purifier').state == 'off':\\n    hass.services.call('switch', 'turn_on', {'entity_id': 'switch.simuhome_living_room_purifier'})\"}]\n家庭上下文：{\"entities\": [{\"name\": \"客厅PM10空气质量 air quality\", \"state\": \"25\", \"tags\": [], \"attributes\": {}, \"domain\": \"sensor\", \"entity_id\": \"sensor.simuhome_living_room_pm10\"}, {\"name\": \"客厅净化器 purifier\", \"state\": \"off\", \"tags\": [\"air\"], \"attributes\": {}, \"domain\": \"switch\", \"entity_id\": \"switch.simuhome_living_room_purifier\"}, {\"name\": \"花园浇水 irrigation\", \"state\": \"on\", \"tags\": [\"irrigation\"], \"attributes\": {}, \"domain\": \"switch\", \"entity_id\": \"switch.demo_irrigation\"}, {\"name\": \"门传感器 door\", \"state\": \"off\", \"tags\": [], \"attributes\": {}, \"domain\": \"binary_sensor\", \"entity_id\": \"binary_sensor.demo_door\"}, {\"name\": \"运动传感器 motion\", \"state\": \"off\", \"tags\": [], \"attributes\": {}, \"domain\": \"binary_sensor\", \"entity_id\": \"binary_sensor.demo_motion\"}], \"services\": {\"switch/light\": {\"turn_on/turn_off\": {\"entity_id\": \"string\"}}, \"notify.demo\": {\"message\": \"string\"}}, \"weather_adapter\": {\"returns\": {\"rain\": \"bool\"}, \"source\": \"demo_fixture\"}}"
  },
  "attempts": [
    {
      "attempt": 1,
      "candidate": {
        "name": "PM10超限提醒",
        "trigger": {
          "kind": "interval",
          "seconds": 60
        },
        "script": "pm10 = float(hass.states.get('sensor.simuhome_living_room_pm10').state)\nif pm10 > 150:\n    hass.services.call('notify', 'demo', {'message': 'PM10超过150，请检查空气质量'})",
        "intent": "每60秒检查客厅PM10，超过150时发送提醒。",
        "plan": [
          "每60秒触发一次",
          "读取sensor.simuhome_living_room_pm10的数值",
          "若大于150则调用notify.demo发送提醒"
        ]
      },
      "model": {
        "provider": "llm",
        "model": "deepseek-flash",
        "seconds": 1.6468,
        "usage": {
          "prompt_tokens": 876,
          "completion_tokens": 139,
          "total_tokens": 1015,
          "prompt_tokens_details": {
            "cached_tokens": 256
          },
          "prompt_cache_hit_tokens": 256,
          "prompt_cache_miss_tokens": 620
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
        "domain": "notify",
        "service": "demo",
        "data": {
          "message": "PM10超过150，请检查空气质量"
        }
      }
    ],
    "context_calls": [],
    "trace": [
      {
        "time": 60,
        "event": {
          "entity_id": null,
          "time": 60
        },
        "calls": [
          {
            "domain": "notify",
            "service": "demo",
            "data": {
              "message": "PM10超过150，请检查空气质量"
            }
          }
        ],
        "budget_left": 4977
      }
    ],
    "final_states": {
      "sensor.simuhome_living_room_pm10": "180",
      "switch.simuhome_living_room_purifier": "off",
      "switch.demo_fan": "off",
      "sensor.demo_bedroom_temperature": "30",
      "sensor.demo_study_temperature": "29",
      "switch.demo_tv": "on",
      "switch.demo_coffee": "on",
      "light.demo_night": "off",
      "switch.demo_camera": "off",
      "switch.demo_irrigation": "on",
      "binary_sensor.demo_door": "off",
      "binary_sensor.demo_motion": "off",
      "input_select.demo_home_mode": "home"
    },
    "memory": {}
  },
  "pipeline_seconds": 1.6617,
  "approval": {
    "approved": true,
    "source": "CLI --approve"
  }
}
```
