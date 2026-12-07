"""中文：启动专用本地1.7B服务，冻结方案，运行对照并保存每轮完整状态与评分。"""
from copy import deepcopy
from pathlib import Path
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import argparse
import json
import socket
import subprocess
import time
import traceback
import requests
from common import ROOT, DATA, MODEL, SERVER, PORT, save, load, digest, stamp
from runtime import session, execute, grade, compile_plan
from pipeline import solve


def contracts():
    """中文：验收执行原子性、类型范围、独立环境和空记忆，使用非正式题目。"""
    state = session()
    bad = {'decision': 'act', 'commands': [{'device': 'living.light', 'field': 'power', 'value': True},
                                           {'device': 'missing.light', 'field': 'power', 'value': True}]}
    original = deepcopy(state)
    result = execute(state, bad, {})
    wrong_type = execute(state, {'decision': 'act', 'commands': [{'device': 'living.light', 'field': 'power', 'value': 'true'}]}, {})
    wrong_range = execute(state, {'decision': 'act', 'commands': [{'device': 'living.light', 'field': 'brightness', 'value': 101}]}, {})
    other = session()
    other['memory']['preferences']['living.brightness'] = 99
    checks = {'atomic_rejection': not result['valid'] and state == original,
              'bool_type': not wrong_type['valid'], 'numeric_range': not wrong_range['valid'],
              'episode_memory_isolation': state['memory']['preferences'] == {},
              'new_episode_resets_devices': session()['world']['devices']['living.light']['state']['power'] is False,
              'plan_binding_preserves_target_and_false': compile_plan(state['world'], [{'room': 'bedroom', 'kind': 'light', 'field': 'power', 'value': False}]) == [{'device': 'bedroom.light', 'field': 'power', 'value': False}]}
    # 中文：独立组件探针验证规则确实持久登记，并能在后续事件中匹配。
    from runtime import matching_rules
    rule = {'room': 'living', 'event_field': 'motion', 'event_value': True,
            'target_room': 'living', 'kind': 'light', 'field': 'power', 'value': True}
    probe = session()
    registered = execute(probe, {'decision': 'rule', 'commands': [], 'rule': rule}, {})
    checks['persistent_rule_registration_and_matching'] = registered['valid'] and matching_rules(probe['memory'], {'source': 'sensor', 'room': 'living', 'field': 'motion', 'value': True}) == [rule]
    assert all(checks.values()), checks
    return checks


def start_server(folder):
    """中文：只启动并回收本次拥有的进程，隐藏窗口，不影响既有服务。"""
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', PORT))
    command = [str(SERVER), '-m', str(MODEL), '--alias', 'harmony-qwen3-1.7b-q8_0', '--host', '127.0.0.1', '--port', str(PORT),
               '--device', 'Vulkan1', '--gpu-layers', '99', '--ctx-size', '12288', '--parallel', '2',
               '--batch-size', '1024', '--ubatch-size', '256', '--flash-attn', 'on', '--threads', '8',
               '--jinja', '--reasoning', 'off', '--reasoning-budget', '0', '--reasoning-format', 'deepseek',
               '--chat-template-kwargs', '{"enable_thinking":false}', '--no-context-shift']
    handle = (folder / 'server.log').open('w', encoding='utf-8')
    proc = subprocess.Popen(command, stdout=handle, stderr=subprocess.STDOUT, creationflags=subprocess.CREATE_NO_WINDOW)
    save(folder / 'server.json', {'time': stamp(), 'pid': proc.pid, 'command': command, 'model_bytes': MODEL.stat().st_size,
                                'gpu': subprocess.check_output(['nvidia-smi', '--query-gpu=name,memory.total,memory.used', '--format=csv,noheader'], text=True)}, '本次专用Qwen3-1.7B Q8_0本地服务，Vulkan1，两个并发槽，关闭原生思考；只停止本PID。')
    for _ in range(90):
        if proc.poll() is not None:
            raise RuntimeError('本地服务提前退出，见server.log')
        try:
            if requests.get(f'http://127.0.0.1:{PORT}/health', timeout=1).ok:
                return proc, handle
        except requests.RequestException:
            pass
        time.sleep(1)
    proc.terminate()
    handle.close()
    raise TimeoutError('模型服务未就绪')


def run_episode(ep, mode, folder):
    """中文：段内状态连续，段间完全重置；每轮结束才让独立评分器读取expected。"""
    state = session()
    records = []
    for task in ep['steps']:
        step_folder = folder / mode / task['id']
        for dev, fields in task.get('patch', {}).items():
            state['world']['devices'][dev]['state'].update(fields)
        before = deepcopy(state)
        started = time.perf_counter()
        record = {'id': task['id'], 'episode': ep['id'], 'category': ep['category'], 'mode': mode,
                  'event': task['event'], 'before': before}
        try:
            answer = solve(state, deepcopy(task['event']), mode, step_folder)
            record.update(answer=answer, grading=grade(before, state, answer['execution'], task['expected']))
        except Exception as exc:
            record.update(error_type=type(exc).__name__, error=str(exc), traceback=traceback.format_exc(), grading={'passed': False, 'reasons': ['pipeline_error']})
        record.update(after=deepcopy(state), expected=task['expected'], seconds=round(time.perf_counter() - started, 4))
        save(step_folder / 'result.json', record, '实际一轮输入、三个模块输出、执行前后状态与独立预期比较；段内保留记忆，失败不反馈给模型。')
        records.append(record)
        print('RESULT', mode, task['id'], record['grading']['passed'], record['grading']['reasons'], flush=True)
    return records


def summarize(folder, records):
    """中文：使用固定24轮分母，统计状态验收、接口合法率、调用次数及耗时。"""
    summary = {'time': stamp(), 'planned_rounds': 72, 'completed_rounds': len(records), 'modes': {}}
    for mode in ['flat', 'harmony', 'harmony_no_memory']:
        rows = [r for r in records if r['mode'] == mode]
        calls = [load(p) for p in (folder / mode).rglob('raw_calls/*.json') if '_transport_' not in p.stem]
        durations = sorted(r['seconds'] for r in rows)
        groups = sorted({r['category'] for r in rows})
        episodes = sorted({r['episode'] for r in rows})
        summary['modes'][mode] = {'total': len(rows), 'passed': sum(r['grading']['passed'] for r in rows),
            'valid': sum(r.get('answer', {}).get('execution', {}).get('valid', False) for r in rows),
            'episodes_total': len(episodes), 'episodes_passed': sum(all(r['grading']['passed'] for r in rows if r['episode'] == eid) for eid in episodes),
            'model_calls': len(calls), 'tokens': sum(x['response'].get('usage', {}).get('total_tokens', 0) for x in calls),
            'length_caps': sum(x['response']['choices'][0]['finish_reason'] == 'length' for x in calls),
            'median_round_seconds': durations[len(durations) // 2] if durations else None,
            'p95_round_seconds': durations[min(len(durations) - 1, int(len(durations) * .95))] if durations else None,
            'per_category': {c: {'total': sum(r['category'] == c for r in rows), 'passed': sum(r['category'] == c and r['grading']['passed'] for r in rows)} for c in groups},
            'failures': [{'id': r['id'], 'reasons': r['grading']['reasons']} for r in rows if not r['grading']['passed']]}
    save(folder / 'summary.json', summary, '三组同题实际结果；flat是本次直接提示基线，不等同原论文Sasha；harmony_no_memory屏蔽上下文记忆读取。计时含并发排队。')
    return summary


def main():
    """中文：先契约检查及接口预检，再冻结方案和源码后正式运行，不据正式成绩调提示。"""
    parser = argparse.ArgumentParser()
    parser.add_argument('--run', default='run_v1')
    args = parser.parse_args()
    folder = ROOT / 'outputs' / args.run
    if folder.exists():
        raise FileExistsError('运行目录已存在，请另用新名字，原结果不覆盖')
    folder.mkdir(parents=True)
    save(folder / 'contracts.json', contracts(), '执行层及段间记忆隔离预检，未使用正式题目的答案。')
    episodes = load(DATA / 'episodes.json')
    proc, handle = start_server(folder)
    try:
        # 中文：用与正式题不同的书房缺失设备做网络和JSON接口预检，不作评分或调参。
        from common import chat
        probe = chat(folder / 'preflight', 'local_ready', '只输出{"ready":true}。', {'check': 'network'}, max_tokens=32)
        assert probe == {'ready': True}
        save(folder / 'plan.json', {'time': stamp(), 'modes': ['flat', 'harmony', 'harmony_no_memory'],
             'episodes': [x['id'] for x in episodes], 'rounds_per_mode': 24,
             'data_sha256': digest(DATA / 'episodes.json'), 'model_sha256': digest(MODEL),
             'source_sha256': {p.name: digest(p) for p in ROOT.glob('*.py')},
             'temperature': 0, 'seed': 42, 'thinking': False, 'parallel_episodes': 2,
             'semantic_retry': 0, 'json_grammar': True, 'grading': 'exact commands + all final device fields + memory effects'}, '本轮运行前冻结；三个模式共享模型与协议，独立预期不进入提示，均使用不含答案的公共JSON结构约束。')
        import shutil
        for p in list(ROOT.glob('*.py')) + list(ROOT.glob('*.中文.md')):
            target = folder / 'source_snapshot' / p.name
            target.parent.mkdir(exist_ok=True)
            shutil.copy2(p, target)
        records = []
        for mode in ['flat', 'harmony', 'harmony_no_memory']:
            with ThreadPoolExecutor(max_workers=2) as pool:
                futures = [pool.submit(run_episode, ep, mode, folder) for ep in episodes]
                for future in futures:
                    records.extend(future.result())
            summarize(folder, records)
        summary = summarize(folder, records)
        save(folder / 'completed.json', {'time': stamp(), 'status': 'completed', 'total_rounds': len(records),
             'summary_sha256': digest(folder / 'summary.json'), 'data_unchanged': digest(DATA / 'episodes.json') == load(folder / 'plan.json')['data_sha256']}, '三组共72轮完成证据；全部失败也保留，数据哈希复核。')
        print(json.dumps(summary, ensure_ascii=False, indent=2), flush=True)
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=15)
        except subprocess.TimeoutExpired:
            proc.kill()
        handle.close()
        save(folder / 'server_stopped.json', {'time': stamp(), 'pid': proc.pid, 'exit_code': proc.poll()}, '本轮专用本地服务已回收，未操作其他进程。')


if __name__ == '__main__':
    main()
