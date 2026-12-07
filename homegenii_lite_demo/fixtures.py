"""中文：提供独立编写的轻量专家规则、模拟家庭与行为测试场景。"""

from copy import deepcopy


PM10 = "sensor.simuhome_living_room_pm10"
PURIFIER = "switch.simuhome_living_room_purifier"
FAN = "switch.demo_fan"


def make_home():
    """中文：建立明确标为模拟的家庭，部分实体名与已有SimuHome一致。"""
    rows = [
        (PM10, "客厅PM10空气质量 air quality", "25", [], {}),
        (PURIFIER, "客厅净化器 purifier", "off", ["air"], {}),
        (FAN, "卧室风扇 fan", "off", ["comfort"], {}),
        ("sensor.demo_bedroom_temperature", "卧室温度 temperature", "30", [], {}),
        ("sensor.demo_study_temperature", "书房温度 temperature", "29", [], {}),
        ("switch.demo_tv", "电视 television", "on", ["nonessential"], {}),
        ("switch.demo_coffee", "咖啡机 coffee maker", "on", ["nonessential"], {}),
        ("light.demo_night", "夜灯 night light", "off", ["essential"], {}),
        ("switch.demo_camera", "安防摄像头 security camera", "off", ["essential"], {}),
        ("switch.demo_irrigation", "花园浇水 irrigation", "on", ["irrigation"], {}),
        ("binary_sensor.demo_door", "门传感器 door", "off", [], {}),
        ("binary_sensor.demo_motion", "运动传感器 motion", "off", [], {}),
        ("input_select.demo_home_mode", "家庭模式 home away", "home", [], {}),
        ("light.demo_hall", "玄关灯 hall welcome guest", "off", ["welcome", "guest"], {}),
        ("switch.demo_heater", "电暖器 heater", "on", ["vacation_off"], {}),
        ("switch.demo_dehumidifier", "除湿机 dehumidifier", "off", [], {}),
        ("sensor.demo_humidity", "卧室湿度 humidity", "50", [], {}),
        ("sensor.demo_outdoor_temperature", "室外温度 outdoor temperature", "20", [], {}),
        ("binary_sensor.demo_motion_2", "第二运动传感器 motion vote", "off", [], {}),
        ("binary_sensor.demo_motion_3", "第三运动传感器 motion vote", "off", [], {}),
        ("binary_sensor.demo_presence", "到家存在传感器 arrival presence", "off", [], {}),
        ("sensor.demo_tv_power", "电视功率 power watt", "150", [], {}),
        ("sensor.demo_coffee_power", "咖啡机功率 power watt", "1200", [], {}),
        ("binary_sensor.demo_smoke", "烟雾传感器 smoke", "off", [], {}),
        ("binary_sensor.demo_leak", "漏水传感器 water leak", "off", [], {}),
        ("switch.demo_main_valve", "总进水阀 main water valve", "on", ["water_valve"], {}),
        ("switch.demo_garden_valve", "花园水阀 garden water valve", "on", ["water_valve"], {}),
    ]
    return {"entities": {eid: {"name": name, "state": state, "tags": tags,
            "attributes": attrs, "domain": eid.split(".")[0]}
            for eid, name, state, tags, attrs in rows},
            "weather": {"rain": True, "source": "demo_fixture"}, "memory": {}}


def rule(name, trigger, script, intent, plan):
    """中文：构造本Demo的增强TAP封装，脚本采用受限Python子集。"""
    return {"name": name, "trigger": trigger, "script": script,
            "intent": intent, "plan": plan}


def expert_rules():
    """中文：25份独立参考规则按论文五种模式各配置5条，附目标、描述与可执行代码。"""
    specs = [
        ("air", "health", "空气质量 PM10 净化 purifier threshold 条件分支 conditional", rule(
            "空气质量超标开启净化器", {"kind": "numeric_state", "entity_id": PM10, "above": 75},
            f'if hass.states.get("{PURIFIER}").state == "off":\n'
            f'    hass.services.call("switch", "turn_on", {{"entity_id": "{PURIFIER}"}})',
            "空气超标时启动关闭中的净化器", ["监听PM10进入大于75区间", "检查净化器关闭", "开启净化器"])),
        ("night", "efficiency", "23点 晚上 关闭 非必要 保留 夜灯 安防 loop batch energy night", rule(
            "夜间节能并保留必要设备", {"kind": "time", "at": "23:00"},
            'for item in devices:\n'
            '    if "nonessential" in item["tags"]:\n'
            '        hass.services.call(item["domain"], "turn_off", {"entity_id": item["entity_id"]})\n'
            '    elif "essential" in item["tags"]:\n'
            '        hass.services.call(item["domain"], "turn_on", {"entity_id": item["entity_id"]})',
            "23点关闭非必要设备，保留夜灯和安防", ["每天23点触发", "遍历设备标签", "分别开关两个设备集合"])),
        ("average", "health", "20点 平均 温度 两个房间 风扇 average temperature aggregate fan", rule(
            "按平均温度控制风扇", {"kind": "time", "at": "20:00"},
            'temps = [float(hass.states.get("sensor.demo_bedroom_temperature").state),\n'
            '         float(hass.states.get("sensor.demo_study_temperature").state)]\n'
            'avg = sum(temps) / len(temps)\n'
            'if avg > 28:\n'
            f'    hass.services.call("switch", "turn_on", {{"entity_id": "{FAN}"}})\n'
            'else:\n'
            f'    hass.services.call("switch", "turn_off", {{"entity_id": "{FAN}"}})',
            "晚上按卧室和书房平均温度调风扇", ["20点触发", "计算两个房间平均温度", "大于28开风扇，否则关闭"])),
        ("sequence", "safety", "开门 两分钟 运动 提醒 顺序 事件 sequence door motion", rule(
            "开门后短时间运动提醒", {"kind": "state", "entity_id": ["binary_sensor.demo_door", "binary_sensor.demo_motion"], "to": "on"},
            'if event["entity_id"] == "binary_sensor.demo_door":\n'
            '    memory["last_door"] = event["time"]\n'
            'elif event["entity_id"] == "binary_sensor.demo_motion":\n'
            '    if event["time"] - memory.get("last_door", -10000) <= 120:\n'
            '        hass.services.call("notify", "demo", {"message": "开门后检测到运动"})',
            "开门后120秒内检测到运动就提醒", ["记录开门时间", "监听后续运动事件", "仅在120秒窗口内通知"])),
        ("duration", "safety", "门 持续 打开 120秒 两分钟 提醒 duration timeout door", rule(
            "门持续打开提醒", {"kind": "state", "entity_id": "binary_sensor.demo_door", "to": "on", "for_seconds": 120},
            'hass.services.call("notify", "demo", {"message": "门已持续打开两分钟"})',
            "门持续打开120秒提醒", ["检测门打开", "持续计时120秒", "中途关闭则取消，达到时长通知"])),
        ("weather", "efficiency", "6点 天气 下雨 浇水 weather irrigation forecast api", rule(
            "根据天气调整浇水", {"kind": "time", "at": "06:00"},
            'forecast = home.weather()\n'
            'for item in devices:\n'
            '    if "irrigation" in item["tags"]:\n'
            '        if forecast["rain"]:\n'
            '            hass.services.call("switch", "turn_off", {"entity_id": item["entity_id"]})\n'
            '        else:\n'
            '            hass.services.call("switch", "turn_on", {"entity_id": item["entity_id"]})',
            "早上6点根据天气关闭或开启浇水", ["查询天气适配器", "雨天关浇水", "晴天开浇水"])),
        ("away", "efficiency", "离家 家庭模式 状态机 away home mode state machine", rule(
            "切换离家模式", {"kind": "state", "entity_id": "input_select.demo_home_mode", "to": "away"},
            'memory["mode"] = "away"\n'
            'for item in devices:\n'
            '    if "nonessential" in item["tags"]:\n'
            '        hass.services.call(item["domain"], "turn_off", {"entity_id": item["entity_id"]})',
            "进入离家模式时关闭非必要设备", ["监听home到away变化", "记录离家模式", "关闭非必要设备"])),
        ("poll", "health", "轮询 每分钟 状态 空气质量 PM10 通知 polling interval", rule(
            "每分钟检查空气质量", {"kind": "interval", "seconds": 60},
            f'if float(hass.states.get("{PM10}").state) > 150:\n'
            '    hass.services.call("notify", "demo", {"message": "请检查空气质量"})',
            "每分钟检查PM10并在严重超标时提醒", ["每60秒唤醒", "检查PM10大于150", "发送演示通知"])),
        ("return_home", "personalization", "离家 返回 居家 模式 玄关 欢迎 灯 return home welcome transition", rule(
            "回家模式开启欢迎灯", {"kind": "state", "entity_id": "input_select.demo_home_mode", "from": "away", "to": "home"},
            'memory["mode"] = "home"\n'
            'for item in devices:\n'
            '    if "welcome" in item["tags"]:\n'
            '        hass.services.call(item["domain"], "turn_on", {"entity_id": item["entity_id"]})',
            "仅从离家切回居家时开启欢迎设备", ["检查away到home的模式转换", "记住当前模式", "打开welcome分组"])),
        ("sleep_mode", "personalization", "睡眠 模式 夜灯 电视 咖啡机 sleep scene state machine", rule(
            "进入睡眠模式", {"kind": "state", "entity_id": "input_select.demo_home_mode", "to": "sleep"},
            'memory["mode"] = "sleep"\n'
            'for item in devices:\n'
            '    if "nonessential" in item["tags"]:\n'
            '        hass.services.call(item["domain"], "turn_off", {"entity_id": item["entity_id"]})\n'
            'hass.services.call("light", "turn_on", {"entity_id": "light.demo_night"})',
            "进入睡眠模式关闭非必要设备并保留夜灯", ["监听sleep模式", "记录互斥模式", "关闭非必要组并开夜灯"])),
        ("vacation_mode", "efficiency", "度假 长期 离家 浇水 电暖器 vacation mode weather", rule(
            "度假模式的设备策略", {"kind": "state", "entity_id": "input_select.demo_home_mode", "to": "vacation"},
            'memory["mode"] = "vacation"\n'
            'for item in devices:\n'
            '    if "vacation_off" in item["tags"]:\n'
            '        hass.services.call(item["domain"], "turn_off", {"entity_id": item["entity_id"]})\n'
            'forecast = home.weather()\n'
            'if forecast["rain"]:\n'
            '    hass.services.call("switch", "turn_off", {"entity_id": "switch.demo_irrigation"})\n'
            'else:\n'
            '    hass.services.call("switch", "turn_on", {"entity_id": "switch.demo_irrigation"})',
            "度假时关电暖器，并按天气决定花园浇水", ["进入vacation模式并记录", "关闭长期离家停用组", "读取模拟天气决定浇水"])),
        ("guest_mode", "personalization", "访客 模式 客人 玄关 摄像头 隐私 guest privacy mode", rule(
            "访客模式与隐私", {"kind": "state", "entity_id": "input_select.demo_home_mode", "to": "guest"},
            'memory["mode"] = "guest"\n'
            'for item in devices:\n'
            '    if "guest" in item["tags"]:\n'
            '        hass.services.call(item["domain"], "turn_on", {"entity_id": item["entity_id"]})\n'
            'hass.services.call("switch", "turn_off", {"entity_id": "switch.demo_camera"})',
            "访客模式开启玄关照明，并按用户选择关闭室内摄像头", ["记录guest模式", "打开guest分组", "关闭指定摄像头"])),
        ("vacancy_delay", "efficiency", "无人 无运动 持续 五分钟 300秒 灯 电视 vacancy timeout cancel", rule(
            "无人五分钟关闭设备", {"kind": "state", "entity_id": "binary_sensor.demo_motion", "to": "off", "for_seconds": 300},
            'hass.services.call("switch", "turn_off", {"entity_id": "switch.demo_tv"})\n'
            'hass.services.call("light", "turn_off", {"entity_id": "light.demo_night"})',
            "连续无运动五分钟再关电视与夜灯，有运动则取消计时", ["进入无运动状态", "等待300秒且状态不变", "关闭两台指定设备"])),
        ("humidity_duration", "health", "湿度 持续 超过 65 两分钟 除湿 humidity duration threshold", rule(
            "持续高湿再除湿", {"kind": "numeric_state", "entity_id": "sensor.demo_humidity", "above": 65, "for_seconds": 120},
            'hass.services.call("switch", "turn_on", {"entity_id": "switch.demo_dehumidifier"})',
            "湿度持续大于65达到两分钟才开除湿机", ["检测进入高湿区间", "低于或等于65则取消", "持续120秒后开启"])),
        ("air_reminder", "health", "空气 PM10 轮询 提醒 冷却 去重 600秒 cooldown reminder memory", rule(
            "空气提醒带冷却", {"kind": "interval", "seconds": 60},
            f'pm10 = float(hass.states.get("{PM10}").state)\n'
            'last = memory.get("last_notice", -10000)\n'
            'if pm10 > 150 and event["time"] - last >= 600:\n'
            '    hass.services.call("notify", "demo", {"message": "空气质量持续偏高，请检查"})\n'
            '    memory["last_notice"] = event["time"]',
            "每分钟检查空气，偏高时提醒，但十分钟内不重复", ["按60秒轮询", "读取上次通知时间", "满足阈值及600秒冷却后通知并更新时间"])),
        ("double_motion", "personalization", "两次 运动 20秒 连续 手势 场景 double motion sequence", rule(
            "短时间两次运动开灯", {"kind": "state", "entity_id": "binary_sensor.demo_motion", "to": "on"},
            'previous = memory.get("first_motion", -10000)\n'
            'gap = event["time"] - previous\n'
            'if gap > 0 and gap <= 20:\n'
            '    hass.services.call("light", "turn_on", {"entity_id": "light.demo_hall"})\n'
            '    memory["first_motion"] = -10000\n'
            'else:\n'
            '    memory["first_motion"] = event["time"]',
            "20秒内连续两次运动上升沿触发玄关灯，配对后清空", ["记录第一次运动", "第二次在20秒内则开灯", "消费事件对，避免第三次直接复用"])),
        ("door_night_light", "personalization", "夜间 开门 然后 运动 90秒 玄关 灯 door night sequence time window", rule(
            "夜间开门后运动开灯", {"kind": "state", "entity_id": ["binary_sensor.demo_door", "binary_sensor.demo_motion"], "to": "on"},
            'if event["entity_id"] == "binary_sensor.demo_door":\n'
            '    memory["door_time"] = event["time"]\n'
            'elif event["entity_id"] == "binary_sensor.demo_motion":\n'
            '    gap = event["time"] - memory.get("door_time", -10000)\n'
            '    clock = event["time"] % 86400\n'
            '    if gap > 0 and gap <= 90 and (clock >= 79200 or clock < 21600):\n'
            '        hass.services.call("light", "turn_on", {"entity_id": "light.demo_hall"})\n'
            '        memory["door_time"] = -10000',
            "22点到次日6点，开门后90秒内运动才开玄关灯", ["记录开门事件", "运动事件检查先后关系与90秒窗口", "夜间才开灯，随后消费该次开门"])),
        ("departure_sequence", "safety", "运动 然后 关门 离开 60秒 事件 顺序 departure sequence reverse", rule(
            "运动后关门提醒检查", {"kind": "state", "entity_id": ["binary_sensor.demo_motion", "binary_sensor.demo_door"], "to": "off"},
            'if event["entity_id"] == "binary_sensor.demo_motion":\n'
            '    memory["motion_end"] = event["time"]\n'
            'elif event["entity_id"] == "binary_sensor.demo_door":\n'
            '    gap = event["time"] - memory.get("motion_end", -10000)\n'
            '    if gap > 0 and gap <= 60:\n'
            '        hass.services.call("notify", "demo", {"message": "检测到运动结束后关门，请核对离家设备"})\n'
            '        memory["motion_end"] = -10000',
            "运动结束后60秒内关门时提醒检查，不把这个线索当作确定离家", ["监听运动结束与关门的下降沿", "检查顺序和60秒窗口", "只发核对提醒并消费事件"])),
        ("coffee_after_return", "personalization", "回家 然后 厨房 运动 三分钟 180秒 咖啡机 return coffee sequence", rule(
            "回家后运动再开咖啡机", {"kind": "state", "entity_id": ["binary_sensor.demo_presence", "binary_sensor.demo_motion"], "to": "on"},
            'if event["entity_id"] == "binary_sensor.demo_presence":\n'
            '    memory["return_time"] = event["time"]\n'
            'elif event["entity_id"] == "binary_sensor.demo_motion":\n'
            '    gap = event["time"] - memory.get("return_time", -10000)\n'
            '    if gap > 0 and gap <= 180 and hass.states.get("input_select.demo_home_mode").state == "home":\n'
            '        hass.services.call("switch", "turn_on", {"entity_id": "switch.demo_coffee"})\n'
            '        memory["return_time"] = -10000',
            "到家传感器先报告到家，三分钟内再运动且仍为居家模式才开咖啡机，每次只用一次", ["记录到家上升沿", "监听后续运动", "检查180秒窗口与当前居家模式，然后消费记录"])),
        ("max_temperature", "health", "多房间 最高 温度 30 风扇 max temperature aggregate", rule(
            "按最高室温开风扇", {"kind": "time", "at": "14:00"},
            'values = [float(hass.states.get("sensor.demo_bedroom_temperature").state), float(hass.states.get("sensor.demo_study_temperature").state)]\n'
            'if max(values) > 30:\n'
            f'    hass.services.call("switch", "turn_on", {{"entity_id": "{FAN}"}})\n'
            'else:\n'
            f'    hass.services.call("switch", "turn_off", {{"entity_id": "{FAN}"}})',
            "14点取两室最高温，大于30开风扇，否则关", ["读取两个温度", "求最大值", "按30阈值控制"])),
        ("temperature_difference", "efficiency", "室内 室外 温差 3 平均 自然 通风 temperature difference aggregate", rule(
            "按内外温差辅助通风", {"kind": "time", "at": "18:00"},
            'inside = (float(hass.states.get("sensor.demo_bedroom_temperature").state) + float(hass.states.get("sensor.demo_study_temperature").state)) / 2\n'
            'outside = float(hass.states.get("sensor.demo_outdoor_temperature").state)\n'
            'if inside - outside >= 3 and outside >= 18:\n'
            f'    hass.services.call("switch", "turn_on", {{"entity_id": "{FAN}"}})\n'
            'else:\n'
            f'    hass.services.call("switch", "turn_off", {{"entity_id": "{FAN}"}})',
            "18点室内平均温比室外高至少3度且室外不低于18度才开风扇", ["求室内平均温", "计算内外差并检查室外下限", "决定是否辅助通风"])),
        ("presence_vote", "safety", "三个 运动 传感器 多数 投票 二取三 一致性 presence majority vote", rule(
            "多传感器多数提醒", {"kind": "interval", "seconds": 30},
            'votes = 0\n'
            'for entity_id in ["binary_sensor.demo_motion", "binary_sensor.demo_motion_2", "binary_sensor.demo_motion_3"]:\n'
            '    if hass.states.get(entity_id).state == "on":\n'
            '        votes = votes + 1\n'
            'active = votes >= 2\n'
            'if active and not memory.get("occupied", False):\n'
            '    hass.services.call("notify", "demo", {"message": "至少两个传感器报告运动，请核对"})\n'
            'memory["occupied"] = active',
            "每30秒统计三路运动，至少两路从不满足变为满足时提醒一次", ["汇总三路开关读数", "二取三判定", "只在多数状态上升沿提醒"])),
        ("power_budget", "efficiency", "功率 总和 上限 1000 咖啡机 电视 优先级 power sum budget", rule(
            "总功率超限关闭低优先设备", {"kind": "interval", "seconds": 60},
            'total = float(hass.states.get("sensor.demo_tv_power").state) + float(hass.states.get("sensor.demo_coffee_power").state)\n'
            'memory["last_total"] = total\n'
            'if total > 1000 and hass.states.get("switch.demo_coffee").state == "on":\n'
            '    hass.services.call("switch", "turn_off", {"entity_id": "switch.demo_coffee"})',
            "每分钟汇总电视与咖啡机功率，超过1000时仅关低优先级咖啡机", ["读取两路功率求和", "保存最近总量", "超预算且咖啡机开启才关闭，不动电视"])),
        ("smoke_shutdown", "safety", "烟雾 应急 分组 关闭 非必要 通知 smoke shutdown loop", rule(
            "烟雾事件关闭指定组并通知", {"kind": "state", "entity_id": "binary_sensor.demo_smoke", "to": "on"},
            'for item in devices:\n'
            '    if "nonessential" in item["tags"]:\n'
            '        hass.services.call(item["domain"], "turn_off", {"entity_id": item["entity_id"]})\n'
            'hass.services.call("notify", "demo", {"message": "烟雾事件：已关闭演示指定组，请人工核查"})',
            "模拟烟雾事件关闭用户指定组并提醒，保留照明和安防", ["接收烟雾上升沿", "按nonessential标签逐一关闭", "发送演示通知"])),
        ("leak_protection", "safety", "漏水 水阀 总阀 花园 批量 关闭 分组 leak valve loop", rule(
            "漏水关闭水阀组", {"kind": "state", "entity_id": "binary_sensor.demo_leak", "to": "on"},
            'for item in devices:\n'
            '    if "water_valve" in item["tags"] and item["state"] == "on":\n'
            '        hass.services.call(item["domain"], "turn_off", {"entity_id": item["entity_id"]})\n'
            'hass.services.call("notify", "demo", {"message": "模拟漏水：已关闭开启中的指定水阀"})',
            "漏水时仅关闭指定水阀组中开启的阀门，然后提醒", ["接收漏水事件", "按标签与当前状态筛选水阀", "逐一关闭并通知"])),
    ]
    # 中文：模式是控制结构标签，目标是使用目的；二者都不直接等于聚类器学到的簇标签。
    patterns = {
        'state_machine': ['away', 'return_home', 'sleep_mode', 'vacation_mode', 'guest_mode'],
        'poll_timeout': ['duration', 'poll', 'vacancy_delay', 'humidity_duration', 'air_reminder'],
        'event_sequence': ['sequence', 'double_motion', 'door_night_light', 'departure_sequence', 'coffee_after_return'],
        'aggregation': ['average', 'max_temperature', 'temperature_difference', 'presence_vote', 'power_budget'],
        'conditional_loop': ['air', 'night', 'weather', 'smoke_shutdown', 'leak_protection'],
    }
    pattern_by_id = {key: pattern for pattern, keys in patterns.items() for key in keys}
    return [{"id": key, "taxonomy": taxonomy, "pattern": pattern_by_id[key], "description": desc,
             "rule": dict(spec, script='# 中文：独立编写的参考规则：' + spec['name'] + '\n' + spec['script'])}
            for key, taxonomy, desc, spec in specs]


def demo_cases():
    """中文：为25条参考规则分别定义事件与行为判据；判据不发送给真实生成模型。"""
    cases = {
        "air": {"query": "客厅PM10进入大于75的区间且净化器关闭时开启它。", "steps": [
            {"time": 1, "states": {PM10: "60"}}, {"time": 2, "states": {PM10: "100"}}],
            "expected": {PURIFIER: "on"}, "calls": 1},
        "night": {"query": "每天晚上23点关闭所有非必要设备，但保持夜灯和安防设备开启。", "steps": [
            {"time": 82799, "states": {}}, {"time": 82800, "states": {}}],
            "expected": {"switch.demo_tv": "off", "switch.demo_coffee": "off",
                         "light.demo_night": "on", "switch.demo_camera": "on"}, "calls": 4},
        "average": {"query": "每天20点计算卧室和书房平均温度，大于28度打开卧室风扇，否则关闭。", "steps": [
            {"time": 72000, "states": {}}], "expected": {FAN: "on"}, "calls": 1},
        "sequence": {"query": "开门后120秒内若检测到运动就提醒，超过两分钟则不提醒。", "steps": [
            {"time": 10, "states": {"binary_sensor.demo_door": "on"}},
            {"time": 80, "states": {"binary_sensor.demo_motion": "on"}}], "expected": {}, "calls": 1},
        "duration": {"query": "门持续打开120秒后提醒我，中途关闭则取消提醒。", "steps": [
            {"time": 10, "states": {"binary_sensor.demo_door": "on"}},
            {"time": 129, "states": {}}, {"time": 130, "states": {}}], "expected": {}, "calls": 1},
        "weather": {"query": "每天早上6点查询天气，雨天关闭花园浇水，没雨则开启浇水。", "steps": [
            {"time": 21600, "states": {}}], "expected": {"switch.demo_irrigation": "off"}, "calls": 1},
        "away": {"query": "家庭模式切换到离家时记录away状态，并关闭非必要设备。", "steps": [
            {"time": 1, "states": {"input_select.demo_home_mode": "away"}}],
            "expected": {"switch.demo_tv": "off", "switch.demo_coffee": "off"}, "calls": 2},
        "poll": {"query": "每60秒检查PM10，超过150时发送提醒。", "initial": {PM10: "180"},
            "steps": [{"time": 59, "states": {}}, {"time": 60, "states": {}}],
            "expected": {}, "calls": 1},
    }
    # 中文：新增场景从触发事件独立给定期望状态及调用次数，不把参考代码当成验收答案。
    cases.update({
        'return_home': {'query': '家庭模式从离家切回居家时，记录居家并开启欢迎灯。',
            'initial': {'input_select.demo_home_mode': 'away'},
            'steps': [{'time': 1, 'states': {'input_select.demo_home_mode': 'home'}}],
            'expected': {'light.demo_hall': 'on'}, 'calls': 1},
        'sleep_mode': {'query': '进入睡眠模式时记录sleep，关闭电视与咖啡机，开启夜灯。',
            'steps': [{'time': 1, 'states': {'input_select.demo_home_mode': 'sleep'}}],
            'expected': {'switch.demo_tv': 'off', 'switch.demo_coffee': 'off', 'light.demo_night': 'on'}, 'calls': 3},
        'vacation_mode': {'query': '进入度假模式记录vacation，关电暖器，按天气决定浇水。',
            'steps': [{'time': 1, 'states': {'input_select.demo_home_mode': 'vacation'}}],
            'expected': {'switch.demo_heater': 'off', 'switch.demo_irrigation': 'off'}, 'calls': 2},
        'guest_mode': {'query': '进入访客模式记录guest，开启玄关灯并按我的选择关闭摄像头。',
            'initial': {'switch.demo_camera': 'on'},
            'steps': [{'time': 1, 'states': {'input_select.demo_home_mode': 'guest'}}],
            'expected': {'light.demo_hall': 'on', 'switch.demo_camera': 'off'}, 'calls': 2},
        'vacancy_delay': {'query': '连续五分钟没有运动才关闭电视与夜灯，中途有运动则取消。',
            'initial': {'binary_sensor.demo_motion': 'on', 'light.demo_night': 'on'},
            'steps': [{'time': 10, 'states': {'binary_sensor.demo_motion': 'off'}}, {'time': 309, 'states': {}}, {'time': 310, 'states': {}}],
            'expected': {'switch.demo_tv': 'off', 'light.demo_night': 'off'}, 'calls': 2},
        'humidity_duration': {'query': '湿度超过65持续两分钟才开除湿机，中途回落则取消。',
            'steps': [{'time': 1, 'states': {'sensor.demo_humidity': '70'}}, {'time': 120, 'states': {}}, {'time': 121, 'states': {}}],
            'expected': {'switch.demo_dehumidifier': 'on'}, 'calls': 1},
        'air_reminder': {'query': '每分钟检查PM10，超过150时提醒，但十分钟内不要重复提醒。',
            'initial': {PM10: '180'},
            'steps': [{'time': 60, 'states': {}}, {'time': 120, 'states': {}}, {'time': 659, 'states': {}}, {'time': 660, 'states': {}}],
            'expected': {}, 'calls': 2},
        'double_motion': {'query': '20秒内两次运动上升沿开玄关灯，触发后这对事件不再复用。',
            'steps': [{'time': 1, 'states': {'binary_sensor.demo_motion': 'on'}}, {'time': 2, 'states': {'binary_sensor.demo_motion': 'off'}},
                      {'time': 10, 'states': {'binary_sensor.demo_motion': 'on'}}, {'time': 11, 'states': {'binary_sensor.demo_motion': 'off'}},
                      {'time': 15, 'states': {'binary_sensor.demo_motion': 'on'}}],
            'expected': {'light.demo_hall': 'on'}, 'calls': 1},
        'door_night_light': {'query': '晚上22点到早上6点，开门后90秒内检测到运动才开玄关灯。',
            'steps': [{'time': 79200, 'states': {'binary_sensor.demo_door': 'on'}}, {'time': 79250, 'states': {'binary_sensor.demo_motion': 'on'}}],
            'expected': {'light.demo_hall': 'on'}, 'calls': 1},
        'departure_sequence': {'query': '运动结束后60秒内关门时，提醒我核对离家设备，不直接认定离家。',
            'initial': {'binary_sensor.demo_motion': 'on', 'binary_sensor.demo_door': 'on'},
            'steps': [{'time': 10, 'states': {'binary_sensor.demo_motion': 'off'}}, {'time': 50, 'states': {'binary_sensor.demo_door': 'off'}}],
            'expected': {}, 'calls': 1},
        'coffee_after_return': {'query': '先报告到家，180秒内再出现运动且处于居家模式才开咖啡机，每次到家只用一次。',
            'initial': {'switch.demo_coffee': 'off'},
            'steps': [{'time': 10, 'states': {'binary_sensor.demo_presence': 'on'}}, {'time': 100, 'states': {'binary_sensor.demo_motion': 'on'}}],
            'expected': {'switch.demo_coffee': 'on'}, 'calls': 1},
        'max_temperature': {'query': '14点比较卧室与书房最高温，大于30度开风扇，否则关闭。',
            'initial': {'sensor.demo_bedroom_temperature': '31'}, 'steps': [{'time': 50400, 'states': {}}],
            'expected': {FAN: 'on'}, 'calls': 1},
        'temperature_difference': {'query': '18点室内两室平均温比室外高至少3度，且室外至少18度，才开风扇。',
            'steps': [{'time': 64800, 'states': {}}], 'expected': {FAN: 'on'}, 'calls': 1},
        'presence_vote': {'query': '每30秒查看三个运动传感器，至少两个报告运动时提醒一次，持续满足不重复。',
            'initial': {'binary_sensor.demo_motion': 'on', 'binary_sensor.demo_motion_2': 'on'},
            'steps': [{'time': 30, 'states': {}}, {'time': 60, 'states': {}}], 'expected': {}, 'calls': 1},
        'power_budget': {'query': '每分钟汇总电视与咖啡机功率，超过1000瓦只关闭咖啡机，保留电视。',
            'steps': [{'time': 60, 'states': {}}], 'expected': {'switch.demo_coffee': 'off'}, 'calls': 1},
        'smoke_shutdown': {'query': '模拟烟雾出现时关闭非必要设备并提醒，保留夜灯和安防。',
            'steps': [{'time': 1, 'states': {'binary_sensor.demo_smoke': 'on'}}],
            'expected': {'switch.demo_tv': 'off', 'switch.demo_coffee': 'off'}, 'calls': 3},
        'leak_protection': {'query': '模拟漏水出现时关闭所有开启的指定水阀，然后提醒。',
            'steps': [{'time': 1, 'states': {'binary_sensor.demo_leak': 'on'}}],
            'expected': {'switch.demo_main_valve': 'off', 'switch.demo_garden_valve': 'off'}, 'calls': 3},
    })
    return cases


def fixture_rule(case):
    """中文：离线回放显式使用已知规则；不将其伪装成自然语言模型推理。"""
    return deepcopy(next(x["rule"] for x in expert_rules() if x["id"] == case))
