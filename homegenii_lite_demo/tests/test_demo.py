"""中文：验证增强TAP的时间语义、脚本隔离、负例、恢复与纠错行为。"""

from copy import deepcopy
from pathlib import Path
import sys
import ast

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fixtures import make_home, fixture_rule, demo_cases, PM10, PURIFIER, FAN
from runtime import Home, Engine, Interpreter, parse_script
from core import validate_rule, compress_code, Pipeline, run_case
from model_client import FixtureProvider


@pytest.mark.parametrize("case", list(demo_cases()))
def test_fixture_end_to_end(case):
    """中文：25条参考规则逐条覆盖触发事件、目标状态、调用次数和无关设备保持。"""
    spec = fixture_rule(case)
    validate_rule(spec, make_home())
    assert run_case(spec, demo_cases()[case])["passed"]


def test_numeric_crossing_and_condition_is_not_trigger():
    """中文：条件变化和阈值区间内部变化不会伪造一次新的数值跨阈值触发。"""
    home = Home(make_home()); engine = Engine(home, fixture_rule("air"))
    engine.step(1, {PM10: "100"}); assert len(home.calls) == 1
    engine.step(2, {PURIFIER: "off"}); engine.step(3, {PM10: "110"})
    assert len(home.calls) == 1 and home.state(PURIFIER).state == "off"
    engine.step(4, {PM10: "60"}); engine.step(5, {PM10: "100"})
    assert len(home.calls) == 2


def test_existing_high_value_is_not_event():
    """中文：规则加载时已在阈值区间，不当作数值变化事件。"""
    data = make_home(); data["entities"][PM10]["state"] = "100"
    home = Home(data); engine = Engine(home, fixture_rule("air"))
    engine.step(1, {}); assert not home.calls


def test_duration_cancelled():
    """中文：持续打开计时中途关门应取消通知。"""
    home = Home(make_home()); engine = Engine(home, fixture_rule("duration"))
    engine.step(1, {"binary_sensor.demo_door": "on"})
    engine.step(119, {"binary_sensor.demo_door": "off"})
    engine.step(130, {}); assert not home.calls


def test_sequence_outside_window():
    """中文：超过120秒的运动事件不满足先后窗口。"""
    home = Home(make_home()); engine = Engine(home, fixture_rule("sequence"))
    engine.step(1, {"binary_sensor.demo_door": "on"})
    engine.step(122, {"binary_sensor.demo_motion": "on"}); assert not home.calls


def test_average_low_branch():
    """中文：聚合判断覆盖低温关闭分支，而不是只测正例。"""
    data = make_home()
    data["entities"]["sensor.demo_bedroom_temperature"]["state"] = "24"
    data["entities"]["sensor.demo_study_temperature"]["state"] = "26"
    data["entities"][FAN]["state"] = "on"
    home = Home(data); Engine(home, fixture_rule("average")).step(72000, {})
    assert home.state(FAN).state == "off"


def test_weather_other_branch_and_adapter_label():
    """中文：晴天分支开浇水，且明确记录天气为模拟适配器。"""
    data = make_home(); data["weather"]["rain"] = False
    home = Home(data); Engine(home, fixture_rule("weather")).step(21600, {})
    assert home.state("switch.demo_irrigation").state == "on"
    assert home.context_calls == [{"adapter": "weather", "source": "demo_fixture"}]


@pytest.mark.parametrize("script", ["import os", "open('x')", "hass.__class__", "while True:\n    pass", "eval('1')"])
def test_restricted_syntax(script):
    """中文：阻止导入、文件读写、私有对象、无限循环和动态执行入口。"""
    with pytest.raises(ValueError): parse_script(script)


def test_unknown_entity_and_service():
    """中文：引用不存在的设备或服务时在部署前拒绝。"""
    spec = fixture_rule("air"); spec["trigger"]["entity_id"] = "sensor.fake"
    with pytest.raises(ValueError): validate_rule(spec, make_home())
    spec = fixture_rule("air"); spec["script"] = spec["script"].replace('"turn_on"', '"fake"')
    with pytest.raises(ValueError): validate_rule(spec, make_home())


def test_runtime_failure_rolls_back():
    """中文：脚本中途失败后撤销之前的本地设备变化、记忆和动作记录。"""
    spec = fixture_rule("air")
    spec["script"] += '\nmemory["changed"] = True\nhass.services.call("switch", "bad", {"entity_id": "' + PURIFIER + '"})'
    home = Home(make_home()); engine = Engine(home, spec)
    with pytest.raises(ValueError): engine.step(1, {PM10: "100"})
    assert home.state(PURIFIER).state == "off" and home.calls == [] and engine.memory == {}


def test_instruction_budget():
    """中文：有限但过大的嵌套遍历同样受到节点预算约束。"""
    code = 'for a in devices:\n    for b in devices:\n        for c in devices:\n            memory["x"] = 1'
    with pytest.raises(ValueError, match="预算"):
        Interpreter(Home(make_home()), {}, {}, budget=30).run(code)


def test_compression_preserves_ast():
    """中文：注释和空白压缩后，解析树及服务调用参数保持一致。"""
    code = '# 中文注释\n' + fixture_rule("average")["script"]
    compressed = compress_code(code)
    assert ast.dump(ast.parse(code)) == ast.dump(ast.parse(compressed))


def test_full_pipeline_and_injected_repair():
    """中文：从检索到验证的闭环及故障注入纠错均有明确阶段记录。"""
    result = Pipeline(FixtureProvider()).generate(demo_cases()["night"]["query"], case="night", inject_error=True)
    assert result["status"] == "pending_review" and len(result["attempts"]) == 2
    assert result["attempts"][0]["fault_injected"] and "error" in result["attempts"][0]
    assert result["behavior_test"]["passed"] and result["compression"]["ast_equivalence"]
    assert len(result["retrieval"]["selected_clusters"]) == 3


def test_fixture_does_not_accept_unknown_requests():
    """中文：未指定预设场景时，离线回放不会伪装成自然语言生成。"""
    with pytest.raises(ValueError): FixtureProvider().generate("", "任意需求")


def test_cli_cannot_approve_failed_behavior(monkeypatch, tmp_path):
    """中文：即使传入--approve，语法通过但行为失败的候选也不能登记为已批准。"""
    import argparse
    import json
    import run_demo

    class BadPipeline:
        """中文：模拟语法合格但漏监听事件的候选，专门验证批准门槛。"""

        def __init__(self, provider):
            """中文：保持正式Pipeline构造签名。"""
            pass

        def generate(self, *args, **kwargs):
            """中文：返回明确失败的行为验证结果，不冒充真实模型输出。"""
            return {"status": "pending_review", "rule": fixture_rule("air"),
                    "behavior_test": {"passed": False}, "attempts": [{}]}

    monkeypatch.setattr(run_demo, "Pipeline", BadPipeline)
    folder = tmp_path / "denied"
    args = argparse.Namespace(case=["air"], provider="fixture", env_file=None,
            output=str(folder), approve=True, inject_error=False, verify_ha=False)
    result = run_demo.execute(args)
    audit = json.loads((folder / "air.json").read_text(encoding="utf-8"))
    assert result["passed"] == 0 and audit["approval"]["approved"] is False
    assert audit["status"] == "pending_review"
