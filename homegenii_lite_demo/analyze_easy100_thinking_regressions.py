"""中文：只读复核新100题四组轨迹，另存配对统计与人工局部修正的诊断重放。"""
from pathlib import Path
from copy import deepcopy
from collections import Counter
from datetime import datetime
from zoneinfo import ZoneInfo
import hashlib
import json
import re

from core import validate_rule
from benchmark_easy100 import grade_easy, verify_dataset

ROOT = Path(__file__).resolve().parent
MATRIX = ROOT / 'outputs/qwen17b4b_matrix_20261129'
DATA = ROOT / 'outputs/benchmark_easy100_20261129'
OUT = MATRIX / 'thinking_regression_analysis_20261129'


def read(path):
    """中文：读取既有JSON证据，不覆盖输入。"""
    return json.loads(path.read_text(encoding='utf-8'))


def category(answer):
    """中文：按最后一次生成的实际停止阶段分类，运行异常与行为不符分开。"""
    if answer['passed']:
        return 'passed'
    last = answer['attempts'][-1]
    if last.get('error'):
        return 'static'
    if any(x.get('failure', {}).get('error') for x in last['behavior']['scenarios'] if x.get('failure')):
        return 'runtime'
    return 'behavior'


def repair(model, qid, candidate):
    """中文：明确列出人工诊断改动；这些改动只用于解释失败，不算模型纠错成绩。"""
    fixed = deepcopy(candidate)
    code = fixed['script']
    if model == 'qwen4b':
        if qid == 'Q001':
            code = code.replace("    if 'sensor_easy1_air_triggered' not in memory:\n", '')
            code = '\n'.join(line[4:] if line.startswith('        ') else line for line in code.splitlines() if "memory['sensor_easy1_air_triggered']" not in line)
        elif qid == 'Q002':
            code = code.replace(" and not memory.get('temperature_over_33', False)", '')
            code = '\n'.join(line for line in code.splitlines() if "memory['temperature_over_33']" not in line)
        elif qid == 'Q018':
            code = code.replace(' and (prev_temp is None or prev_temp >= 39)', '')
            code = '\n'.join(line for line in code.splitlines() if not line.startswith('prev_temp =') and "memory['temperature_state']" not in line)
        note = '删除脚本自加的记忆门控及其读写，保留原trigger与设备动作。'
    else:
        if qid in {'Q002', 'Q005'}:
            code = re.sub(r"(hass\.states\.get\('[^']+'\)\.state)( > (?:33|36))", r'float(\1)\2', code)
            note = '仅把重复的数值比较左侧转换为float。'
        elif qid in {'Q028', 'Q038'}:
            code = code.replace("event.get('old_state') != 'on'", "event.get('old_state') == 'on'")
            note = '仅将old_state与on的比较由!=改为==。'
        elif qid in {'Q037', 'Q039'}:
            code = re.sub(r" and hass\.states\.get\('light\.[^']+'\)\.state == 'off'", '', code)
            note = '仅删除用户未要求的灯必须为off条件。'
        elif qid == 'Q009':
            code = code.replace("'switch.easy9_dehumidifier'}):", "'switch.easy9_dehumidifier'})")
            code = '\n'.join(line[4:] if line.startswith('        ') else line for line in code.splitlines())
            note = '删除服务调用结尾多余的冒号，并将其后误缩进的记忆代码退一级。'
        elif qid == 'Q017':
            fixed['plan'] = [fixed['plan']]
            note = '仅将plan字符串包装成字符串列表。'
        elif qid == 'Q023':
            code = code.removesuffix('*')
            note = '仅删除脚本结尾孤立的*。'
        elif qid == 'Q029':
            code = code.replace('劝', ')')
            note = '将调用结尾的劝替换成缺失的右括号。'
        elif qid == 'Q031':
            code = code.replace('劝退', ')')
            note = '将调用结尾的劝退替换成缺失的右括号。'
        elif qid == 'Q045':
            code = "hass.services.call('switch', 'turn_off', {'entity_id': 'switch.easy5_irrigation'})"
            note = '删除import与自行计时整段逻辑，保留原time触发器及服务动作；此项是整段简化。'
        elif qid == 'Q093':
            fixed.pop('memory')
            note = '仅删除JSON顶层多出的memory字段，script完全不改。'
        else:
            raise ValueError(qid)
    fixed['script'] = code
    return fixed, note


def main():
    """中文：核对400份回答与444次原始调用，重放既有规则并另存失败诊断。"""
    verify_dataset(DATA)
    OUT.mkdir(exist_ok=True)
    tasks = {t['id']: t for t in read(DATA / 'questions.json')}
    worlds = read(DATA / 'worlds.json')
    prompts = read(DATA / 'prompts.json')
    result = {'scope': '仅新100题、1.7B与4B；不调用模型，不修改正式成绩。', 'models': {}, 'diagnostics': [], 'sources': {}}
    calls = replays = 0
    for model in ['qwen17b', 'qwen4b']:
        groups = {}
        raw_first = {}
        for mode in ['nothink', 'think']:
            group = MATRIX / f'{model}_easy100_{mode}'
            answers = {p.stem: read(p) for p in sorted((group / 'answers').glob('Q*.json'))}
            groups[mode] = answers
            for qid, answer in answers.items():
                assert answer['prompt'] == prompts[qid]
                source = group / 'answers' / (qid + '.json')
                result['sources'][str(source.relative_to(ROOT))] = hashlib.sha256(source.read_bytes()).hexdigest()
                last = answer['attempts'][-1]
                if 'behavior' in last:
                    task = tasks[qid]
                    actual = grade_easy(last['candidate'], task['test_scenarios'], worlds[task['world_id']])
                    assert json.loads(json.dumps(actual)) == last['behavior']
                    replays += 1
                for attempt in answer['attempts']:
                    path = group / attempt['model']['raw_call']
                    raw = read(path)
                    calls += 1
                    assert raw['http_status'] == 200
                    assert raw['response']['choices'][0]['finish_reason'] == 'stop'
                    msg = raw['response']['choices'][0]['message']
                    assert json.loads(msg['content']) == attempt['candidate']
                    assert bool(msg.get('reasoning_content')) == (mode == 'think')
                    result['sources'][str(path.relative_to(ROOT))] = hashlib.sha256(path.read_bytes()).hexdigest()
                    if attempt['attempt'] == 1:
                        raw_first[mode, qid] = raw['request']
        off, on = groups['nothink'], groups['think']
        regress = sorted(q for q in on if off[q]['passed'] and not on[q]['passed'])
        gain = sorted(q for q in on if not off[q]['passed'] and on[q]['passed'])
        both_fail = sorted(q for q in on if not off[q]['passed'] and not on[q]['passed'])
        paired_request_diffs = {}
        for q in on:
            a, b = raw_first['nothink', q], raw_first['think', q]
            diff = [k for k in set(a) | set(b) if a.get(k) != b.get(k)]
            assert diff == ['chat_template_kwargs'], diff
            paired_request_diffs[q] = diff
        result['models'][model] = {
            'off_first': sum(x['first_passed'] for x in off.values()), 'on_first': sum(x['first_passed'] for x in on.values()),
            'off_final': sum(x['passed'] for x in off.values()), 'on_final': sum(x['passed'] for x in on.values()),
            'regression_ids': regress, 'gain_ids': gain, 'both_fail_ids': both_fail,
            'off_categories': dict(Counter(category(x) for x in off.values())),
            'on_categories': dict(Counter(category(x) for x in on.values())),
            'first_request_differences': paired_request_diffs,
        }
        for qid in regress:
            answer = on[qid]
            candidate = answer['attempts'][-1]['candidate']
            task = tasks[qid]
            world = worlds[task['world_id']]
            fixed, note = repair(model, qid, candidate)
            validate_rule(fixed, world)
            after = grade_easy(fixed, task['test_scenarios'], world)
            assert after['passed'], (model, qid, after)
            result['diagnostics'].append({'model': model, 'id': qid, 'failure_category': category(answer),
                'original_candidate': candidate, 'manual_change': note, 'diagnostic_candidate': fixed,
                'diagnostic_behavior': after, 'official_result_unchanged': True})
    result.update(answers_checked=400, raw_calls_checked=calls, original_behavior_replays=replays,
                  manual_diagnostics_passed=len(result['diagnostics']))
    stamp = datetime.now(ZoneInfo('Asia/Shanghai')).strftime('%Y-%m-%d %H:%M')
    (OUT / 'analysis.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    rows = '\n'.join(f"|{x['model']} {x['id']}|{x['manual_change']}|{x['diagnostic_behavior']['passed_scenarios']}/{x['diagnostic_behavior']['total_scenarios']}|" for x in result['diagnostics'])
    (OUT / 'analysis.中文.md').write_text(f'# 14：新100题思考下降的轨迹复核\n\n最后修改：{stamp}（Asia/Shanghai）\n\n'
        f'核对400份回答、{calls}次原始调用，重放{replays}份已进入执行评测的规则，全部与原保存结果一致。'
        '逐题首轮请求仅chat_template_kwargs不同，模型开关组分别使用同一冻结提示、采样参数及请求输出上限；服务端思考预算随模式改变。'
        '所有调用均HTTP 200、finish_reason=stop，响应JSON与宿主解析的候选对象逐项相同。\n\n'
        '1.7B：13题由对变错、3题由错变对，97→87；4B：3题由对变错、没有新增答对，100→97。'
        '统计使用最多三次生成后的整题结果。完整题号、错误阶段、输入哈希和逐项人工改动见analysis.json。\n\n'
        '下表为人工看过失败后做的诊断重放，原规则副本接受局部修改后执行同一冻结场景；不能计为模型成绩或无泄漏纠错成绩。'
        'Q045是删除自行计时整段代码，其余修改范围分别明示。\n\n|模型与题号|人工诊断改动|重放通过场景|\n|---|---|---|\n'+rows+'\n', encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in {'sources','diagnostics','models'}}, ensure_ascii=True))
    print(json.dumps(result['models'], ensure_ascii=True))


if __name__ == '__main__':
    # 中文：直接运行进行只读证据复核，结果写入独立的事后分析目录。
    main()
