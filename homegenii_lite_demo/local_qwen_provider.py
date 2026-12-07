"""中文：调用本地llama.cpp服务，关闭thinking，按题保存未裁剪的原始响应。"""

import json
from pathlib import Path
import re
import threading
import time

import requests

from run_benchmark50 import save


class LocalQwenProvider:
    """中文：适配原50题评测的generate接口，模型权重和推理始终在本机。"""

    def __init__(self,base_url,output):
        """中文：线程局部题号关联原始调用，锁只统计并发，不串行化推理请求。"""
        self.base=base_url.rstrip('/');self.output=Path(output)
        self.name='local_llama_cpp';self.model='qwen3-0.6b-q4_0-local'
        self.local=threading.local();self.lock=threading.Lock()
        self.active=0;self.max_active=0;self.total_calls=0

    def bind_task(self,identifier):
        """中文：每个线程开始一题时固定题号和本题调用计数，不与其他题串联对话。"""
        self.local.identifier=identifier;self.local.counter=0

    def generate(self,system,user,case=None,feedback=None,previous=None):
        """中文：保持原提示与静态反馈格式，记录完整响应后解析JSON，绝不调用云端兜底。"""
        messages=[{'role':'system','content':system},{'role':'user','content':user}]
        if previous is not None:
            messages.extend([{'role':'assistant','content':json.dumps(previous,ensure_ascii=False)},
                             {'role':'user','content':'验证失败，请修正并重新输出完整JSON：'+str(feedback)}])
        body={'model':self.model,'messages':messages,'temperature':0,'max_tokens':2200,
              'response_format':{'type':'json_object'},'chat_template_kwargs':{'enable_thinking':False},
              'top_p':1.0,'top_k':0,'min_p':0.0,'repeat_penalty':1.0,'seed':42,'stream':False}
        self.local.counter=getattr(self.local,'counter',0)+1
        identifier=getattr(self.local,'identifier','smoke');counter=self.local.counter
        with self.lock:
            self.active+=1;self.total_calls+=1;self.max_active=max(self.max_active,self.active)
            active=self.active
        started=time.perf_counter();record={'task':identifier,'attempt':counter,'request':body,'concurrency_at_start':active}
        try:
            response=requests.post(self.base+'/v1/chat/completions',json=body,timeout=(10,240))
            record['http_status']=response.status_code
            try:payload=response.json()
            except ValueError:payload={'raw_text':response.text}
            record['response']=payload
            if not response.ok:raise RuntimeError(f'本地推理HTTP {response.status_code}：'+response.text[:500])
            choice=payload['choices'][0];message=choice['message'];reasoning=message.get('reasoning_content') or message.get('reasoning') or ''
            content=message.get('content') or ''
            meta={'provider':self.name,'model':payload.get('model',self.model),
                  'seconds':round(time.perf_counter()-started,4),'usage':payload.get('usage',{}),
                  'finish_reason':choice.get('finish_reason'),'reasoning_chars':len(reasoning),
                  'thinking_tags_in_content':'<think>' in content,'raw_call':f'raw_calls/{identifier}_{counter}.json',
                  'timings':payload.get('timings',{})}
            record['metadata']=meta
            if reasoning.strip() or '<think>' in content:raise RuntimeError('检测到思考输出，停止将该回答当作非thinking结果')
            text=re.sub(r'^```(?:json)?\s*|\s*```$','',content.strip())
            value=json.loads(text)
            if not isinstance(value,dict):raise ValueError('输出必须是JSON对象')
            return value,meta
        except Exception as exc:
            record['error']=type(exc).__name__+': '+str(exc)
            raise
        finally:
            record['seconds']=round(time.perf_counter()-started,4)
            save(self.output/'raw_calls'/f'{identifier}_{counter}.json',record,'本机Qwen原始请求、未裁剪响应、finish_reason、token与耗时。没有云端回退。')
            with self.lock:self.active-=1
