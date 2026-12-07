"""中文：复现提示式三分类、直接／短草稿规划和核心意图提取。"""
import json
import re
import time
from io_client import parse_json
from world_memory import validate_action

CLASSIFY = '''You classify a smart-home request. Return only {"category":"DIRECT|INDIRECT|AMBIGUOUS"}.
DIRECT: explicit target device and action, e.g. turn on bedroom light.
INDIRECT: implied goal resolvable from current context, e.g. room is too hot.
AMBIGUOUS: subjective, preference-dependent or routine-like request with several valid interpretations, e.g. I want to relax.
Choose exactly one category. Do not generate actions.'''

SCHEMA = '''Available devices have only status on/off. Names: living_room_light, bedroom_light, living_room_heater, bedroom_heater, living_room_ac, bedroom_ac, living_room_television, coffee_maker, air_purifier, bedroom_blinds, robot_vacuum, front_door_lock.
on means activated: blinds open, lock locked, vacuum cleaning; off means blinds closed, lock unlocked, vacuum docked. Other devices on/off is normal power.
Infer only necessary device state changes. Do not change unrelated devices, do not unlock doors without explicit request. Use only listed names and status. No scripts, memory variables, tools or explanations.
The action format is a JSON object like {"living_room_light":{"status":"on"}}. Empty action is invalid.'''

DIRECT = 'You are the direct planner of a smart-home assistant. '+SCHEMA+'\nReturn only the action JSON, without intermediate reasoning.'
COD = 'You are the reasoning planner of a smart-home assistant. '+SCHEMA+'''
Think step by step but retain only one minimal reasoning draft of at most 8 English words. Do not write long reasoning.
Reply strictly in this format in one response:
Draft: <at most 8 English words>
Action: <valid action JSON>'''
EXTRACT = '''Extract the underlying core intent from the Chinese smart-home command in one or two English words. Normalize synonyms to the same intent, e.g. 电影之夜/看电影 -> movie night, 放松/休息一下 -> relax, 离家 -> leaving, 睡觉 -> bedtime. Return only {"core_intent":"..."}. Do not output devices, actions or commentary.'''


def classify(client, label, command):
    """中文：分类由模型一次提示式调用完成，非法标签重试一次，不用题目标准标签兜底。"""
    attempts = []
    for index in range(2):
        content, meta = client.call(label + f'_classify{index+1}', CLASSIFY, command, limit=110,
                                    previous=attempts[-1]['text'] if attempts else None,
                                    feedback=attempts[-1]['error'] if attempts else None)
        record = {'text': content, 'meta': meta}
        try:
            value = parse_json(content)
            if set(value) != {'category'} or value['category'] not in {'DIRECT', 'INDIRECT', 'AMBIGUOUS'}:
                raise ValueError('category只能为DIRECT/INDIRECT/AMBIGUOUS，且不能有其他字段')
            record['category'] = value['category']
            attempts.append(record)
            return value['category'], attempts
        except (ValueError, TypeError) as exc:
            record['error'] = str(exc)
            attempts.append(record)
    return None, attempts


def parse_plan(content, cod):
    """中文：严格保留原始草稿并检查8词限制，不靠截断伪造合规输出。"""
    draft = None
    if cod:
        match = re.fullmatch(r'\s*Draft:\s*(.*?)\s*Action:\s*(.*?)\s*', content, re.S)
        if not match:
            raise ValueError('必须使用Draft:短草稿 换行 Action:JSON格式')
        draft, action_text = match.groups()
        words = re.findall(r"[A-Za-z]+(?:[-'][A-Za-z]+)*|\d+", draft)
        if not words or len(words) > 8 or re.search(r'[\u4e00-\u9fff]', draft):
            raise ValueError('Draft必须为1至8个英文词，当前词数=' + str(len(words)))
    else:
        action_text = content
    action = validate_action(parse_json(action_text))
    return {'draft': draft, 'draft_words': len(words) if cod else 0, 'action': action}


def plan(client, label, command, world, cod):
    """中文：同一次生成中产生草稿和动作；只对格式及能力约束修正一次，不反馈预期动作。"""
    user = '设备状态：' + json.dumps(world, ensure_ascii=False) + '\n用户指令：' + command
    attempts = []
    for index in range(2):
        content, meta = client.call(label + f'_plan{index+1}', COD if cod else DIRECT, user, json_mode=not cod,
                                    previous=attempts[-1]['text'] if attempts else None,
                                    feedback=attempts[-1]['error'] if attempts else None)
        record = {'text': content, 'meta': meta}
        try:
            parsed = parse_plan(content, cod)
            record['parsed'] = parsed
            attempts.append(record)
            return parsed, attempts
        except (ValueError, TypeError) as exc:
            record['error'] = str(exc)
            attempts.append(record)
    return None, attempts


def generate(client, label, command, world, strategy='adaptive'):
    """中文：比较始终直接、始终草稿与真实分类分流，耗时包括分类及修正。"""
    started = time.perf_counter()
    category, route_attempts = (None, [])
    if strategy == 'adaptive':
        category, route_attempts = classify(client, label, command)
        if category is None:
            return {'category': None, 'route_attempts': route_attempts, 'plan_attempts': [], 'plan': None, 'error': 'classification_failed'}
    cod = strategy == 'always_cod' or (strategy == 'adaptive' and category != 'DIRECT')
    parsed, attempts = plan(client, label, command, world, cod)
    metas = [x['meta'] for x in route_attempts + attempts]
    return {'strategy': strategy, 'category': category, 'cod': cod, 'route_attempts': route_attempts, 'plan_attempts': attempts,
            'plan': parsed, 'error': None if parsed else 'planning_constraints_failed',
            'seconds': round(sum(m['seconds'] for m in metas), 4), 'calls': len(metas),
            'usage': {k: sum(m['usage'].get(k, 0) for m in metas) for k in ['prompt_tokens', 'completion_tokens', 'total_tokens']}}


def extract(client, label, command):
    """中文：用同一模型抽取核心意图，失败保留记录并让调用方回退普通规划。"""
    text, meta = client.call(label + '_extract', EXTRACT, command, limit=100)
    try:
        value = parse_json(text)
        intent = value['core_intent'].strip().lower()
        if not re.fullmatch(r'[a-z]+(?:[ -][a-z]+)?', intent):
            raise ValueError('核心意图应为1至2个英文词')
        return intent, {'text': text, 'meta': meta}
    except (ValueError, KeyError, TypeError) as exc:
        return None, {'text': text, 'meta': meta, 'error': str(exc)}
