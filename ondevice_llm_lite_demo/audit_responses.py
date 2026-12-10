"""中文：对固定测试子集的自然语言回复做独立语义审阅，不反馈给学生模型。"""
import json
import sys
from common import PROJECT, OUT, DATA, load, save, compact


def main():
    """中文：固定前24条基础题、四组相同题，盲化模型名称后请DeepSeek审阅。"""
    sys.path.insert(0, str(PROJECT / 'adahome_lite_demo'))
    from io_client import Client
    client = Client(OUT / 'reply_audit', 'deepseek')
    ids = {r['id'] for r in load(DATA / 'test.json')[:24]}
    results = {}
    for index, group in enumerate(['base_f16', 'sft_f16', 'sft_q8', 'sft_q4']):
        path = OUT / 'cpu' / group / 'results.jsonl'
        rows = [json.loads(line) for line in path.read_text('utf-8').splitlines() if line.strip()]
        cases = []
        for row in rows:
            if row['id'] not in ids:
                continue
            value = row['grade'].get('parsed', {})
            cases.append({'id': row['id'], 'request': row['command'],
                          'expected_service': row['expected']['service'], 'expected_device': row['expected']['device'],
                          'reply': value.get('assistant', '')})
        assert len(cases) == 24
        system = ('Evaluate only the natural language reply, independently from any executable action. '
                  'It must acknowledge the intended operation and must not mention a wrong device or opposite action. '
                  'A short generic acknowledgement is acceptable but mark specific=false. '
                  'Judge readable English, even if informal. Do not require exact reference wording. '
                  'Return JSON {"checks":[{"id":"...","faithful":true,"readable":true,"specific":true,"reason":"brief"}]}. '
                  'Missing or empty replies fail. Do not repeat information, add reports, or emoji.')
        text, meta = client.call('blind_' + str(index), system, compact(cases), limit=3600)
        checks = json.loads(text)['checks']
        assert {r['id'] for r in checks} == ids
        assert all(type(r[k]) is bool for r in checks for k in ['faithful', 'readable', 'specific'])
        results[group] = {'n': len(checks), 'faithful': sum(x['faithful'] for x in checks),
                          'readable': sum(x['readable'] for x in checks),
                          'specific': sum(x['specific'] for x in checks), 'checks': checks, 'usage': meta}
        print(group, 'AUDIT', results[group]['faithful'], '/', len(checks), flush=True)
    save(OUT / 'reply_audit.json', {'selection': '固定前24条基础题，每种服务2条；同一教师一次盲审每组，不是人类评测或BERTScore',
         'groups': results}, '自然语言回复的辅助审阅；它不改变动作精确匹配分数，不参与训练选参，不反馈重答。教师判断可能有误。')


if __name__ == '__main__':
    main()
