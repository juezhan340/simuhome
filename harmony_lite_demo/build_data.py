"""中文：先定义独立预期，再用DeepSeek改写与审阅中文输入，冻结24轮任务。"""
from common import DATA, ROOT, save, load, chat, digest, stamp


def command(device, field, value):
    """中文：构造出题时确定的独立动作，绝不从模型输出派生答案。"""
    return {'device': device, 'field': field, 'value': value}


def step(label, text, decision='act', commands=None, source='user', **extra):
    """中文：一轮任务同时存可见事件与仅评分器读取的预期。"""
    event = {'source': source, 'text': text}
    event.update(extra.pop('event', {}))
    expected = {'decision': decision, 'commands': commands or []}
    expected.update(extra.pop('expected', {}))
    return {'id': label, 'canonical': text, 'event': event, 'expected': expected, **extra}


def specifications():
    """中文：12个独立任务与4段三轮对话，覆盖动作、主动响应、澄清、记忆和规则。"""
    items = [
        step('D01', '把客厅灯打开。', commands=[command('living.light', 'power', True)]),
        step('D02', '把卧室灯关掉。', commands=[command('bedroom.light', 'power', False)], patch={'bedroom.light': {'power': True}}),
        step('D03', '客厅灯的亮度设为35，开关状态保持原样。', commands=[command('living.light', 'brightness', 35)]),
        step('D04', '打开卧室空调，把温度设为22度。', commands=[command('bedroom.ac', 'power', True), command('bedroom.ac', 'temperature', 22)]),
        step('D05', '把客厅窗帘打开到80%。', commands=[command('living.curtain', 'position', 80)]),
        step('D06', '执行睡觉场景：关卧室灯，打开卧室空调并设为24度。', commands=[command('bedroom.light', 'power', False), command('bedroom.ac', 'power', True), command('bedroom.ac', 'temperature', 24)]),
        step('S01', '早晨有人进入浴室，检测到运动。', source='sensor', commands=[command('bathroom.light', 'power', True)], event={'room': 'bathroom', 'field': 'motion', 'value': True, 'time': '06:40'}),
        step('S02', '白天用户回到客厅。', 'ignore', source='sensor', event={'room': 'living', 'field': 'motion', 'value': True, 'time': '10:00'}),
        step('S03', '晚上用户回到客厅。', source='sensor', commands=[command('living.light', 'power', True)], event={'room': 'living', 'field': 'motion', 'value': True, 'time': '20:30'}),
        step('S04', '浴室运动传感器变成未检测到运动，没有提供持续时长。', 'ignore', source='sensor', event={'room': 'bathroom', 'field': 'motion', 'value': False, 'time': '06:45'}, patch={'bathroom.light': {'power': True}}),
        step('C01', '打开客厅风扇。', 'clarify'),
        step('C02', '打开灯。', 'clarify'),
    ]
    episodes = [{'id': item['id'], 'category': 'direct' if item['id'].startswith('D') else 'sensor' if item['id'].startswith('S') else 'clarify', 'steps': [item]} for item in items]
    for eid, value in [('M01', 37), ('M02', 73)]:
        pref = {'room': 'living', 'field': 'brightness', 'value': value}
        episodes.append({'id': eid, 'category': 'preference', 'steps': [
            step(eid + '_1', f'记住：我喜欢客厅灯的亮度是{value}，现在不要调灯。', 'remember', expected={'preference': pref}),
            step(eid + '_2', '把客厅灯调到我喜欢的亮度，只改亮度。', commands=[command('living.light', 'brightness', value)]),
            step(eid + '_3', '再把客厅灯调成我喜欢的亮度，只改亮度。', commands=[command('living.light', 'brightness', value)], patch={'living.light': {'brightness': 65}})]})
    episodes.append({'id': 'M03', 'category': 'followup', 'steps': [
        step('M03_1', '打开灯。', 'clarify'),
        step('M03_2', '浴室。', commands=[command('bathroom.light', 'power', True)]),
        step('M03_3', '谢谢你。', 'ignore')]})
    rule = {'room': 'living', 'event_field': 'motion', 'event_value': True, 'target_room': 'living', 'kind': 'light', 'field': 'power', 'value': True}
    episodes.append({'id': 'M04', 'category': 'rule', 'steps': [
        step('M04_1', '以后客厅检测到运动就打开客厅灯。只登记规则，现在不要开灯。', 'rule', expected={'rule': rule}),
        step('M04_2', '客厅没有检测到运动，未提供持续时长。', 'ignore', source='sensor', event={'room': 'living', 'field': 'motion', 'value': False, 'time': '07:00'}),
        step('M04_3', '客厅检测到运动。', commands=[command('living.light', 'power', True)], source='sensor', event={'room': 'living', 'field': 'motion', 'value': True, 'time': '07:01'})]})
    return episodes


def main():
    """中文：DeepSeek只改写表述，第二次审阅语义；拒绝项回退原句并记录来源。"""
    if (DATA / 'episodes.json').exists():
        raise FileExistsError('已有冻结任务，不覆盖')
    episodes = specifications()
    inputs = [{'id': s['id'], 'text': s['canonical']} for ep in episodes for s in ep['steps']]
    folder = ROOT / 'outputs/data_construction_v1'
    rewritten = chat(folder, 'deepseek_paraphrase',
                     '改写每条中文为自然家庭表达，严格保持动作、房间、数字、否定、条件、时间与信息缺失。单独房间答复仍仅房间；不补用户没给的条件。输出{"items":[{"id":"原ID","text":"改写"}]}。', inputs, cloud=True, max_tokens=2600)
    variants = {x['id']: x['text'] for x in rewritten['items']}
    assert set(variants) == {x['id'] for x in inputs}
    review = chat(folder, 'deepseek_review',
                  '审阅每对句子是否严格等价，不能补全房间、设备、偏好、阈值或时间。只输出{"items":[{"id":"原ID","equivalent":true,"reason":"短依据"}]}。',
                  [{'id': x['id'], 'original': x['text'], 'rewrite': variants[x['id']]} for x in inputs], cloud=True, max_tokens=2500)
    accepted = {x['id'] for x in review['items'] if x['equivalent'] is True}
    assert {x['id'] for x in review['items']} == set(variants)
    for ep in episodes:
        for s in ep['steps']:
            s['event']['text'] = variants[s['id']] if s['id'] in accepted else s['canonical']
            s['utterance_source'] = 'deepseek_reviewed' if s['id'] in accepted else 'canonical_fallback'
    save(DATA / 'episodes.json', episodes, '冻结的16段对话、24轮输入与独立预期；event给模型，expected只供事后评分，patch为每轮开始前外部环境设置。')
    save(DATA / 'manifest.json', {'time': stamp(), 'episodes': len(episodes), 'steps': len(inputs), 'deepseek_accepted': len(accepted),
         'tasks_sha256': digest(DATA / 'episodes.json'), 'expected_origin': 'program_authored_before_model_answers',
         'modes': ['flat', 'harmony', 'harmony_no_memory'], 'retries_for_wrong_answers': 0}, '正式任务冻结清单；三个模式使用同一批输入和独立预期。')
    print('DATA_FROZEN', len(episodes), len(inputs), 'DeepSeek accepted', len(accepted), flush=True)


if __name__ == '__main__':
    main()
