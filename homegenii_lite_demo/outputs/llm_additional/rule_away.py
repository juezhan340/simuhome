"""中文：本次生成的增强TAP脚本，由Demo的AST解释器执行。"""

memory['mode'] = 'away'
for item in devices:
    if 'nonessential' in item['tags']:
        hass.services.call(item['domain'], 'turn_off', {'entity_id': item['entity_id']})
