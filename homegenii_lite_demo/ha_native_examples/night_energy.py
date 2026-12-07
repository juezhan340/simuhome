# 中文：被HA的python_script集成调用的夜间控制示例；本文件尚未安装到HA。
# 目标：关闭客厅电视和主灯，保留侧灯，并根据PM10决定净化器是否开启。

# 1. 这个名单明确写出要关闭的两台设备，不再使用抽象的输入参数。
turn_off_entities = [
    "switch.simuhome_living_room_tv",          # 客厅电视
    "switch.simuhome_living_room_main_light",  # 客厅主灯
]

# 2. 循环两次：每次取一台设备，调用HA官方的switch.turn_off服务。
for entity_id in turn_off_entities:
    hass.services.call("switch", "turn_off", {"entity_id": entity_id})

# 3. 侧灯作为本例的夜灯，单独调用switch.turn_on，保证它开启。
hass.services.call(
    "switch", "turn_on",
    {"entity_id": "switch.simuhome_living_room_side_light"},
)

# 4. 读取客厅PM10传感器；HA返回的是状态对象，数值保存在.state里。
pm10_state = hass.states.get("sensor.simuhome_living_room_pm10")

# 5. 没有有效读数时只记录日志，不擅自调整净化器。
if pm10_state is None or pm10_state.state in ["unknown", "unavailable"]:
    logger.warning("没有有效的客厅PM10读数，本轮不调整净化器")
else:
    # 6. .state是字符串，例如"25"；转成数值后才能与75比较。
    pm10_value = float(pm10_state.state)

    # 7. PM10大于75就开启净化器；小于或等于75就关闭，作为本例的节能策略。
    if pm10_value > 75:
        hass.services.call(
            "switch", "turn_on",
            {"entity_id": "switch.simuhome_living_room_purifier"},
        )
    else:
        hass.services.call(
            "switch", "turn_off",
            {"entity_id": "switch.simuhome_living_room_purifier"},
        )
