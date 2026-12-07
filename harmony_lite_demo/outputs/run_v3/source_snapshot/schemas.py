"""中文：第三轮加入公共JSON结构约束，所有模式一致使用，不编码测试答案。"""


def obj(properties):
    """中文：要求对象字段齐全且无额外字段，避免小模型遗漏动作数组。"""
    return {'type': 'object', 'properties': properties, 'required': list(properties), 'additionalProperties': False}


def array(item):
    """中文：动作数组上限6，容纳多动作而不强制生成任何具体动作。"""
    return {'type': 'array', 'items': item, 'maxItems': 6}


def nullable(value):
    """中文：偏好和规则可为null，是否写入由模型决定。"""
    return {'anyOf': [{'type': 'null'}, value]}


TEXT = {'type': 'string'}
ROOM = {'type': 'string', 'enum': ['living', 'bedroom', 'bathroom']}
KIND = {'type': 'string', 'enum': ['light', 'ac', 'curtain']}
FIELD = {'type': 'string', 'enum': ['power', 'brightness', 'temperature', 'position']}
VALUE = {'anyOf': [{'type': 'boolean'}, {'type': 'integer'}]}
PLAN = obj({'room': ROOM, 'kind': KIND, 'field': FIELD, 'value': VALUE})
COMMAND = obj({'device': {'type': 'string', 'enum': ['living.light', 'bedroom.light', 'bathroom.light', 'bedroom.ac', 'living.curtain']}, 'field': FIELD, 'value': VALUE})
BASE = {'decision': {'type': 'string', 'enum': ['act', 'remember', 'rule', 'clarify', 'ignore']},
        'reason': TEXT, 'preference': nullable(obj({'room': ROOM, 'field': FIELD, 'value': VALUE})),
        'rule': nullable(obj({'room': ROOM, 'event_field': {'type': 'string', 'enum': ['motion', 'temperature']},
                              'event_value': VALUE, 'target_room': ROOM, 'kind': KIND, 'field': FIELD, 'value': VALUE})),
        'question': TEXT}
AGENT = obj({**BASE, 'plan': array(PLAN)})
FLAT = obj({**BASE, 'commands': array(COMMAND)})
CONTROLLER = obj({'commands': array(COMMAND)})
HANDLER = obj({'urgency': {'type': 'string', 'enum': ['normal', 'urgent']}, 'situation': TEXT,
               'request': TEXT, 'needs_clarification': {'type': 'boolean'}})
