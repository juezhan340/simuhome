"""中文：调动DeepSeek合成规格表述和指令，再由程序构建隔离的数据与独立答案。"""
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
from copy import deepcopy
import argparse
import random
import json
from common import DATA, OUT, SEED, Client, save, load, compact, answer, render, SYSTEM, LEARN_SYSTEM

FAMILIES = [
    {'family': 'light', 'name': '阅读灯', 'action': 'brightness', 'ranges': [[1, 100], [1, 10]], 'label': '亮度'},
    {'family': 'climate', 'name': '空调', 'action': 'temperature', 'ranges': [[16, 30], [18, 26]], 'label': '温度'},
    {'family': 'humidifier', 'name': '加湿器', 'action': 'humidity', 'ranges': [[30, 80], [40, 70]], 'label': '目标湿度'},
    {'family': 'fan', 'name': '风扇', 'action': 'speed', 'ranges': [[1, 3], [1, 5]], 'label': '风速档位'},
]
INTENTS = ['min', 'max', 'mid', 'off']
SIZES = {'train': 10, 'validation': 2, 'test': 4}


def teacher_family(family):
    """中文：教师只产生语言材料，结构化能力和标准答案由程序控制。"""
    system = ('你是智能家居训练数据助手。只返回JSON。不重复：同一个结论只说一次。'
              '不汇报步骤、不输出emoji、不要附加总结。每条指令必须语义明确。')
    request = {'task': '为固定设备能力生成中文规格说明和多样指令，严格遵守给定动作及范围，不发明能力。',
               'family': family, 'description_requirements': '为两个ranges分别生成100到160字中文说明，含动作英文名、精确数值上下限、power布尔开关；不要写型号、房间、当前状态。',
               'phrase_requirements': '每条含原样占位符{room}和设备名称。min为调到最低、max最高、mid上下限中间值、off关闭。min/max/mid不要写具体数值、百分比或单位换算，不要用相对增减。不同split必须用不同句式。',
               'sizes_per_intent': SIZES,
               'output_schema': {'descriptions': ['第一个范围规格说明', '第二个范围规格说明'],
                                 'phrases': {s: {i: ['...'] for i in INTENTS} for s in SIZES}}}
    client = Client(OUT / 'teacher', 'deepseek')
    text, meta = client.call('synthesize_' + family['family'], system, compact(request), limit=5500)
    for attempt in range(4):
        # 中文：教师计数或占位符错误仅在数据冻结前回传纠正，保留每次原始响应。
        obj = json.loads(text)
        errors = []
        for split, count in SIZES.items():
            for intent in INTENTS:
                values = obj.get('phrases', {}).get(split, {}).get(intent, [])
                if len(values) != count:
                    errors.append(f'{split}.{intent}必须恰好{count}条，目前{len(values)}条')
                if any('{room}' not in v or family['name'] not in v for v in values):
                    errors.append(f'{split}.{intent}每条必须包含原样{{room}}和{family["name"]}')
        phrases = [p for group in obj.get('phrases', {}).values() for values in group.values() for p in values]
        if not errors:
            break
        if attempt == 3:
            raise ValueError(compact(errors))
        text, meta = client.call('synthesize_' + family['family'] + f'_countrepair_v2_{attempt+1}', system, compact(request),
                                 limit=6500, previous=text, feedback=compact(errors))
    assert len(obj['descriptions']) == 2
    all_phrases = []
    for split, count in SIZES.items():
        for intent in INTENTS:
            phrases = obj['phrases'][split][intent]
            assert len(phrases) == count, (family['family'], split, intent, len(phrases))
            assert all('{room}' in p and family['name'] in p for p in phrases)
            all_phrases.extend(phrases)
    return {'family': family, 'material': obj, 'teacher': meta}


def clean_materials(materials):
    """中文：测试优先保留原句，训练去重；让教师按统一能力契约重写规格并逐项留证。"""
    removed = []
    for material in materials:
        seen = set()
        for split in ['test', 'validation', 'train']:
            for intent in INTENTS:
                accepted = []
                for phrase in material['material']['phrases'][split][intent]:
                    if phrase in seen:
                        removed.append({'family': material['family']['family'], 'split': split, 'phrase': phrase})
                    else:
                        seen.add(phrase)
                        accepted.append(phrase)
                assert accepted, '去重后类别为空'
                material['material']['phrases'][split][intent] = accepted
    client = Client(OUT / 'teacher', 'deepseek')
    payload = [{'family': m['family'], 'descriptions': m['material']['descriptions']} for m in materials]
    system = ('你是设备规格审核助手。只返回JSON，不重复同一个结论，不输出总结或emoji。'
              '按给定family中的动作、范围、设备名称重写规格。每种规格支持power布尔开关与一个数值动作。'
              '设置数值仅更新目标设定值，不受当前power影响，不改变power。不得发明模式、条件、额外动作或状态联动。'
              '每段90至130字，保留英文动作名和精确上下限；不要写房间、型号、当前状态。'
              '返回{"specifications":[{"family":"...","descriptions":["范围一规格","范围二规格"]}]}，包含全部四类。')
    text, _ = client.call('audit_specifications_v1', system, compact(payload), limit=2400)
    for attempt in range(3):
        # 中文：模型有时照抄原说明中“关机不能设置”的错误条件，冻结前强制语义契约检查。
        checked = json.loads(text)['specifications']
        invalid = [row['family'] for row in checked for description in row['descriptions']
                   if '不执行' in description or '关闭电源不妨碍更新目标值' not in description]
        if not invalid:
            break
        text, _ = client.call('audit_specifications_contract_v2_' + str(attempt + 1), system, compact(payload),
                              limit=3000, previous=text,
                              feedback='所有规格中删除power为true/false时是否允许设置的条件语句，禁止出现“不执行”。每段必须原样包含：关闭电源不妨碍更新目标值。请完整重写全部8段。')
    assert '不执行' not in text
    assert all('关闭电源不妨碍更新目标值' in d for r in json.loads(text)['specifications'] for d in r['descriptions'])
    cleaned = {row['family']: row['descriptions'] for row in json.loads(text)['specifications']}
    for material in materials:
        descriptions = cleaned[material['family']['family']]
        assert len(descriptions) == 2
        material['material']['descriptions'] = descriptions
    save(DATA / 'deduplication.json', removed, '冻结前剔除重复句式：优先保留测试，再验证，再训练；不根据模型分数筛题。')
    return materials


def learning_rows(specs):
    """中文：按论文的双向映射、规格问答两阶段构建训练对。"""
    mapping, qa = [], []
    for spec in specs:
        token, description = spec['token'], spec['description']
        for repeat in range(12):
            mapping.extend([
                {'system': LEARN_SYSTEM, 'user': f'还原设备规格：{token}', 'assistant': description, 'kind': 'token_to_spec'},
                {'system': LEARN_SYSTEM, 'user': f'输出这段规格对应的特殊token：{description}', 'assistant': token, 'kind': 'spec_to_token'}])
        facts = [
            ('主要数值动作的英文名称是什么？', spec['action']),
            ('主要数值动作允许的最小值是多少？', str(spec['low'])),
            ('主要数值动作允许的最大值是多少？', str(spec['high'])),
            ('主要数值动作允许的范围是什么？只输出JSON。', compact({'min': spec['low'], 'max': spec['high']})),
            ('是否允许power动作？只回答true或false。', 'true'),
            ('主要数值动作的中间值是多少？向下取整。', str((spec['low'] + spec['high']) // 2)),
            ('调到最高时动作和值是什么？只输出JSON。', compact({'action': spec['action'], 'value': spec['high']})),
            ('调到最低时动作和值是什么？只输出JSON。', compact({'action': spec['action'], 'value': spec['low']})),
        ]
        for repeat in range(8):
            for question, response in facts:
                qa.append({'system': LEARN_SYSTEM, 'user': f'设备规格：{token}\n{question}', 'assistant': response, 'kind': 'spec_qa'})
    return mapping, qa


def cases_for_split(materials, specs, split):
    """中文：同类双设备的规格、房间、ID和当前值随机化，答案只由冻结结构推导。"""
    rng = random.Random(SEED + list(SIZES).index(split))
    cases = []
    for material in materials:
        family = material['family']
        pair = [s for s in specs if s['family'] == family['family']]
        for intent in INTENTS:
            for phrase_index, phrase in enumerate(material['material']['phrases'][split][intent]):
                for repetition in range(6 if split == 'train' else 2):
                    target_spec = pair[repetition % 2]
                    rooms = rng.sample(['卧室', '客厅', '书房', '餐厅'], 2)
                    devices = []
                    ordered = [target_spec, next(s for s in pair if s != target_spec)]
                    for j, spec in enumerate(ordered):
                        # 中文：使用两种规格共有的状态范围，避免当前状态泄露规格身份。
                        low, high = max(s['low'] for s in pair), min(s['high'] for s in pair)
                        devices.append({'id': 'dev_' + str(rng.randint(100, 999)), 'room': rooms[j], 'name': family['name'],
                                        'state': {'power': bool(rng.randrange(2)), family['action']: rng.randint(low, high)}, 'spec_id': spec['id']})
                    while devices[0]['id'] == devices[1]['id']:
                        devices[1]['id'] = 'dev_' + str(rng.randint(100, 999))
                    rng.shuffle(devices)
                    case = {'id': f'{split}_{family["family"]}_{intent}_{phrase_index:02}_{repetition}',
                            'family': family['family'], 'command': phrase.format(room=rooms[0]), 'phrase_template': phrase,
                            'target_room': rooms[0], 'intent': intent, 'devices': devices}
                    case['expected'] = answer(case, specs)
                    cases.append(case)
    rng.shuffle(cases)
    return cases


def validate(specs, partitions):
    """中文：验证切分隔离、规格必要性、动态状态范围与答案来源。"""
    phrase_sets = {s: {c['phrase_template'] for c in rows} for s, rows in partitions.items()}
    for left in phrase_sets:
        for right in phrase_sets:
            if left < right:
                assert not phrase_sets[left] & phrase_sets[right], '训练和评测句式泄漏'
    commands = {s: {c['command'] for c in rows} for s, rows in partitions.items()}
    assert not commands['train'] & (commands['test'] | commands['validation'])
    for rows in partitions.values():
        for case in rows:
            assert answer(case, specs) == case['expected']
            assert all(s['token'] not in render(case, specs, 'full') for s in specs)
    return {'split_counts': {s: len(v) for s, v in partitions.items()}, 'exact_phrase_overlap': 0,
            'exact_command_overlap': 0, 'answer_source': '冻结的规格、意图和目标房间，程序独立计算',
            'test_scope': '已知8种规格；未见过的指令句式、房间组合、ID、状态；不测未知设备规格'}


def main():
    """中文：恢复缓存的真实DeepSeek调用，冻结数据与配置，不因评测结果重写题目。"""
    if (DATA / 'manifest.json').exists():
        print('DATA ALREADY FROZEN', flush=True)
        return
    with ThreadPoolExecutor(max_workers=2) as pool:
        materials = list(pool.map(teacher_family, FAMILIES))
    materials = clean_materials(materials)
    save(DATA / 'teacher_materials.json', materials, 'DeepSeek真实合成的规格表述和分组指令；原始请求响应保存在outputs/teacher/raw_calls。')
    indices = list(range(1, 9))
    random.Random(SEED).shuffle(indices)
    specs = []
    for material in materials:
        family = material['family']
        for index, bounds in enumerate(family['ranges']):
            # 中文：规范尾注由程序补上，保证教师自然语言与可执行能力范围一致。
            canonical = {'power': 'boolean', family['action']: {'type': 'integer', 'min': bounds[0], 'max': bounds[1]}}
            specs.append({'id': f'{family["family"]}_{index}', 'family': family['family'], 'action': family['action'],
                          'low': bounds[0], 'high': bounds[1], 'token': f'<spec_token_{indices[len(specs)]}>',
                          'description': material['material']['descriptions'][index] + '\n唯一允许的动作及约束：' + compact(canonical)})
    save(DATA / 'specs.json', specs, '8种静态规格，4类各两种范围；每种规格对应独立单token。当前状态不压缩。')
    partitions = {s: cases_for_split(materials, specs, s) for s in SIZES}
    manifest = validate(specs, partitions)
    for split, rows in partitions.items():
        save(DATA / (split + '.json'), rows, f'{split}冻结题目，expected仅供训练标签或事后评分，不随模型输入发送。')
    mapping, qa = learning_rows(specs)
    task_rows = []
    for case in partitions['train']:
        for mode in ['full', 'compressed']:
            task_rows.append({'system': SYSTEM, 'user': render(case, specs, mode), 'assistant': compact(case['expected']), 'kind': mode})
    save(DATA / 'mapping.json', mapping, '阶段一：特殊token和完整规格的双向映射训练对，重复用于学习稳定静态知识。')
    save(DATA / 'qa.json', qa, '阶段二：动作名称、上下限、开关能力等规格问答。')
    save(DATA / 'task_train.json', task_rows, '阶段三：相同训练题的完整规格和压缩规格各一份；同一模型同时支持两种输入。')
    manifest.update(seed=SEED, specs=8, mapping_rows=len(mapping), qa_rows=len(qa), task_rows=len(task_rows),
                    teacher_backend='实际配置的DeepSeek API；仅用于离线数据合成',
                    training={'method': 'LoRA r16 + 新增token嵌入可训练', 'epochs': [3, 3, 2],
                              'batch_size': 4, 'gradient_accumulation': 4, 'learning_rates': [0.001, 0.0005, 0.0003],
                              'max_length': 896, 'seed': SEED},
                    controls=['base_full', 'base_compressed', 'trained_full', 'trained_compressed', 'trained_masked', 'trained_swapped'])
    save(DATA / 'manifest.json', manifest, '在训练和正式测试前冻结的数据规模、切分、训练超参数和对照组。')
    print(compact(manifest), flush=True)


if __name__ == '__main__':
    main()
