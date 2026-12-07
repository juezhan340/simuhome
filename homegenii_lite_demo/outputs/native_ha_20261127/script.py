# 中文：由HomeGenii轻量流水线生成，交由HA官方python_script执行。
# 关闭电视和主灯
for entity_id in ['switch.simuhome_living_room_tv', 'switch.simuhome_living_room_main_light']:
    hass.services.call('switch', 'turn_off', {'entity_id': entity_id}, blocking=True)

# 开启侧灯
hass.services.call('switch', 'turn_on', {'entity_id': 'switch.simuhome_living_room_side_light'}, blocking=True)

# 读取PM10并处理无效状态
pm10_entity = hass.states.get('sensor.simuhome_living_room_pm10')
pm10_value = None
pm10_valid = False
if pm10_entity is None:
    logger.warning('PM10实体不存在，跳过净化器控制')
else:
    pm10_raw = pm10_entity.state
    if pm10_raw in ['unknown', 'unavailable']:
        logger.warning('PM10状态无效: %s，跳过净化器控制', pm10_raw)
        pm10_value = pm10_raw
    else:
        pm10_value = float(pm10_raw)
        pm10_valid = True

# 阈值与净化器控制
threshold = float(data.get('threshold', 75))
purifier_service = 'skipped'
if pm10_valid:
    if pm10_value > threshold:
        hass.services.call('switch', 'turn_on', {'entity_id': 'switch.simuhome_living_room_purifier'}, blocking=True)
        purifier_service = 'turn_on'
    else:
        hass.services.call('switch', 'turn_off', {'entity_id': 'switch.simuhome_living_room_purifier'}, blocking=True)
        purifier_service = 'turn_off'

# 输出结果
output['pm10'] = pm10_value
output['threshold'] = threshold
output['purifier_service'] = purifier_service
