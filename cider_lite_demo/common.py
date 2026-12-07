"""中文：统一CIDER简版复现的路径、证据保存、真实API调用和凭据读取。"""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import hashlib
import json
import os
import re
import time
import requests

ROOT=Path(__file__).resolve().parent
PROJECT=ROOT.parent
DATA=ROOT/'data'
PORT=18114
MODEL=Path('D:/D_program/models/Qwen3-4B-GGUF/Qwen3-4B-Q4_K_M.gguf')
SERVER=Path('D:/D_program/llama.cpp/vulkan-b10991/llama-server.exe')
STYLE='Do not repeat conclusions. No emoji or status reports. Return only the requested JSON. 不重复结论，不输出汇报、寒暄或emoji。'


def stamp():
    """中文：所有证据与说明统一使用上海时区。"""
    return datetime.now(ZoneInfo('Asia/Shanghai')).strftime('%Y-%m-%d %H:%M')


def load(path):
    """中文：只读UTF8 JSON，评分材料不会自动改写。"""
    return json.loads(Path(path).read_text('utf-8'))


def save(path,value,description):
    """中文：每份JSON同时生成同名中文说明，短内容完整展示。"""
    p=Path(path);p.parent.mkdir(parents=True,exist_ok=True)
    body=json.dumps(value,ensure_ascii=False,indent=2,default=str)
    p.write_text(body,encoding='utf-8')
    detail='\n\n```json\n'+body+'\n```\n' if len(body)<7000 else '\n\n数据较长，完整原始内容见同名JSON；说明不重复展开全部输入输出。\n'
    p.with_suffix('.中文.md').write_text('最后修改：'+stamp()+'（Asia/Shanghai）\n\n'+description+detail,encoding='utf-8')


def digest(path):
    """中文：分块计算源代码、冻结材料和模型文件的SHA-256。"""
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()


def settings():
    """中文：仅在内存读取既有DeepSeek凭据，不将其写入日志。"""
    d={}
    for p in [PROJECT/'homegenii_lite_demo/.env',PROJECT/'ha_mcp_server/.env']:
        if p.exists():
            for line in p.read_text('utf-8-sig').splitlines():
                m=re.match(r'(DEEPSEEK_[A-Z_]+)\s*=\s*(.*)',line)
                if m:d[m[1]]=m[2].strip().strip('"').strip("'")
            break
    for k in ['DEEPSEEK_API_KEY','DEEPSEEK_BASE_URL','DEEPSEEK_MODEL']:
        if os.getenv(k):d[k]=os.environ[k]
    if not d.get('DEEPSEEK_API_KEY'):raise ValueError('缺少现有DeepSeek配置')
    return d


def parse_json(text):
    """中文：允许围栏包裹，但拒绝JSON之外的非空解释和多个答案。"""
    s=text.strip()
    if s.startswith('```'):
        s=re.sub(r'^```(?:json)?\s*','',s);s=re.sub(r'\s*```$','',s)
    return json.loads(s)


def chat(folder,label,system,user,cloud=False,max_tokens=1400,schema=None):
    """中文：保存每一次真实请求响应；只重试网络故障，不把评分预期反馈给模型。"""
    if cloud:
        cfg=settings();base=cfg.get('DEEPSEEK_BASE_URL','https://api.deepseek.com').rstrip('/')
        url=base+('/chat/completions' if base.endswith('/v1') else '/v1/chat/completions')
        model=cfg.get('DEEPSEEK_MODEL','deepseek-flash');headers={'Authorization':'Bearer '+cfg['DEEPSEEK_API_KEY']}
    else:
        url=f'http://127.0.0.1:{PORT}/v1/chat/completions';model='cider-qwen3-4b-q4_k_m';headers={}
    body={'model':model,'messages':[{'role':'system','content':STYLE+'\n'+system},{'role':'user','content':json.dumps(user,ensure_ascii=False)}],
          'temperature':0,'max_tokens':max_tokens,'stream':False}
    body.update({'thinking':{'type':'disabled'}} if cloud else {'chat_template_kwargs':{'enable_thinking':False},'seed':42})
    if schema is not None and not cloud:
        # 中文：统一约束JSON结构与公开接口枚举，不包含题目答案、隐藏类别或预期参数。
        body['response_format']={'type':'json_object','schema':schema}
    folder=Path(folder);path=folder/'raw_calls'/(label+'.json')
    if path.exists():raise FileExistsError('已有模型调用，禁止覆盖：'+str(path))
    start=time.perf_counter();record={'time':stamp(),'provider':'deepseek' if cloud else 'local_qwen4b','request':body}
    for retry in range(2):
        try:
            r=requests.post(url,json=body,headers=headers,timeout=(15,240));record['http_status']=r.status_code
            r.raise_for_status();payload=r.json();record.update(response=payload,seconds=round(time.perf_counter()-start,4),transport_retry=retry)
            save(path,record,'真实模型调用；离线DeepSeek与在线本地Qwen分开记录，不含认证头或凭据。')
            return parse_json(payload['choices'][0]['message']['content'])
        except (requests.RequestException,) as exc:
            record['error_type']=type(exc).__name__
            save(path.with_name(path.stem+f'_transport{retry}.json'),record,'HTTP或网络故障，和有效模型输出分开，不包含认证信息。')
    raise RuntimeError('模型网络请求连续失败')
