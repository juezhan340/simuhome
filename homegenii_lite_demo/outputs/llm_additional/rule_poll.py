"""中文：本次生成的增强TAP脚本，由Demo的AST解释器执行。"""

pm10 = float(hass.states.get('sensor.simuhome_living_room_pm10').state)
if pm10 > 150:
    hass.services.call('notify', 'demo', {'message': 'PM10超过150，请检查空气质量'})
