"""中文：隔离运行旧50题思考复测及新100题三组实验，完整记录模型请求与资源。"""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from copy import deepcopy
import json
from pathlib import Path
import re
import socket
import statistics
import struct
import subprocess
import threading
import time

import requests

from core import Retriever, SYSTEM, compress_code, stamp, validate_rule
from model_client import load_settings
from run_benchmark50 import save, digest, evaluate_one, verify_frozen


class RecordedProvider:
    """中文：统一云端与本地接口，原始请求不记录Authorization，思考与最终答案分开保存。"""

    def __init__(self, output, backend='local', thinking=False, base=None, max_tokens=5500, model_alias='qwen3-0.6b-q4_0-local'):
        """中文：初始化并发计数和线程局部题号，密钥只留在进程内。"""
        self.output=Path(output);self.backend=backend;self.thinking=thinking;self.base=base
        self.local=threading.local();self.lock=threading.Lock();self.active=0;self.max_active=0
        self.max_tokens=max_tokens;self.name=backend;self.key=None
        if backend=='deepseek':
            settings=load_settings();self.key=settings.get('DEEPSEEK_API_KEY','')
            if not self.key:raise ValueError('缺少DeepSeek配置')
            self.model=settings.get('DEEPSEEK_MODEL','deepseek-flash')
            self.base=settings.get('DEEPSEEK_BASE_URL','https://api.deepseek.com').rstrip('/')
            self.url=self.base+('/chat/completions' if self.base.endswith('/v1') else '/v1/chat/completions')
        else:self.model=model_alias;self.url=base+'/v1/chat/completions'

    def bind_task(self, identifier):
        """中文：独立记录每题请求序号，禁止不同题目共享消息。"""
        self.local.identifier=identifier;self.local.counter=0

    def template_tokens(self, messages):
        """中文：按真实聊天模板计算输入长度，保证思考和最终答案不超单槽上下文。"""
        response=requests.post(self.base+'/apply-template',json={'messages':messages,'add_generation_prompt':True,
            'chat_template_kwargs':{'enable_thinking':self.thinking}},timeout=30)
        response.raise_for_status();rendered=response.json()['prompt']
        response=requests.post(self.base+'/tokenize',json={'content':rendered,'add_special':False},timeout=30)
        response.raise_for_status()
        return len(response.json()['tokens']),rendered.rsplit('<|im_start|>assistant',1)[-1]

    def generate(self, system, user, case=None, feedback=None, previous=None):
        """中文：发送真实请求并保存完整响应；解析失败也保留token和截断证据，不用模板答案补救。"""
        messages=[{'role':'system','content':system},{'role':'user','content':user}]
        if previous is not None:messages.extend([{'role':'assistant','content':json.dumps(previous,ensure_ascii=False)},
            {'role':'user','content':'验证失败，请修正并重新输出完整JSON：'+str(feedback)}])
        body={'model':self.model,'messages':messages,'max_tokens':self.max_tokens,
              'temperature':0 if self.backend=='deepseek' else .6,'response_format':{'type':'json_object'},'stream':False}
        token_count=None
        if self.backend=='deepseek':body['thinking']={'type':'disabled'}
        else:
            token_count,_=self.template_tokens(messages)
            body['max_tokens']=min(self.max_tokens,8192-token_count-64)
            if body['max_tokens']<1000:raise ValueError('提示过长，保留的输出空间不足1000token')
            body.update(chat_template_kwargs={'enable_thinking':self.thinking},top_p=.95,top_k=20,min_p=0,
                        repeat_penalty=1.0,seed=42)
        self.local.counter=getattr(self.local,'counter',0)+1
        identifier=getattr(self.local,'identifier','smoke');counter=self.local.counter
        with self.lock:self.active+=1;self.max_active=max(self.active,self.max_active);active=self.active
        started=time.perf_counter();record={'task':identifier,'attempt':counter,'request':body,
            'thinking':self.thinking,'prompt_template_tokens':token_count,'concurrency_at_start':active}
        try:
            response=requests.post(self.url,json=body,headers={'Authorization':'Bearer '+self.key} if self.key else {},timeout=(15,900))
            record['http_status']=response.status_code
            if not response.ok:raise RuntimeError('模型HTTP状态：'+str(response.status_code))
            payload=response.json();record['response']=payload
            choice=payload['choices'][0];message=choice['message'];content=message.get('content') or ''
            reasoning=message.get('reasoning_content') or message.get('reasoning') or ''
            if '<think>' in content:
                match=re.search(r'<think>(.*?)</think>',content,re.S)
                if match:reasoning=reasoning or match.group(1);content=content[match.end():]
            meta={'provider':self.backend,'model':payload.get('model',self.model),'thinking_enabled':self.thinking,
                'reasoning_chars':len(reasoning),'finish_reason':choice.get('finish_reason'),'usage':payload.get('usage',{}),
                'seconds':round(time.perf_counter()-started,4),'raw_call':f'raw_calls/{identifier}_{counter}.json',
                'timings':payload.get('timings',{}),'max_tokens_requested':body['max_tokens']}
            record['metadata']=meta
            if not self.thinking and reasoning.strip():raise ValueError('关闭思考组出现非空思考内容')
            text=re.sub(r'^```(?:json)?\s*|\s*```$','',content.strip())
            value=json.loads(text)
            if not isinstance(value,dict):raise ValueError('最终答案必须为JSON对象')
            return value,meta
        except Exception as exc:
            record['error']=type(exc).__name__+': '+str(exc);raise
        finally:
            record['seconds']=round(time.perf_counter()-started,4)
            save(self.output/'raw_calls'/f'{identifier}_{counter}.json',record,'真实模型调用：完整请求和响应，思考与最终答案分别记录；不保存凭据。')
            with self.lock:self.active-=1


def read_model_metadata(path):
    """中文：只读取GGUF头部，记录实际模型身份、聊天模板和KV结构，不加载权重张量。"""
    formats={0:'B',1:'b',2:'H',3:'h',4:'I',5:'i',6:'f',7:'?',10:'Q',11:'q',12:'d'}
    with Path(path).open('rb') as handle:
        def number(fmt):
            """中文：按GGUF小端格式读取一个标量。"""
            return struct.unpack('<'+fmt,handle.read(struct.calcsize('<'+fmt)))[0]
        def string(keep=True):
            """中文：仅保留需要的字符串，其余词表内容直接跳过。"""
            size=number('Q')
            if keep:return handle.read(size).decode('utf-8',errors='replace')
            handle.seek(size,1)
        def value(kind,keep):
            """中文：读取元数据或跳过大型词表数组，避免占用权重级内存。"""
            if kind==8:return string(keep)
            if kind==9:
                subtype=number('I');count=number('Q')
                if subtype in formats:handle.seek(struct.calcsize('<'+formats[subtype])*count,1)
                else:
                    for _ in range(count):value(subtype,False)
                return None
            result=number(formats[kind]);return result if keep else None
        if handle.read(4)!=b'GGUF':raise ValueError('模型不是GGUF文件')
        result={'gguf_version':number('I'),'tensor_count':number('Q')};count=number('Q')
        for _ in range(count):
            key=string();kind=number('I')
            keep=key.startswith('general.') or key=='tokenizer.chat_template' or key.endswith(('.block_count','.embedding_length','.attention.head_count','.attention.head_count_kv','.attention.key_length','.attention.value_length'))
            item=value(kind,keep)
            if keep:result[key]=item
    return result


def gpu_memory():
    """中文：读取独立GPU的实时显存，供槽位预算与运行记录使用。"""
    result=subprocess.run(['nvidia-smi','--query-gpu=memory.used,memory.total','--format=csv,noheader,nounits'],
        capture_output=True,text=True,timeout=15,check=True)
    used,total=map(int,result.stdout.strip().splitlines()[0].split(','))
    return {'used_MiB':used,'total_MiB':total,'free_bytes':(total-used)*1024**2}


def start_local(output, thinking, workers, port, model_path=None, model_alias='qwen3-0.6b-q4_0-local'):
    """中文：先尝试五槽，加载或显存不足才降到三槽、两槽；仅清理自己启动的服务。"""
    binary=Path('D:/D_program/llama.cpp/vulkan-b10991/llama-server.exe')
    model=Path(model_path or 'D:/_cache_staging/qwen3-06b-gguf/Qwen3-0.6B-Q4_0.gguf')
    metadata=read_model_metadata(model);memory_before=gpu_memory()
    probe=socket.socket()
    try:probe.bind(('127.0.0.1',port))
    finally:probe.close()
    failures=[]
    for count in dict.fromkeys([workers,3,2]):
        if count>workers:continue
        architecture=metadata.get('general.architecture');prefix=str(architecture)+'.'
        if architecture=='qwen3':
            heads=metadata[prefix+'attention.head_count_kv'];layers=metadata[prefix+'block_count']
            key_length=metadata.get(prefix+'attention.key_length',metadata[prefix+'embedding_length']//metadata[prefix+'attention.head_count'])
            value_length=metadata.get(prefix+'attention.value_length',key_length)
            kv_bytes=8192*count*layers*heads*(key_length+value_length)*2
            estimated_bytes=model.stat().st_size+kv_bytes+768*1024**2
            if estimated_bytes+256*1024**2>memory_before['free_bytes']:
                failures.append({'workers':count,'stage':'memory_preflight','estimated_weight_KV_compute_bytes':estimated_bytes,
                    'free_bytes':memory_before['free_bytes'],'reason':'保留768MiB计算缓冲和256MiB余量后显存预算不足，降低并发；不更改KV精度'})
                continue
        command=[str(binary),'-m',str(model),'--alias',model_alias,'--host','127.0.0.1','--port',str(port),
            '--device','Vulkan1','--gpu-layers','99','--ctx-size',str(8192*count),'--parallel',str(count),
            '--batch-size','1024','--ubatch-size','256','--flash-attn','on','--threads','8','--cont-batching','--jinja',
            '--cache-type-k','f16','--cache-type-v','f16',
            '--reasoning','on' if thinking else 'off','--reasoning-budget','3072' if thinking else '0',
            '--reasoning-format','deepseek','--chat-template-kwargs',json.dumps({'enable_thinking':thinking}),
            '--no-context-shift','--slots']
        handle=(output/f'llama_server_{count}slots.log').open('w',encoding='utf-8')
        process=subprocess.Popen(command,stdout=handle,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        base=f'http://127.0.0.1:{port}'
        try:
            deadline=time.monotonic()+120
            while time.monotonic()<deadline:
                if process.poll() is not None:raise RuntimeError('模型服务加载退出')
                try:
                    if requests.get(base+'/health',timeout=2).ok:break
                except requests.RequestException:pass
                time.sleep(.5)
            else:raise RuntimeError('模型服务加载超时')
            save(output/'server_configuration.json',{'time':stamp(),'command':command,'pid':process.pid,'workers':count,
                'thinking':thinking,'reasoning_budget':3072 if thinking else 0,'per_slot_context':8192,'max_generated_tokens':5500,
                'model_path':str(model),'model_sha256':digest(model),'model_bytes':model.stat().st_size,'fallback_history':failures,
                'model_metadata':metadata,'gpu_memory_before':memory_before,'gpu_memory_after_load':gpu_memory(),
                'server_version':subprocess.run([str(binary),'--version'],capture_output=True,text=True,timeout=15).stdout.strip(),
                'props':requests.get(base+'/props',timeout=15).json(),'slots':requests.get(base+'/slots',timeout=15).json()},
                '本轮本机服务、权重哈希、并发与上下文记录；开关思考使用同一采样参数。')
            return process,handle,base,count
        except Exception as exc:
            failures.append({'workers':count,'error':str(exc)});stop_local(process,handle)
    raise RuntimeError('五路、三路、两路均未加载：'+str(failures))


def stop_local(process, handle):
    """中文：仅回收本轮拥有的推理进程，不操作其他模型或家庭服务。"""
    process.terminate()
    try:process.wait(timeout=20)
    except subprocess.TimeoutExpired:process.kill();process.wait()
    handle.close()


def smoke_check(provider, output, prompt):
    """中文：检查真实模板开关和最小生成；思考组必须有实际非空思考。"""
    tokens,suffix=provider.template_tokens([{'role':'system','content':prompt['system']},{'role':'user','content':prompt['user']}])
    provider.bind_task('smoke')
    value,meta=provider.generate('只返回JSON对象。不重复：同一结论只出现一次，不汇报步骤。','检查输出使用JSON布尔值true，最后返回{"ok":true}。')
    if value.get('ok') is not True:raise ValueError('最小JSON接口请求失败')
    if provider.thinking and meta['reasoning_chars']==0:raise ValueError('开启思考但最小请求没有思考输出')
    save(output/'thinking_verification.json',{'thinking':provider.thinking,'longest_prompt_tokens':tokens,
        'template_assistant_suffix':suffix,'max_tokens':5500,'reasoning_budget':3072 if provider.thinking else 0,
        'smoke_response':value,'smoke_metadata':meta},'实际模板及响应的思考开关验证，smoke不计入正式成绩。')


def run_easy_one(task, provider, prompts, worlds, output):
    """中文：新100题共用冻结提示；只反馈格式与接口错误，行为失败不回传隐藏答案。"""
    from benchmark_easy100 import grade_easy
    path=output/'answers'/(task['id']+'.json')
    if path.exists():return json.loads(path.read_text(encoding='utf-8'))
    prompt=prompts[task['id']];world=worlds[task['world_id']]
    record={'id':task['id'],'family':task['family'],'query':task['question'],'prompt':prompt,'attempts':[],
            'first_passed':False,'passed':False,'semantic_feedback_used':False}
    previous=feedback=None;started=time.perf_counter()
    for index in range(3):
        attempt={'attempt':index+1}
        try:
            value,meta=provider.generate(**prompt,feedback=feedback,previous=previous)
            attempt.update(candidate=value,model=meta);attempt['validation']=validate_rule(value,world)
        except Exception as exc:
            feedback=type(exc).__name__+': '+str(exc);previous=attempt.get('candidate',{'invalid_response':True})
            attempt['error']=feedback;record['attempts'].append(attempt);continue
        attempt['behavior']=grade_easy(value,task['test_scenarios'],world)
        record['attempts'].append(attempt);record.update(rule=value,passed=attempt['behavior']['passed'],
            first_passed=index==0 and attempt['behavior']['passed']);break
    record['seconds']=round(time.perf_counter()-started,4)
    save(path,record,'新100题独立作答结果；格式修正最多三轮，隐藏预期不反馈模型。')
    return record


def run_batch(args):
    """中文：读取冻结数据，启动后端，完整评测并汇总，异常时仍清理本轮服务。"""
    source=Path(args.source);output=Path(args.output);output.mkdir(parents=True,exist_ok=True)
    if args.dataset=='old50':verify_frozen(source)
    else:
        from benchmark_easy100 import verify_dataset
        verify_dataset(source)
    tasks=json.loads((source/'questions.json').read_text(encoding='utf-8'))
    worlds=json.loads((source/'worlds.json').read_text(encoding='utf-8'))
    refs=json.loads((source/'reference_library.json').read_text(encoding='utf-8'))
    retriever=Retriever(refs,n_clusters=5)
    prompts=json.loads((source/'prompts.json').read_text(encoding='utf-8')) if args.dataset=='easy100' else {
        t['id']:json.loads((source/'answers'/(t['id']+'.json')).read_text(encoding='utf-8'))['prompt'] for t in tasks}
    process=handle=None;workers=args.workers
    try:
        if args.backend=='local':
            model_alias=getattr(args,'model_alias','qwen3-0.6b-q4_0-local')
            process,handle,base,workers=start_local(output,args.thinking,workers,args.port,getattr(args,'model',None),model_alias)
            provider=RecordedProvider(output,thinking=args.thinking,base=base,model_alias=model_alias)
            smoke_check(provider,output,max(prompts.values(),key=lambda p:len(p['system'])+len(p['user'])))
        else:provider=RecordedProvider(output,backend='deepseek')
        save(output/'source_dataset.json',{'source':str(source.resolve()),'manifest_sha256':digest(source/'manifest.json'),
            'dataset':args.dataset,'questions':len(tasks),'backend':args.backend,'thinking':args.thinking,'workers':workers,
            'execution_code_hashes':{name:digest(Path(__file__).parent/name) for name in ['experiment_suite.py','run_benchmark50.py','benchmark_easy100.py']}},'本轮输入冻结清单及执行器版本，原数据只读。')
        started=time.perf_counter();results=[]
        def execute(task):
            """中文：在线程内绑定题号后进入对应评分流程，保持原50题代码不变。"""
            provider.bind_task(task['id'])
            if args.dataset=='old50':
                record=evaluate_one(task,provider,retriever,worlds,output)
                if record['prompt']!=prompts[task['id']]:raise ValueError('旧题提示与原基线不一致')
                save(output/'answers'/(task['id']+'.json'),record,'本轮实际模型'+provider.model+'的原50题解题记录；复用原评分函数，隐藏预期不反馈模型。')
                return record
            return run_easy_one(task,provider,prompts,worlds,output)
        with ThreadPoolExecutor(max_workers=workers) as executor:
            futures={executor.submit(execute,t):t['id'] for t in tasks}
            for future in as_completed(futures):
                row=future.result();results.append(row)
                print(json.dumps({'finished':len(results),'total':len(tasks),'id':row['id'],'passed':row['passed']},ensure_ascii=True),flush=True)
                if args.backend=='local' and len(results)==1:
                    save(output/'live_parallel_slots.json',requests.get(provider.base+'/slots',timeout=15).json(),'首题结束时的服务槽位现场记录。')
        summary=write_summary(output,results,provider,time.perf_counter()-started,args.dataset,workers)
        if args.dataset=='old50':verify_frozen(source)
        else:verify_dataset(source)
        return summary
    finally:
        if process is not None:
            stop_local(process,handle)
            save(output/'server_shutdown.json',{'pid':process.pid,'stopped':process.poll() is not None,'exit_code':process.returncode},'本轮自行启动的模型服务已回收。')


def write_summary(output, results, provider, seconds, dataset, workers):
    """中文：保留所有失败与截断，以完整题数为分母，区分首次通过和仅格式修正后通过。"""
    results.sort(key=lambda x:x['id']);raw=[json.loads(p.read_text(encoding='utf-8')) for p in (output/'raw_calls').glob('Q*.json')]
    total=len(results);families=sorted(set(x['family'] for x in results));usage=Counter()
    for x in raw:usage.update({k:v for k,v in x.get('metadata',{}).get('usage',{}).items() if isinstance(v,(int,float))})
    summary={'time':stamp(),'dataset':dataset,'model':provider.model,'thinking':provider.thinking,'workers':workers,
        'questions':total,'first_passed':sum(x['first_passed'] for x in results),'passed':sum(x['passed'] for x in results),
        'accuracy':sum(x['passed'] for x in results)/total,'max_http_concurrency':provider.max_active,
        'formal_calls':len(raw),'calls_with_reasoning':sum(x.get('metadata',{}).get('reasoning_chars',0)>0 for x in raw),
        'length_limited_calls':sum(x.get('metadata',{}).get('finish_reason')=='length' for x in raw),
        'http_errors':sum(x.get('http_status',200)!=200 for x in raw),'usage':dict(usage),
        'wall_seconds':round(seconds,3),'task_seconds_median':statistics.median(x['seconds'] for x in results),
        'task_seconds_max':max(x['seconds'] for x in results),'failed_ids':[x['id'] for x in results if not x['passed']],
        'per_family':{f:{'total':sum(x['family']==f for x in results),'passed':sum(x['family']==f and x['passed'] for x in results)} for f in families},
        'scope':'旧50题保持历史评分缺陷；新100题不含持续计时/事件配对。均为模拟评测，未连接真实HA。'}
    save(output/'evaluation_summary.json',summary,'本轮完整结果；截断及失败均计分，思考采样参数与原非思考50题不同，不能归因于单一开关。')
    text=f'# 01：{dataset}评测结果\n\n最后修改：{stamp()}（Asia/Shanghai）\n\n模型{provider.model}，thinking={provider.thinking}，并发{workers}。首次通过{summary["first_passed"]}/{total}，格式修正后通过{summary["passed"]}/{total}（{summary["accuracy"]:.1%}）。\n\n正式调用{len(raw)}次，非空思考{summary["calls_with_reasoning"]}次，输出上限截断{summary["length_limited_calls"]}次，HTTP错误{summary["http_errors"]}次。整批耗时{seconds:.2f}秒，不含模型加载。\n\n|任务族|题数|通过数|\n|---|---:|---:|\n'
    for f,v in summary['per_family'].items():text+=f'|{f}|{v["total"]}|{v["passed"]}|\n'
    text+='\n|题号|首次通过|最终通过|生成轮数|耗时/秒|\n|---|---|---|---:|---:|\n'
    for x in results:text+=f'|[{x["id"]}](answers/{x["id"]}.中文.md)|{x["first_passed"]}|{x["passed"]}|{len(x["attempts"])}|{x["seconds"]:.2f}|\n'
    text+='\n原始请求与完整响应保存在raw_calls，思考smoke验证不计入准确率。旧50题结果继续受已知覆盖与虚拟计时缺陷限制；新100题为较简单的合成分布，不能外推真实家庭。\n'
    (output/'01_评测结果.md').write_text(text,encoding='utf-8')
    print(json.dumps(summary,ensure_ascii=True),flush=True)
    return summary


if __name__=='__main__':
    # 中文：命令行只选择实验模式，密钥通过既有本地配置在进程内读取。
    parser=argparse.ArgumentParser();parser.add_argument('--source',required=True);parser.add_argument('--output',required=True)
    parser.add_argument('--dataset',choices=['old50','easy100'],required=True);parser.add_argument('--backend',choices=['local','deepseek'],default='local')
    parser.add_argument('--thinking',action='store_true');parser.add_argument('--workers',type=int,default=5);parser.add_argument('--port',type=int,default=18087)
    parser.add_argument('--model',default=None);parser.add_argument('--model-alias',default='qwen3-0.6b-q4_0-local')
    run_batch(parser.parse_args())
