"""中文：核对本地适配器不隐藏思考或无效输出，保留原始证据。"""

import json
from pathlib import Path
import sys

import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from local_qwen_provider import LocalQwenProvider


class FakeResponse:
    """中文：只替代本地HTTP响应，测试不加载模型或请求云端。"""

    status_code=200
    ok=True
    text='fixture'

    def __init__(self,message):
        """中文：提供含原始内容的最小聊天响应。"""
        self.payload={'model':'qwen3-0.6b-q4_0-local','choices':[{'message':message,'finish_reason':'stop'}],'usage':{}}

    def json(self):
        """中文：返回固定响应对象供实际适配器解析。"""
        return self.payload


def test_reject_thinking_and_preserve_raw(monkeypatch,tmp_path):
    """中文：即使JSON答案有效，只要返回思考内容就不能冒充非thinking。"""
    monkeypatch.setattr('local_qwen_provider.requests.post',lambda *a,**k:FakeResponse({'content':'{"ok":true}','reasoning_content':'some reasoning'}))
    provider=LocalQwenProvider('http://127.0.0.1:18086',tmp_path);provider.bind_task('Q001')
    with pytest.raises(RuntimeError,match='思考输出'):provider.generate('system','user')
    raw=json.loads((tmp_path/'raw_calls/Q001_1.json').read_text(encoding='utf-8'))
    assert raw['response']['choices'][0]['message']['reasoning_content']=='some reasoning'
    assert raw['request']['chat_template_kwargs']=={'enable_thinking':False}


def test_invalid_json_is_preserved(monkeypatch,tmp_path):
    """中文：解析失败也必须保留原始文本，而非偷偷修改模型答案或切换云端。"""
    monkeypatch.setattr('local_qwen_provider.requests.post',lambda *a,**k:FakeResponse({'content':'broken json'}))
    provider=LocalQwenProvider('http://127.0.0.1:18086',tmp_path);provider.bind_task('Q002')
    with pytest.raises(ValueError):provider.generate('system','user')
    raw=json.loads((tmp_path/'raw_calls/Q002_1.json').read_text(encoding='utf-8'))
    assert raw['response']['choices'][0]['message']['content']=='broken json'
    assert provider.active==0
