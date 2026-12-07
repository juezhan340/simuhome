# duration的完整生成与执行记录

最后修改：2026-11-27 21:46（Asia/Shanghai）

同名JSON保存本次duration的完整生成与执行记录。模型凭据不会写入此文件；fixture与真实LLM结果按provider区分。

```json
{
  "id": "5186da8ca7ed",
  "query": "门持续打开120秒后提醒我，中途关闭则取消提醒。",
  "case": "duration",
  "provider": "llm",
  "status": "approved_demo_rule",
  "rule": {
    "name": "门开超时提醒",
    "trigger": {
      "kind": "state",
      "entity_id": "binary_sensor.demo_door",
      "to": "on",
      "for_seconds": 120
    },
    "script": "hass.services.call('notify', 'demo', {'message': '门已持续打开两分钟'})",
    "intent": "门持续打开120秒后发送提醒，中途关闭则因状态未保持而自动取消。",
    "plan": [
      "监听门传感器变为on并保持120秒",
      "触发时调用notify.demo发送提醒",
      "若期间门关闭则状态条件不满足，不发送提醒"
    ]
  },
  "retrieval": {
    "selected_clusters": [
      0,
      1,
      3
    ],
    "probabilities": {
      "0": 0.3626,
      "1": 0.33484,
      "2": 0.13418,
      "3": 0.16838
    },
    "rules": [
      {
        "id": "duration",
        "cluster": 3,
        "score": 0.27147
      },
      {
        "id": "night",
        "cluster": 1,
        "score": 0.01198
      }
    ]
  },
  "context": {
    "entities": [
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
    "raw_chars": 945,
    "compact_chars": 530,
    "saved_ratio": 0.4392,
    "metric": "字符数，非真实token数",
    "ast_equivalence": true
  },
  "prompt": {
    "system": "你是增强TAP规则生成器，只返回JSON对象，不加Markdown。\n不重复：同一个结论只说一次。不向用户反复汇报步骤，不输出emoji或无关总结。\n字段严格为name(短名称)、trigger(对象)、script(Python脚本字符串)、intent(一句话)、plan(字符串列表)。\n触发器kind只可选time/state/numeric_state/interval。\ntime包含at=HH:MM；state包含entity_id(字符串或列表)、to，可选from与for_seconds；\nnumeric_state包含entity_id、above或below，可选for_seconds；interval包含seconds。\nscript不定义函数，不import、不while、不用列表推导、lambda、异常或动态执行；使用赋值、if/elif/else、for遍历devices即可。\n可用API：hass.states.get(entity_id).state是字符串；hass.services.call(domain,service,dict)。\n已开放switch/light的turn_on/turn_off，参数只能有entity_id；notify.demo的参数只能有字符串message。\ndevices是全部设备的字典列表，字段entity_id/domain/tags/state/name；不要凭空假设标签。\nhome.weather()返回本地演示天气{rain:bool,source:demo_fixture}。\nmemory是每条规则持久化的字典，读可用memory.get(key,default)，写用memory[key]=value。\nevent包含entity_id、time(虚拟秒)，状态事件还含old_state/new_state。\n可调用float/int/str/len/sum/min/max/abs/round；可用列表、字典、运算和比较。\n使用环境里真实存在的实体和服务；只执行用户要求的操作，保留无关设备。\n查询/例子经压缩仅供参考，用户原需求为准；不要把专家例子直接照抄。\n",
    "user": "用户原始需求：门持续打开120秒后提醒我，中途关闭则取消提醒。\n专家示例（压缩）：[{\"id\":\"duration\",\"trigger\":{\"kind\":\"state\",\"entity_id\":\"binary_sensor.demo_door\",\"to\":\"on\",\"for_seconds\":120},\"script\":\"hass.services.call('notify', 'demo', {'message': '门已持续打开两分钟'})\"},{\"id\":\"night\",\"trigger\":{\"kind\":\"time\",\"at\":\"23:00\"},\"script\":\"for item in devices:\\n    if 'nonessential' in item['tags']:\\n        hass.services.call(item['domain'], 'turn_off', {'entity_id': item['entity_id']})\\n    elif 'essential' in item['tags']:\\n        hass.services.call(item['domain'], 'turn_on', {'entity_id': item['entity_id']})\"}]\n家庭上下文：{\"entities\": [{\"name\": \"花园浇水 irrigation\", \"state\": \"on\", \"tags\": [\"irrigation\"], \"attributes\": {}, \"domain\": \"switch\", \"entity_id\": \"switch.demo_irrigation\"}, {\"name\": \"门传感器 door\", \"state\": \"off\", \"tags\": [], \"attributes\": {}, \"domain\": \"binary_sensor\", \"entity_id\": \"binary_sensor.demo_door\"}, {\"name\": \"运动传感器 motion\", \"state\": \"off\", \"tags\": [], \"attributes\": {}, \"domain\": \"binary_sensor\", \"entity_id\": \"binary_sensor.demo_motion\"}, {\"name\": \"家庭模式 home away\", \"state\": \"home\", \"tags\": [], \"attributes\": {}, \"domain\": \"input_select\", \"entity_id\": \"input_select.demo_home_mode\"}], \"services\": {\"switch/light\": {\"turn_on/turn_off\": {\"entity_id\": \"string\"}}, \"notify.demo\": {\"message\": \"string\"}}, \"weather_adapter\": {\"returns\": {\"rain\": \"bool\"}, \"source\": \"demo_fixture\"}}"
  },
  "attempts": [
    {
      "attempt": 1,
      "candidate": {
        "name": "门开超时提醒",
        "trigger": {
          "kind": "state",
          "entity_id": "binary_sensor.demo_door",
          "to": "on",
          "for_seconds": 120
        },
        "script": "hass.services.call('notify', 'demo', {'message': '门已持续打开两分钟'})",
        "intent": "门持续打开120秒后发送提醒，中途关闭则因状态未保持而自动取消。",
        "plan": [
          "监听门传感器变为on并保持120秒",
          "触发时调用notify.demo发送提醒",
          "若期间门关闭则状态条件不满足，不发送提醒"
        ]
      },
      "model": {
        "provider": "llm",
        "model": "deepseek-flash",
        "seconds": 2.0269,
        "usage": {
          "prompt_tokens": 814,
          "completion_tokens": 123,
          "total_tokens": 937,
          "prompt_tokens_details": {
            "cached_tokens": 256
          },
          "prompt_cache_hit_tokens": 256,
          "prompt_cache_miss_tokens": 558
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
          "message": "门已持续打开两分钟"
        }
      }
    ],
    "context_calls": [],
    "trace": [
      {
        "time": 130,
        "event": {
          "entity_id": "binary_sensor.demo_door",
          "old_state": "off",
          "new_state": "on",
          "time": 130
        },
        "calls": [
          {
            "domain": "notify",
            "service": "demo",
            "data": {
              "message": "门已持续打开两分钟"
            }
          }
        ],
        "budget_left": 4990
      }
    ],
    "final_states": {
      "sensor.simuhome_living_room_pm10": "25",
      "switch.simuhome_living_room_purifier": "off",
      "switch.demo_fan": "off",
      "sensor.demo_bedroom_temperature": "30",
      "sensor.demo_study_temperature": "29",
      "switch.demo_tv": "on",
      "switch.demo_coffee": "on",
      "light.demo_night": "off",
      "switch.demo_camera": "off",
      "switch.demo_irrigation": "on",
      "binary_sensor.demo_door": "on",
      "binary_sensor.demo_motion": "off",
      "input_select.demo_home_mode": "home"
    },
    "memory": {}
  },
  "pipeline_seconds": 2.041,
  "approval": {
    "approved": true,
    "source": "CLI --approve"
  }
}
```
