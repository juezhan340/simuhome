"""中文：测试50题独立判据的边界、顺序、取消与反作弊行为。"""

from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from benchmark_contracts import FAMILIES,make_contract,scenarios,oracle,grade
from runtime import Home, Interpreter


def test_fifty_contracts_and_separated_entities():
    """中文：参考和测试各50项，实体不重合，每项都有多个测试且至少一个正例。"""
    count=0
    for family,_,_ in FAMILIES:
        for i in range(5):
            reference,refworld=make_contract(family,i,'reference')
            spec,world=make_contract(family,i,'question')
            assert not set(refworld['entities'])&set(world['entities'])
            cases=scenarios(spec)
            assert len(cases)>=4
            assert any(oracle(spec,world,c)[-1]['calls'] for c in cases)
            assert spec!=reference
            count+=1
    assert count==50


def test_threshold_independent_expected_boundary():
    """中文：跨阈值正例发一次，等于、错误门控和初始已满足均不发。"""
    spec,world=make_contract('threshold',0,'question')
    answers={c['name']:oracle(spec,world,c)[-1]['calls'] for c in scenarios(spec)}
    assert len(answers['positive'])==1
    assert not answers['equal'] and not answers['gate_false'] and not answers['initially_true']


def test_duration_oracle_exact_deadline():
    """中文：持续时间只在截止时刻触发，提前取消和初始已满足不触发。"""
    spec,world=make_contract('duration',0,'question')
    cases={c['name']:c for c in scenarios(spec)}
    trace=oracle(spec,world,cases['boundary'])
    assert not trace[-2]['calls'] and trace[-1]['calls'][0][0]==10+spec['seconds']
    assert not oracle(spec,world,cases['cancel'])[-1]['calls']
    assert not oracle(spec,world,cases['initially_true'])[-1]['calls']


def test_sequence_correct_script_and_consumption():
    """中文：独立手写的顺序处理通过所有反例，验证测试器不会一律判错。"""
    spec,world=make_contract('sequence',0,'question');a=spec['first'];b=spec['second'];w=spec['window']
    source=f'if event["entity_id"] == "{a}":\n    memory["first"] = event["time"]\nelif event["entity_id"] == "{b}":\n    gap = event["time"] - memory.get("first", -100000)\n    if gap > 0 and gap <= {w}:\n        hass.services.call("notify", "demo", {{"message":"任意有效提醒"}})\n        memory["first"] = -100000'
    rule={'name':'测试顺序','trigger':{'kind':'state','entity_id':[a,b],'to':'on'},'script':source}
    assert grade(rule,spec,world)['passed']


def test_incorrect_always_notify_is_rejected():
    """中文：有正例通过但提前或取消后仍提醒的程序不能获整题通过。"""
    spec,world=make_contract('duration',0,'question')
    rule={'name':'错误提醒','trigger':{'kind':'interval','seconds':1},'script':'hass.services.call("notify", "demo", {"message":"错误"})'}
    assert not grade(rule,spec,world)['passed']


def test_cooldown_boundary_independent():
    """中文：首条提醒后，窗口未满不重复，刚到冷却边界允许第二条。"""
    spec,world=make_contract('cooldown',0,'question');case=scenarios(spec)[0]
    trace=oracle(spec,world,case)
    assert len(trace[-2]['calls'])==1 and len(trace[-1]['calls'])==2
    assert trace[-1]['calls'][1][0]-trace[-1]['calls'][0][0]==spec['cooldown']


def test_extra_actions_rejected_even_if_state_restored():
    """中文：额外控制无关设备再恢复，最终状态一样也会被调用轨迹检查拒绝。"""
    spec,world=make_contract('power',0,'question')
    unrelated=next(e for e in world['entities'] if e.startswith('light.'))
    rule={'name':'额外动作','trigger':{'kind':'interval','seconds':spec['interval']},
          'script':f'hass.services.call("light","turn_on",{{"entity_id":"{unrelated}"}})\nhass.services.call("light","turn_off",{{"entity_id":"{unrelated}"}})'}
    assert not grade(rule,spec,world)['passed']


def test_safe_none_identity_checks():
    """中文：允许常见的None身份判断，不因解释器缺少基础语法错误拒绝有效脚本。"""
    _,world=make_contract('duration',0,'question')
    memory={}
    Interpreter(Home(world),memory,{}).run('value = memory.get("missing")\nif value is None:\n    memory["none_ok"] = True\nif memory.get("none_ok") is not None:\n    memory["guard_ok"] = True')
    assert memory=={'none_ok':True,'guard_ok':True}
