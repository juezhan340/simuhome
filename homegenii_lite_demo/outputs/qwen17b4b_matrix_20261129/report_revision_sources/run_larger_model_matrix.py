"""中文：串行调度1.7B与4B的新旧题开关思考八组实验，保留全部数据并审计成文。"""

import argparse
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import time
from types import SimpleNamespace

from benchmark_contracts import grade
from benchmark_easy100 import grade_easy, verify_dataset
from core import stamp
from experiment_suite import run_batch, read_model_metadata
from run_benchmark50 import save, digest, verify_frozen


PROJECT=Path(__file__).resolve().parent.parent
SOURCES={'old50':PROJECT/'homegenii_lite_demo/outputs/benchmark50_20261128',
         'easy100':PROJECT/'homegenii_lite_demo/outputs/benchmark_easy100_20261129'}
MODELS=[{'tag':'qwen17b','label':'Qwen3-1.7B Q8_0','alias':'qwen3-1.7b-q8_0-local',
         'path':'D:/D_program/models/Qwen3-1.7B-GGUF/Qwen3-1.7B-Q8_0.gguf'},
        {'tag':'qwen4b','label':'Qwen3-4B Q4_K_M','alias':'qwen3-4b-q4_k_m-local',
         'path':'D:/D_program/models/Qwen3-4B-GGUF/Qwen3-4B-Q4_K_M.gguf'}]


def load(path):
    """中文：读取完整UTF8 JSON，不修改已有实验产物。"""
    return json.loads(Path(path).read_text(encoding='utf-8'))


def make_plan():
    """中文：固定两权重、两数据集、两模式，得到600个题目实例和八个独立输出组。"""
    plan=[]
    for model in MODELS:
        for dataset in ['old50','easy100']:
            for thinking in [False,True]:
                identifier=model['tag']+'_'+dataset+('_think' if thinking else '_nothink')
                plan.append({'id':identifier,'model':model,'dataset':dataset,'thinking':thinking,
                    'questions':50 if dataset=='old50' else 100,'source':str(SOURCES[dataset])})
    return plan


def preserve_incomplete(folder, root):
    """中文：续跑时保留未完成整组，先验证源目标均在本实验根目录内，再改名归档。"""
    folder=folder.resolve();root=root.resolve()
    target=root/'attempt_history'/(folder.name+'_'+str(time.time_ns()))
    if root not in folder.parents or root not in target.resolve().parents:raise ValueError('归档路径越界')
    target.parent.mkdir(parents=True,exist_ok=True)
    folder.rename(target)


def write_status(root, plan, completed, current=None, error=None):
    """中文：每组开始结束都保存状态和可阅读索引，不把部分组写成已完成。"""
    data={'time':stamp(),'groups':8,'question_instances':600,'completed_groups':len(completed),
          'current':current,'error':error,'results':completed}
    save(root/'matrix_status.json',data,'八组实际执行进度；每组目录内保存完整原始调用、回答、服务配置和结果。')
    text=f'# 01：1.7B与4B八组实验进度\n\n最后修改：{stamp()}（Asia/Shanghai）\n\n已完成{len(completed)}/8组，共600个题目实例；当前组：{current or "无"}。\n\n|组|模型|数据集|思考|首轮通过|修正后通过|并发|\n|---|---|---|---|---:|---:|---:|\n'
    by_id={x['id']:x for x in completed}
    for item in plan:
        row=by_id.get(item['id']);summary=row['summary'] if row else None
        text+=f'|[{item["id"]}]({item["id"]}/01_评测结果.md)|{item["model"]["label"]}|{item["dataset"]}|{item["thinking"]}|{summary["first_passed"] if summary else "未完成"}|{summary["passed"] if summary else "未完成"}|{summary["workers"] if summary else "未确定"}|\n'
    if error:text+='\n本次中断原因：'+error+'。已完成组可续用，未完成组归档后重跑。\n'
    (root/'01_八组结果索引.md').write_text(text,encoding='utf-8')


def audit(root, plan):
    """中文：核对600份实际首轮请求、全部可用规则回放、冻结哈希、思考开关和模型身份。"""
    verify_frozen(SOURCES['old50']);verify_dataset(SOURCES['easy100'])
    source_data={name:{'tasks':load(path/'questions.json'),'worlds':load(path/'worlds.json')} for name,path in SOURCES.items()}
    source_data['easy100']['prompts']=load(SOURCES['easy100']/'prompts.json')
    checked=[];hashes={};program_hashes=None
    for item in plan:
        folder=root/item['id'];summary=load(folder/'evaluation_summary.json');config=load(folder/'server_configuration.json')
        source_record=load(folder/'source_dataset.json')
        assert source_record['manifest_sha256']==digest(SOURCES[item['dataset']]/'manifest.json')
        if program_hashes is None:program_hashes=source_record['execution_code_hashes']
        assert program_hashes==source_record['execution_code_hashes']
        assert config['model_path'].replace('\\','/')==item['model']['path']
        assert summary['model']==item['model']['alias'] and summary['thinking']==item['thinking']
        tag=item['model']['tag'];hashes.setdefault(tag,config['model_sha256']);assert hashes[tag]==config['model_sha256']
        assert load(folder/'server_shutdown.json')['stopped']
        data=source_data[item['dataset']];rows=[];replayed=0;stages=Counter()
        for task in data['tasks']:
            answer=load(folder/'answers'/(task['id']+'.json'))
            prompt=data['prompts'][task['id']] if item['dataset']=='easy100' else load(SOURCES['old50']/'answers'/(task['id']+'.json'))['prompt']
            assert answer['prompt']==prompt
            first=load(folder/'raw_calls'/(task['id']+'_1.json'))
            assert first['request']['messages'][:2]==[{'role':'system','content':prompt['system']},{'role':'user','content':prompt['user']}]
            if answer.get('rule'):
                again=grade(answer['rule'],task['contract'],data['worlds'][task['world_id']]) if item['dataset']=='old50' else grade_easy(answer['rule'],task['test_scenarios'],data['worlds'][task['world_id']])
                assert json.loads(json.dumps(again))==answer['attempts'][-1]['behavior'];replayed+=1
                if answer['passed']:stages['passed']+=1
                elif any(x['failure'] and 'error' in x['failure'] for x in again['scenarios']):stages['runtime_error']+=1
                else:stages['behavior_mismatch']+=1
            else:stages['static_failed']+=1
            rows.append(answer)
        assert len(rows)==item['questions']==summary['questions']
        assert sum(x['passed'] for x in rows)==summary['passed']
        assert sum(x['first_passed'] for x in rows)==summary['first_passed']
        raw=[load(p) for p in (folder/'raw_calls').glob('Q*.json')];assert len(raw)==summary['formal_calls']
        thought=0;network_errors=0
        for call in raw:
            body=call['request'];assert body['model']==item['model']['alias'] and 'tools' not in body
            assert body['chat_template_kwargs']['enable_thinking']==item['thinking']
            assert body['temperature']==.6 and body['top_p']==.95 and body['top_k']==20 and body['seed']==42
            assert call['prompt_template_tokens']+body['max_tokens']+64<=8192
            if 'response' not in call or call.get('http_status')!=200:network_errors+=1;continue
            message=call['response']['choices'][0]['message'];reasoning=message.get('reasoning_content') or message.get('reasoning') or ''
            thought+=bool(reasoning.strip())
        assert thought==summary['calls_with_reasoning']
        if not item['thinking']:assert thought==0
        checked.append({'id':item['id'],'answers':len(rows),'first_prompts_match':True,'replayed_rules':replayed,
            'replays_match_saved_results':True,'actual_reasoning_calls':thought,'network_error_calls':network_errors,
            'failure_stages':{k:stages[k] for k in ['static_failed','runtime_error','behavior_mismatch','passed']}})
    missing=[str(p) for p in root.rglob('*.json') if not p.with_suffix('.中文.md').exists()]
    assert not missing
    result={'time':stamp(),'groups':8,'answers':sum(x['answers'] for x in checked),'verified':True,'frozen_inputs_unchanged':True,
            'weights_consistent_within_model':hashes,'execution_code_hashes':program_hashes,'all_local_servers_stopped':True,
            'all_json_have_chinese_companions':True,'groups_checked':checked}
    save(root/'audit.json',result,'八组终审：600份实际首轮消息与基线一致，所有通过格式检查规则的回放结果一致，思考开关及权重身份核对通过。')
    return result


def example_detail(folder):
    """中文：从Q001实际回答提取触发器及首个失败，例子不替代整批统计。"""
    row=load(folder/'answers/Q001.json');last=row['attempts'][-1]
    trigger=json.dumps(row.get('rule',{}).get('trigger',{}),ensure_ascii=False)
    behavior=last.get('behavior')
    if not behavior:return trigger,last.get('error','未通过格式检查').replace('|','／')
    if behavior['passed']:return trigger,f"{behavior['total_scenarios']}/{behavior['total_scenarios']}场景通过"
    failure=next(x for x in behavior['scenarios'] if not x['passed'])
    detail=failure['failure']
    if 'error' in detail:return trigger,(failure['name']+'：'+detail['error']).replace('|','／')
    states='；'.join(f"{eid}预期{value['expected']}、实际{value['actual']}" for eid,value in detail.get('state_mismatches',{}).items())
    actions=f"累计预期动作{len(detail.get('expected_calls',[]))}次、实际{len(detail.get('actual_calls',[]))}次"
    return trigger,f"{failure['name']}，t={detail.get('time')}：{states+'；' if states else ''}{actions}".replace('|','／')


def write_report(root, plan, completed, audit_result):
    """中文：按完整八组结果生成14文档，解释配对设置、Q001例子、证据和历史限制。"""
    summaries={x['id']:x['summary'] for x in completed};rel='../homegenii_lite_demo/outputs/'+root.name+'/'
    text=f'# 14：Qwen3-1.7B与4B的新旧题开关思考八组评测\n\n最后修改：{stamp()}（Asia/Shanghai）\n\n**八组已全部完成，共600个题目实例。** 旧版每组50题，新版每组100题；沿用已冻结的题目、共享参考和提示，不重新出题。1.7B与4B分别关闭、开启思考，所有失败和截断均保留计分。\n\n## 1. 八组结果\n\n|模型|数据集|思考|实际并发|首次整题通过|格式修正后通过|正式调用|整批耗时/秒|\n|---|---|---|---:|---:|---:|---:|---:|\n'
    for item in plan:
        s=summaries[item['id']];link=rel+item['id']+'/01_评测结果.md'
        text+=f'|{item["model"]["label"]}|旧50题' if item['dataset']=='old50' else f'|{item["model"]["label"]}|新100题'
        text+=f'|{"开" if item["thinking"] else "关"}|{s["workers"]}|{s["first_passed"]}/{s["questions"]}|[{s["passed"]}/{s["questions"]}]({link})|{s["formal_calls"]}|{s["wall_seconds"]:.2f}|\n'
    text+='\n首次通过与格式修正后通过分别统计。最多生成三轮，只回传格式、实体、语法等检查错误；运行错误或隐藏场景行为不符直接计错。任一场景失败即整题失败。整批耗时不含模型加载和smoke，包含本机排队、生成及逐题落盘，不能直接当作单路模型速度。\n\n## 2. 模型、资源和开关怎样保持对应\n\n'
    for model in MODELS:
        config=load(root/(model['tag']+'_old50_nothink')/'server_configuration.json');meta=config['model_metadata']
        text+=f'**{model["label"]}**：权重{model["path"]}，{config["model_bytes"]}字节，SHA-256为`{config["model_sha256"]}`。GGUF内部名称为{meta.get("general.name")}，架构为{meta.get("general.architecture")}。\n\n'
    text+='4B元数据带有finetune=Instruct-awq；本轮按这份本地文件的实际身份报告，未认定它与官方原始精度权重完全等价。不同模型还使用不同量化，分数差异不能只归于参数规模。\n\n本轮共同设置：llama.cpp b10991、Vulkan1、RTX 5060 Laptop GPU 8GB；FP16 K/V缓存、每槽8192上下文、关闭context shift。temperature=0.6、top_p=0.95、top_k=20、min_p=0、seed=42；最大输出5500 token，按真实模板长度动态缩减并保留64 token余量。开启组设enable_thinking=true、思考预算3072 token；关闭组设false、预算0。输出上限包含思考和最终回答。\n\n宿主先按实际GGUF层数、KV头数及头维度估算显存，预留768MiB计算缓冲和256MiB余量，再选择五、三、两路；不通过降低KV精度凑并发。每组的实际选择、预检跳过原因、加载前后显存都在server_configuration记录。smoke验证最小JSON和真实思考开关，不计入正式成绩。\n\n|组|非空思考调用|输出达到上限|HTTP错误|提示token|生成token|单题中位数/最长，秒|\n|---|---:|---:|---:|---:|---:|---:|\n'
    for item in plan:
        s=summaries[item['id']];text+=f'|{item["id"]}|{s["calls_with_reasoning"]}|{s["length_limited_calls"]}|{s["http_errors"]}|{s["usage"].get("prompt_tokens",0)}|{s["usage"].get("completion_tokens",0)}|{s["task_seconds_median"]:.2f}/{s["task_seconds_max"]:.2f}|\n'
    text+='\n## 3. 实际流程：相同题目，分别作答与评测\n\n```text\n旧50题或新100题的冻结输入 → 宿主检索两条参考 → AST压缩与家庭上下文 → 冻结首轮提示\n  → 指定模型按开/关模式生成规则 → 格式与接口检查，失败最多生成三轮\n  → 同一规则重置后执行各隐藏场景 → 同时刻比较预期设备状态与动作和模拟后端执行结果\n  → 保存逐题通过/失败、完整请求、思考、token、耗时和服务配置\n```\n\n这是宿主固定流程，请求没有tools字段，模型不自主驱动检索或操作设备。旧题逐题核对与原DeepSeek提示一致；新题读取同一份prompts.json。预期不读取待测脚本，也不调用另一个模型猜测执行结果。全部使用自写模拟后端，没有安装到HA或SimuHome。\n\n## 4. 用Q001看实际输出，区分新旧版本\n\n旧版Q001要求PM10新进入严格大于75、净化器off时开启；正常场景初始73、t=1变76。新版Q001要求阈值67；正常场景初始65，t=1变67不动作，t=2变68开启一次，t=3变69不重复。两版本都另有门控反例、初始已超标、重复等测试；编号相同不代表同一道题。\n\n|组|实际生成的trigger|Q001原评测结果或首个失败|\n|---|---|---|\n'
    for item in plan:
        trigger,detail=example_detail(root/item['id']);text+=f'|[{item["id"]}]({rel}{item["id"]}/answers/Q001.中文.md)|`{trigger}`|{detail}|\n'
    text+='\n表格只摘取实际trigger及结果，完整script与每次生成见同题链接。格式检查通过、intent写对用户要求，都不能代替执行比较；应核对同一测试时刻的设备状态、动作目标、次数和时刻。\n\n## 5. 失败位置和与已有0.6B结果的关系\n\n|组|最终格式检查失败|运行报错|运行后行为不符|整题通过|\n|---|---:|---:|---:|---:|\n'
    for row in audit_result['groups_checked']:
        stages=row['failure_stages'];text+=f'|{row["id"]}|{stages["static_failed"]}|{stages["runtime_error"]}|{stages["behavior_mismatch"]}|{stages["passed"]}|\n'
    text+='\n前轮0.6B：旧50题关闭思考为5/50、开启思考为11/50；新100题关闭为14/100、开启为40/100，均为格式修正后成绩。DeepSeek原旧题为47/50，新题为100/100。具体首轮与运行设置见[12文档](12_原50题Qwen开启思考复测.md)和[13文档](13_新50条参考与100题三组评测.md)。本轮1.7B、4B的开关组使用同一套采样和预算；历史0.6B旧题关闭组采用greedy和2200输出上限，不能当作严格单变量规模对照。\n\n## 6. 核验与材料保存\n\n'
    text+=f'终审核对了{audit_result["answers"]}份实际首轮消息，均与对应冻结提示一致；共{sum(x["replayed_rules"] for x in audit_result["groups_checked"])}份通过格式检查的规则重新执行，结果与保存记录一致。两模型各自四组的权重哈希一致，全部组使用同一版执行器，冻结题目和评分代码未变，每份JSON都有同名中文说明，所有本轮模型进程均已回收。\n\n'
    text+='旧50题仍保留先前已发现的生命周期漏测、持续时间检查点影响执行及oracle的缺陷。本轮为保持旧题对照而保留原判据，旧题成绩仍受这些问题限制；新100题没有持续计时、事件配对等要求，测试覆盖也只代表已定义场景。题面和参考由同一DeepSeek合成，并非独立真实用户分布。本轮为一次固定种子运行，未测试多种子、RAG消融或真实设备泛化。\n\n'
    text+=f'完整索引见[八组结果]({rel}01_八组结果索引.md)，逐题答案与原始请求均在对应组的answers、raw_calls中；[终审记录]({rel}audit.中文.md)和[实验计划]({rel}matrix_plan.中文.md)保留模型元数据、冻结输入与版本。运行入口见[八组执行器说明](../homegenii_lite_demo/run_larger_model_matrix.中文.md)。\n'
    destination=PROJECT/'deploy/14_1.7B与4B新旧题开关思考八组评测.md'
    destination.write_text(text,encoding='utf-8')


def main():
    """中文：串行运行避免两权重抢显存；已完成组不重跑，失败数据归档，八组结束再审计出报告。"""
    parser=argparse.ArgumentParser();parser.add_argument('--output',required=True);parser.add_argument('--workers',type=int,default=5)
    args=parser.parse_args();root=Path(args.output).resolve();root.mkdir(parents=True,exist_ok=True);plan=make_plan()
    if not (root/'matrix_plan.json').exists():
        save(root/'matrix_plan.json',{'time':stamp(),'plan':plan,'models':[dict(m,metadata=read_model_metadata(m['path']),sha256=digest(m['path'])) for m in MODELS],
            'source_manifest_hashes':{k:digest(p/'manifest.json') for k,p in SOURCES.items()},
            'requested_workers':args.workers,'seed':42,'thinking_budget':3072,'max_output_tokens':5500},'预先固定的八组实验，不新出题、不改变参考、提示或评分。')
    completed=[]
    for item in plan:
        folder=root/item['id'];write_status(root,plan,completed,item['id'])
        if (folder/'evaluation_summary.json').exists() and (folder/'server_shutdown.json').exists() and load(folder/'server_shutdown.json')['stopped']:
            summary=load(folder/'evaluation_summary.json')
        else:
            if folder.exists():preserve_incomplete(folder,root)
            settings=SimpleNamespace(source=item['source'],output=str(folder),dataset=item['dataset'],backend='local',
                thinking=item['thinking'],workers=args.workers,port=18087,model=item['model']['path'],model_alias=item['model']['alias'])
            try:summary=run_batch(settings)
            except Exception as exc:
                write_status(root,plan,completed,item['id'],type(exc).__name__+': '+str(exc));raise
        completed.append({'id':item['id'],'summary':summary});write_status(root,plan,completed)
        print(json.dumps({'matrix_completed':len(completed),'groups':8,'id':item['id'],'passed':summary['passed'],'questions':summary['questions']},ensure_ascii=True),flush=True)
    result=audit(root,plan);write_report(root,plan,completed,result)
    save(root/'matrix_complete.json',{'time':stamp(),'groups':8,'answers':600,'audit_passed':True,
        'report':str(PROJECT/'deploy/14_1.7B与4B新旧题开关思考八组评测.md')},'八组全部完成且终审通过；主报告已生成。')


if __name__=='__main__':
    # 中文：实验可在同一根目录续跑；旧成果不覆盖，所有评分输入只读。
    main()
