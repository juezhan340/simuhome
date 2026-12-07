"""中文：用本机Qwen3-0.6B GGUF、五槽并发和关闭thinking复测冻结50题。"""

import argparse
from collections import defaultdict
import json
from pathlib import Path
import socket
import statistics
import subprocess
import time

import requests

from benchmark_extra_checks import extra_cases,check
from core import Retriever,stamp
from local_qwen_provider import LocalQwenProvider
from run_benchmark50 import save,digest,verify_frozen,pool_jobs,evaluate_one


def load_data(folder):
    """中文：仅读取已冻结参考、问题和家庭，防止本轮重新出题或改变原判据。"""
    verify_frozen(folder)
    return [json.loads((folder/name).read_text(encoding='utf-8')) for name in ['reference_library.json','questions.json','worlds.json']]


def start_server(args,output):
    """中文：只启动自己拥有的新服务，绑定本机端口，明确选择RTX GPU和五个槽位。"""
    probe=socket.socket()
    try:probe.bind(('127.0.0.1',args.port))
    except OSError as exc:raise RuntimeError('指定端口已占用，不接管或停止现有进程') from exc
    finally:probe.close()
    binary=Path(args.server);model=Path(args.model)
    if not binary.exists() or not model.exists():raise FileNotFoundError('本地服务程序或模型权重缺失')
    command=[str(binary),'-m',str(model),'--alias','qwen3-0.6b-q4_0-local','--host','127.0.0.1','--port',str(args.port),
             '--device','Vulkan1','--gpu-layers','99','--ctx-size','40960','--parallel',str(args.workers),
             '--batch-size','1024','--ubatch-size','256','--flash-attn','on','--threads','8',
             '--cont-batching','--jinja','--reasoning','off','--reasoning-budget','0',
             '--chat-template-kwargs','{"enable_thinking":false}','--no-context-shift','--slots']
    log=output/'llama_server.log';handle=log.open('w',encoding='utf-8')
    process=subprocess.Popen(command,stdout=handle,stderr=subprocess.STDOUT,
                             creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    base=f'http://127.0.0.1:{args.port}'
    try:
        deadline=time.monotonic()+120
        while time.monotonic()<deadline:
            if process.poll() is not None:raise RuntimeError('本地服务启动退出，请查看llama_server.log')
            try:
                if requests.get(base+'/health',timeout=2).ok:break
            except requests.RequestException:pass
            time.sleep(.5)
        else:raise RuntimeError('本地模型加载超时')
        record={'time':stamp(),'pid':process.pid,'command':command,'server_version':subprocess.run([str(binary),'--version'],capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=15).stdout.strip(),
                'model_path':str(model),'model_sha256':digest(model),'model_bytes':model.stat().st_size,
                'backend':'Vulkan1 NVIDIA GeForce RTX 5060 Laptop GPU','workers':args.workers,'thinking':False,
                'props':requests.get(base+'/props',timeout=10).json(),
                'slots':requests.get(base+'/slots',timeout=10).json()}
        save(output/'server_configuration.json',record,'本地模型路径、哈希、后台进程、GPU、上下文与并发槽位；thinking关闭。')
        return process,handle,base
    except Exception:
        # 中文：只回收本函数刚创建的子进程，不操作既有HA、模拟器或其他推理服务。
        process.terminate()
        try:process.wait(timeout=15)
        except subprocess.TimeoutExpired:process.kill();process.wait()
        handle.close();raise


def verify_non_thinking(provider,baseline_prompt,output):
    """中文：核对真实模板中的关闭标记、上下文长度及一个最小JSON生成，再开始50题。"""
    messages=[{'role':'system','content':baseline_prompt['system']},{'role':'user','content':baseline_prompt['user']}]
    response=requests.post(provider.base+'/apply-template',json={'messages':messages,'add_generation_prompt':True,
                           'chat_template_kwargs':{'enable_thinking':False}},timeout=15)
    response.raise_for_status();rendered=response.json()['prompt']
    tokenized=requests.post(provider.base+'/tokenize',json={'content':rendered,'add_special':False},timeout=15)
    tokenized.raise_for_status();tokens=len(tokenized.json()['tokens'])
    # 中文：Qwen3的非思考模板在assistant起点补空的think块，而非开放一个待模型续写的思考段。
    suffix=rendered.rsplit('<|im_start|>assistant',1)[-1]
    if '<think>' in suffix and '</think>' not in suffix:raise RuntimeError('模板留下开放思考段')
    if tokens+2200>8192:raise RuntimeError('最长提示和输出上限超过单槽8192上下文，停止避免截断')
    provider.bind_task('smoke')
    answer,meta=provider.generate('只输出JSON对象，不输出其他信息。','返回{"ok":true}')
    if answer.get('ok') is not True:raise RuntimeError('本地最小JSON请求未通过')
    record={'thinking_disabled':True,'template_assistant_suffix':suffix,'longest_prompt_tokens':tokens,
            'generation_limit':2200,'per_slot_context':8192,'smoke_response':answer,'smoke_model_metadata':meta}
    save(output/'non_thinking_verification.json',record,'关闭thinking的模板和真实响应验证；最小调用不计入50题正确率。')


def evaluate_local(task,provider,retriever,worlds,output,baseline):
    """中文：复用原始评测函数，逐题确认首轮提示与DeepSeek基线完全一致。"""
    provider.bind_task(task['id'])
    record=evaluate_one(task,provider,retriever,worlds,output)
    original=json.loads((baseline/'answers'/(task['id']+'.json')).read_text(encoding='utf-8'))
    if record['prompt']!=original['prompt']:raise RuntimeError('与原基线提示不一致：'+task['id'])
    record['model']='Qwen3-0.6B-Q4_0';record['prompt_matches_deepseek_baseline']=True
    save(output/'answers'/(task['id']+'.json'),record,'本地Qwen0.6B解题记录；首轮提示与原DeepSeek基线一致，原271场景判定不变。')
    return record


def write_report(results,provider,source,output,wall_seconds,tasks,worlds):
    """中文：按50题完整分母统计首轮及静态纠错，保留原模型比较和追加诊断。"""
    grouped=defaultdict(list)
    for row in results:grouped[row['family']].append(row)
    first=sum(x['first_passed'] for x in results);passed=sum(x['passed'] for x in results)
    raw=[]
    for p in (output/'raw_calls').glob('Q*.json'):raw.append(json.loads(p.read_text(encoding='utf-8')))
    baseline=json.loads((source/'evaluation_summary.json').read_text(encoding='utf-8'))
    summary={'time':stamp(),'model':'Qwen3-0.6B','quantization':'Q4_0 GGUF','thinking':False,'workers':5,
             'max_observed_http_concurrency':provider.max_active,'questions':len(results),'first_passed':first,
             'first_accuracy':first/len(results),'after_static_repair_passed':passed,'after_static_repair_accuracy':passed/len(results),
             'per_family':{f:{'total':len(rows),'first_passed':sum(x['first_passed'] for x in rows),'passed':sum(x['passed'] for x in rows)} for f,rows in grouped.items()},
             'failed_ids':[x['id'] for x in results if not x['passed']],
             'all_prompts_match_baseline':all(x['prompt_matches_deepseek_baseline'] for x in results),
             'recorded_model_calls':len(raw),'calls_with_thinking_output':sum(bool(x.get('metadata',{}).get('reasoning_chars') or x.get('metadata',{}).get('thinking_tags_in_content')) for x in raw),
             'length_limited_calls':sum(x.get('metadata',{}).get('finish_reason')=='length' for x in raw),
             'http_error_calls':sum(x.get('http_status',200)!=200 for x in raw),
             'evaluation_wall_seconds':round(wall_seconds,3),
             'per_task_seconds':{'median':statistics.median(x['seconds'] for x in results),'max':max(x['seconds'] for x in results)},
             'deepseek_baseline':{'first_passed':baseline['first_passed'],'after_static_repair_passed':baseline['after_static_repair_passed'],'questions':50},
             'scope':'同一冻结50题/参考/家庭/提示/原271场景；本机RTX5060 Vulkan五槽并发，非手机或Jetson。没有行为反馈修正。'}
    save(output/'evaluation_summary.json',summary,'Qwen0.6B关闭thinking、五路并发的原50题评测；与DeepSeek原94%按同判据比较。')
    # 中文：追加已有35项诊断及已发现的Q021第二周期，不混入原271场景主指标。
    diagnostics=[]
    lifecycle=json.loads((source/'Q021_lifecycle_audit.json').read_text(encoding='utf-8'))['additional_case']
    for task,result in zip(tasks,results):
        cases=extra_cases(task['contract'])
        if task['id']=='Q021':cases=cases+[lifecycle]
        checked=check(result['rule'],task['contract'],worlds[task['world_id']],cases) if result.get('rule') else {'passed':False,'scenarios':[]}
        diagnostics.append({'id':task['id'],'original_passed':result['passed'],'diagnostic':checked})
    save(output/'additional_diagnostics.json',diagnostics,'原分数以外的35项覆盖复核及Q021第二周期；原数据不修改，模型不再生成。')
    text=f'# 本地Qwen3-0.6B关闭thinking的50题结果\n\n最后修改：{stamp()}（Asia/Shanghai）\n\n模型为本地Q4_0 GGUF，RTX5060 Laptop GPU Vulkan后端，5槽并发；模型文件和关闭思考验证见server_configuration与non_thinking_verification。\n\n原271场景下首次{first}/50（{first/50:.1%}），仅静态修正后{passed}/50（{passed/50:.1%}）；DeepSeek原基线47/50（94%）。50个首轮提示完全一致，参考和判据不变。\n\n|任务族|题数|首次通过|静态修正后通过|\n|---|---:|---:|---:|\n'
    for f,v in summary['per_family'].items():text+=f'|{f}|{v["total"]}|{v["first_passed"]}|{v["passed"]}|\n'
    text+='\n## 逐题结果\n\n|题号|首次|静态修正后|轮数|耗时/秒|\n|---|---|---|---:|---:|\n'
    for x in results:text+=f'|[{x["id"]}](answers/{x["id"]}.中文.md)|{x["first_passed"]}|{x["passed"]}|{len(x["attempts"])}|{x["seconds"]:.2f}|\n'
    text+=f'\n生成和验收并发总耗时{wall_seconds:.2f}秒；单题包含本机服务排队，不代表单请求独占速度，也不代表手机或Jetson性能。截断调用{summary["length_limited_calls"]}次，HTTP失败{summary["http_error_calls"]}次；所有原始响应保留在raw_calls。原271场景存在已知Q021生命周期漏测，额外诊断单独保存，不修改或抬高主成绩。\n'
    (output/'01_本地Qwen评测结果.md').write_text(text,encoding='utf-8')
    print(json.dumps(summary,ensure_ascii=True),flush=True)
    return summary


def main():
    """中文：先验证本地后端和非思考模板，再五路运行，最后仅回收自己创建的进程。"""
    parser=argparse.ArgumentParser();parser.add_argument('--source',default='homegenii_lite_demo/outputs/benchmark50_20261128')
    parser.add_argument('--output',required=True);parser.add_argument('--workers',type=int,default=5)
    parser.add_argument('--model',default='D:/_cache_staging/qwen3-06b-gguf/Qwen3-0.6B-Q4_0.gguf')
    parser.add_argument('--server',default='D:/D_program/llama.cpp/vulkan-b10991/llama-server.exe')
    parser.add_argument('--port',type=int,default=18086);args=parser.parse_args()
    if args.workers!=5:raise ValueError('此轮按用户要求固定五路并发')
    source=Path(args.source);output=Path(args.output);output.mkdir(parents=True,exist_ok=False)
    references,tasks,worlds=load_data(source)
    save(output/'source_dataset.json',{'source':str(source.resolve()),'source_manifest_sha256':digest(source/'manifest.json'),'dataset_hashes':json.loads((source/'manifest.json').read_text(encoding='utf-8'))['hashes'],'source_code_hashes':json.loads((source/'manifest.json').read_text(encoding='utf-8'))['code_hashes']},'本轮只读原冻结数据，回答保存在新目录，不覆盖DeepSeek结果。')
    process=handle=None
    try:
        process,handle,base=start_server(args,output)
        provider=LocalQwenProvider(base,output)
        # 中文：以最长字符提示做上下文检查，完整50题仍逐题发送，不加入测试答案。
        prompts=[json.loads((source/'answers'/(t['id']+'.json')).read_text(encoding='utf-8'))['prompt'] for t in tasks]
        longest=max(prompts,key=lambda x:len(x['system'])+len(x['user']))
        verify_non_thinking(provider,longest,output)
        retriever=Retriever(references,n_clusters=5)
        started=time.perf_counter()
        results=pool_jobs([(t,provider,retriever,worlds,output,source) for t in tasks],evaluate_local,args.workers)
        verify_frozen(source)
        write_report(results,provider,source,output,time.perf_counter()-started,tasks,worlds)
    finally:
        if process is not None:
            # 中文：服务只由本脚本创建并持有，不终止其他现有进程。
            process.terminate()
            try:process.wait(timeout=20)
            except subprocess.TimeoutExpired:process.kill();process.wait()
            handle.close()
            save(output/'server_shutdown.json',{'owned_pid':process.pid,'exit_code':process.returncode,'stopped':process.poll() is not None},'本轮自行启动的模型服务已回收；现有HA和其他进程未操作。')


if __name__=='__main__':
    # 中文：此入口只调用127.0.0.1，不读取或使用DeepSeek API密钥。
    main()
