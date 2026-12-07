"""中文：保留原冻结成绩，补查异构传感器输入与同刻事件；不重新请求或修正模型答案。"""

import argparse
from copy import deepcopy
import json
from pathlib import Path

from benchmark_contracts import clock_seconds, oracle, json_key
from runtime import Home, Engine
from run_benchmark50 import save, digest, verify_frozen


def extra_cases(spec):
    """中文：增加能区分真聚合与只读单路输入的反事实，不改变原任务语义。"""
    cases=[];f=spec['family']
    def add(name,initial,steps):
        """中文：补充场景只提供输入事件，期望仍由原独立规格解释器计算。"""
        cases.append({'name':name,'initial':initial,'steps':[{'time':t,'states':s} for t,s in steps],'rain':None})
    if f=='aggregate':
        limit=spec['threshold'];kind=spec['operation'];at=clock_seconds(spec['at'])
        values = [[limit-4,limit+6],[limit+4,limit-6],[limit-2,limit+2]] if kind=='mean' else \
                 [[limit-2,limit+1],[limit+1,limit-2],[limit-1,limit-2]] if kind=='max' else \
                 [[limit+2,limit-1],[limit-1,limit+2],[limit+1,limit+2]] if kind=='min' else \
                 [[limit+100,100],[10,10+limit+1],[limit+101,100]] if kind=='difference' else \
                 [['on','off','on'],['off','on','on'],['off','off','on']]
        for i,vector in enumerate(values):add('heterogeneous_'+str(i),{e:str(v) for e,v in zip(spec['sensors'],vector)},[(at,{})])
    elif f=='power':
        for delta in [-1,0,1]:
            total=spec['threshold']+delta;n=len(spec['sensors']);base,remainder=divmod(total,n)
            values=[base+remainder]+[base]*(n-1)
            initial={e:str(v) for e,v in zip(spec['sensors'],values)};initial[spec['target']]='on'
            add('distributed_sum_'+str(delta),initial,[(spec['interval'],{})])
    elif f=='sequence':
        a,b=spec['first'],spec['second']
        add('simultaneous_not_strictly_later',{a:'off',b:'off'},[(10,{a:'on',b:'on'})])
    return cases


def check(rule,spec,world,cases):
    """中文：对补充输入逐步比较状态与动作，使用原判据而不修改冻结评分代码。"""
    rows=[]
    for case in cases:
        data=deepcopy(world)
        for e,v in case['initial'].items():data['entities'][e]['state']=v
        home=Home(data);engine=Engine(home,rule);expected=oracle(spec,world,case);failure=None
        try:
            for step,gold in zip(case['steps'],expected):
                engine.step(step['time'],step['states'])
                calls=[(t['time'],c['domain'],c['service'],c['data'].get('entity_id')) for t in engine.trace for c in t['calls']]
                states={e:v['state'] for e,v in home.data['entities'].items()}
                if sorted(calls,key=json_key)!=sorted(gold['calls'],key=json_key) or states!=gold['states']:
                    failure={'expected_calls':gold['calls'],'actual_calls':calls,'state_mismatches':{e:{'expected':v,'actual':states.get(e)} for e,v in gold['states'].items() if states.get(e)!=v}}
                    break
        except Exception as exc:failure={'error':type(exc).__name__+': '+str(exc)}
        rows.append({'name':case['name'],'passed':failure is None,'failure':failure})
    return {'passed':all(x['passed'] for x in rows),'scenarios':rows}


def main():
    """中文：先保存补充测试输入再执行，保留原94%成绩及全部原始答案。"""
    parser=argparse.ArgumentParser();parser.add_argument('--output',required=True);args=parser.parse_args()
    root=Path(args.output);verify_frozen(root)
    tasks=json.loads((root/'questions.json').read_text(encoding='utf-8'))
    worlds=json.loads((root/'worlds.json').read_text(encoding='utf-8'))
    additional={t['id']:extra_cases(t['contract']) for t in tasks}
    save(root/'supplemental_cases.json',additional,'原50题完成后增加的覆盖复核输入：异构聚合、分散功率和同刻事件。先保存输入再执行，不回送模型，不替换原271场景。')
    results=[]
    for task in tasks:
        answer=json.loads((root/'answers'/(task['id']+'.json')).read_text(encoding='utf-8'))
        checked=check(answer['rule'],task['contract'],worlds[task['world_id']],additional[task['id']]) if 'rule' in answer else {'passed':False,'scenarios':[]}
        results.append({'id':task['id'],'original_passed':answer['passed'],'extra':checked,'combined_passed':answer['passed'] and checked['passed']})
    result={'test_inputs_sha256':digest(root/'supplemental_cases.json'),'scope':'评分后的覆盖诊断，不改原成绩、不重抽答案、不修改原冻结数据。',
            'additional_scenarios':sum(map(len,additional.values())),'original_passed':sum(x['original_passed'] for x in results),
            'combined_passed':sum(x['combined_passed'] for x in results),'newly_failed':[x['id'] for x in results if x['original_passed'] and not x['extra']['passed']],
            'results':results}
    save(root/'supplemental_review.json',result,'补充覆盖复核结果；正式首次生成成绩仍见evaluation_summary.json。')
    verify_frozen(root)
    print(json.dumps({k:v for k,v in result.items() if k!='results'},ensure_ascii=True))


if __name__=='__main__':
    # 中文：只重放已生成代码，无API请求，也不触碰HA设备。
    main()
