"""中文：正式运行结束后独立汇总证据、检查原始文件与密钥，再请DeepSeek分析已封存的失败轨迹。"""
import os
import json
from collections import Counter
from pathlib import Path
from common import ROOT, UPSTREAM, load, save, settings, digest


def collect():
    """中文：只读正式输出，计算各题调用数、消歧覆盖、状态差异与完整性，不重跑作答。"""
    run=ROOT/'outputs/run_v1'
    summary=load(run/'summary.json')
    plan=load(run/'plan.json')
    assert summary['completed']==summary['planned']==14,'正式14题尚未全部结束'
    calls=[load(p) for p in sorted((run/'raw_calls').glob('call_*.json')) if '_transport' not in p.stem]
    counts=Counter(d['case'] for d in calls)
    clip=[load(p) for p in (run/'cases').rglob('decision_*.json')]
    cases=[]
    failed=[]
    for record in summary['results']:
        name=record['case']
        folder=run/'cases'/name
        requests=[load(p) for p in sorted((folder/'top_requests').glob('request_*.json'))]
        initial=load(folder/'initial_state.json')
        final=record['state_records'][0]['device_state'] if record['state_records'] else {}
        changed=[key for key in initial if initial[key]!=final.get(key)]
        cases.append({'case':name,'passed':record['passed'],'seconds':record['seconds'],'model_calls':counts[name],
                      'top_commands':[r['command'] for r in requests],'changed_device_ids':changed,
                      'clip_calls':sum(1 for p in (folder/'clip').glob('*.json')),
                      'retrieval_calls':sum(1 for p in (folder/'retrieval').glob('*.json')),
                      'error_type':record.get('error_type'),'error':record.get('error')})
        if not record['passed']:
            trace=[{'content':d['response']['choices'][0]['message']['content']} for d in calls if d['case']==name]
            failed.append({'case':name,'traceback':record.get('traceback'),'last_model_outputs':trace[-10:],
                           'registered_code':record['registered_code']})
    key=settings()['DEEPSEEK_API_KEY']
    exposed=[]
    for p in (ROOT/'outputs').rglob('*'):
        if p.is_file() and p.suffix in {'.json','.md','.log'}:
            if key in p.read_text('utf-8',errors='replace'): exposed.append(str(p.relative_to(ROOT)))
    missing=[str(p.relative_to(ROOT)) for p in (ROOT/'outputs').rglob('*.json') if not p.with_suffix('.中文.md').exists()]
    result={'summary':{k:summary[k] for k in ['passed','completed','planned','model_calls','usage','length_caps','clip_decisions','retrieval_calls']},
            'requested_models':sorted({d['request']['model'] for d in calls}),
            'reported_models':sorted({d['response'].get('model','') for d in calls}),
            'clip_multicandidate_calls':sum(d['nontrivial_visual_match'] for d in clip),
            'upstream_unchanged':all(digest(UPSTREAM/name)==sha for name,sha in plan['upstream_hashes'].items()),
            'fixtures_unchanged':all(digest(UPSTREAM/name)==sha for name,sha in plan['data_hashes'].items()),
            'configured_api_key_exposed_in_outputs':exposed,'json_missing_chinese_notes':missing,'cases':cases}
    return result,failed


def main():
    """中文：先封存程序汇总，再调用一次分析助手；该分析不会反馈正式作答Agent。"""
    out=ROOT/'outputs/analysis_v1'
    out.mkdir(parents=True,exist_ok=True)
    facts,failed=collect()
    save(out/'audit.json',facts,'正式14题结束后的只读汇总和源码、凭据、同名说明审计。状态变化不自动等同于需求完成，得分仍为原版断言。')
    os.environ['SAGE_OUTPUT']=str(out)
    os.environ['SAGE_CASE']='post_run_analysis'
    from deepseek_model import DeepSeekChat
    from langchain.schema import HumanMessage
    prompt=('请作为实验轨迹分析助手，中文简洁分析下面已经结束的SAGE简化验证。不要生成代码或重答题目。'
            '只能依据给定轨迹，区分观察和推断；不要把原版断言通过称为所有需求都正确。'
            '解释失败发生在哪层、真实CLIP是否参与、有什么不能证明。不要重复结论。最多800字。\n'
            +json.dumps({'facts':facts,'failed_traces':failed},ensure_ascii=False))
    answer=DeepSeekChat().invoke([HumanMessage(content=prompt)])
    save(out/'deepseek_analysis.json',{'text':answer.content},'DeepSeek在正式运行封存之后分析证据，不参与正式评分，也不修改任何正式答案。')
    print(json.dumps(facts['summary'],ensure_ascii=False))


if __name__=='__main__':
    main()
