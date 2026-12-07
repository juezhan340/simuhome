"""中文：只读审计CIDER两轮结果、证据完整性与在线本地调用，生成文档所需事实。"""
from pathlib import Path
from collections import Counter
import math
import json
import shutil
import socket
from common import ROOT,DATA,load,save,digest,settings


def percentile(values,p):
    """中文：小样本分位数用最近秩定义，不把批量耗时除以并发数冒充单题延迟。"""
    return sorted(values)[max(0,math.ceil(len(values)*p)-1)] if values else None


def main():
    """中文：全部题结束后封存当前源码和统计；不调用任何模型、不修改原结果或提示。"""
    out=ROOT/'outputs/audit_v2';out.mkdir(parents=True,exist_ok=True)
    plan=load(ROOT/'outputs/run_v2/plan.json');s=load(ROOT/'outputs/run_v2/summary.json')
    assert s['completed']==75
    facts={'rounds':{},'integrity':load(ROOT/'outputs/run_v2/integrity.json'),'intervention':load(ROOT/'outputs/interventions_v2/summary.json'),
           'contracts':load(ROOT/'outputs/run_v2/contracts.json'),'examples':{}}
    for version in ['v1','v2']:
        run=ROOT/'outputs'/('run_'+version);summary=load(run/'summary.json');details={}
        for mode,v in summary['modes'].items():
            records=[load(p) for p in (run/mode).glob('*/result.json')]
            calls=[load(p) for p in (run/mode).rglob('raw_calls/*.json') if '_transport' not in p.stem]
            usage={k:sum((x['response'].get('usage') or {}).get(k,0) for x in calls) for k in ['prompt_tokens','completion_tokens','total_tokens']}
            details[mode]={'passed':v['passed'],'total':v['completed'],'reported_category_correct':v['category_correct'],
                'per_category':v['per_category'],'model_calls':len(calls),'usage':usage,
                'task_seconds_sum':round(sum(r['seconds'] for r in records),3),'p50_seconds':percentile([r['seconds'] for r in records],.5),
                'p95_seconds':percentile([r['seconds'] for r in records],.95),
                'failure_types':dict(Counter(r.get('error_type','state_or_candidate_failure') for r in records if not r['grading']['passed'])),
                'format_caps':v['length_caps'],'providers':sorted({x['provider'] for x in calls}),
                'models':sorted({x['response'].get('model') for x in calls}),
                'native_reasoning_responses':sum(bool(x['response']['choices'][0]['message'].get('reasoning_content')) for x in calls),
                'bad_http_responses':sum(x.get('http_status')!=200 for x in calls)}
        facts['rounds'][version]=details
    for name in ['C017','C014','C021']:
        facts['examples'][name]={mode:load(ROOT/f'outputs/run_v2/{mode}/{name}/result.json') for mode in plan['modes']}
    key=settings()['DEEPSEEK_API_KEY'];exposed=[];missing=[]
    for p in (ROOT/'outputs').rglob('*'):
        if p.is_file() and p.suffix in ['.json','.md','.log','.py'] and key in p.read_text('utf-8',errors='replace'):exposed.append(str(p.relative_to(ROOT)))
        if p.is_file() and p.suffix=='.json' and not p.with_suffix('.中文.md').exists():missing.append(str(p.relative_to(ROOT)))
    snapshot=ROOT/'outputs/run_v2/source_snapshot';snapshot.mkdir(exist_ok=True)
    for name,sha in plan['code_hashes'].items():
        assert digest(ROOT/name)==sha
        shutil.copy2(ROOT/name,snapshot/name)
        note=(ROOT/name).with_suffix('.中文.md')
        if note.exists():shutil.copy2(note,snapshot/note.name)
    sock=socket.socket();code=sock.connect_ex(('127.0.0.1',18114));sock.close()
    facts['audit']={'configured_deepseek_key_exposed':exposed,'json_missing_chinese_notes':missing,
                    'runtime_files_match_v2_plan':True,'data_files_match_v2_plan':all(digest(DATA/name)==sha for name,sha in plan['data_hashes'].items()),
                    'owned_model_port_closed':code!=0,'offline_rule_count':len(load(DATA/'rules.json'))}
    save(out/'facts.json',facts,'正式两轮全部结束后的只读审计：源代码快照、同名说明、真实本地调用、独立评分与耗时。v1分类汇总会漏记后续异常项，不用于和v2比较分类提升。')
    print(json.dumps({v:{m:(d['passed'],d['total']) for m,d in rows.items()} for v,rows in facts['rounds'].items()},ensure_ascii=False))
    print('AUDIT',facts['audit'])


if __name__=='__main__':
    main()
