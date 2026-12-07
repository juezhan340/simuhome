"""中文：本次生成的增强TAP脚本，由Demo的AST解释器执行。"""

bedroom = float(hass.states.get('sensor.demo_bedroom_temperature').state)
study = float(hass.states.get('sensor.demo_study_temperature').state)
avg = (bedroom + study) / 2
if avg > 28:
    hass.services.call('switch', 'turn_on', {'entity_id': 'switch.demo_fan'})
else:
    hass.services.call('switch', 'turn_off', {'entity_id': 'switch.demo_fan'})
