"""中文：本次生成的增强TAP脚本，由Demo的AST解释器执行。"""

if hass.states.get('switch.simuhome_living_room_purifier').state == 'off':
    hass.services.call('switch', 'turn_on', {'entity_id': 'switch.simuhome_living_room_purifier'})
