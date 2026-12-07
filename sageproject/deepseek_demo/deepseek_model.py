"""中文：把现有DeepSeek API适配到原版LangChain聊天模型接口，保留所有真实请求响应。"""
import os
import time
import json
from pathlib import Path
from typing import Any, Optional, List
import requests
from pydantic import PrivateAttr
from langchain.chat_models.base import BaseChatModel
from langchain.schema import AIMessage, ChatGeneration, ChatResult
from common import settings, save, stamp

CALL_COUNTS = {}


class DeepSeekChat(BaseChatModel):
    """中文：主Agent、嵌套工具和评审模型都通过同一个真实API适配器。"""
    model_name: str = 'deepseek-configured'
    max_tokens: int = 1800
    temperature: float = 0.0
    _settings: dict = PrivateAttr(default_factory=settings)

    @property
    def _llm_type(self):
        """中文：回调仅记录后端类型，不序列化凭据。"""
        return 'sage-deepseek-adapter'

    @property
    def _identifying_params(self):
        """中文：日志参数只包含公开模型配置。"""
        return {'model_name':self._settings.get('DEEPSEEK_MODEL','deepseek-flash'),'temperature':self.temperature}

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        """中文：尊重原版ReAct的stop边界，只对网络故障重试，不替模型纠正任务答案。"""
        roles = {'human':'user','ai':'assistant','system':'system','chat':'user'}
        formatted = [{'role':roles[m.type],'content':m.content} for m in messages]
        rule = ('Do not repeat the same conclusion. No emoji or repeated status summaries. '
                'Follow the output format specified in this request.\n')
        clarification = ('Output Thought, Action and Action Input only while further tool work is needed. '
                         'When the requested task is complete, output Thought and Final Answer only, without an Action. '
                         'Do not call a tool again merely to repeat an already completed operation.')
        for item in formatted:
            # 中文：原提示的“始终Action”与Final Answer冲突，统一澄清终止协议，不提供正确动作或答案。
            for sentence in ['You must always output a thought, action, and action input.',
                             'Your must always output a thought, action, and action input.']:
                item['content'] = item['content'].replace(sentence,clarification)
        formatted[0]['content'] = rule + formatted[0]['content']
        request = {'model':self._settings.get('DEEPSEEK_MODEL','deepseek-flash'),'messages':formatted,
                   'temperature':0,'max_tokens':self.max_tokens,'stream':False,'thinking':{'type':'disabled'}}
        if stop:
            request['stop'] = stop
        base = self._settings.get('DEEPSEEK_BASE_URL','https://api.deepseek.com').rstrip('/')
        url = base+('/chat/completions' if base.endswith('/v1') else '/v1/chat/completions')
        output = Path(os.environ['SAGE_OUTPUT'])/'raw_calls'
        output.mkdir(parents=True,exist_ok=True)
        case = os.getenv('SAGE_CASE','preflight')
        CALL_COUNTS[case] = CALL_COUNTS.get(case,0)+1
        if CALL_COUNTS[case] > 40:
            raise RuntimeError('达到预先固定的每题40次模型调用上限，终止本题循环')
        call_id = f'{len(list(output.glob("call_*.json")))+1:05}'
        record = {'time':stamp(),'case':case,'request':request}
        started = time.perf_counter()
        for retry in range(2):
            try:
                response = requests.post(url,json=request,headers={'Authorization':'Bearer '+self._settings['DEEPSEEK_API_KEY']},timeout=(15,180))
                record['http_status'] = response.status_code
                if not response.ok:
                    raise RuntimeError('模型HTTP '+str(response.status_code))
                payload = response.json()
                record.update(response=payload,seconds=round(time.perf_counter()-started,4),transport_retry=retry)
                save(output/('call_'+call_id+'.json'),record,'真实DeepSeek模型调用，不含Authorization或凭据。case标识上层测试，所有主Agent与子Agent均经此入口。')
                choice = payload['choices'][0]
                text = choice['message'].get('content') or ''
                return ChatResult(generations=[ChatGeneration(message=AIMessage(content=text))],llm_output={'token_usage':payload.get('usage',{}),'model_name':payload.get('model')})
            except (requests.RequestException, RuntimeError) as exc:
                record.update(error=type(exc).__name__+': '+str(exc),seconds=round(time.perf_counter()-started,4))
                save(output/('call_'+call_id+f'_transport{retry}.json'),record,'网络或HTTP故障，不冒充有效模型作答。')
        raise RuntimeError('DeepSeek请求失败，详情见无凭据的调用记录')
