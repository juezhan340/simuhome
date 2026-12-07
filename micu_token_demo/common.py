"""中文：统一保存证据、构建设备提示和计算独立标准答案。"""
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parent
sys.path.insert(0, str(PROJECT / 'adahome_lite_demo'))
from io_client import Client, save, load, digest, stamp
# 中文：复用旧客户端后恢复本demo优先级，避免同名build_data被旧项目覆盖。
sys.path.insert(0, str(ROOT))

DATA = ROOT / 'data'
OUT = ROOT / 'outputs'
DOCS = PROJECT / 'finally new paper/1130 MiCU token压缩验证'
BASE = 'D:/D_program/models/Qwen3-0.6B'
SEED = 1130
SYSTEM = ('你是设备控制解析器。根据需求和设备规格选择一个设备、动作和参数。'
          '只输出JSON，字段严格为device、action、value；value为数字或布尔值。'
          '最大、最小和中间值必须遵守该设备规格，中间值取上下限平均后向下取整。'
          '不重复：同一个结论只说一次。不输出解释、总结或emoji。')
LEARN_SYSTEM = '你在学习设备规格。按问题要求输出答案，不重复同一结论，不输出解释、总结或emoji。'


def compact(value):
    """中文：用固定紧凑JSON保证训练与评测使用一致的序列化。"""
    return json.dumps(value, ensure_ascii=False, separators=(',', ':'))


def answer(case, specs):
    """中文：只根据冻结元数据计算动作和值，不依赖教师或学生回答。"""
    device = next(d for d in case['devices'] if d['room'] == case['target_room'])
    spec = next(s for s in specs if s['id'] == device['spec_id'])
    intent = case['intent']
    if intent == 'off':
        action, value = 'power', False
    else:
        action = spec['action']
        value = {'min': spec['low'], 'max': spec['high'], 'mid': (spec['low'] + spec['high']) // 2}[intent]
    return {'device': device['id'], 'action': action, 'value': value}


def render(case, specs, mode='compressed'):
    """中文：只替换规格字段；设备ID、位置和动态状态始终保留，禁止隐藏展开。"""
    lookup = {s['id']: s for s in specs}
    devices = []
    for device in case['devices']:
        spec = lookup[device['spec_id']]
        descriptor = spec['description'] if mode == 'full' else spec['token']
        if mode == 'masked':
            descriptor = '[规格已移除]'
        elif mode == 'swapped':
            descriptor = next(s['token'] for s in specs if s['family'] == spec['family'] and s['id'] != spec['id'])
        devices.append({'id': device['id'], 'room': device['room'], 'name': device['name'],
                        'state': device['state'], 'spec': descriptor})
    return '需求：' + case['command'] + '\n设备：' + compact(devices)


def chat(tokenizer, system, user):
    """中文：所有组共用Qwen聊天模板，并关闭原生长思考。"""
    return tokenizer.apply_chat_template([{'role': 'system', 'content': system}, {'role': 'user', 'content': user}],
                                        tokenize=False, add_generation_prompt=True, enable_thinking=False)


def token_list(specs):
    """中文：返回固定顺序的新增规格token，不把类别含义编码进token名称。"""
    return [s['token'] for s in specs]
