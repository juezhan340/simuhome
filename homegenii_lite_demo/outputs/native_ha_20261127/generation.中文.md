# 原生HA真实模型生成与纠错记录

最后修改：2026-11-27 22:56（Asia/Shanghai）

同名JSON保存本次原生HA真实模型生成与纠错记录。模型凭据不会写入此文件；fixture与真实LLM结果按provider区分。

```json
{
  "query": "每天23点关闭客厅电视和主灯，开启侧灯；读取客厅PM10，超过阈值则开净化器，否则关净化器。默认阈值75；也允许专用演示事件传入不同阈值，以便立即验收两个分支。",
  "provider": "llm",
  "context": {
    "switch.simuhome_living_room_tv": {
      "state": "on",
      "name": "TV TV"
    },
    "switch.simuhome_living_room_main_light": {
      "state": "on",
      "name": "Dimmable Light Dimmable Light"
    },
    "switch.simuhome_living_room_side_light": {
      "state": "on",
      "name": "On/Off Light On/Off Light"
    },
    "switch.simuhome_living_room_purifier": {
      "state": "on",
      "name": "Air Purifier Air Purifier"
    },
    "sensor.simuhome_living_room_pm10": {
      "state": "25",
      "name": "living_room PM10"
    }
  },
  "retrieval": {
    "selected_clusters": [
      0,
      1,
      3
    ],
    "probabilities": {
      "0": 0.40219,
      "1": 0.33914,
      "2": 0.129,
      "3": 0.12966
    },
    "rules": [
      {
        "id": "air",
        "cluster": 0,
        "score": 0.08499
      },
      {
        "id": "poll",
        "cluster": 0,
        "score": 0.06379
      }
    ]
  },
  "compression": {
    "raw_chars": 1249,
    "compact_chars": 457,
    "ast_equivalence": true
  },
  "prompt": {
    "system": "你生成可直接由Home Assistant官方automation与python_script执行的两份产物，只返回JSON。\n不重复：每个结论只说一次；不要汇报过程、不要emoji或无关总结。\n字段严格为intent(中文字符串)、plan(中文字符串列表)、automation(HA原生配置对象)、script(Python字符串)。\nautomation只能有alias/triggers/conditions/actions/mode；mode=single；conditions=[]。\ntriggers严格包含两个：{\"trigger\":\"time\",\"at\":\"23:00:00\"} 和\n{\"trigger\":\"event\",\"event_type\":\"homegenii_native_request\"}。\nactions严格只有[{\"action\":\"python_script.homegenii_native_night\"}]。宿主会补充参数和验收事件。\n脚本使用HA内置hass、data、output、logger。不使用devices、memory、home或任何示例里的虚构实体。\n脚本先用for遍历电视和主灯实体并关闭，再开启侧灯，再读PM10；unknown/unavailable或没有对象时记录警告并跳过净化器。\n有效PM10用float转换；threshold=float(data.get(\"threshold\",75))，严格大于才开启，否则关闭。\n调用hass.services.call(\"switch\",\"turn_off\"或\"turn_on\",{\"entity_id\":...},blocking=True)。\n只使用上下文里的四个开关与一个PM10实体；不修改传感器，不调用其他设备。\n脚本不import、不定义函数、不while、不异常处理、不推导式、不动态执行；使用赋值、for、if/elif/else、字典、列表。\n只准调用hass.states.get、hass.services.call、data.get、float和logger.warning。\noutput需要包含pm10(有效时float，无效时原值或None)、threshold(float)、purifier_service(turn_on/turn_off/skipped)。\n每个逻辑模块至少一行中文注释。专家示例仅提供思路，真实上下文优先。",
    "user": "用户需求：每天23点关闭客厅电视和主灯，开启侧灯；读取客厅PM10，超过阈值则开净化器，否则关净化器。默认阈值75；也允许专用演示事件传入不同阈值，以便立即验收两个分支。\n真实HA实体：{\"switch.simuhome_living_room_tv\": {\"state\": \"on\", \"name\": \"TV TV\"}, \"switch.simuhome_living_room_main_light\": {\"state\": \"on\", \"name\": \"Dimmable Light Dimmable Light\"}, \"switch.simuhome_living_room_side_light\": {\"state\": \"on\", \"name\": \"On/Off Light On/Off Light\"}, \"switch.simuhome_living_room_purifier\": {\"state\": \"on\", \"name\": \"Air Purifier Air Purifier\"}, \"sensor.simuhome_living_room_pm10\": {\"state\": \"25\", \"name\": \"living_room PM10\"}}\n检索示例：[{\"description\":\"空气质量 PM10 净化 purifier threshold 条件分支 conditional\",\"script\":\"if hass.states.get('switch.simuhome_living_room_purifier').state == 'off':\\n    hass.services.call('switch', 'turn_on', {'entity_id': 'switch.simuhome_living_room_purifier'})\"},{\"description\":\"轮询 每分钟 状态 温度 通知 polling interval\",\"script\":\"if float(hass.states.get('sensor.simuhome_living_room_pm10').state) > 150:\\n    hass.services.call('notify', 'demo', {'message': '请检查空气质量'})\"}]"
  },
  "attempts": [
    {
      "attempt": 1,
      "candidate": {
        "intent": "每天23点关闭客厅电视和主灯并开启侧灯，读取客厅PM10，超过阈值则开启净化器，否则关闭净化器；默认阈值75，也支持专用演示事件传入不同阈值。",
        "plan": [
          "每天23:00触发自动化，调用python_script.homegenii_native_night。",
          "监听homegenii_native_request事件，调用同一脚本以支持演示阈值。",
          "脚本遍历电视和主灯实体并关闭。",
          "脚本开启侧灯。",
          "脚本读取PM10，无效时记录警告并跳过净化器。",
          "脚本将有效PM10转为float，与阈值比较，严格大于则开启净化器，否则关闭。",
          "输出pm10、threshold和purifier_service。"
        ],
        "automation": {
          "alias": "夜间客厅设备与空气净化控制",
          "triggers": [
            {
              "trigger": "time",
              "at": "23:00:00"
            },
            {
              "trigger": "event",
              "event_type": "homegenii_native_request"
            }
          ],
          "conditions": [],
          "actions": [
            {
              "action": "python_script.homegenii_native_night"
            }
          ],
          "mode": "single"
        },
        "script": "# 关闭电视和主灯\nfor entity_id in ['switch.simuhome_living_room_tv', 'switch.simuhome_living_room_main_light']:\n    hass.services.call('switch', 'turn_off', {'entity_id': entity_id}, blocking=True)\n\n# 开启侧灯\nhass.services.call('switch', 'turn_on', {'entity_id': 'switch.simuhome_living_room_side_light'}, blocking=True)\n\n# 读取PM10并处理无效状态\npm10_entity = hass.states.get('sensor.simuhome_living_room_pm10')\npm10_value = None\npm10_valid = False\nif pm10_entity is None:\n    logger.warning('PM10实体不存在，跳过净化器控制')\nelse:\n    pm10_raw = pm10_entity.state\n    if pm10_raw in ['unknown', 'unavailable']:\n        logger.warning('PM10状态无效: %s，跳过净化器控制', pm10_raw)\n        pm10_value = pm10_raw\n    else:\n        pm10_value = float(pm10_raw)\n        pm10_valid = True\n\n# 阈值与净化器控制\nthreshold = float(data.get('threshold', 75))\npurifier_service = 'skipped'\nif pm10_valid:\n    if pm10_value > threshold:\n        hass.services.call('switch', 'turn_on', {'entity_id': 'switch.simuhome_living_room_purifier'}, blocking=True)\n        purifier_service = 'turn_on'\n    else:\n        hass.services.call('switch', 'turn_off', {'entity_id': 'switch.simuhome_living_room_purifier'}, blocking=True)\n        purifier_service = 'turn_off'\n\n# 输出结果\noutput['pm10'] = pm10_value\noutput['threshold'] = threshold\noutput['purifier_service'] = purifier_service\nhass.services.call(\"switch\",\"nonexistent\", {\"entity_id\":\"switch.simuhome_living_room_tv\"},blocking=True)\n"
      },
      "model": {
        "provider": "llm",
        "model": "deepseek-flash",
        "seconds": 2.829,
        "usage": {
          "prompt_tokens": 801,
          "completion_tokens": 667,
          "total_tokens": 1468,
          "prompt_tokens_details": {
            "cached_tokens": 0
          },
          "prompt_cache_hit_tokens": 0,
          "prompt_cache_miss_tokens": 801
        }
      },
      "fault_injected": true,
      "error": "ValueError: 服务名必须为固定turn_on或turn_off"
    },
    {
      "attempt": 2,
      "candidate": {
        "intent": "每天23点关闭客厅电视和主灯并开启侧灯，读取客厅PM10，超过阈值则开启净化器，否则关闭净化器；默认阈值75，也支持专用演示事件传入不同阈值。",
        "plan": [
          "每天23:00触发自动化，调用python_script.homegenii_native_night。",
          "监听homegenii_native_request事件，调用同一脚本以支持演示阈值。",
          "脚本遍历电视和主灯实体并关闭。",
          "脚本开启侧灯。",
          "脚本读取PM10，无效时记录警告并跳过净化器。",
          "脚本将有效PM10转为float，与阈值比较，严格大于则开启净化器，否则关闭。",
          "输出pm10、threshold和purifier_service。"
        ],
        "automation": {
          "alias": "夜间客厅设备与空气净化控制",
          "triggers": [
            {
              "trigger": "time",
              "at": "23:00:00"
            },
            {
              "trigger": "event",
              "event_type": "homegenii_native_request"
            }
          ],
          "conditions": [],
          "actions": [
            {
              "action": "python_script.homegenii_native_night"
            }
          ],
          "mode": "single"
        },
        "script": "# 关闭电视和主灯\nfor entity_id in ['switch.simuhome_living_room_tv', 'switch.simuhome_living_room_main_light']:\n    hass.services.call('switch', 'turn_off', {'entity_id': entity_id}, blocking=True)\n\n# 开启侧灯\nhass.services.call('switch', 'turn_on', {'entity_id': 'switch.simuhome_living_room_side_light'}, blocking=True)\n\n# 读取PM10并处理无效状态\npm10_entity = hass.states.get('sensor.simuhome_living_room_pm10')\npm10_value = None\npm10_valid = False\nif pm10_entity is None:\n    logger.warning('PM10实体不存在，跳过净化器控制')\nelse:\n    pm10_raw = pm10_entity.state\n    if pm10_raw in ['unknown', 'unavailable']:\n        logger.warning('PM10状态无效: %s，跳过净化器控制', pm10_raw)\n        pm10_value = pm10_raw\n    else:\n        pm10_value = float(pm10_raw)\n        pm10_valid = True\n\n# 阈值与净化器控制\nthreshold = float(data.get('threshold', 75))\npurifier_service = 'skipped'\nif pm10_valid:\n    if pm10_value > threshold:\n        hass.services.call('switch', 'turn_on', {'entity_id': 'switch.simuhome_living_room_purifier'}, blocking=True)\n        purifier_service = 'turn_on'\n    else:\n        hass.services.call('switch', 'turn_off', {'entity_id': 'switch.simuhome_living_room_purifier'}, blocking=True)\n        purifier_service = 'turn_off'\n\n# 输出结果\noutput['pm10'] = pm10_value\noutput['threshold'] = threshold\noutput['purifier_service'] = purifier_service\n"
      },
      "model": {
        "provider": "llm",
        "model": "deepseek-flash",
        "seconds": 2.6195,
        "usage": {
          "prompt_tokens": 1560,
          "completion_tokens": 692,
          "total_tokens": 2252,
          "prompt_tokens_details": {
            "cached_tokens": 768
          },
          "prompt_cache_hit_tokens": 768,
          "prompt_cache_miss_tokens": 792
        }
      },
      "fault_injected": false,
      "validation": {
        "schema": "passed",
        "entities": "passed",
        "restricted_calls": "passed"
      },
      "official_compile": {
        "errors": [],
        "warnings": []
      }
    }
  ],
  "candidate": {
    "intent": "每天23点关闭客厅电视和主灯并开启侧灯，读取客厅PM10，超过阈值则开启净化器，否则关闭净化器；默认阈值75，也支持专用演示事件传入不同阈值。",
    "plan": [
      "每天23:00触发自动化，调用python_script.homegenii_native_night。",
      "监听homegenii_native_request事件，调用同一脚本以支持演示阈值。",
      "脚本遍历电视和主灯实体并关闭。",
      "脚本开启侧灯。",
      "脚本读取PM10，无效时记录警告并跳过净化器。",
      "脚本将有效PM10转为float，与阈值比较，严格大于则开启净化器，否则关闭。",
      "输出pm10、threshold和purifier_service。"
    ],
    "automation": {
      "alias": "夜间客厅设备与空气净化控制",
      "triggers": [
        {
          "trigger": "time",
          "at": "23:00:00"
        },
        {
          "trigger": "event",
          "event_type": "homegenii_native_request"
        }
      ],
      "conditions": [],
      "actions": [
        {
          "action": "python_script.homegenii_native_night"
        }
      ],
      "mode": "single"
    },
    "script": "# 关闭电视和主灯\nfor entity_id in ['switch.simuhome_living_room_tv', 'switch.simuhome_living_room_main_light']:\n    hass.services.call('switch', 'turn_off', {'entity_id': entity_id}, blocking=True)\n\n# 开启侧灯\nhass.services.call('switch', 'turn_on', {'entity_id': 'switch.simuhome_living_room_side_light'}, blocking=True)\n\n# 读取PM10并处理无效状态\npm10_entity = hass.states.get('sensor.simuhome_living_room_pm10')\npm10_value = None\npm10_valid = False\nif pm10_entity is None:\n    logger.warning('PM10实体不存在，跳过净化器控制')\nelse:\n    pm10_raw = pm10_entity.state\n    if pm10_raw in ['unknown', 'unavailable']:\n        logger.warning('PM10状态无效: %s，跳过净化器控制', pm10_raw)\n        pm10_value = pm10_raw\n    else:\n        pm10_value = float(pm10_raw)\n        pm10_valid = True\n\n# 阈值与净化器控制\nthreshold = float(data.get('threshold', 75))\npurifier_service = 'skipped'\nif pm10_valid:\n    if pm10_value > threshold:\n        hass.services.call('switch', 'turn_on', {'entity_id': 'switch.simuhome_living_room_purifier'}, blocking=True)\n        purifier_service = 'turn_on'\n    else:\n        hass.services.call('switch', 'turn_off', {'entity_id': 'switch.simuhome_living_room_purifier'}, blocking=True)\n        purifier_service = 'turn_off'\n\n# 输出结果\noutput['pm10'] = pm10_value\noutput['threshold'] = threshold\noutput['purifier_service'] = purifier_service\n"
  },
  "status": "validated_pending_approval"
}
```
