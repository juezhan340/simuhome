"""中文：可逐次确认的命令行Demo，真实模型生成提议，确认后才执行并记录偏好。"""
from pathlib import Path
from datetime import datetime, timezone
import argparse
import json
import time
from io_client import ROOT, Client, load, save, stamp
from world_memory import initial_world, execute, validate_action, PreferenceMemory
from pipeline import generate, extract
from experiment_suite import start_local, stop_local
from run_experiment import MODEL


def main():
    """中文：preview只产生待确认文件；approve/correct/reject消费待确认提议且不再调用模型。"""
    parser = argparse.ArgumentParser()
    parser.add_argument('--command')
    parser.add_argument('--pending')
    parser.add_argument('--decision', choices=['preview', 'approve', 'correct', 'reject'], default='preview')
    parser.add_argument('--correct-json')
    parser.add_argument('--base')
    args = parser.parse_args()
    folder = ROOT / 'outputs/interactive_demo'
    folder.mkdir(parents=True, exist_ok=True)
    world_path = folder / 'current_world.json'
    world = load(world_path) if world_path.exists() else initial_world()
    memory = PreferenceMemory(folder / 'preferences.sqlite')
    memory.path.with_suffix('.中文.md').write_text(f'# Demo用户偏好\n\n最后修改：{stamp()}（Asia/Shanghai）\n\n仅保存此命令行Demo用户已经确认或纠正的动作；preview与reject不写入。\n', encoding='utf-8')
    if args.pending:
        path = Path(args.pending).resolve()
        if folder.resolve() not in path.parents:
            raise ValueError('pending必须为本Demo生成的文件')
        pending = load(path)
        if pending.get('consumed') or args.decision == 'preview':
            raise ValueError('已消费提议不能重复确认，且须明确给出decision')
        if pending['world'] != world:
            raise ValueError('提议后家庭状态发生变化，请重新生成提议')
        confirmed = None if args.decision == 'reject' else validate_action(json.loads(args.correct_json) if args.decision == 'correct' else pending['action'])
        if confirmed:
            result = execute(world, confirmed)
            save(world_path, result['after'], '当前Demo家庭的实际模拟状态，仅由已确认动作更新。')
            if pending.get('intent'):
                memory.add('demo', pending['intent'], datetime.now(timezone.utc).timestamp()/86400, confirmed)
            pending['execution'] = result
        pending.update(consumed=True, decision=args.decision)
        save(path, pending, '已经消费的确认提议；同意或纠正才执行，拒绝不执行、不更新偏好。')
        print(json.dumps({'decision': args.decision, 'executed': bool(confirmed), 'action': confirmed}, ensure_ascii=True))
        return
    if not args.command or args.decision != 'preview':
        raise ValueError('先用--command生成preview，再用--pending明确确认')
    label = 'demo_' + str(time.time_ns())
    output = folder / label
    output.mkdir()
    process = handle = None
    try:
        base = args.base
        if not base:
            process, handle, base, _ = start_local(output, False, 2, 18090, MODEL, 'adahome-qwen3-1.7b-q8_0')
        client = Client(output, 'local', base)
        intent, extracted = extract(client, label, args.command)
        action, retrieval = memory.predict('demo', intent, datetime.now(timezone.utc).timestamp()/86400) if intent else (None, {'hit': False})
        generation = None
        if action is None:
            generation = generate(client, label, args.command, world, 'adaptive')
            if generation['plan'] is None:
                save(output / 'failed.json', generation, '模型未能生成符合约束的提议，没有执行动作。')
                raise ValueError('模型规划失败；见本轮完整轨迹')
            action = generation['plan']['action']
        pending = {'command': args.command, 'world': world, 'intent': intent, 'extraction': extracted,
                   'retrieval': retrieval, 'generation': generation, 'action': action, 'consumed': False}
        path = folder / (label + '_pending.json')
        save(path, pending, '待确认提议，此时设备状态不变。命令行Demo为便于人工审阅，对所有类别均先preview；论文式模糊类别确认路径已在正式实验中单独记录。')
        print(json.dumps({'pending': str(path), 'action': action, 'executed': False}, ensure_ascii=True))
    finally:
        if process:
            stop_local(process, handle)
            save(output / 'server_shutdown.json', {'pid': process.pid, 'stopped': process.poll() is not None}, '只回收本次Demo自行启动的模型服务。')


if __name__ == '__main__':
    # 中文：用户可以分两条命令审阅、确认，不需要网页或真实家庭设备。
    main()
