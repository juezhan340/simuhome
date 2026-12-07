"""中文：调用DeepSeek生成新50条参考和100道较简单任务，审阅并冻结三组共用提示。"""

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from copy import deepcopy
import json
from pathlib import Path
import re

from benchmark_easy100 import FAMILIES, LABELS, make_spec, requirements, make_cases, grade_easy, preflight, verify_dataset
from core import SYSTEM, Retriever, compress_code, validate_rule, stamp
from experiment_suite import RecordedProvider
from run_benchmark50 import save, digest


def build_record(kind, number, provider, folder):
    """中文：参考经执行验收，问题经另一次API语义审阅；构建对话不进入待测请求。"""
    reference=kind=='reference';count=5 if reference else 10
    family=FAMILIES[(number-1)//count];index=(number-1)%count
    identifier=('R' if reference else 'Q')+f'{number:03}'
    path=folder/'construction'/kind/(identifier+'.json')
    if path.exists():
        record=json.loads(path.read_text(encoding='utf-8'))
        if record['accepted']:return record
        save(folder/'construction'/'history'/(kind+'_'+identifier+'_'+str(len(record['attempts']))+'.json'),record,'上次构建失败记录保留。')
    spec,world=make_spec(family,index,reference);requirement=requirements(spec,world);cases=make_cases(spec,world)
    record={'id':identifier,'family':family,'family_label':LABELS[FAMILIES.index(family)],'variant':index,
        'contract':spec,'world_id':'refeasy' if reference else f'easy{index+1}','world':world,
        'requirements':requirement,'test_scenarios':cases,'accepted':False,'attempts':[]}
    if reference:
        system=SYSTEM+'\n你在编写较简单参考规则。严格按要求，不加通知，不使用+=或-=；不定义函数。每段脚本至少一行中文注释。'
        user='根据完整要求独立编写规则，只返回name/trigger/script/intent/plan。\n完整要求：'+requirement+'\n当前参考家庭：'+json.dumps(world,ensure_ascii=False)
    else:
        system='你编写智能家居任务，只返回JSON对象。不重复：每个信息只出现一次，不汇报步骤，不用emoji。返回question和requirements_echo两个字符串。question用自然中文准确完整表达输入要求，不增删约束，不写代码或标准答案；保留实体ID、阈值、时间、模式值和标签。requirements_echo原样复制输入要求。不要写成抽象模块说明。'
        user='写一条独立可理解的家庭用户需求指令。\n完整要求：'+requirement
    record['prompt']={'system':system,'user':user};previous=feedback=None
    for attempt in range(1,7):
        entry={'attempt':attempt}
        try:
            provider.bind_task(f'build_{identifier}_a{attempt}')
            value,meta=provider.generate(system,user,feedback=feedback,previous=previous)
            entry.update(response=value,model=meta)
            if reference:
                entry['validation']=validate_rule(value,world);entry['behavior']=grade_easy(value,cases,world)
                if not entry['behavior']['passed']:raise ValueError('参考行为不符：'+json.dumps([x for x in entry['behavior']['scenarios'] if not x['passed']][:2],ensure_ascii=False))
                if '#' not in value['script']:raise ValueError('脚本需要中文注释')
                record.update(rule=value,description=value['intent'],pattern=family,taxonomy='easy_moderate')
            else:
                if set(value)!={'question','requirements_echo'} or value['requirements_echo']!=requirement:raise ValueError('输出字段或要求回显不一致')
                question=value['question']
                if not isinstance(question,str) or len(question)<35:raise ValueError('题面太短')
                for eid in re.findall(r'(?:sensor|binary_sensor|switch|light|input_select)\.[A-Za-z0-9_]+',requirement):
                    if eid not in question:raise ValueError('题面遗漏实体：'+eid)
                provider.bind_task(f'review_{identifier}_a{attempt}')
                audit,audit_meta=provider.generate('你审核任务语义，只返回JSON对象。不重复，不汇报过程。逐项核对用户需求指令是否等价于原始要求：触发、条件、阈值、动作目标、次数、边界、初始状态及无关设备。返回approved布尔值、issues字符串列表。禁止因为文风不同而拒绝。',
                    '原始要求：'+requirement+'\n待审核用户需求指令：'+question)
                entry['semantic_review']={'response':audit,'model':audit_meta}
                if audit.get('approved') is not True or audit.get('issues'):raise ValueError('题面语义审阅未通过：'+json.dumps(audit,ensure_ascii=False))
                record.update(question=question,pattern=family,taxonomy='easy_moderate')
            record['accepted']=True;record['attempts'].append(entry);break
        except Exception as exc:
            feedback=type(exc).__name__+': '+str(exc);previous=entry.get('response',{'invalid_response':True})
            entry['error']=feedback;record['attempts'].append(entry)
        finally:save(path,record,'新版本构建记录：参考实际由DeepSeek写代码并经独立预期验收；问题由DeepSeek改写并另请求语义审核。')
    print(json.dumps({'kind':kind,'id':identifier,'accepted':record['accepted'],'attempts':len(record['attempts'])},ensure_ascii=True),flush=True)
    return record


def freeze(folder, records):
    """中文：150项全部通过后建立共享检索库、冻结100份提示，并输出可阅读的问题与预期。"""
    references=[{k:x[k] for k in ['id','family','pattern','taxonomy','description','rule','contract','world_id']} for x in records if x['id'].startswith('R')]
    tasks=[{k:x[k] for k in ['id','family','family_label','pattern','taxonomy','question','contract','world_id','requirements','test_scenarios']} for x in records if x['id'].startswith('Q')]
    references.sort(key=lambda x:x['id']);tasks.sort(key=lambda x:x['id']);worlds={x['world_id']:x['world'] for x in records}
    assert len(references)==50 and len(tasks)==100
    save(folder/'reference_library.json',references,'新共享参考库50条，DeepSeek独立生成且每条通过本任务全部隐藏场景。仅description、trigger和AST处理后的script进入模型提示。')
    save(folder/'questions.json',tasks,'新100题，包含用户需求指令、冻结规格、测试输入、各时刻预期设备状态与动作。生成模型只收到用户需求指令。')
    save(folder/'worlds.json',worlds,'参考家庭refeasy与测试家庭easy1至easy10，每个16个实体。')
    retriever=Retriever(references,n_clusters=5);prompts={};retrievals={}
    system=SYSTEM+'\n只根据用户需求执行。参考来自另一个家庭，参考实体ID、阈值和时间不能直接照搬；请适配当前家庭。禁止使用+=或-=。notify.demo的message可自由撰写非空中文，评测不要求固定措辞。'
    for task in tasks:
        examples,trace=retriever.search(task['question']);retrievals[task['id']]=trace
        compact=[{'description':x['description'],'trigger':x['rule']['trigger'],'script':compress_code(x['rule']['script'])} for x in examples]
        user='用户需求：'+task['question']+'\n当前测试家庭：'+json.dumps(worlds[task['world_id']],ensure_ascii=False)+'\n检索的参考（来自另一个家庭，请适配实体）：'+json.dumps(compact,ensure_ascii=False,separators=(',',':'))
        prompts[task['id']]={'system':system,'user':user}
    save(folder/'prompts.json',prompts,'100份首轮提示预先冻结，三组读取相同字符串；不含contract、测试输入或预期。')
    save(folder/'retrievals.json',retrievals,'宿主对100题的实际检索轨迹；五簇路由取两条参考，模型不自主调工具。')
    qtext=f'# 01：新100题及预期关键结果\n\n最后修改：{stamp()}（Asia/Shanghai）\n\n每类10题，先固定要求和测试场景，再调用DeepSeek改写题面并独立请求审核。以下未混入待测模型回答。\n'
    for task in tasks:
        qtext+=f'\n## {task["id"]}：{task["family_label"]}\n\n用户需求指令：{task["question"]}\n\n测试场景：'+ '、'.join(x['name'] for x in task['test_scenarios'])+'。\n\n|场景|测试时刻/秒|输入变化|截至该时刻的预期动作|\n|---|---:|---|---|\n'
        for case in task['test_scenarios']:
            first=case['steps'][0];qtext+=f'|{case["name"]}|{first["time"]}|{json.dumps(first["states"],ensure_ascii=False)}|{json.dumps(first["expected_calls"],ensure_ascii=False)}|\n'
        qtext+='\n表格摘录每场景首个检查点，完整初始状态、全部检查点和全部设备预期状态见questions.json中的同题test_scenarios。\n'
    (folder/'01_100个问题.md').write_text(qtext,encoding='utf-8')
    rtext=f'# 02：新50条共享参考规则\n\n最后修改：{stamp()}（Asia/Shanghai）\n\n独立调用DeepSeek编写，仅作为检索参考，不是测试题标准答案。\n'
    for item in references:rtext+=f'\n## {item["id"]}：{item["description"]}\n\n触发器：{json.dumps(item["rule"]["trigger"],ensure_ascii=False)}\n\n```python\n{item["rule"]["script"]}\n```\n'
    (folder/'02_50条参考规则.md').write_text(rtext,encoding='utf-8')
    manifest={'time':stamp(),'version':'easy_moderate_v2','references':50,'questions':100,
        'scenarios':sum(len(t['test_scenarios']) for t in tasks),'families':dict(zip(FAMILIES,LABELS)),
        'question_semantic_reviews':100,'reference_execution_checks':50,'construction_model':'deepseek-flash',
        'difficulty':'每题一个触发器、最多一个附加条件或一次两数平均、最多两个受控设备；无持续计时/冷却/事件配对/优先级',
        'hashes':{name:digest(folder/name) for name in ['reference_library.json','questions.json','worlds.json','prompts.json','retrievals.json']},
        'code_hashes':{name:digest(Path(__file__).parent/name) for name in ['benchmark_easy100.py','runtime.py','core.py']},
        'scope':'同一DeepSeek合成并审阅，非独立真实用户数据；保留RAG固定宿主流程，模拟后端执行，不部署HA。'}
    save(folder/'manifest.json',manifest,'新数据和判据冻结清单，三组实验前后均核对哈希。')
    verify_dataset(folder)


def main():
    """中文：先验证评分器再并发构建；可续跑已验收条目，全部成功才冻结。"""
    parser=argparse.ArgumentParser();parser.add_argument('--output',required=True);parser.add_argument('--workers',type=int,default=5)
    args=parser.parse_args();folder=Path(args.output);folder.mkdir(parents=True,exist_ok=True)
    if (folder/'manifest.json').exists():verify_dataset(folder);print('already frozen',flush=True);return
    save(folder/'scorer_preflight.json',preflight(),'150套规格的正确探针通过，450个错误变异被拒绝；探针不进入模型提示。')
    provider=RecordedProvider(folder/'construction',backend='deepseek',max_tokens=2200)
    jobs=[(kind,i) for kind,count in [('reference',50),('question',100)] for i in range(1,count+1)]
    records=[]
    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures=[executor.submit(build_record,kind,i,provider,folder) for kind,i in jobs]
        for future in as_completed(futures):records.append(future.result())
    failed=[x['id'] for x in records if not x['accepted']]
    save(folder/'construction_status.json',{'accepted':len(records)-len(failed),'expected':150,'failed':failed},'参考50条、问题100条构建完成情况，不接受部分题目进入评测。')
    if failed:raise RuntimeError('构建未完成：'+','.join(failed))
    freeze(folder,records)
    print(json.dumps({'frozen':True,'references':50,'questions':100},ensure_ascii=True),flush=True)


if __name__=='__main__':
    # 中文：配置在API客户端内部读取，进度不含密钥或请求头。
    main()
