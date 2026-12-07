"""中文：检查原生HA适配拒绝虚构接口、额外动作和不受控运行时。"""

from copy import deepcopy
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from native_ha import DEVICES, PM10, EVENT, SCRIPT_NAME, validate_native


def candidate():
    """中文：构造原生接口最小样例，测试只关心适配约束，不替代设备端到端验收。"""
    return {'intent': '测试', 'plan': ['关电视'], 'automation': {
        'alias': '测试规则', 'mode': 'single', 'conditions': [],
        'triggers': [{'trigger': 'time', 'at': '23:00:00'}, {'trigger': 'event', 'event_type': EVENT}],
        'actions': [{'action': 'python_script.' + SCRIPT_NAME}]},
        'script': 'hass.services.call("switch", "turn_off", {"entity_id":"switch.simuhome_living_room_tv"},blocking=True)'}


def test_valid_native_contract():
    """中文：正常的官方脚本调用与原生双触发器通过适配检查。"""
    assert validate_native(candidate(), {*DEVICES, PM10})['restricted_calls'] == 'passed'


@pytest.mark.parametrize('source', [
    'import os',
    'home.weather()',
    'hass.states.set("sensor.fake", 1)',
    'hass.services.call("switch", "nonexistent", {},blocking=True)',
    'hass.services.call("switch", "turn_on", {"entity_id":"switch.fake"},blocking=True)',
    'hass.services.call("switch", "turn_on", {"entity_id":"switch.simuhome_living_room_tv"})',
    'while True: pass',
    'hass.__class__',
])
def test_reject_invalid_native_script(source):
    """中文：在接触实际设备前拒绝假实体、未知服务、额外API和无界循环。"""
    value = candidate(); value['script'] += '\n' + source
    with pytest.raises(ValueError): validate_native(value, {*DEVICES, PM10})


def test_reject_extra_automation_action():
    """中文：模型不能在脚本之外偷偷添加第二个设备动作绕开检查。"""
    value = deepcopy(candidate())
    value['automation']['actions'].append({'action': 'homeassistant.restart'})
    with pytest.raises(ValueError): validate_native(value, {*DEVICES, PM10})
