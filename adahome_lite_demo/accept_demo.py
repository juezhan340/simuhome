"""中文：真实调用命令行Demo，验证预览、用户纠正、记忆复用与拒绝的端到端闭环。"""
import json
import sqlite3
import subprocess
import sys
from io_client import ROOT, PROJECT, save, load
from world_memory import initial_world


def cli(arguments):
    """中文：使用结构化参数调用自身Demo，不拼接用户文本为shell命令。"""
    result = subprocess.run([sys.executable, str(ROOT / 'demo.py')] + arguments,
                            capture_output=True, text=True, encoding='utf-8', errors='replace', cwd=PROJECT, timeout=180)
    if result.returncode:
        raise RuntimeError('Demo调用失败：' + result.stderr[-1200:])
    return json.loads(result.stdout.strip().splitlines()[-1])


def main():
    """中文：验收只在独立交互目录运行一次，保留模拟用户纠正及拒绝的证据。"""
    output = ROOT / 'outputs/interactive_acceptance.json'
    if output.exists():
        print('Existing real acceptance evidence retained.')
        return
    folder = ROOT / 'outputs/interactive_demo'
    assert not (folder / 'current_world.json').exists(), '已有交互家庭，请另行保留，不能覆盖'
    command = '我想准备看电影了，帮我弄一下。'
    first = cli(['--command', command])
    assert first['executed'] is False and not (folder / 'current_world.json').exists()
    pending_before = load(first['pending'])
    desired = {'living_room_television': {'status': 'on'}, 'living_room_light': {'status': 'off'}}
    corrected = cli(['--pending', first['pending'], '--decision', 'correct', '--correct-json', json.dumps(desired)])
    after = load(folder / 'current_world.json')
    assert after['living_room_television']['status'] == 'on' and after['living_room_light']['status'] == 'off'
    second = cli(['--command', command])
    pending_second = load(second['pending'])
    assert pending_second['retrieval']['hit'] and pending_second['action'] == desired
    rejected = cli(['--pending', second['pending'], '--decision', 'reject'])
    assert rejected['executed'] is False and load(folder / 'current_world.json') == after
    with sqlite3.connect(folder / 'preferences.sqlite') as db:
        rows = db.execute('SELECT count(*) FROM feedback').fetchone()[0]
    assert rows == 1
    record = {'first_preview': first, 'first_model_plan': pending_before['action'], 'user_correction': corrected,
              'actual_after_correction': after, 'second_preview': second, 'second_uses_confirmed_memory': True,
              'second_rejected': rejected, 'memory_feedback_rows': rows, 'preview_did_not_execute': True,
              'reject_did_not_execute_or_learn': True, 'passed': True}
    save(output, record, '实际本地模型两次预览的验收：第一次不执行，模拟用户纠正后执行并学偏好；第二次复用已确认历史，拒绝后不执行且不写历史。与正式90题及72轮统计隔离。')
    print(json.dumps({'passed': True, 'memory_rows': rows}, ensure_ascii=True))


if __name__ == '__main__':
    # 中文：本验收实际加载GPU模型，确认阶段仅操作本地模拟家庭。
    main()
