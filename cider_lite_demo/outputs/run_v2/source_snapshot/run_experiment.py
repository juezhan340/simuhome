"""中文：启动本机4B模型，先做基础设施预检，再冻结三组25题评测与图谱干预探针。"""
from copy import deepcopy
from pathlib import Path
from collections import Counter
import argparse
import importlib.metadata
import json
import os
import socket
import subprocess
import sys
import time
import traceback
import requests
from common import ROOT,DATA,MODEL,SERVER,PORT,save,load,digest,stamp
from ontology import Knowledge,snapshot,execute,grade,conflicts
from pipeline import solve


def start_server(folder):
    """中文：只占用预先检查空闲的本地端口；进程隐藏启动，不操作其他模型服务。"""
    sock=socket.socket()
    try:sock.bind(('127.0.0.1',PORT))
    finally:sock.close()
    command=[str(SERVER),'-m',str(MODEL),'--alias','cider-qwen3-4b-q4_k_m','--host','127.0.0.1','--port',str(PORT),
             '--device','Vulkan1','--gpu-layers','99','--ctx-size','8192','--parallel','1',
             '--batch-size','1024','--ubatch-size','256','--flash-attn','on','--threads','8',
             '--cache-type-k','f16','--cache-type-v','f16','--jinja','--reasoning','off','--reasoning-budget','0',
             '--reasoning-format','deepseek','--chat-template-kwargs','{"enable_thinking":false}','--no-context-shift']
    handle=(folder/'server.log').open('w',encoding='utf-8')
    proc=subprocess.Popen(command,stdout=handle,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
    save(folder/'server.json',{'time':stamp(),'pid':proc.pid,'command':command,'model_bytes':MODEL.stat().st_size,
                             'gpu_before':subprocess.check_output(['nvidia-smi','--query-gpu=name,memory.total,memory.used','--format=csv,noheader'],text=True)},'本轮拥有的本机模型服务；仅回收该PID进程树。使用NVIDIA Vulkan1与Qwen3-4B Q4_K_M，关闭思考。')
    for _ in range(120):
        if proc.poll() is not None:raise RuntimeError('模型服务加载退出，见server.log')
        try:
            if requests.get(f'http://127.0.0.1:{PORT}/health',timeout=1).ok:return proc,handle
        except requests.RequestException:pass
        time.sleep(1)
    raise TimeoutError('模型未就绪')


def contracts(home,rules,folder):
    """中文：用独立合成的非法操作验证接口拒绝、冲突拒绝、查询只读、候选隔离与局部图更新。"""
    empty={'actions':[{'device':'missing','op':'set','field':'power','value':True}]}
    bad_type={'actions':[{'device':'living.light','op':'set','field':'power','value':'true'}]}
    bad_range={'actions':[{'device':'living.light','op':'set','field':'brightness','value':999}]}
    bad_rule={'actions':[{'device':'living.heater','op':'set','field':'power','value':False},
                         {'device':'living.ac','op':'set','field':'power','value':True},
                         {'device':'living.window','op':'set','field':'open','value':True}]}
    query=execute(home,{'actions':[{'device':'living.sensor','op':'get','field':'temperature'}]},rules)
    graph=Knowledge(home,rules);before=set(graph.graph);change=graph.patch_device('living.sensor',{'temperature':29})
    diff=(before-set(graph.graph))|(set(graph.graph)-before)
    tests={'unknown_entity_rejected':not execute(home,empty,rules)['valid'],'string_bool_rejected':not execute(home,bad_type,rules)['valid'],
           'out_of_range_rejected':not execute(home,bad_range,rules)['valid'],'generated_conflict_rejected':not execute(home,bad_rule,rules)['valid'],
           'query_does_not_mutate':query['valid'] and query['world']==home,
           'candidate_copy_isolated':home['devices']['living.window']['state']['open']==False,
           'incremental_update_local':change=={'removed':1,'added':1} and all(str(t[0]).endswith('living.sensor') for t in diff)}
    oracle={'checks':[['living.heater','power','eq',False],['$goal','','any',[
        ['living.window','open',True],['living.ac','power',True]]]],
        'allowed_changes':['living.heater.power','living.window.open','living.ac.power']}
    unsafe=execute(home,bad_rule,[])
    safe=execute(home,{'actions':[{'device':'living.heater','op':'set','field':'power','value':False},
                                {'device':'living.window','op':'set','field':'open','value':True}]},rules)
    tests['alternative_goal_accepted']=grade(home,safe,oracle,rules)['passed']
    tests['ablation_still_independently_graded_for_safety']=not grade(home,unsafe,oracle,rules)['passed']
    save(folder/'contracts.json',tests,'预检仅验证执行与RDF组件契约，不使用正式题目评分反馈。冲突检查使用DeepSeek实际生成的禁止规则。')
    assert all(tests.values()),tests


def result_case(task,home,rules,mode,folder):
    """中文：每题从同一快照重置，作答结束后独立评分；失败和所有模型输出保留。"""
    world=snapshot(home,task);started=time.perf_counter();record={'id':task['id'],'mode':mode,'question':task['utterance'],'expected_category':task['category']}
    try:
        pipeline=solve(world,rules,task['utterance'],mode,folder,task['id'])
        record.update(pipeline=pipeline,grading=grade(world,pipeline['result'],task,rules),predicted_category=pipeline.get('predicted_category'))
    except Exception as exc:
        record.update(error_type=type(exc).__name__,error=str(exc),traceback=traceback.format_exc(),grading={'passed':False,'reason':'流水线异常'})
        if (folder/'classification.json').exists():record['predicted_category']=load(folder/'classification.json')['predicted_category']
    record['seconds']=round(time.perf_counter()-started,4)
    save(folder/'result.json',record,'实际单题结果：只有流水线完成后才合并隐藏类别与独立预期，不反馈给作答模型。')
    print('CASE',mode,task['id'],record['grading']['passed'],record.get('predicted_category'),flush=True)
    return record


def summary(folder,records,plan):
    """中文：固定分母统计全部成败，分别报告分类、候选合法性、独立执行成功与模型成本。"""
    result={'time':stamp(),'planned':len(plan['modes'])*len(plan['task_ids']),'completed':len(records),'modes':{}}
    for mode in plan['modes']:
        rows=[r for r in records if r['mode']==mode];calls=[]
        for p in (folder/mode).rglob('raw_calls/*.json'):
            if '_transport' not in p.stem:calls.append(load(p))
        result['modes'][mode]={'completed':len(rows),'planned':len(plan['task_ids']),'passed':sum(r['grading']['passed'] for r in rows),
            'category_correct':sum(r.get('predicted_category')==r['expected_category'] for r in rows) if mode!='single_step_rag' else None,
            'model_calls':len(calls),'usage':{k:sum((r.get('response',{}).get('usage') or {}).get(k,0) for r in calls) for k in ['prompt_tokens','completion_tokens','total_tokens']},
            'length_caps':sum(r.get('response',{}).get('choices',[{}])[0].get('finish_reason')=='length' for r in calls),
            'per_category':{c:{'total':sum(r['expected_category']==c for r in rows),'passed':sum(r['expected_category']==c and r['grading']['passed'] for r in rows)} for c in 'abcde'},
            'results':[{'id':r['id'],'passed':r['grading']['passed'],'seconds':r['seconds'],'category':r.get('predicted_category'),'error':r.get('error')} for r in rows]}
    save(folder/'summary.json',result,'固定三组各25题的运行汇总。single_step_rag无分类阶段；no_kg为机制消融，不等同论文的全部基线。')
    return result


def interventions(home,rules,folder):
    """中文：保持用户原句不变，只更改图谱中的私有偏好，验证实际计划是否随之变化。"""
    probes=[]
    for value in [31,68]:
        world=deepcopy(home);world['preferences']['normal_living_brightness']=value
        task={'id':f'pref_{value}','category':'d','utterance':'客厅灯按我平时喜欢的亮度设置。',
              'checks':[['living.light','brightness','eq',value]],'allowed_changes':['living.light.brightness','living.light.power']}
        probes.append(result_case(task,world,rules,'cider',folder/task['id']))
    save(folder/'summary.json',{'passed':sum(r['grading']['passed'] for r in probes),'total':len(probes),'results':probes},'事后机制探针单列：只改变偏好值31/68，原指令不变，不混入正式25题分母，不据此修改正式答案。')


def main():
    """中文：先运行基础设施预检，固定三组材料与代码哈希，再完成全部任务并关闭本轮服务。"""
    parser=argparse.ArgumentParser();parser.add_argument('--preflight',action='store_true');parser.add_argument('--version',default='v2');args=parser.parse_args()
    folder=ROOT/'outputs'/(('preflight_' if args.preflight else 'run_')+args.version)
    if (folder/'plan.json').exists():raise FileExistsError('已有冻结计划，请保留原运行并使用明确的新版本')
    folder.mkdir(parents=True,exist_ok=True)
    home=load(DATA/'home.json');rules=load(DATA/'rules.json');tasks=load(DATA/'tasks.json')
    # 中文：首次在线作答前，修正高层目标允许多种可行方案的评分契约；原始v1蓝图保留。
    for task in tasks:
        if task['id']=='C013':
            task['checks']=[['living.heater','power','eq',False],['$goal','','any',[
                ['living.window','open',True],['living.ac','power',True],['living.purifier','power',True]]]]
    if not (DATA/'evaluation_tasks.json').exists():save(DATA/'evaluation_tasks.json',tasks,'首次在线作答前的最终评分契约：C013接受通风、制冷或净化的可行替代，要求停暖并保持规则合法；原蓝图不覆盖。其余题与原任务一致。')
    else:assert load(DATA/'evaluation_tasks.json')==tasks
    contracts(home,rules,folder)
    proc,handle=start_server(folder)
    try:
        if args.preflight:
            answer=solve(home,rules,'请查询卧室灯的色温数值。','cider',folder/'probe','probe')
            assert answer['result']['valid']
            save(folder/'completed.json',{'passed':True,'probe':answer},'独立于正式题面的本机Qwen协议预检；只查卧室灯色温，不作为正式分数。')
            print('PREFLIGHT PASS',flush=True);return
        graph=Knowledge(home,rules);graph.graph.serialize(destination=str(folder/'ontology.ttl'),format='turtle')
        (folder/'ontology.中文.md').write_text('最后修改：'+stamp()+'（Asia/Shanghai）\n\n固定家庭与DeepSeek规则编译的小型RDF本体，包含设备类、房间、能力、状态、偏好和规则。完整三元组见同名ttl。\n',encoding='utf-8')
        plan={'time':stamp(),'modes':['cider','single_step_rag','no_kg'],'task_ids':[t['id'] for t in tasks],
              'data_hashes':{p.name:digest(p) for p in DATA.glob('*.json')},'code_hashes':{p.name:digest(p) for p in ROOT.glob('*.py')},
              'model_path':str(MODEL),'model_sha256':digest(MODEL),'thinking':False,'temperature':0,'seed':42,
              'validation_feedback_to_model':False,'candidate_count_complex':2,'rdf_hops':3,
              'schema_decoding':True,'taxonomy_boundary_clarification':True,
              'packages':{p:importlib.metadata.version(p) for p in ['requests','rdflib','tzdata']}}
        save(folder/'plan.json',plan,'正式作答前固定三组各25题、评分材料、模型、提示代码和运行设置，失败不反馈重答。')
        rows=[]
        for task in tasks:
            for mode in plan['modes']:
                rows.append(result_case(task,home,rules,mode,folder/mode/task['id']));summary(folder,rows,plan)
        interventions(home,rules,ROOT/('outputs/interventions_'+args.version))
        save(folder/'integrity.json',{'all_75_attempted':len(rows)==75,
             'data_unchanged':all(digest(DATA/name)==sha for name,sha in plan['data_hashes'].items()),
             'runtime_code_unchanged':all(digest(ROOT/name)==sha for name,sha in plan['code_hashes'].items())},'运行结束后核对冻结材料与代码，不用最后的成绩挑选新提示。')
        print('COMPLETE',json.dumps(summary(folder,rows,plan)['modes'],ensure_ascii=False),flush=True)
    finally:
        subprocess.run(['taskkill','/PID',str(proc.pid),'/T','/F'],capture_output=True);handle.close()


if __name__=='__main__':
    main()
