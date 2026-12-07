# 已批准Demo规则

最后修改：2026-11-27 21:51（Asia/Shanghai）

同名JSON保存本次已批准Demo规则。模型凭据不会写入此文件；fixture与真实LLM结果按provider区分。

```json
{
  "f53aac8f3cdd": {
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
  "fda2ef603201": {
    "name": "夜间非必要设备关闭",
    "trigger": {
      "kind": "time",
      "at": "23:00"
    },
    "script": "for item in devices:\n    if 'nonessential' in item['tags']:\n        hass.services.call(item['domain'], 'turn_off', {'entity_id': item['entity_id']})\n    elif 'essential' in item['tags']:\n        hass.services.call(item['domain'], 'turn_on', {'entity_id': item['entity_id']})",
    "intent": "每天23点关闭所有非必要设备，并保持夜灯和安防设备开启。",
    "plan": [
      "遍历所有设备",
      "对带nonessential标签的设备调用turn_off",
      "对带essential标签的设备调用turn_on"
    ]
  }
}
```
