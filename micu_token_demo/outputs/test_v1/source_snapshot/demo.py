"""中文：单题命令行演示，直接观察完整规格、压缩规格或交换规格下的真实输出。"""
from copy import deepcopy
from pathlib import Path
import argparse
from common import DATA, OUT, SYSTEM, load, save, render, chat, compact, stamp
from train import load_trained
from evaluate import generate_batch, grade, swapped_expected


def main():
    """中文：只调用本地模型，用户自定义指令没有预设答案，不冒充自动验收通过。"""
    parser = argparse.ArgumentParser()
    parser.add_argument('--command', default=None)
    parser.add_argument('--case', default=None)
    parser.add_argument('--mode', choices=['both', 'full', 'compressed', 'swapped'], default='both')
    parser.add_argument('--checkpoint', default=str(OUT / 'run_v1/task_train'))
    parser.add_argument('--output', default=None)
    args = parser.parse_args()
    specs = load(DATA / 'specs.json')
    cases = load(DATA / 'test.json')
    case = deepcopy(next(c for c in cases if c['id'] == args.case) if args.case else
                    next(c for c in cases if c['family']=='light' and c['intent']=='max' and c['expected']['value']==10))
    if args.command:
        case['command'] = args.command
    tokenizer, model, _ = load_trained(args.checkpoint)
    modes = ['full', 'compressed'] if args.mode == 'both' else [args.mode]
    rows = []
    for mode in modes:
        user = render(case, specs, mode)
        generation = generate_batch(model, tokenizer, [chat(tokenizer, SYSTEM, user)])[0]
        row = {'mode': mode, 'messages': [{'role':'system','content':SYSTEM},{'role':'user','content':user}], 'generation': generation}
        # 中文：只有冻结例题能用独立答案评分；改写后的自由输入不沿用旧答案。
        if not args.command:
            expected = swapped_expected(case, specs) if mode == 'swapped' else case['expected']
            row.update(expected=expected, evaluation=grade(generation['text'], expected))
        rows.append(row)
        print(mode + ': ' + generation['text'], flush=True)
    path = Path(args.output) if args.output else OUT / 'interactive' / (stamp().replace(':','').replace(' ','_') + '.json')
    if path.exists():
        raise ValueError('输出路径已存在，请用--output指定新文件，避免覆盖演示轨迹')
    save(path, {'case_id':case['id'], 'command':case['command'], 'custom_command':bool(args.command), 'records':rows},
         '单题真实生成演示。自定义command不沿用例题标准答案，不把JSON可解析当作满足用户需求。首轮包含模型预热，不用于正式延迟统计。')
    print('SAVED ' + str(path.resolve()), flush=True)


if __name__ == '__main__':
    main()
