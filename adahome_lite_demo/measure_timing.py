"""中文：在独立本地服务上重放AdaHome未命中历史的三份请求，测量prefill、decode和请求耗时。"""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from copy import deepcopy
import argparse
import json
import socket
import statistics
import subprocess
import time
import requests

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / 'outputs/interactive_demo/demo_1795960700618524200'
PREFIX = 'demo_1795960700618524200'
STAGES = [('extract', '意图提取'), ('classify1', '分类'), ('plan1', '草稿与动作')]


def save(path, data, explanation):
    """中文：每份JSON附同名中文说明，保存无密钥的请求、响应和计时。"""
    body = json.dumps(data, ensure_ascii=False, indent=2)
    path.write_text(body, encoding='utf-8')
    stamp = datetime.now(ZoneInfo('Asia/Shanghai')).strftime('%Y-%m-%d %H:%M')
    detail = '\n\n```json\n' + body + '\n```\n' if len(body) < 6500 else '\n\n完整逐次请求与响应见[同名JSON](' + path.name + ')。\n'
    path.with_suffix('.中文.md').write_text(f'最后修改：{stamp}（Asia/Shanghai）\n\n# {path.stem}\n\n{explanation}' + detail, encoding='utf-8')


def call(session, base, request):
    """中文：按HTTP墙钟计时，另保存服务自身的prompt与predicted计时，二者口径分开。"""
    started = time.perf_counter()
    response = session.post(base + '/v1/chat/completions', json=request, timeout=(10, 60))
    response.raise_for_status()
    result = response.json()
    wall = time.perf_counter() - started
    assert 'timings' in result, '服务没有返回分项计时'
    return {'wall_seconds': wall, 'request': request, 'response': result}


def report(output, runs, model, command):
    """中文：按阶段取五轮中位数，并保留每轮三请求总耗时；不把成功生成当作需求通过。"""
    rows = []
    for key, title in STAGES:
        samples = [r for r in runs if r['stage'] == key]
        timings = [r['response']['timings'] for r in samples]
        rows.append({
            'stage': key, 'title': title, 'samples': len(samples),
            'prompt_n': [t['prompt_n'] for t in timings],
            'cache_n': [t['cache_n'] for t in timings],
            'predicted_n': [t['predicted_n'] for t in timings],
            'prefill_tps_median': statistics.median(t['prompt_per_second'] for t in timings),
            'decode_tps_median': statistics.median(t['predicted_per_second'] for t in timings),
            'prefill_ms_median': statistics.median(t['prompt_ms'] for t in timings),
            'decode_ms_median': statistics.median(t['predicted_ms'] for t in timings),
            'wall_seconds_median': statistics.median(r['wall_seconds'] for r in samples),
            'answers': [r['response']['choices'][0]['message'].get('content') for r in samples],
        })
    trials = sorted({r['trial'] for r in runs})
    totals = [sum(r['wall_seconds'] for r in runs if r['trial'] == n) for n in trials]
    summary = {'time': datetime.now(ZoneInfo('Asia/Shanghai')).isoformat(), 'model': str(model),
               'command': command, 'cache_prompt': False, 'trials': len(trials), 'stages': rows,
               'round_request_seconds': totals, 'round_request_seconds_median': statistics.median(totals),
               'all_cache_n_zero': all(r['response']['timings']['cache_n'] == 0 for r in runs)}
    save(output / 'summary.json', summary, '同原电影例题的三份模型请求，单路顺序运行，关闭KV提示缓存。分项速度直接采用服务timings，不含模型加载和人工确认。')
    stamp = datetime.now(ZoneInfo('Asia/Shanghai')).strftime('%Y-%m-%d %H:%M')
    content = f'最后修改：{stamp}（Asia/Shanghai）\n\n# AdaHome未命中历史：本机prefill与decode复测\n\n'
    content += f'模型Qwen3-1.7B Q8_0；RTX 5060 Laptop GPU，llama.cpp b10991 Vulkan1。复用原服务参数与原始三份提示，另开本地端口；两槽服务、单路顺序请求，关闭原生thinking及提示缓存。每个阶段重复{len(trials)}次，先完成一次不计入统计的设备预热。\n\n'
    content += '| 阶段 | 输入token | 输出token | prefill token/s中位数 | decode token/s中位数 | prefill毫秒中位数 | decode毫秒中位数 | 请求秒数中位数 |\n|---|---|---|---:|---:|---:|---:|---:|\n'
    for r in rows:
        content += f'| {r["title"]} | {sorted(set(r["prompt_n"]))} | {sorted(set(r["predicted_n"]))} | {r["prefill_tps_median"]:.1f} | {r["decode_tps_median"]:.1f} | {r["prefill_ms_median"]:.2f} | {r["decode_ms_median"]:.2f} | {r["wall_seconds_median"]:.4f} |\n'
    content += f'\n每轮三次请求合计：{[round(t, 4) for t in totals]}秒；中位数{statistics.median(totals):.4f}秒。所有请求cache_n均为0：{summary["all_cache_n_zero"]}。\n\n'
    content += '这是三次模型请求之和，不含模型加载、偏好检索、文件保存和用户确认等待；不执行任何设备，也不改原评测结果。草稿输出与动作语义保持原样，不因计时成功而标记任务正确。\n\n'
    content += 'prefill与decode采用服务返回的prompt_per_second和predicted_per_second。decode通常按后续token间隔计时，不能直接用包含首token的输出总数除以predicted_ms重新命名同一指标。短输出的速率会有波动。\n\n'
    content += '手机参照：ljb/JMP 8E5测试/logs/17b-base-interaction-20261022.json；Magic8、骁龙8 Elite Gen 5、Q4_K_M、HTP0，关闭thinking。手机使用不同任务和量化；不能据此宣称同负载硬件加速比。\n\n[统计字段](summary.中文.md)；[全部请求与响应](raw_calls.中文.md)；[运行与服务回收](completed.中文.md)。\n'
    (output / '1_本机prefill与decode实测.md').write_text(content, encoding='utf-8')
    return summary


def main():
    """中文：只启动并回收本次新服务，冻结原始提示和实验结果全程只读。"""
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', type=int, default=18193)
    parser.add_argument('--trials', type=int, default=5)
    args = parser.parse_args()
    assert args.trials > 0
    with socket.socket() as probe:
        probe.bind(('127.0.0.1', args.port))
    now = datetime.now(ZoneInfo('Asia/Shanghai'))
    output = ROOT / 'outputs' / ('timing_' + now.strftime('%Y%m%d_%H%M%S'))
    output.mkdir(parents=True, exist_ok=False)
    old = json.loads((SOURCE / 'server_configuration.json').read_text('utf-8'))
    command = old['command'][:]
    command[0] = str(Path(command[0]))
    command[command.index('-m') + 1] = str(Path(command[command.index('-m') + 1]))
    model = Path(command[command.index('-m') + 1])
    assert model.is_file()
    command[command.index('--port') + 1] = str(args.port)
    originals = {key: json.loads((SOURCE / 'raw_calls' / f'{PREFIX}_{key}.json').read_text('utf-8'))['request'] for key, _ in STAGES}
    save(output / 'configuration.json', {'command': command, 'source': str(SOURCE), 'trials': args.trials,
         'timing_policy': 'cache_prompt=false; id_slot=0; same messages; one sequential caller'}, '本次新服务配置，原提示不变。只对测时请求增加禁用提示缓存及固定槽位。')
    base = f'http://127.0.0.1:{args.port}'
    session = requests.Session()
    process = None
    records = []
    summary = None
    try:
        with (output / 'server.log').open('w', encoding='utf-8') as log:
            process = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT,
                                       creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
            deadline = time.monotonic() + 60
            while time.monotonic() < deadline:
                if process.poll() is not None:
                    raise RuntimeError('新服务提前退出，查看server.log')
                try:
                    if session.get(base + '/health', timeout=1).ok:
                        break
                except requests.RequestException:
                    pass
                time.sleep(0.25)
            else:
                raise TimeoutError('服务启动超过60秒')
            warm = deepcopy(originals['extract'])
            warm.update(cache_prompt=False, id_slot=0)
            save(output / 'warmup.json', call(session, base, warm), '使用提取请求预热一次，不计入正式五轮。')
            for trial in range(1, args.trials + 1):
                for key, _ in STAGES:
                    request = deepcopy(originals[key])
                    request.update(cache_prompt=False, id_slot=0)
                    record = call(session, base, request)
                    record.update(trial=trial, stage=key)
                    records.append(record)
                print('完成第' + str(trial) + '轮三次请求', flush=True)
            save(output / 'raw_calls.json', records, '逐次保存原请求、完整响应、HTTP墙钟与原生timings；不含密钥。')
            summary = report(output, records, model, command)
    finally:
        if process is not None and process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=10)
        save(output / 'completed.json', {'server_pid': process.pid if process else None,
             'server_stopped': process is not None and process.poll() is not None,
             'recorded_requests': len(records), 'finished': summary is not None}, '只回收本脚本启动的服务；模型文件、历史轨迹和其他进程不变。')
        session.close()
    print(str(output))
    print(json.dumps({'stages': [{k: r[k] for k in ['stage', 'prefill_tps_median', 'decode_tps_median', 'wall_seconds_median']} for r in summary['stages']],
                      'total_median': summary['round_request_seconds_median'], 'no_cache': summary['all_cache_n_zero']}, ensure_ascii=False))


if __name__ == '__main__':
    main()
