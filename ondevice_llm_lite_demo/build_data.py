"""中文：清洗论文公开数据，按用户原句去重，冻结训练及独立评测材料。"""
from collections import Counter, defaultdict
from pathlib import Path
import json
import random
import re
import sys
from common import ROOT, DATA, OUT, PROJECT, SEED, SYSTEM, compact, save, load, normalize_command, digest

ALLOWED = {'light.turn_on', 'light.turn_off', 'switch.turn_on', 'switch.turn_off',
           'fan.turn_on', 'fan.turn_off', 'cover.open', 'cover.close',
           'lock.lock', 'lock.unlock', 'vacuum.start', 'vacuum.stop'}
ALIASES = {'cover.open': 'cover.open_cover', 'cover.close': 'cover.close_cover'}


def read_candidates():
    """中文：只保留单设备、无额外参数的十二种服务，删除同一句对应不同动作的歧义记录。"""
    groups = defaultdict(list)
    raw_counts = {}
    for path in sorted((ROOT / 'data_raw').glob('*.jsonl')):
        count = 0
        for line_number, line in enumerate(path.read_text('utf-8').splitlines(), 1):
            conv = json.loads(line)['conversations']
            user = next(x['value'] for x in conv if x['from'] == 'user')
            answer = next(x['value'] for x in conv if x['from'] == 'assistant')
            match = re.search(r'```homeassistant\s*(.*?)\s*```', answer, re.S)
            if not match:
                continue
            try:
                action = json.loads(match[1])
            except ValueError:
                continue
            if not isinstance(action, dict) or set(action) != {'service', 'target_device'} or action['service'] not in ALLOWED:
                continue
            reply = answer[:match.start()].strip()
            if not reply:
                continue
            target = {'service': ALIASES.get(action['service'], action['service']),
                      'device': action['target_device'], 'assistant': reply}
            groups[normalize_command(user)].append({'command': user, 'expected': target,
                                                   'source_file': path.name, 'source_line': line_number})
            count += 1
        raw_counts[path.name] = count
    clean, ambiguous = [], []
    for key, rows in sorted(groups.items()):
        actions = {(r['expected']['service'], r['expected']['device']) for r in rows}
        if len(actions) != 1:
            ambiguous.append(key)
        else:
            clean.append(rows[0])
    return clean, {'eligible_raw': raw_counts, 'unique_commands': len(groups), 'ambiguous_removed': ambiguous}


def balanced_take(rows, n, rng):
    """中文：按服务轮流抽样，避免小测试集被light类别完全支配。"""
    buckets = defaultdict(list)
    for row in rows:
        buckets[row['expected']['service']].append(row)
    for bucket in buckets.values():
        rng.shuffle(bucket)
    selected = []
    while len(selected) < n:
        progress = False
        for service in sorted(buckets):
            if buckets[service] and len(selected) < n:
                selected.append(buckets[service].pop())
                progress = True
        if not progress:
            raise ValueError('不足以抽取冻结样本')
    keys = {normalize_command(r['command']) for r in selected}
    return selected, [r for r in rows if normalize_command(r['command']) not in keys]


def paraphrases(rows):
    """中文：DeepSeek只改写测试原句并独立审阅；动作标签仍沿用冻结来源，不由学生模型决定。"""
    sys.path.insert(0, str(PROJECT / 'adahome_lite_demo'))
    from io_client import Client
    client = Client(OUT / 'teacher', 'deepseek')
    result = []
    for start in range(0, len(rows), 8):
        batch = rows[start:start + 8]
        requests = [{'id': r['id'], 'command': r['command']} for r in batch]
        system = ('Return JSON {"rewrites":[{"id":"...","command":"..."}]}. '
                  'Rewrite each English home command in a fresh natural style, preserving exactly the device '
                  'and operation. Do not add conditions, locations, intensity, devices or parameters. '
                  'No repetition, reports or emoji. Do not include entity IDs or answers.')
        response = client.call(f'paraphrase_{start:02}', system, compact(requests), limit=1800)
        # 中文：复用客户端返回结构，只接受明确通过独立语义审阅的整批说法。
        rewritten = json.loads(response[0])
        revised = rewritten['rewrites']
        assert {x['id'] for x in revised} == {x['id'] for x in requests}
        lookup = {x['id']: x['command'] for x in revised}
        audit_input = [{'id': r['id'], 'original': r['command'], 'rewrite': lookup[r['id']]} for r in batch]
        audit = client.call(f'review_{start:02}',
                            'Check whether each rewrite preserves exactly the same device and action as the original. '
                            'Reject any added conditions or omitted target. Return JSON {"checks":[{"id":"...","approved":true,"reason":"..."}]}. '
                            'Do not repeat information or add reports or emoji.', compact(audit_input), limit=1800)
        audited = json.loads(audit[0])
        assert all(x['approved'] is True for x in audited['checks']), audited
        assert {x['id'] for x in audited['checks']} == {x['id'] for x in requests}
        for row in batch:
            result.append(dict(row, id='P' + row['id'][1:], command=lookup[row['id']], family='paraphrase', parent_id=row['id']))
    return result


def main():
    """中文：固定一次拆分与教师改写，测试失败不触发重写标准答案。"""
    if (DATA / 'manifest.json').exists():
        raise RuntimeError('数据已经冻结；如需新实验请另建版本，不覆盖')
    rows, cleaning = read_candidates()
    rng = random.Random(SEED)
    rng.shuffle(rows)
    # 中文：先留出测试与验证原句，再取训练；清洗后的每条原句全局唯一。
    test, remaining = balanced_take(rows, 128, rng)
    validation, remaining = balanced_take(remaining, 96, rng)
    rng.shuffle(remaining)
    train = remaining[:1536]
    for split, family in [(train, 'train'), (validation, 'validation'), (test, 'synthetic')]:
        for i, row in enumerate(split, 1):
            row.update(id={'train': 'R', 'validation': 'V', 'synthetic': 'T'}[family] + f'{i:03}', family=family)
    probe, _ = balanced_take(test, 32, random.Random(SEED + 1))
    noisy = []
    for row in probe:
        # 中文：可复现文本扰动模拟大小写、空白和标点噪声，不冒充真实用户测试。
        words = row['command'].split()
        command = '  ' + '   '.join(words).upper() + ' please!!!'
        noisy.append(dict(row, id='N' + row['id'][1:], command=command, family='noisy', parent_id=row['id']))
    candidates = paraphrases(probe)
    # 中文：教师常用说法也可能与原始训练句重复；只做集合去重，不依据学生成绩筛选。
    seen = {normalize_command(r['command']) for r in train + validation + test + noisy}
    fresh, excluded = [], []
    for row in candidates:
        key = normalize_command(row['command'])
        if key in seen:
            excluded.append(row)
        else:
            seen.add(key)
            fresh.append(row)
    save(DATA / 'excluded_paraphrases.json', excluded, '教师改写与冻结基础数据或先前改写重复时剔除，与学生模型成绩无关。')
    all_test = test + noisy + fresh
    train_keys = {normalize_command(r['command']) for r in train}
    assert not train_keys & {normalize_command(r['command']) for r in validation + all_test}
    assert len({normalize_command(r['command']) for r in train + validation + test}) == len(train + validation + test)
    for name, value, explanation in [('train', train, '原始数据去重后冻结的训练题；expected三字段为监督目标。'),
                                     ('validation', validation, '验证题不参与参数更新；不使用它反复调参。'),
                                     ('test', all_test, '128条基础题、32条噪声变体、32条教师改写。后两类与基础题有关联，不能当作192个独立意图。')]:
        save(DATA / (name + '.json'), value, explanation)
    save(DATA / 'cleaning.json', cleaning, '保留的原始行数、按用户原句去重与歧义剔除记录；原数据同一句可能对应多份随机家庭。')
    services = sorted({r['expected']['service'] for r in train + validation + test})
    save(DATA / 'manifest.json', {'seed': SEED, 'system': SYSTEM, 'source_hash': digest(DATA / 'source.json'),
         'counts': {'train': len(train), 'validation': len(validation), 'synthetic': 128, 'noisy': 32, 'paraphrase': len(fresh)},
         'services': services, 'devices_train': len({r['expected']['device'] for r in train}),
         'test_known_device_count': sum(r['expected']['device'] in {x['expected']['device'] for x in train} for r in test),
         'aliases': ALIASES, 'splits': '重新拆分去重后的原始train+test，不等同于论文划分',
         'training': {'epochs': 2, 'batch_size': 8, 'gradient_accumulation': 2, 'learning_rate': 0.0002,
                      'lora_r': 16, 'lora_alpha': 32, 'max_length': 320, 'gradient_checkpointing': False},
         'data_hashes': {n: digest(DATA / (n + '.json')) for n in ['train', 'validation', 'test']}},
         '正式数据、规范化、模型输入及训练配置冻结记录。英文原句和英文回复保持原数据语言。模型只看到固定system与用户原句，家庭注册表与答案不发给模型。')
    print('DATA_FROZEN', compact(load(DATA / 'manifest.json')['counts']), flush=True)


if __name__ == '__main__':
    main()
