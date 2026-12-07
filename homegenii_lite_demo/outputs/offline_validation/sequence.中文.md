# sequence的完整生成与执行记录

最后修改：2026-11-27 21:45（Asia/Shanghai）

同名JSON保存本次sequence的完整生成与执行记录。模型凭据不会写入此文件；fixture与真实LLM结果按provider区分。

```json
{
  "id": "e513d56dda04",
  "query": "开门后120秒内若检测到运动就提醒，超过两分钟则不提醒。",
  "case": "sequence",
  "provider": "fixture",
  "status": "approved_demo_rule",
  "rule": {
    "name": "开门后短时间运动提醒",
    "trigger": {
      "kind": "state",
      "entity_id": [
        "binary_sensor.demo_door",
        "binary_sensor.demo_motion"
      ],
      "to": "on"
    },
    "script": "if event[\"entity_id\"] == \"binary_sensor.demo_door\":\n    memory[\"last_door\"] = event[\"time\"]\nelif event[\"entity_id\"] == \"binary_sensor.demo_motion\":\n    if event[\"time\"] - memory.get(\"last_door\", -10000) <= 120:\n        hass.services.call(\"notify\", \"demo\", {\"message\": \"开门后检测到运动\"})",
    "intent": "开门后120秒内检测到运动就提醒",
    "plan": [
      "记录开门时间",
      "监听后续运动事件",
      "仅在120秒窗口内通知"
    ]
  },
  "retrieval": {
    "selected_clusters": [
      0,
      1,
      3
    ],
    "probabilities": {
      "0": 0.36543,
      "1": 0.33259,
      "2": 0.14951,
      "3": 0.15248
    },
    "rules": [
      {
        "id": "duration",
        "cluster": 3,
        "score": 0.15415
      },
      {
        "id": "poll",
        "cluster": 0,
        "score": 0.00675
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
    "raw_chars": 773,
    "compact_chars": 395,
    "saved_ratio": 0.489,
    "metric": "字符数，非真实token数",
    "ast_equivalence": true
  },
  "prompt": {
    "system": "你是增强TAP规则生成器，只返回JSON对象，不加Markdown。\n不重复：同一个结论只说一次。不向用户反复汇报步骤，不输出emoji或无关总结。\n字段严格为name(短名称)、trigger(对象)、script(Python脚本字符串)、intent(一句话)、plan(字符串列表)。\n触发器kind只可选time/state/numeric_state/interval。\ntime包含at=HH:MM；state包含entity_id(字符串或列表)、to，可选from与for_seconds；\nnumeric_state包含entity_id、above或below，可选for_seconds；interval包含seconds。\nscript不定义函数，不import、不while、不用列表推导、lambda、异常或动态执行；使用赋值、if/elif/else、for遍历devices即可。\n可用API：hass.states.get(entity_id).state是字符串；hass.services.call(domain,service,dict)。\n已开放switch/light的turn_on/turn_off，参数只能有entity_id；notify.demo的参数只能有字符串message。\ndevices是全部设备的字典列表，字段entity_id/domain/tags/state/name；不要凭空假设标签。\nhome.weather()返回本地演示天气{rain:bool,source:demo_fixture}。\nmemory是每条规则持久化的字典，读可用memory.get(key,default)，写用memory[key]=value。\nevent包含entity_id、time(虚拟秒)，状态事件还含old_state/new_state。\n可调用float/int/str/len/sum/min/max/abs/round；可用列表、字典、运算和比较。\n使用环境里真实存在的实体和服务；只执行用户要求的操作，保留无关设备。\n查询/例子经压缩仅供参考，用户原需求为准；不要把专家例子直接照抄。\n",
    "user": "用户原始需求：开门后120秒内若检测到运动就提醒，超过两分钟则不提醒。\n专家示例（压缩）：[{\"id\":\"duration\",\"trigger\":{\"kind\":\"state\",\"entity_id\":\"binary_sensor.demo_door\",\"to\":\"on\",\"for_seconds\":120},\"script\":\"hass.services.call('notify', 'demo', {'message': '门已持续打开两分钟'})\"},{\"id\":\"poll\",\"trigger\":{\"kind\":\"interval\",\"seconds\":60},\"script\":\"if float(hass.states.get('sensor.simuhome_living_room_pm10').state) > 150:\\n    hass.services.call('notify', 'demo', {'message': '请检查空气质量'})\"}]\n家庭上下文：{\"entities\": [{\"name\": \"客厅PM10空气质量 air quality\", \"state\": \"25\", \"tags\": [], \"attributes\": {}, \"domain\": \"sensor\", \"entity_id\": \"sensor.simuhome_living_room_pm10\"}, {\"name\": \"花园浇水 irrigation\", \"state\": \"on\", \"tags\": [\"irrigation\"], \"attributes\": {}, \"domain\": \"switch\", \"entity_id\": \"switch.demo_irrigation\"}, {\"name\": \"门传感器 door\", \"state\": \"off\", \"tags\": [], \"attributes\": {}, \"domain\": \"binary_sensor\", \"entity_id\": \"binary_sensor.demo_door\"}, {\"name\": \"运动传感器 motion\", \"state\": \"off\", \"tags\": [], \"attributes\": {}, \"domain\": \"binary_sensor\", \"entity_id\": \"binary_sensor.demo_motion\"}, {\"name\": \"家庭模式 home away\", \"state\": \"home\", \"tags\": [], \"attributes\": {}, \"domain\": \"input_select\", \"entity_id\": \"input_select.demo_home_mode\"}], \"services\": {\"switch/light\": {\"turn_on/turn_off\": {\"entity_id\": \"string\"}}, \"notify.demo\": {\"message\": \"string\"}}, \"weather_adapter\": {\"returns\": {\"rain\": \"bool\"}, \"source\": \"demo_fixture\"}}"
  },
  "attempts": [
    {
      "attempt": 1,
      "candidate": {
        "name": "开门后短时间运动提醒",
        "trigger": {
          "kind": "state",
          "entity_id": [
            "binary_sensor.demo_door",
            "binary_sensor.demo_motion"
          ],
          "to": "on"
        },
        "script": "if event[\"entity_id\"] == \"binary_sensor.demo_door\":\n    memory[\"last_door\"] = event[\"time\"]\nelif event[\"entity_id\"] == \"binary_sensor.demo_motion\":\n    if event[\"time\"] - memory.get(\"last_door\", -10000) <= 120:\n        hass.services.call(\"notify\", \"demo\", {\"message\": \"开门后检测到运动\"})",
        "intent": "开门后120秒内检测到运动就提醒",
        "plan": [
          "记录开门时间",
          "监听后续运动事件",
          "仅在120秒窗口内通知"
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
        "domain": "notify",
        "service": "demo",
        "data": {
          "message": "开门后检测到运动"
        }
      }
    ],
    "context_calls": [],
    "trace": [
      {
        "time": 10,
        "event": {
          "entity_id": "binary_sensor.demo_door",
          "old_state": "off",
          "new_state": "on",
          "time": 10
        },
        "calls": [],
        "budget_left": 4989
      },
      {
        "time": 80,
        "event": {
          "entity_id": "binary_sensor.demo_motion",
          "old_state": "off",
          "new_state": "on",
          "time": 80
        },
        "calls": [
          {
            "domain": "notify",
            "service": "demo",
            "data": {
              "message": "开门后检测到运动"
            }
          }
        ],
        "budget_left": 4965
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
      "binary_sensor.demo_motion": "on",
      "input_select.demo_home_mode": "home"
    },
    "memory": {
      "last_door": 10
    }
  },
  "pipeline_seconds": 0.009,
  "approval": {
    "approved": true,
    "source": "CLI --approve"
  }
}
```
