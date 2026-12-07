# 待审阅的HA原生双产物

最后修改：2026-11-27 23:14（Asia/Shanghai）

同名JSON保存本次待审阅的HA原生双产物。模型凭据不会写入此文件；fixture与真实LLM结果按provider区分。

```json
{
  "intent": "每天23点关闭客厅电视和主灯并开启侧灯，读取客厅PM10，超过阈值则开启净化器，否则关闭净化器；默认阈值75，也支持专用演示事件传入不同阈值。",
  "plan": [
    "每天23:00触发自动化，调用python_script.homegenii_native_night。",
    "监听homegenii_native_request事件，调用同一脚本以支持演示阈值。",
    "脚本遍历电视和主灯实体并关闭。",
    "脚本开启侧灯。",
    "脚本读取PM10，无效时记录警告并跳过净化器。",
    "脚本将有效PM10转为float，与threshold比较，严格大于则开净化器，否则关净化器。",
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
  "script": "# 关闭电视和主灯\nfor entity_id in ['switch.simuhome_living_room_tv', 'switch.simuhome_living_room_main_light']:\n    hass.services.call('switch', 'turn_off', {'entity_id': entity_id}, blocking=True)\n\n# 开启侧灯\nhass.services.call('switch', 'turn_on', {'entity_id': 'switch.simuhome_living_room_side_light'}, blocking=True)\n\n# 读取PM10并处理无效状态\npm10_state = hass.states.get('sensor.simuhome_living_room_pm10')\npm10_value = None\nif pm10_state is None:\n    logger.warning('PM10传感器不存在，跳过净化器控制')\n    purifier_service = 'skipped'\nelse:\n    pm10_raw = pm10_state.state\n    if pm10_raw in ['unknown', 'unavailable']:\n        logger.warning('PM10状态无效: %s，跳过净化器控制' % pm10_raw)\n        pm10_value = pm10_raw\n        purifier_service = 'skipped'\n    else:\n        pm10_value = float(pm10_raw)\n        threshold = float(data.get('threshold', 75))\n        # 根据PM10与阈值比较控制净化器\n        if pm10_value > threshold:\n            hass.services.call('switch', 'turn_on', {'entity_id': 'switch.simuhome_living_room_purifier'}, blocking=True)\n            purifier_service = 'turn_on'\n        else:\n            hass.services.call('switch', 'turn_off', {'entity_id': 'switch.simuhome_living_room_purifier'}, blocking=True)\n            purifier_service = 'turn_off'\n\n# 输出结果\noutput['pm10'] = pm10_value\noutput['threshold'] = float(data.get('threshold', 75))\noutput['purifier_service'] = purifier_service"
}
```
