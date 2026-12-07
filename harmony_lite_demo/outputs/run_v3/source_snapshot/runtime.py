"""中文：可重置家庭、隔离记忆、规则匹配、原子执行和独立验收。"""
from copy import deepcopy


def home():
    """中文：三个房间的设备能力固定，状态在每段对话开始时重置。"""
    devices = {}
    for room in ['living', 'bedroom', 'bathroom']:
        devices[room + '.light'] = {'room': room, 'kind': 'light', 'state': {'power': False, 'brightness': 50},
                                   'fields': {'power': 'bool', 'brightness': [0, 100]}}
    devices['bedroom.ac'] = {'room': 'bedroom', 'kind': 'ac', 'state': {'power': False, 'temperature': 26},
                             'fields': {'power': 'bool', 'temperature': [16, 30]}}
    devices['living.curtain'] = {'room': 'living', 'kind': 'curtain', 'state': {'position': 0}, 'fields': {'position': [0, 100]}}
    return {'devices': devices, 'sensors': {'living.motion': False, 'bathroom.motion': False,
                                           'bedroom.temperature': 26}, 'user_room': 'living', 'time': '20:00'}


def session():
    """中文：每段对话拥有独立家庭与长短期记忆，段内逐轮保留。"""
    return {'world': home(), 'memory': {'recent': [], 'preferences': {}, 'rules': [], 'pending': None}, 'seen': []}


def preference_key(pref):
    """中文：偏好按房间与字段登记，不依赖题目ID。"""
    return pref['room'] + '.' + pref['field']


def validate_command(world, command):
    """中文：检查真实注册设备、字段、布尔类型和整数范围。"""
    if set(command) != {'device', 'field', 'value'}:
        return 'command_fields'
    device = world['devices'].get(command['device'])
    if not device or command['field'] not in device['fields']:
        return 'unknown_device_or_field'
    spec, value = device['fields'][command['field']], command['value']
    if spec == 'bool':
        return None if type(value) is bool else 'bool_type'
    return None if type(value) is int and spec[0] <= value <= spec[1] else 'range_or_type'


def matching_rules(memory, event):
    """中文：从已注册自动化中匹配传感器事件；无记忆消融时传入空规则。"""
    return [rule for rule in memory['rules'] if event.get('source') == 'sensor' and
            rule['room'] == event.get('room') and rule['event_field'] == event.get('field') and
            type(rule['event_value']) is type(event.get('value')) and rule['event_value'] == event.get('value')]


def compile_plan(world, plan):
    """中文：按Agent明确给出的房间、类别和参数唯一绑定实体，不读取原题或预期。"""
    if not isinstance(plan, list):
        raise ValueError('plan_type')
    commands = []
    for item in plan:
        if set(item) != {'room', 'kind', 'field', 'value'}:
            raise ValueError('plan_fields')
        candidates = [key for key, value in world['devices'].items() if value['room'] == item['room'] and value['kind'] == item['kind']]
        if len(candidates) != 1:
            raise ValueError('plan_binding_not_unique')
        command = {'device': candidates[0], 'field': item['field'], 'value': item['value']}
        error = validate_command(world, command)
        if error:
            raise ValueError(error)
        commands.append(command)
    return commands


def execute(state, output, event):
    """中文：先验证所有命令与记忆写入，再原子提交；非法输出不产生部分副作用。"""
    before = deepcopy(state)
    try:
        decision = output['decision']
        if decision not in ['act', 'remember', 'rule', 'clarify', 'ignore']:
            raise ValueError('decision')
        commands = output.get('commands', [])
        if not isinstance(commands, list) or len(commands) > 6:
            raise ValueError('commands')
        if decision != 'act' and commands:
            raise ValueError('unexpected_commands')
        if decision == 'act' and not commands:
            raise ValueError('empty_act')
        seen = set()
        for command in commands:
            error = validate_command(state['world'], command)
            if error:
                raise ValueError(error)
            key = (command['device'], command['field'])
            if key in seen:
                raise ValueError('duplicate_field')
            seen.add(key)
        pref = output.get('preference')
        if decision == 'remember':
            if not isinstance(pref, dict) or set(pref) != {'room', 'field', 'value'}:
                raise ValueError('preference_fields')
            if validate_command(state['world'], {'device': pref['room'] + '.light', 'field': pref['field'], 'value': pref['value']}):
                raise ValueError('preference_value')
        rule = output.get('rule')
        if decision == 'rule':
            required = {'room', 'event_field', 'event_value', 'target_room', 'kind', 'field', 'value'}
            if not isinstance(rule, dict) or set(rule) != required:
                raise ValueError('rule_fields')
            if rule['room'] + '.' + rule['event_field'] not in state['world']['sensors']:
                raise ValueError('rule_sensor')
            if validate_command(state['world'], {'device': rule['target_room'] + '.' + rule['kind'],
                                                 'field': rule['field'], 'value': rule['value']}):
                raise ValueError('rule_action')
        if decision == 'clarify' and not output.get('question', '').strip():
            raise ValueError('empty_question')
        for command in commands:
            state['world']['devices'][command['device']]['state'][command['field']] = command['value']
        if decision == 'remember':
            state['memory']['preferences'][preference_key(pref)] = pref['value']
        if decision == 'rule':
            state['memory']['rules'].append(deepcopy(rule))
        state['memory']['pending'] = deepcopy(event) if decision == 'clarify' else None
        return {'valid': True, 'commands': commands, 'decision': decision}
    except (KeyError, TypeError, ValueError, AttributeError) as exc:
        state.clear()
        state.update(before)
        return {'valid': False, 'error': str(exc), 'commands': []}


def grade(before, after, result, expected):
    """中文：作答结束后按冻结的动作、状态、偏好或规则验收，预期从不发给模型。"""
    reasons = []
    if not result['valid']:
        reasons.append('interface:' + result.get('error', 'unknown'))
    if result.get('decision') != expected['decision']:
        reasons.append('decision')
    actual = sorted(result.get('commands', []), key=lambda x: (x['device'], x['field']))
    target = sorted(expected.get('commands', []), key=lambda x: (x['device'], x['field']))
    if actual != target:
        reasons.append('commands')
    allowed = {(c['device'], c['field']) for c in target}
    for dev, obj in before['world']['devices'].items():
        for field, value in obj['state'].items():
            got = after['world']['devices'][dev]['state'][field]
            want = next((c['value'] for c in target if c['device'] == dev and c['field'] == field), value)
            if type(got) is not type(want) or got != want:
                reasons.append('state:' + dev + '.' + field)
    if expected['decision'] == 'remember':
        pref = expected['preference']
        if after['memory']['preferences'].get(preference_key(pref)) != pref['value']:
            reasons.append('preference')
    if expected['decision'] == 'rule' and expected['rule'] not in after['memory']['rules']:
        reasons.append('rule')
    # 中文：禁止非对应决定偷偷写入偏好或规则，验收澄清问题只要求非空而不固定措辞。
    for key, allowed_decision in [('preferences', 'remember'), ('rules', 'rule')]:
        if expected['decision'] != allowed_decision and before['memory'][key] != after['memory'][key]:
            reasons.append('extra_memory:' + key)
    return {'passed': not reasons, 'reasons': sorted(set(reasons))}
