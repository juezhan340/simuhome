"""中文：完整原生HA链路入口，支持先生成审阅，再批准部署及实际事件验收。"""

import argparse
import json
from pathlib import Path

from core import stamp, write_json
from model_client import ModelProvider
from native_ha import HA, generate_native, deploy_native, verify_native, verify_native_clock, ensure_integration


def main():
    """中文：只用真实模型生成；批准后安装原生集成产物，再核对实际后端执行。"""
    parser = argparse.ArgumentParser(description='HomeGenii轻量原生HA完整链路')
    parser.add_argument('--output', required=True)
    parser.add_argument('--approve', action='store_true')
    parser.add_argument('--inject-error', action='store_true')
    parser.add_argument('--resume', action='store_true', help='读取本目录已生成候选，不再次调用模型')
    args = parser.parse_args()
    output = Path(args.output)
    if not args.resume and output.exists(): raise ValueError('输出目录已存在，换新目录或显式--resume')
    output.mkdir(parents=True, exist_ok=True)
    ha = HA()
    if args.resume:
        generation = json.loads((output / 'generation.json').read_text(encoding='utf-8'))
    else:
        generation = generate_native(ModelProvider(), ha, args.inject_error, output)
        write_json(output / 'candidate.json', generation['candidate'], '待审阅的HA原生双产物')
    if not args.approve:
        print(json.dumps({'status': 'awaiting_approval', 'candidate': str(output / 'candidate.json')}, ensure_ascii=False))
        return
    ensure_integration(ha, output)
    deployment = deploy_native(ha, generation, output, approved=True)
    checked = verify_native(ha, deployment, output)
    clock = verify_native_clock(ha, deployment, output)
    write_json(output / 'summary.json', {'time': stamp(), 'model': generation['attempts'][-1]['model'],
        'generation_attempts': len(generation['attempts']), 'deployment': deployment,
        'verification_passed': checked['passed'] and clock['passed'], 'native_event_runs': len(checked['runs']),
        'native_clock_passed': clock['passed']}, '原生HA端到端运行汇总')
    print(json.dumps({'passed': checked['passed'], 'runs': len(checked['runs']),
                      'automation': deployment['automation_entity'], 'output': str(output)}, ensure_ascii=False))
    if not checked['passed'] or not clock['passed']: raise SystemExit(1)


if __name__ == '__main__':
    # 中文：不启动浏览器；命令行即可完成实际生成、部署、触发与设备回读。
    main()
