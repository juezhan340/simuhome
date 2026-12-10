"""中文：对冻结回答做错误归因与量化配对比较，不改变任何原始分数。"""
from collections import Counter
import json
from common import DATA, OUT, load, save


def read(group):
    """中文：读取正式主实验，排除预检与额外速度探针。"""
    return [json.loads(x) for x in (OUT / 'cpu' / group / 'results.jsonl').read_text('utf-8').splitlines() if x.strip()]


def main():
    """中文：保持错误类型互斥，并列出同题量化新增错误和新增正确。"""
    known = {r['expected']['device'] for r in load(DATA / 'train.json')}
    groups = {}
    all_rows = {}
    for group in ['base_f16', 'sft_f16', 'sft_q8', 'sft_q4']:
        rows = read(group)
        all_rows[group] = {r['id']: r for r in rows}
        counts = Counter()
        examples = {}
        for row in rows:
            score = row['grade']
            value = score.get('parsed', {})
            if not score['schema_ok']:
                kind = 'invalid_format'
            elif score['action_correct']:
                kind = 'correct'
            elif value.get('service') != row['expected']['service']:
                kind = 'wrong_service' if value.get('device') == row['expected']['device'] else 'both_wrong'
            else:
                kind = 'wrong_device'
            counts[kind] += 1
            if kind not in examples and kind != 'correct':
                examples[kind] = {'id': row['id'], 'command': row['command'], 'expected': row['expected'], 'actual': value,
                                  'target_seen_in_training': row['expected']['device'] in known}
        groups[group] = {'error_counts': dict(counts), 'examples': examples,
                         'cache_nonzero': sum(r['response']['timings'].get('cache_n', 0) != 0 for r in rows),
                         'generation_limit_stops': sum(r['response'].get('stop_type') == 'limit' for r in rows)}
    paired = {}
    for group in ['sft_q8', 'sft_q4']:
        regressions, improvements = [], []
        for case_id, row in all_rows['sft_f16'].items():
            a = row['grade']['action_correct']
            b = all_rows[group][case_id]['grade']['action_correct']
            if a and not b:
                regressions.append(case_id)
            if b and not a:
                improvements.append(case_id)
        paired[group] = {'new_errors_vs_f16': regressions, 'new_correct_vs_f16': improvements}
    save(OUT / 'diagnostics.json', {'groups': groups, 'paired': paired},
         '逐题原始结果的事后错误类型与同题量化配对；互斥错误优先分格式、服务、设备，不作为修正提示返回模型。')
    print({k: v['error_counts'] for k, v in groups.items()})


if __name__ == '__main__':
    main()
