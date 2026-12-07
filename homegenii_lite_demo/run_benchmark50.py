"""中文：两阶段调用DeepSeek构建50条参考及50道题，再进行隔离答案的执行评测。"""

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re
import statistics
import sys
import time

from benchmark_contracts import FAMILIES, make_contract, contract_requirements, scenarios, grade
from core import SYSTEM, Retriever, compress_code, stamp, validate_rule
from model_client import ModelProvider


def save(path, data, explanation):
    """中文：JSON完整保存，中文说明给出内容、问题或代码；不在中途截断长JSON。"""
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    raw=json.dumps(data,ensure_ascii=False,indent=2)
    path.write_text(raw,encoding='utf-8')
    text=f'# {path.stem}：运行数据说明\n\n最后修改：{stamp()}（Asia/Shanghai）\n\n{explanation}\n'
    if isinstance(data,dict) and isinstance(data.get('question'),str):text+='\n用户问题：'+data['question']+'\n'
    if isinstance(data,dict) and isinstance(data.get('rule'),dict):text+='\n规则源码：\n\n```python\n'+data['rule']['script']+'\n```\n'
    text+='\n```json\n'+raw+'\n```\n' if len(raw)<=24000 else '\n数据较长，完整内容见同名JSON；此处不复制或截断。\n'
    path.with_suffix('.中文.md').write_text(text,encoding='utf-8')


def digest(path):
    """中文：给已冻结数据计算文件哈希，评测前后验证参考库和题目未改写。"""
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def question_numbers(requirements):
    """中文：只检查任务语义里的数字，不把实体ID中的家庭编号当作题目要求。"""
    plain=re.sub(r'（[^）]*）','',requirements)
    return set(re.findall(r'\d+(?::\d+)?',plain))


def build_one(kind, number, provider, folder):
    """中文：API生成参考代码或中文问题；构建期允许纠错，题目验收答案永不进入评测提示。"""
    family,pattern,taxonomy=FAMILIES[(number-1)//5];index=(number-1)%5
    is_reference=kind=='reference';identifier=('R' if is_reference else 'Q')+f'{number:03d}'
    path=folder/'construction'/kind/(identifier+'.json')
    if path.exists():
        existing=json.loads(path.read_text(encoding='utf-8'))
        if existing.get('accepted'):return existing
        # 中文：构建失败后续跑保留原始API记录，不用新版本覆盖历史失败。
        history=folder/'construction'/'history'/(kind+'_'+identifier+'_'+str(time.time_ns())+'.json')
        save(history,existing,'此前未通过的构建完整记录；后续修正不覆盖此历史。')
    spec,world=make_contract(family,index,'reference' if is_reference else 'question')
    requirements=contract_requirements(spec,world)
    base={'id':identifier,'family':family,'pattern':pattern,'taxonomy':taxonomy,'contract':spec,
          'world_id':'reference' if is_reference else 'test'+str(index%3+1),'requirements':requirements,'attempts':[],'accepted':False}
    if is_reference:
        system=SYSTEM+'\n你正在构建参考规则库。严格依据完整任务规格编写可执行规则，不新增通知或动作；仅明确要求提醒时才调用notify。禁止使用+=或-=；state多个实体共用同一个to，持续时长优先声明for_seconds，由引擎计时及取消。非state变化不要伪造额外事件。可用is None/is not None判断。每段逻辑配中文注释。'
        user='请独立编写一条完整参考规则，返回标准name/trigger/script/intent/plan对象。\n完整要求：'+requirements+'\n结构化规格：'+json.dumps(spec,ensure_ascii=False)+'\n参考家庭（仅用这些实体与标签）：'+json.dumps(world,ensure_ascii=False)
    else:
        system='你构建智能家居评测问题，只返回JSON对象。不重复：每个信息只出现一次，不汇报过程，不用emoji。输出question与requirements_echo两个字符串；echo完整复制输入要求。question用自然中文完整表达所有触发、比较、时间、取消、消费和无关设备约束，不写代码或答案，不新增功能。所有时间和数字保留阿拉伯数字格式；模式值和标签保留原字符串；不要写实体ID，用其中文名称区分设备。'
        user='为下面完整行为要求编写一条可独立理解的用户需求。\n完整要求：'+requirements
    base['prompt']={'system':system,'user':user}
    previous=None;feedback=None
    for attempt in range(1,7):
        record={'attempt':attempt}
        try:
            value,meta=provider.generate(system,user,feedback=feedback,previous=previous)
            record.update(response=value,model=meta)
            if is_reference:
                record['static']=validate_rule(value,world)
                behavior=grade(value,spec,world);record['behavior']=behavior
                if not behavior['passed']:
                    raise ValueError('参考构建的行为不符：'+json.dumps([x for x in behavior['scenarios'] if not x['passed']][:2],ensure_ascii=False))
                base.update(rule=value,description=value['intent'],world=world)
            else:
                if not isinstance(value,dict) or set(value)!={'question','requirements_echo'}:raise ValueError('必须返回question和requirements_echo')
                if value['requirements_echo']!=requirements:raise ValueError('requirements_echo未完整复制要求')
                if not isinstance(value['question'],str) or len(value['question'])<35:raise ValueError('问题过短或类型不符')
                missing=question_numbers(requirements)-set(re.findall(r'\d+(?::\d+)?',value['question']))
                if missing:raise ValueError('问题遗漏原始数值：'+','.join(sorted(missing)))
                base.update(question=value['question'],world=world,test_scenarios=scenarios(spec))
            base['accepted']=True;base['attempts'].append(record)
            break
        except Exception as exc:
            feedback=type(exc).__name__+': '+str(exc)
            record['error']=feedback
            previous=record.get('response',{'invalid_response':True})
            base['attempts'].append(record)
            if isinstance(exc,RuntimeError) and 'HTTP 401' in str(exc):break
        finally:
            save(path,base,'DeepSeek构建阶段的完整请求结果与纠错记录。reference经独立执行测试验证；question含冻结规格及隐藏场景，均不会作为待测答案传给模型。')
    return base


def pool_jobs(jobs, worker, count):
    """中文：并发API请求但逐项落盘，主线程输出进度，失败不覆盖已成功项。"""
    results=[]
    with ThreadPoolExecutor(max_workers=count) as executor:
        futures={executor.submit(worker,*job):job for job in jobs}
        for future in as_completed(futures):
            result=future.result();results.append(result)
            print(json.dumps({'finished':len(results),'total':len(jobs),'id':result['id'],'accepted':result.get('accepted'),'passed':result.get('passed')},ensure_ascii=True),flush=True)
    return sorted(results,key=lambda x:x['id'])


def build_dataset(provider, folder, workers):
    """中文：全部50参考及50问题成功后才冻结数据；两个API请求上下文互不共享。"""
    if (folder/'manifest.json').exists():
        verify_frozen(folder)
        return
    jobs=[(kind,i,provider,folder) for kind in ['reference','question'] for i in range(1,51)]
    records=pool_jobs(jobs,build_one,workers)
    failed=[x['id'] for x in records if not x['accepted']]
    save(folder/'construction_status.json',{'accepted':len(records)-len(failed),'expected':100,'failed':failed},'构建完整性；未达100个成功记录时不进入评测。')
    if failed:raise RuntimeError('构建未完成，可原目录续跑；失败项：'+','.join(failed))
    references=[{k:x[k] for k in ['id','family','pattern','taxonomy','description','rule','contract','world_id']} for x in records if x['id'].startswith('R')]
    tasks=[{k:x[k] for k in ['id','family','pattern','taxonomy','question','contract','world_id','requirements','test_scenarios']} for x in records if x['id'].startswith('Q')]
    worlds={x['world_id']:x['world'] for x in records}
    for row in references+tasks:
        # 中文：旧构建记录中无关的通知注释不是任务要求，冻结前删除无效元数据，原API记录保留。
        row['contract']=deepcopy(row['contract'])
        if row['family'] not in {'duration','cooldown','sequence'}:row['contract'].pop('notification',None)
    for row in references:
        checked=grade(row['rule'],row['contract'],worlds[row['world_id']])
        if not checked['passed']:raise ValueError('冻结前参考复核失败：'+row['id'])
    save(folder/'reference_library.json',references,'DeepSeek实际生成并验证的50条共享参考；待测模型只检索其中两条，禁止把隐藏题目加入此库。')
    save(folder/'questions.json',tasks,'DeepSeek实际撰写的50道问题；contract和test_scenarios仅供独立判定，解题时只发送question。')
    save(folder/'worlds.json',worlds,'一个参考家庭与三个测试家庭，实体ID分离；全部为独立模拟状态，不操作真实HA。')
    paths=['reference_library.json','questions.json','worlds.json']
    manifest={'time':stamp(),'model':provider.model,'thinking':'disabled','references':50,'questions':50,
              'family_counts':dict(Counter(x['family'] for x in tasks)),
              'hashes':{name:digest(folder/name) for name in paths},
              'code_hashes':{name:digest(Path(__file__).parent/name) for name in ['benchmark_contracts.py','runtime.py','core.py']},
              'construction_method':'框架预先定义任务规格与分离参数；DeepSeek独立生成参考源码及完整中文提问。独立状态机按规格构造判据。',
              'construction_revision':'构建期间移除非通知任务的无关通知元数据，并补齐None身份比较；历史失败API返回保留，正式评测尚未开始。',
              'leakage_control':'参考与题目分开发请求，实体ID和参数不同；解题请求不含contract、requirements、tests、期望动作或参考答案。',
              'scope':'合成受控模拟评测；非独立真实用户数据，也非50题真实HA部署。'}
    save(folder/'manifest.json',manifest,'在解题之前冻结的数据集与哈希；后续不得按生成结果修改题目或判据。')
    render_catalog(folder,references,tasks)


def verify_frozen(folder):
    """中文：验证待测阶段没有修改题目、参考库或家庭状态文件。"""
    manifest=json.loads((folder/'manifest.json').read_text(encoding='utf-8'))
    for name,expected in manifest['hashes'].items():
        if digest(folder/name)!=expected:raise ValueError('冻结数据被改动：'+name)
    for name,expected in manifest.get('code_hashes',{}).items():
        if digest(Path(__file__).parent/name)!=expected:raise ValueError('冻结后的评测代码被改动：'+name)


def render_catalog(folder,references,tasks):
    """中文：生成可直接阅读的50题目录和50份参考代码，不只给JSON索引。"""
    questions=f'# 01：50道DeepSeek构建的评测问题\n\n最后修改：{stamp()}（Asia/Shanghai）\n\n每个任务对应4—7个独立场景；以下仅列提问，隐藏规格及场景在questions.json。\n'
    for x in tasks:questions+=f'\n## {x["id"]}：{x["family"]}\n\n{x["question"]}\n'
    (folder/'01_50个问题.md').write_text(questions,encoding='utf-8')
    library=f'# 02：50条DeepSeek构建的共享参考规则\n\n最后修改：{stamp()}（Asia/Shanghai）\n\n参考家庭与测试家庭ID分离。每条源码通过其规格下全部独立场景后才入库；不把本文件当作模型测试正确率。\n'
    for x in references:
        r=x['rule'];library+=f'\n## {x["id"]}：{r["name"]}\n\n{x["description"]}\n\n触发器：`{json.dumps(r["trigger"],ensure_ascii=False)}`\n\n```python\n{r["script"]}\n```\n'
    (folder/'02_50条参考规则.md').write_text(library,encoding='utf-8')


def evaluate_one(task, provider, retriever, worlds, folder):
    """中文：只提供题目、家庭和检索参考，先记录首次表现，静态失败至多修正两次。"""
    identifier=task['id'];path=folder/'answers'/(identifier+'.json')
    if path.exists():return json.loads(path.read_text(encoding='utf-8'))
    world=worlds[task['world_id']]
    examples,retrieval=retriever.search(task['question'])
    compact=[{'description':x['description'],'trigger':x['rule']['trigger'],'script':compress_code(x['rule']['script'])} for x in examples]
    user='用户需求：'+task['question']+'\n当前测试家庭：'+json.dumps(world,ensure_ascii=False)+'\n检索的参考（来自另一个家庭，请适配实体）：'+json.dumps(compact,ensure_ascii=False,separators=(',',':'))
    system=SYSTEM+'\n只根据用户需求执行。参考来自另一个家庭，参考实体ID、阈值和时间不能直接照搬；请适配当前家庭。禁止使用+=或-=。notify.demo的message可自由撰写非空中文，评测不要求固定措辞。'
    result={'id':identifier,'family':task['family'],'pattern':task['pattern'],'query':task['question'],
            'retrieval':retrieval,'prompt':{'system':system,'user':user},'attempts':[],
            'first_passed':False,'passed':False,'semantic_feedback_used':False}
    previous=None;feedback=None;started=time.perf_counter()
    for index in range(3):
        record={'attempt':index+1}
        try:
            value,meta=provider.generate(system,user,feedback=feedback,previous=previous)
            record.update(candidate=value,model=meta)
            record['validation']=validate_rule(value,world)
        except Exception as exc:
            record['error']=type(exc).__name__+': '+str(exc)
            feedback=record['error'];previous=record.get('candidate',{'invalid_response':True})
            result['attempts'].append(record)
            continue
        record['behavior']=grade(value,task['contract'],world)
        result['attempts'].append(record)
        result['passed']=record['behavior']['passed'];result['rule']=value
        result['first_passed']=index==0 and result['passed']
        # 中文：行为失败直接计错，不把隐藏场景或正确动作反馈给待测模型。
        break
    result['seconds']=round(time.perf_counter()-started,4)
    save(path,result,'待测DeepSeek的独立解题记录。首次正确率与静态纠错后正确率分别统计；行为失败不反馈隐藏答案。')
    return result


def report(folder,results):
    """中文：按全部50题统计正确率、分族结果、耗时和失败；不把重试或场景数当题数。"""
    grouped=defaultdict(list)
    for row in results:grouped[row['family']].append(row)
    total=len(results);passed=sum(x['passed'] for x in results);first=sum(x['first_passed'] for x in results)
    summary={'time':stamp(),'model':'deepseek-flash','thinking':'disabled','questions':total,
             'first_passed':first,'first_accuracy':first/total,'after_static_repair_passed':passed,
             'after_static_repair_accuracy':passed/total,'semantic_repair':False,
             'per_family':{key:{'total':len(values),'first_passed':sum(x['first_passed'] for x in values),'passed':sum(x['passed'] for x in values)} for key,values in grouped.items()},
             'failed_ids':[x['id'] for x in results if not x['passed']],
             'latency_seconds':{'median':statistics.median(x['seconds'] for x in results),'max':max(x['seconds'] for x in results)},
             'total_model_calls':sum(len(x['attempts']) for x in results),
             'total_usage':{key:sum(a.get('model',{}).get('usage',{}).get(key,0) for x in results for a in x['attempts']) for key in ['prompt_tokens','completion_tokens','total_tokens']},
             'scope':'50题全部计入；与参考同模型合成、同任务族的受控模拟先导实验，不能外推真实家庭泛化或端侧准确率。'}
    save(folder/'evaluation_summary.json',summary,'50题真实模型执行评测汇总；参考规则自身正确不计入此准确率。')
    text=f'# 03：50题真实模型评测结果\n\n最后修改：{stamp()}（Asia/Shanghai）\n\n模型deepseek-flash，thinking关闭。参考库50条，测试问题50道；两阶段均实际调用API。\n\n首次生成通过{first}/{total}（{first/total:.1%}）；只允许静态/接口纠错后通过{passed}/{total}（{passed/total:.1%}）。不向待测模型反馈行为判据。\n\n|任务族|题数|首次通过|静态纠错后通过|\n|---|---:|---:|---:|\n'
    for name,v in summary['per_family'].items():text+=f'|{name}|{v["total"]}|{v["first_passed"]}|{v["passed"]}|\n'
    text+='\n## 失败与具体原因\n\n'
    for row in results:
        if row['passed']:continue
        last=row['attempts'][-1];failure=next((x for x in last.get('behavior',{}).get('scenarios',[]) if not x['passed']),None)
        text+=f'### {row["id"]}：{row["family"]}\n\n问题：{row["query"]}\n\n首个失败：`{json.dumps(failure or last.get("error"),ensure_ascii=False)}`\n\n完整记录：[本题回答](answers/{row["id"]}.中文.md)。\n\n'
    text+='\n## 判定与局限\n\n每题在独立状态机按预先冻结规格构造的多个场景中执行，逐步检查全体状态与带时刻的服务调用；同刻独立动作不强求顺序，通知只要求有效提醒。数据由同一模型生成，且参考与题目属于同一组任务族；实体与参数分离不等于独立真实用户分布。全部运行于模拟器，未将50条安装到真实HA，也没有测试手机或Jetson。\n\n构建完整数据见[问题](01_50个问题.md)、[共享参考库](02_50条参考规则.md)和[冻结清单](manifest.中文.md)。\n'
    (folder/'03_评测结果.md').write_text(text,encoding='utf-8')
    print(json.dumps(summary,ensure_ascii=True),flush=True)
    return summary


def main():
    """中文：完整构建必须先完成并冻结，然后才能进入API解题评测；可在原目录恢复。"""
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',required=True);parser.add_argument('--stage',choices=['build','evaluate','all'],default='all')
    parser.add_argument('--workers',type=int,default=4)
    args=parser.parse_args();folder=Path(args.output);folder.mkdir(parents=True,exist_ok=True)
    if not 1<=args.workers<=6:raise ValueError('并发数需在1到6之间')
    provider=ModelProvider()
    if provider.model!='deepseek-flash':raise ValueError('此实验固定使用deepseek-flash')
    if args.stage in ['build','all']:build_dataset(provider,folder,args.workers)
    if args.stage in ['evaluate','all']:
        verify_frozen(folder)
        references=json.loads((folder/'reference_library.json').read_text(encoding='utf-8'))
        tasks=json.loads((folder/'questions.json').read_text(encoding='utf-8'))
        worlds=json.loads((folder/'worlds.json').read_text(encoding='utf-8'))
        retriever=Retriever(references,n_clusters=5)
        results=pool_jobs([(task,provider,retriever,worlds,folder) for task in tasks],evaluate_one,args.workers)
        verify_frozen(folder);report(folder,results)


if __name__=='__main__':
    # 中文：输出只含进度和统计，API密钥始终由本机.env在进程内读取。
    main()
