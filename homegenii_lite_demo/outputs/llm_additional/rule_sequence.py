"""中文：本次生成的增强TAP脚本，由Demo的AST解释器执行。"""

memory['door_opened_at'] = event['time']
if hass.states.get('binary_sensor.demo_motion').state == 'on':
    hass.services.call('notify', 'demo', {'message': '开门后检测到运动'})
