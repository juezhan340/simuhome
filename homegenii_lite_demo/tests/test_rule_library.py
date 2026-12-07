"""中文：验证25条库的结构覆盖及顺序、超时、冷却、聚合的关键反例。"""

from collections import Counter
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fixtures import expert_rules, demo_cases, fixture_rule, make_home, PM10, FAN
from runtime import Home, Engine
from core import Retriever, compress_code


def test_library_coverage_and_compression():
    """中文：25条ID唯一，每种模式5条、四类目标都存在，每条源码都可按AST等价压缩。"""
    rows = expert_rules()
    assert len(rows) == len({row['id'] for row in rows}) == 25
    assert {row['id'] for row in rows} == set(demo_cases())
    assert set(Counter(row['pattern'] for row in rows).values()) == {5}
    assert set(row['taxonomy'] for row in rows) == {'safety', 'efficiency', 'health', 'personalization'}
    for row in rows: assert compress_code(row['rule']['script'])


def test_expanded_index_is_actually_used():
    """中文：真实检索索引记录25条，且新增规则可以被查询检索返回，避免只扩表不扩索引。"""
    retriever = Retriever()
    examples, record = retriever.search('漏水 水阀 总阀 花园 批量关闭')
    assert record['library_size'] == 25
    assert 'leak_protection' in [x['id'] for x in examples]


def test_humidity_recovery_cancels_timer():
    """中文：湿度在两分钟前回落，不能迟到后再开除湿机。"""
    home = Home(make_home()); engine = Engine(home, fixture_rule('humidity_duration'))
    engine.step(1, {'sensor.demo_humidity': '70'})
    engine.step(120, {'sensor.demo_humidity': '65'})
    engine.step(200, {})
    assert home.state('switch.demo_dehumidifier').state == 'off' and not home.calls


def test_vacancy_interrupted_by_motion():
    """中文：无运动计时未满时再次运动，不关闭仍在使用的设备。"""
    data = make_home(); data['entities']['binary_sensor.demo_motion']['state'] = 'on'
    home = Home(data); engine = Engine(home, fixture_rule('vacancy_delay'))
    engine.step(1, {'binary_sensor.demo_motion': 'off'})
    engine.step(300, {'binary_sensor.demo_motion': 'on'})
    engine.step(400, {})
    assert home.state('switch.demo_tv').state == 'on' and not home.calls


@pytest.mark.parametrize('motion_time', [2, 802])
def test_door_sequence_rejects_daytime_and_expiry(motion_time):
    """中文：白天即使顺序正确也不点灯，夜间超过90秒也不点灯。"""
    home = Home(make_home()); engine = Engine(home, fixture_rule('door_night_light'))
    start = 36000 if motion_time == 2 else 79200
    engine.step(start, {'binary_sensor.demo_door': 'on'})
    engine.step(start + motion_time, {'binary_sensor.demo_motion': 'on'})
    assert not home.calls


def test_sequence_wrong_order_and_reuse():
    """中文：到家之前的运动不生效；完成一次后继续运动也不复用同一到家事件。"""
    home = Home(make_home()); engine = Engine(home, fixture_rule('coffee_after_return'))
    engine.step(1, {'binary_sensor.demo_motion': 'on'})
    assert not home.calls
    engine.step(2, {'binary_sensor.demo_motion': 'off'})
    engine.step(10, {'binary_sensor.demo_presence': 'on'})
    engine.step(20, {'binary_sensor.demo_motion': 'on'})
    engine.step(21, {'binary_sensor.demo_motion': 'off'})
    engine.step(30, {'binary_sensor.demo_motion': 'on'})
    assert len(home.calls) == 1


def test_air_reminder_cooldown_boundary():
    """中文：第一条通知后599秒不重复，达到600秒才允许下一条。"""
    data = make_home(); data['entities'][PM10]['state'] = '180'
    home = Home(data); engine = Engine(home, fixture_rule('air_reminder'))
    engine.step(60, {}); engine.step(659, {})
    assert len(home.calls) == 1
    engine.step(660, {})
    assert len(home.calls) == 2


def test_majority_rearms_only_after_recovery():
    """中文：多数投票持续满足只提醒一次，退回不满足后再次满足才能重新提醒。"""
    home = Home(make_home()); engine = Engine(home, fixture_rule('presence_vote'))
    engine.step(30, {'binary_sensor.demo_motion': 'on'})
    assert not home.calls
    engine.step(60, {'binary_sensor.demo_motion_2': 'on'})
    engine.step(90, {}); assert len(home.calls) == 1
    engine.step(120, {'binary_sensor.demo_motion_2': 'off'})
    engine.step(150, {'binary_sensor.demo_motion_3': 'on'})
    assert len(home.calls) == 2


def test_temperature_difference_cold_outdoor_guard():
    """中文：室外过冷即使温差很大也不开风扇，避免只验证温差正例。"""
    data = make_home(); data['entities']['sensor.demo_outdoor_temperature']['state'] = '10'
    data['entities'][FAN]['state'] = 'on'
    home = Home(data); Engine(home, fixture_rule('temperature_difference')).step(64800, {})
    assert home.state(FAN).state == 'off'


def test_leak_skips_valves_already_closed():
    """中文：组内已经关闭的阀门不再重复操作，无关设备保持原状态。"""
    data = make_home(); data['entities']['switch.demo_main_valve']['state'] = 'off'
    home = Home(data); Engine(home, fixture_rule('leak_protection')).step(1, {'binary_sensor.demo_leak': 'on'})
    assert len(home.calls) == 2
    assert home.calls[0]['data']['entity_id'] == 'switch.demo_garden_valve'
    assert home.state('switch.demo_tv').state == 'on'
