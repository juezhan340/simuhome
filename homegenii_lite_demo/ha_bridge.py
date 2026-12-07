"""中文：可选验证生成脚本的单个净化器动作是否经HA到达现有SimuHome。"""

from pathlib import Path
import time
import requests

from core import run_case
from fixtures import demo_cases, PURIFIER


def verify_purifier(spec):
    """中文：先本地验收，再只执行已白名单化的模拟净化器动作，最终恢复原状态。"""
    checked = run_case(spec, demo_cases()["air"])
    if not checked["passed"]: raise ValueError("空气场景行为测试未通过，不能验证后端")
    expected = {"domain": "switch", "service": "turn_on", "data": {"entity_id": PURIFIER}}
    if checked["calls"] != [expected]: raise ValueError("生成动作超出净化器单次开启验证范围")
    token = (Path(__file__).resolve().parents[1] / "_secrets" / "ha_token.txt").read_text(encoding="utf-8-sig").strip()
    session = requests.Session(); session.headers["Authorization"] = "Bearer " + token
    base, sim = "http://127.0.0.1:8123", "http://127.0.0.1:8000"

    def read():
        """中文：独立读取HA显示与模拟器属性，两者都必须与预期一致。"""
        ha = session.get(base + "/api/states/" + PURIFIER, timeout=8); ha.raise_for_status()
        device = requests.get(sim + "/api/devices/living_room_purifier/attributes/1/OnOff/OnOff", timeout=8)
        device.raise_for_status()
        return {"ha": ha.json()["state"], "simuhome": device.json()["data"]}

    def call(service):
        """中文：只向已存在的模拟净化器实体发出指定开关服务。"""
        response = session.post(base + "/api/services/switch/" + service, json={"entity_id": PURIFIER}, timeout=8)
        response.raise_for_status()

    def wait(state):
        """中文：短时间轮询双端状态，避免将仅发送请求当成执行成功。"""
        value = None
        for _ in range(25):
            value = read()
            if value == {"ha": state, "simuhome": state == "on"}: return value
            time.sleep(0.2)
        raise RuntimeError("净化器双端状态未达到预期")

    original = read()
    if original["ha"] not in {"on", "off"} or original["simuhome"] != (original["ha"] == "on"):
        raise ValueError("初始双端状态不一致，停止验证")
    result = {"scope": "本地脚本触发后，将生成动作经HA/MQTT施加到现有SimuHome；未部署持久化HA规则", "before": original}
    try:
        call("turn_off"); result["baseline"] = wait("off")
        call(checked["calls"][0]["service"]); result["after_generated_action"] = wait("on")
        result["passed"] = True
    finally:
        call("turn_on" if original["ha"] == "on" else "turn_off")
        result["restored"] = wait(original["ha"])
    return result
