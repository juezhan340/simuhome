# 25条参考规则快照

最后修改：2026-11-27 23:14（Asia/Shanghai）

输入：fixtures.expert_rules()。输出：本次索引实际采用的25条规则。仅为参考库，单条包含目标、模式、触发方式、意图和完整源码；没有把新增模拟设备安装进真实HA。

## 1. air：空气质量超标开启净化器

目标：health；控制模式：conditional_loop。空气超标时启动关闭中的净化器。

触发器：`{"kind": "numeric_state", "entity_id": "sensor.simuhome_living_room_pm10", "above": 75}`

```python
# 中文：独立编写的参考规则：空气质量超标开启净化器
if hass.states.get("switch.simuhome_living_room_purifier").state == "off":
    hass.services.call("switch", "turn_on", {"entity_id": "switch.simuhome_living_room_purifier"})
```

## 2. night：夜间节能并保留必要设备

目标：efficiency；控制模式：conditional_loop。23点关闭非必要设备，保留夜灯和安防。

触发器：`{"kind": "time", "at": "23:00"}`

```python
# 中文：独立编写的参考规则：夜间节能并保留必要设备
for item in devices:
    if "nonessential" in item["tags"]:
        hass.services.call(item["domain"], "turn_off", {"entity_id": item["entity_id"]})
    elif "essential" in item["tags"]:
        hass.services.call(item["domain"], "turn_on", {"entity_id": item["entity_id"]})
```

## 3. average：按平均温度控制风扇

目标：health；控制模式：aggregation。晚上按卧室和书房平均温度调风扇。

触发器：`{"kind": "time", "at": "20:00"}`

```python
# 中文：独立编写的参考规则：按平均温度控制风扇
temps = [float(hass.states.get("sensor.demo_bedroom_temperature").state),
         float(hass.states.get("sensor.demo_study_temperature").state)]
avg = sum(temps) / len(temps)
if avg > 28:
    hass.services.call("switch", "turn_on", {"entity_id": "switch.demo_fan"})
else:
    hass.services.call("switch", "turn_off", {"entity_id": "switch.demo_fan"})
```

## 4. sequence：开门后短时间运动提醒

目标：safety；控制模式：event_sequence。开门后120秒内检测到运动就提醒。

触发器：`{"kind": "state", "entity_id": ["binary_sensor.demo_door", "binary_sensor.demo_motion"], "to": "on"}`

```python
# 中文：独立编写的参考规则：开门后短时间运动提醒
if event["entity_id"] == "binary_sensor.demo_door":
    memory["last_door"] = event["time"]
elif event["entity_id"] == "binary_sensor.demo_motion":
    if event["time"] - memory.get("last_door", -10000) <= 120:
        hass.services.call("notify", "demo", {"message": "开门后检测到运动"})
```

## 5. duration：门持续打开提醒

目标：safety；控制模式：poll_timeout。门持续打开120秒提醒。

触发器：`{"kind": "state", "entity_id": "binary_sensor.demo_door", "to": "on", "for_seconds": 120}`

```python
# 中文：独立编写的参考规则：门持续打开提醒
hass.services.call("notify", "demo", {"message": "门已持续打开两分钟"})
```

## 6. weather：根据天气调整浇水

目标：efficiency；控制模式：conditional_loop。早上6点根据天气关闭或开启浇水。

触发器：`{"kind": "time", "at": "06:00"}`

```python
# 中文：独立编写的参考规则：根据天气调整浇水
forecast = home.weather()
for item in devices:
    if "irrigation" in item["tags"]:
        if forecast["rain"]:
            hass.services.call("switch", "turn_off", {"entity_id": item["entity_id"]})
        else:
            hass.services.call("switch", "turn_on", {"entity_id": item["entity_id"]})
```

## 7. away：切换离家模式

目标：efficiency；控制模式：state_machine。进入离家模式时关闭非必要设备。

触发器：`{"kind": "state", "entity_id": "input_select.demo_home_mode", "to": "away"}`

```python
# 中文：独立编写的参考规则：切换离家模式
memory["mode"] = "away"
for item in devices:
    if "nonessential" in item["tags"]:
        hass.services.call(item["domain"], "turn_off", {"entity_id": item["entity_id"]})
```

## 8. poll：每分钟检查空气质量

目标：health；控制模式：poll_timeout。每分钟检查PM10并在严重超标时提醒。

触发器：`{"kind": "interval", "seconds": 60}`

```python
# 中文：独立编写的参考规则：每分钟检查空气质量
if float(hass.states.get("sensor.simuhome_living_room_pm10").state) > 150:
    hass.services.call("notify", "demo", {"message": "请检查空气质量"})
```

## 9. return_home：回家模式开启欢迎灯

目标：personalization；控制模式：state_machine。仅从离家切回居家时开启欢迎设备。

触发器：`{"kind": "state", "entity_id": "input_select.demo_home_mode", "from": "away", "to": "home"}`

```python
# 中文：独立编写的参考规则：回家模式开启欢迎灯
memory["mode"] = "home"
for item in devices:
    if "welcome" in item["tags"]:
        hass.services.call(item["domain"], "turn_on", {"entity_id": item["entity_id"]})
```

## 10. sleep_mode：进入睡眠模式

目标：personalization；控制模式：state_machine。进入睡眠模式关闭非必要设备并保留夜灯。

触发器：`{"kind": "state", "entity_id": "input_select.demo_home_mode", "to": "sleep"}`

```python
# 中文：独立编写的参考规则：进入睡眠模式
memory["mode"] = "sleep"
for item in devices:
    if "nonessential" in item["tags"]:
        hass.services.call(item["domain"], "turn_off", {"entity_id": item["entity_id"]})
hass.services.call("light", "turn_on", {"entity_id": "light.demo_night"})
```

## 11. vacation_mode：度假模式的设备策略

目标：efficiency；控制模式：state_machine。度假时关电暖器，并按天气决定花园浇水。

触发器：`{"kind": "state", "entity_id": "input_select.demo_home_mode", "to": "vacation"}`

```python
# 中文：独立编写的参考规则：度假模式的设备策略
memory["mode"] = "vacation"
for item in devices:
    if "vacation_off" in item["tags"]:
        hass.services.call(item["domain"], "turn_off", {"entity_id": item["entity_id"]})
forecast = home.weather()
if forecast["rain"]:
    hass.services.call("switch", "turn_off", {"entity_id": "switch.demo_irrigation"})
else:
    hass.services.call("switch", "turn_on", {"entity_id": "switch.demo_irrigation"})
```

## 12. guest_mode：访客模式与隐私

目标：personalization；控制模式：state_machine。访客模式开启玄关照明，并按用户选择关闭室内摄像头。

触发器：`{"kind": "state", "entity_id": "input_select.demo_home_mode", "to": "guest"}`

```python
# 中文：独立编写的参考规则：访客模式与隐私
memory["mode"] = "guest"
for item in devices:
    if "guest" in item["tags"]:
        hass.services.call(item["domain"], "turn_on", {"entity_id": item["entity_id"]})
hass.services.call("switch", "turn_off", {"entity_id": "switch.demo_camera"})
```

## 13. vacancy_delay：无人五分钟关闭设备

目标：efficiency；控制模式：poll_timeout。连续无运动五分钟再关电视与夜灯，有运动则取消计时。

触发器：`{"kind": "state", "entity_id": "binary_sensor.demo_motion", "to": "off", "for_seconds": 300}`

```python
# 中文：独立编写的参考规则：无人五分钟关闭设备
hass.services.call("switch", "turn_off", {"entity_id": "switch.demo_tv"})
hass.services.call("light", "turn_off", {"entity_id": "light.demo_night"})
```

## 14. humidity_duration：持续高湿再除湿

目标：health；控制模式：poll_timeout。湿度持续大于65达到两分钟才开除湿机。

触发器：`{"kind": "numeric_state", "entity_id": "sensor.demo_humidity", "above": 65, "for_seconds": 120}`

```python
# 中文：独立编写的参考规则：持续高湿再除湿
hass.services.call("switch", "turn_on", {"entity_id": "switch.demo_dehumidifier"})
```

## 15. air_reminder：空气提醒带冷却

目标：health；控制模式：poll_timeout。每分钟检查空气，偏高时提醒，但十分钟内不重复。

触发器：`{"kind": "interval", "seconds": 60}`

```python
# 中文：独立编写的参考规则：空气提醒带冷却
pm10 = float(hass.states.get("sensor.simuhome_living_room_pm10").state)
last = memory.get("last_notice", -10000)
if pm10 > 150 and event["time"] - last >= 600:
    hass.services.call("notify", "demo", {"message": "空气质量持续偏高，请检查"})
    memory["last_notice"] = event["time"]
```

## 16. double_motion：短时间两次运动开灯

目标：personalization；控制模式：event_sequence。20秒内连续两次运动上升沿触发玄关灯，配对后清空。

触发器：`{"kind": "state", "entity_id": "binary_sensor.demo_motion", "to": "on"}`

```python
# 中文：独立编写的参考规则：短时间两次运动开灯
previous = memory.get("first_motion", -10000)
gap = event["time"] - previous
if gap > 0 and gap <= 20:
    hass.services.call("light", "turn_on", {"entity_id": "light.demo_hall"})
    memory["first_motion"] = -10000
else:
    memory["first_motion"] = event["time"]
```

## 17. door_night_light：夜间开门后运动开灯

目标：personalization；控制模式：event_sequence。22点到次日6点，开门后90秒内运动才开玄关灯。

触发器：`{"kind": "state", "entity_id": ["binary_sensor.demo_door", "binary_sensor.demo_motion"], "to": "on"}`

```python
# 中文：独立编写的参考规则：夜间开门后运动开灯
if event["entity_id"] == "binary_sensor.demo_door":
    memory["door_time"] = event["time"]
elif event["entity_id"] == "binary_sensor.demo_motion":
    gap = event["time"] - memory.get("door_time", -10000)
    clock = event["time"] % 86400
    if gap > 0 and gap <= 90 and (clock >= 79200 or clock < 21600):
        hass.services.call("light", "turn_on", {"entity_id": "light.demo_hall"})
        memory["door_time"] = -10000
```

## 18. departure_sequence：运动后关门提醒检查

目标：safety；控制模式：event_sequence。运动结束后60秒内关门时提醒检查，不把这个线索当作确定离家。

触发器：`{"kind": "state", "entity_id": ["binary_sensor.demo_motion", "binary_sensor.demo_door"], "to": "off"}`

```python
# 中文：独立编写的参考规则：运动后关门提醒检查
if event["entity_id"] == "binary_sensor.demo_motion":
    memory["motion_end"] = event["time"]
elif event["entity_id"] == "binary_sensor.demo_door":
    gap = event["time"] - memory.get("motion_end", -10000)
    if gap > 0 and gap <= 60:
        hass.services.call("notify", "demo", {"message": "检测到运动结束后关门，请核对离家设备"})
        memory["motion_end"] = -10000
```

## 19. coffee_after_return：回家后运动再开咖啡机

目标：personalization；控制模式：event_sequence。到家传感器先报告到家，三分钟内再运动且仍为居家模式才开咖啡机，每次只用一次。

触发器：`{"kind": "state", "entity_id": ["binary_sensor.demo_presence", "binary_sensor.demo_motion"], "to": "on"}`

```python
# 中文：独立编写的参考规则：回家后运动再开咖啡机
if event["entity_id"] == "binary_sensor.demo_presence":
    memory["return_time"] = event["time"]
elif event["entity_id"] == "binary_sensor.demo_motion":
    gap = event["time"] - memory.get("return_time", -10000)
    if gap > 0 and gap <= 180 and hass.states.get("input_select.demo_home_mode").state == "home":
        hass.services.call("switch", "turn_on", {"entity_id": "switch.demo_coffee"})
        memory["return_time"] = -10000
```

## 20. max_temperature：按最高室温开风扇

目标：health；控制模式：aggregation。14点取两室最高温，大于30开风扇，否则关。

触发器：`{"kind": "time", "at": "14:00"}`

```python
# 中文：独立编写的参考规则：按最高室温开风扇
values = [float(hass.states.get("sensor.demo_bedroom_temperature").state), float(hass.states.get("sensor.demo_study_temperature").state)]
if max(values) > 30:
    hass.services.call("switch", "turn_on", {"entity_id": "switch.demo_fan"})
else:
    hass.services.call("switch", "turn_off", {"entity_id": "switch.demo_fan"})
```

## 21. temperature_difference：按内外温差辅助通风

目标：efficiency；控制模式：aggregation。18点室内平均温比室外高至少3度且室外不低于18度才开风扇。

触发器：`{"kind": "time", "at": "18:00"}`

```python
# 中文：独立编写的参考规则：按内外温差辅助通风
inside = (float(hass.states.get("sensor.demo_bedroom_temperature").state) + float(hass.states.get("sensor.demo_study_temperature").state)) / 2
outside = float(hass.states.get("sensor.demo_outdoor_temperature").state)
if inside - outside >= 3 and outside >= 18:
    hass.services.call("switch", "turn_on", {"entity_id": "switch.demo_fan"})
else:
    hass.services.call("switch", "turn_off", {"entity_id": "switch.demo_fan"})
```

## 22. presence_vote：多传感器多数提醒

目标：safety；控制模式：aggregation。每30秒统计三路运动，至少两路从不满足变为满足时提醒一次。

触发器：`{"kind": "interval", "seconds": 30}`

```python
# 中文：独立编写的参考规则：多传感器多数提醒
votes = 0
for entity_id in ["binary_sensor.demo_motion", "binary_sensor.demo_motion_2", "binary_sensor.demo_motion_3"]:
    if hass.states.get(entity_id).state == "on":
        votes = votes + 1
active = votes >= 2
if active and not memory.get("occupied", False):
    hass.services.call("notify", "demo", {"message": "至少两个传感器报告运动，请核对"})
memory["occupied"] = active
```

## 23. power_budget：总功率超限关闭低优先设备

目标：efficiency；控制模式：aggregation。每分钟汇总电视与咖啡机功率，超过1000时仅关低优先级咖啡机。

触发器：`{"kind": "interval", "seconds": 60}`

```python
# 中文：独立编写的参考规则：总功率超限关闭低优先设备
total = float(hass.states.get("sensor.demo_tv_power").state) + float(hass.states.get("sensor.demo_coffee_power").state)
memory["last_total"] = total
if total > 1000 and hass.states.get("switch.demo_coffee").state == "on":
    hass.services.call("switch", "turn_off", {"entity_id": "switch.demo_coffee"})
```

## 24. smoke_shutdown：烟雾事件关闭指定组并通知

目标：safety；控制模式：conditional_loop。模拟烟雾事件关闭用户指定组并提醒，保留照明和安防。

触发器：`{"kind": "state", "entity_id": "binary_sensor.demo_smoke", "to": "on"}`

```python
# 中文：独立编写的参考规则：烟雾事件关闭指定组并通知
for item in devices:
    if "nonessential" in item["tags"]:
        hass.services.call(item["domain"], "turn_off", {"entity_id": item["entity_id"]})
hass.services.call("notify", "demo", {"message": "烟雾事件：已关闭演示指定组，请人工核查"})
```

## 25. leak_protection：漏水关闭水阀组

目标：safety；控制模式：conditional_loop。漏水时仅关闭指定水阀组中开启的阀门，然后提醒。

触发器：`{"kind": "state", "entity_id": "binary_sensor.demo_leak", "to": "on"}`

```python
# 中文：独立编写的参考规则：漏水关闭水阀组
for item in devices:
    if "water_valve" in item["tags"] and item["state"] == "on":
        hass.services.call(item["domain"], "turn_off", {"entity_id": item["entity_id"]})
hass.services.call("notify", "demo", {"message": "模拟漏水：已关闭开启中的指定水阀"})
```
