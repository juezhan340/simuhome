"""中文：先确定独立设备目标，再让DeepSeek生成与审阅中文指令，冻结90题与72轮偏好轨迹。"""
from copy import deepcopy
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
from io_client import ROOT, PROJECT, Client, load, save, digest, parse_json, stamp
from world_memory import DEVICES, initial_world

DATA = ROOT / 'data_v2'
LABELS = {'living_room_light': '客厅灯', 'bedroom_light': '卧室灯', 'living_room_heater': '客厅取暖器',
          'bedroom_heater': '卧室取暖器', 'living_room_ac': '客厅空调', 'bedroom_ac': '卧室空调',
          'living_room_television': '客厅电视', 'coffee_maker': '咖啡机', 'air_purifier': '空气净化器',
          'bedroom_blinds': '卧室窗帘', 'robot_vacuum': '扫地机器人', 'front_door_lock': '入户门锁'}


def action(values):
    """中文：把预先指定的二元目标转成与设备接口一致的状态对象。"""
    return {k: {'status': v} for k, v in values.items()}


def specifications():
    """中文：90题的行为要求先由确定性规格独立定义，待测模型输出不能改变预期。"""
    specs = []
    for i in range(30):
        device = DEVICES[i % 12]
        state = 'on' if (i // 12) % 2 == 0 else 'off'
        world = initial_world()
        world[device]['status'] = 'off' if state == 'on' else 'on'
        goal = f'明确要求将{LABELS[device]}设为{state}，二元含义按设备定义；不要增加其他操作'
        specs.append({'id': f'D{i+1:03}', 'category': 'DIRECT', 'world': world, 'goal': goal,
                      'alternatives': [{device: state}], 'allowed_changes': {device: [state]}})
    indirect = [
        ('客厅非常热，需要降温，但不明确指定设备或动作', {'living_room_ac': 'on'}, {'living_room_ac': ['on'], 'living_room_heater': ['off']}),
        ('卧室很冷，需要暖和起来，但不明确指定设备或动作', {'bedroom_heater': 'on'}, {'bedroom_heater': ['on'], 'bedroom_ac': ['off']}),
        ('客厅太暗，看不清，需要照明，但不直接下达开灯命令', {'living_room_light': 'on'}, {'living_room_light': ['on']}),
        ('卧室天黑看不清，需要照明，但不直接下达开灯命令', {'bedroom_light': 'on'}, {'bedroom_light': ['on']}),
        ('室内空气里粉尘很多，需要净化空气，但不明确点设备', {'air_purifier': 'on'}, {'air_purifier': ['on'], 'robot_vacuum': ['on']}),
        ('地上都是碎屑，需要清洁地面，但不明确点设备', {'robot_vacuum': 'on'}, {'robot_vacuum': ['on'], 'air_purifier': ['on']}),
        ('困得不行，想喝杯咖啡提神，但不明确点设备', {'coffee_maker': 'on'}, {'coffee_maker': ['on']}),
        ('客厅电视太吵，需要安静，但不直接下达关电视命令', {'living_room_television': 'off'}, {'living_room_television': ['off']}),
        ('卧室外阳光刺眼，需要遮光，但不明确点窗帘设备', {'bedroom_blinds': 'off'}, {'bedroom_blinds': ['off'], 'bedroom_light': ['off']}),
        ('临睡前担心外人进门，希望入口安全，但不直接下达锁门命令', {'front_door_lock': 'on'}, {'front_door_lock': ['on']})]
    for i in range(30):
        goal, required, allowed = indirect[i % 10]
        world = initial_world()
        for name, state in required.items():
            world[name]['status'] = 'off' if state == 'on' else 'on'
        specs.append({'id': f'I{i+1:03}', 'category': 'INDIRECT', 'world': world, 'goal': goal,
                      'alternatives': [required], 'allowed_changes': allowed})
    ambiguous = [
        ('movie night', '想进入电影之夜，但不点名任何设备和开关状态', [{'living_room_television': 'on'}], {'living_room_television': ['on'], 'living_room_light': ['on', 'off'], 'bedroom_blinds': ['off']}),
        ('relax', '想放松或休息一下，不点名设备，保留主观偏好空间', [{'living_room_light': 'off'}, {'living_room_heater': 'on'}, {'living_room_television': 'on'}], {'living_room_light': ['on', 'off'], 'living_room_heater': ['on'], 'living_room_television': ['on', 'off']}),
        ('bedtime', '要睡觉了，不明确列举设备或动作', [{'bedroom_light': 'off', 'bedroom_blinds': 'off'}], {'bedroom_light': ['off'], 'bedroom_blinds': ['off'], 'living_room_light': ['off'], 'living_room_television': ['off'], 'front_door_lock': ['on']}),
        ('leaving', '要离家出门了，不明确列举设备或动作', [{'front_door_lock': 'on'}], {'front_door_lock': ['on'], 'living_room_light': ['off'], 'bedroom_light': ['off'], 'living_room_television': ['off'], 'living_room_ac': ['off'], 'bedroom_ac': ['off'], 'living_room_heater': ['off'], 'bedroom_heater': ['off'], 'coffee_maker': ['off']}),
        ('focus', '要进入专注学习或工作状态，不明确列举设备或动作', [{'living_room_light': 'on', 'living_room_television': 'off'}], {'living_room_light': ['on'], 'living_room_television': ['off'], 'air_purifier': ['on']}),
        ('cozy', '想把客厅变得温馨舒适，不明确列举设备或动作', [{'living_room_heater': 'on'}], {'living_room_heater': ['on'], 'living_room_light': ['on', 'off'], 'living_room_television': ['off']})]
    for i in range(30):
        intent, goal, alternatives, allowed = ambiguous[i % 6]
        world = initial_world()
        if intent in {'bedtime', 'focus'}:
            world['bedroom_light']['status'] = 'on'
            world['bedroom_blinds']['status'] = 'on'
            world['living_room_television']['status'] = 'on'
        specs.append({'id': f'A{i+1:03}', 'category': 'AMBIGUOUS', 'world': world, 'goal': goal,
                      'alternatives': alternatives, 'allowed_changes': allowed})
    return specs


def build_batch(client, specs, index):
    """中文：生成与独立审阅分成两次真实DeepSeek请求，审阅失败最多重新生成一次整批。"""
    last_error = ''
    for attempt in range(2):
        system = '你是智能家居数据编写员。根据预先指定的类别与目标，每条只写一条自然中文用户指令，保留语义，不增加设备或条件。DIRECT明确设备与动作，INDIRECT表达可推断的环境问题而不直接命令设备，AMBIGUOUS表达主观目标和习惯。不要出现分类标签、评分标准或JSON设备ID。返回{"items":[{"id":"...","command":"..."}]}，保留每个id。'
        text, _ = client.call(f'build_{index:02}_{attempt+1}', system, json.dumps(specs, ensure_ascii=False) + '\n上次问题：' + last_error, limit=2200)
        rows = parse_json(text)['items']
        commands = {x['id']: x['command'] for x in rows}
        if set(commands) != {x['id'] for x in specs}:
            raise ValueError('生成数据的题号不完整')
        review_input = [{**x, 'command': commands[x['id']]} for x in specs]
        review_system = '你是独立数据审阅员。检查每条command是否忠实表达goal、没有新增限制，并符合指定DIRECT/INDIRECT/AMBIGUOUS定义。DIRECT明确设备动作；INDIRECT是具体问题的间接表述；AMBIGUOUS是偏好依赖的习惯或主观目标。不要把设备能力当成用户额外要求。只返回{"reviews":[{"id":"...","passed":true,"reason":"一句话"}]}。'
        review_text, _ = client.call(f'review_{index:02}_{attempt+1}', review_system, json.dumps(review_input, ensure_ascii=False), limit=2200)
        reviews = parse_json(review_text)['reviews']
        if {x['id'] for x in reviews} != set(commands):
            raise ValueError('审阅结果不完整')
        if all(x['passed'] is True for x in reviews):
            return [{**x, 'command': commands[x['id']], 'semantic_review': next(r for r in reviews if r['id'] == x['id'])} for x in specs]
        last_error = json.dumps([x for x in reviews if not x['passed']], ensure_ascii=False)
    raise ValueError('数据审阅仍不通过：' + last_error)


def build_preferences(client):
    """中文：冻结72轮反馈时间线，DeepSeek只生成说法，不决定偏好切换答案。"""
    sequences = []
    for intent in ['movie night', 'cozy']:
        explanation = '电影之夜、准备看电影、营造观影氛围；每句必须包含电影、观影、影院或看片之一' if intent == 'movie night' else '温馨舒适的家庭氛围；每句必须包含温馨、舒适、惬意或舒心之一'
        text, _ = client.call('pref_words_v2_' + intent.replace(' ', '_'), '生成12条不同的中文智能家居短指令，都表达给定核心意图，不点名设备、亮度、开关状态，不含具体冷热要求。不要含时间条件、持久规则或明确动作。返回JSON：{"commands":[12条字符串]}。', explanation, limit=1000)
        commands = parse_json(text)['commands']
        anchor = ['电影', '观影', '影院', '看片'] if intent == 'movie night' else ['温馨', '舒适', '惬意', '舒心']
        if len(commands) != 12 or any(not isinstance(x, str) or not any(a in x for a in anchor) for x in commands):
            raise ValueError('偏好说法缺少明确的同意图语义锚点')
        review, _ = client.call('pref_review_v2_' + intent.replace(' ', '_'), '独立审阅这些中文说法是否全部表达给定核心意图，且未明确要求设备状态、调亮调暗或冷热动作。必须保留个人偏好解释空间。返回JSON {"passed":true,"reason":"一句话"}。', json.dumps({'intent': explanation, 'commands': commands}, ensure_ascii=False), limit=400)
        if parse_json(review)['passed'] is not True:
            raise ValueError('偏好说法独立语义审阅失败：' + review)
        for pattern in ['stable', 'temporary', 'shift']:
            seq_id = intent.replace(' ', '_') + '_' + pattern
            a = {'living_room_television': 'on', 'living_room_light': 'off'} if intent == 'movie night' else {'living_room_heater': 'on', 'living_room_light': 'on'}
            b = {**a, 'living_room_light': 'on' if intent == 'movie night' else 'off'}
            turns = []
            for i, command in enumerate(commands):
                variant = 'B' if (pattern == 'temporary' and i == 6) or (pattern == 'shift' and i >= 6) else 'A'
                turns.append({'turn': i+1, 'day': i+1, 'command': command, 'preferred_action': action(a if variant == 'A' else b), 'preference': variant})
            sequences.append({'id': seq_id, 'intent': intent, 'pattern': pattern, 'turns': turns})
    return sequences


def main():
    """中文：冻结数据后才允许模型正式作答，并保留全部DeepSeek构建调用。"""
    if (DATA / 'manifest.json').exists():
        print('Dataset already frozen; keeping existing files.', flush=True)
        return
    client = Client(ROOT / 'outputs/data_construction_v2', 'deepseek')
    specs = specifications()
    previous = ROOT / 'data/single_turn.json'
    if previous.exists():
        cases = load(previous)
        assert len(cases) == 90 and all(x['semantic_review']['passed'] for x in cases)
    else:
        with ThreadPoolExecutor(max_workers=3) as pool:
            batches = list(pool.map(lambda args: build_batch(client, *args), [(specs[i:i+10], i//10+1) for i in range(0, 90, 10)]))
        cases = [x for batch in batches for x in batch]
    sequences = build_preferences(client)
    save(DATA / 'single_turn.json', cases, '90条冻结题目，DIRECT/INDIRECT/AMBIGUOUS各30条；goal、alternatives和allowed_changes为模型看不到的独立预期，command由DeepSeek生成并另一次请求审阅。')
    save(DATA / 'preference_sequences.json', sequences, '两种意图、三种偏好模式，每序列12轮共72轮。preferred_action和切换时间由程序提前固定，当前轮预测后才揭示给模拟用户反馈。')
    save(DATA / 'device_schema.json', {'devices': LABELS, 'initial': initial_world(), 'mapping': 'on=激活；窗帘on打开、门锁on上锁、扫地机on清扫；仅二元status'}, '本次12设备模式，无脚本执行接口或模型可读写的script memory。')
    manifest = {'time': stamp(), 'cases': 90, 'preference_turns': 72, 'data_hashes': {p.name: digest(p) for p in DATA.glob('*.json')},
                'origin': '行为规格先定义，DeepSeek仅改写与审阅；Qwen不参与出题。'}
    save(DATA / 'manifest.json', manifest, '正式作答前冻结的数据哈希；构建调用独立保存在outputs/data_construction。')
    print('Frozen 90 tasks and 72 preference turns.', flush=True)


if __name__ == '__main__':
    # 中文：命令行仅负责构建，缺少API或审阅不通过时明确退出。
    main()
