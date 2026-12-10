"""中文：重跑一条CPU请求，再把真实命令送入最小设备状态模拟器。"""
import argparse
from copy import deepcopy
from transformers import AutoTokenizer
from common import BASE, DATA, OUT, load, save, prompt, grade, compact
from evaluate_cpu import CpuServer, completion


def simulate(answer, registry):
    """中文：只执行模型自己生成的合法服务与实体；未知实体拒绝，不用标签替换。"""
    result = {'executed': False, 'before': {}, 'after': {}, 'reason': ''}
    if not isinstance(answer, dict) or not isinstance(answer.get('service'), str) or not isinstance(answer.get('device'), str):
        return dict(result, reason='没有可执行的服务与设备字段')
    service, device = answer['service'], answer['device']
    if device not in registry or service.split('.')[0] != device.split('.')[0]:
        return dict(result, reason='实体不存在，或服务领域与实体不匹配')
    states = {'light.turn_on': ('off', 'on'), 'light.turn_off': ('on', 'off'),
              'switch.turn_on': ('off', 'on'), 'switch.turn_off': ('on', 'off'),
              'fan.turn_on': ('off', 'on'), 'fan.turn_off': ('on', 'off'),
              'cover.open_cover': ('closed', 'open'), 'cover.close_cover': ('open', 'closed'),
              'lock.lock': ('unlocked', 'locked'), 'lock.unlock': ('locked', 'unlocked'),
              'vacuum.start': ('idle', 'cleaning'), 'vacuum.stop': ('cleaning', 'idle')}
    if service not in states:
        return dict(result, reason='本简版后端未实现该服务')
    before, after = states[service]
    return {'executed': True, 'service': service, 'device': device,
            'before': {device: before}, 'after': {device: after},
            'reason': '已执行模型原始命令；初始状态设为该动作的反向状态，便于观察变化'}


def main():
    """中文：围绕选定测试题真实生成，不复用参考答案充当模型输出。"""
    parser = argparse.ArgumentParser()
    parser.add_argument('--case', default=None)
    parser.add_argument('--group', choices=['base_f16', 'sft_f16', 'sft_q8', 'sft_q4'], default='sft_q4')
    args = parser.parse_args()
    case_id = args.case or load(OUT / 'example.json')['case']['id']
    case = next(r for r in load(DATA / 'test.json') if r['id'] == case_id)
    tokenizer = AutoTokenizer.from_pretrained(BASE, local_files_only=True)
    folder = OUT / 'demo' / (args.group + '_' + case_id)
    with CpuServer(OUT / 'gguf' / (args.group + '.gguf'), folder, 4) as server:
        request, response, seconds = completion(server, prompt(tokenizer, case['command']))
    score = grade(response['content'], case['expected'])
    registry = {r['expected']['device'] for name in ['train', 'validation', 'test'] for r in load(DATA / (name + '.json'))}
    # 中文：执行只读取已注册实体集合，评分再独立核对本题预期；两者职责分开。
    execution = simulate(score.get('parsed'), registry) if score['schema_ok'] else {'executed': False, 'reason': '输出结构不合法'}
    record = {'case': case, 'request': request, 'response': response, 'seconds': seconds, 'grade': score, 'execution': execution}
    save(folder / 'demo.json', record, '真实CPU回答与最小模拟后端执行。没有接入真实HA或硬件；后端执行成功与是否符合用户需求分开判断。')
    print(compact({'case': case_id, 'command': case['command'], 'answer': response['content'],
                   'action_correct': score['action_correct'], 'execution': execution, 'seconds': seconds}), flush=True)


if __name__ == '__main__':
    main()
