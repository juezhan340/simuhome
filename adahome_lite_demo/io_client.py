"""中文：提供带中文说明的证据保存、原始API记录和不泄露凭据的模型调用。"""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import hashlib
import json
import re
import sys
import time
import requests

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parent
sys.path.insert(0, str(PROJECT / 'homegenii_lite_demo'))
from model_client import load_settings

NO_REPEAT = '不重复：同一个结论只说一次。不向用户反复汇报步骤，不输出emoji或无关总结。'


def stamp():
    """中文：统一用上海时区记录文档与实验时间。"""
    return datetime.now(ZoneInfo('Asia/Shanghai')).strftime('%Y-%m-%d %H:%M')


def load(path):
    """中文：读取UTF-8实验数据。"""
    return json.loads(Path(path).read_text(encoding='utf-8'))


def digest(path):
    """中文：对文件分块计算哈希，避免加载整个模型权重。"""
    h = hashlib.sha256()
    with Path(path).open('rb') as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def save(path, value, explanation):
    """中文：同时保存完整JSON与同名中文说明；小数据在说明中完整展示。"""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    body = json.dumps(value, ensure_ascii=False, indent=2)
    path.write_text(body, encoding='utf-8')
    readable = '\n\n```json\n' + body + '\n```\n' if len(body) < 6000 else '\n\n完整字段和长文本保存在同名JSON；此处不重复展开整批原始轨迹。\n'
    path.with_suffix('.中文.md').write_text(f'# {path.stem}：数据说明\n\n最后修改：{stamp()}（Asia/Shanghai）\n\n{explanation}\n\n[完整JSON]({path.name})'+readable, encoding='utf-8')


def parse_json(content):
    """中文：只清理Markdown外壳后解析JSON，不猜测或补写动作。"""
    text = re.sub(r'^```(?:json)?\s*|\s*```$', '', content.strip())
    return json.loads(text)


class Client:
    """中文：本地Qwen和DeepSeek共用证据结构，按固定调用标签支持精确续跑。"""

    def __init__(self, output, backend, base=None):
        """中文：密钥只在内存中使用，不进入原始请求证据。"""
        self.output = Path(output)
        self.backend = backend
        self.key = None
        if backend == 'deepseek':
            config = load_settings()
            self.key = config.get('DEEPSEEK_API_KEY')
            if not self.key:
                raise ValueError('缺少本地DeepSeek凭据')
            self.model = config.get('DEEPSEEK_MODEL', 'deepseek-flash')
            base = config.get('DEEPSEEK_BASE_URL', 'https://api.deepseek.com').rstrip('/')
        else:
            self.model = 'adahome-qwen3-1.7b-q8_0'
        self.url = base.rstrip('/') + ('/chat/completions' if base.rstrip('/').endswith('/v1') else '/v1/chat/completions')

    def call(self, label, system, user, json_mode=True, limit=900, previous=None, feedback=None):
        """中文：保存真实请求与完整响应；仅对HTTP故障重试，解析与行为错误交上层处理。"""
        messages = [{'role': 'system', 'content': NO_REPEAT + '\n' + system}, {'role': 'user', 'content': user}]
        if previous is not None:
            messages.extend([{'role': 'assistant', 'content': previous}, {'role': 'user', 'content': '约束检查失败，请仅修正这些问题并保持原意：' + str(feedback)}])
        if json_mode and not any('json' in item['content'].lower() for item in messages):
            # 中文：兼容服务要求JSON对象模式提示必须显式出现JSON一词。
            messages[0]['content'] += '\nReturn valid JSON.'
        request = {'model': self.model, 'messages': messages, 'temperature': 0, 'max_tokens': limit, 'stream': False}
        if json_mode:
            request['response_format'] = {'type': 'json_object'}
        if self.backend == 'local':
            request.update(chat_template_kwargs={'enable_thinking': False}, seed=42, top_p=1, top_k=1)
        else:
            request['thinking'] = {'type': 'disabled'}
        path = self.output / 'raw_calls' / (label + '.json')
        if path.exists():
            record = load(path)
            if record['request'] != request:
                raise ValueError('续跑请求与已有记录不一致：' + label)
            if record.get('response'):
                return self.unpack(record, label)
        last = None
        for retry in range(2):
            start = time.perf_counter()
            record = {'backend': self.backend, 'label': label, 'request': request, 'time': stamp()}
            try:
                response = requests.post(self.url, json=request, headers={'Authorization': 'Bearer ' + self.key} if self.key else {}, timeout=(15, 180))
                record['http_status'] = response.status_code
                if not response.ok:
                    raise RuntimeError('HTTP ' + str(response.status_code))
                record['response'] = response.json()
                record['seconds'] = round(time.perf_counter() - start, 4)
                save(path, record, '真实API请求与响应；没有Authorization、密钥或隐藏标准答案反馈。耗时为实际HTTP请求墙钟时间。')
                return self.unpack(record, label)
            except requests.RequestException as exc:
                last = type(exc).__name__
            except RuntimeError as exc:
                last = str(exc)
            record.update(error=last, seconds=round(time.perf_counter() - start, 4))
            save(path.with_name(path.stem + f'_transport{retry}.json'), record, 'HTTP故障记录；网络重试不冒充一次有效模型生成。')
        raise RuntimeError('模型请求失败：' + str(last))

    def unpack(self, record, label):
        """中文：把最终文本和实际token等元信息分开返回，不把原生思考当作短草稿。"""
        choice = record['response']['choices'][0]
        msg = choice['message']
        if self.backend == 'local' and (msg.get('reasoning_content') or '').strip():
            raise ValueError('本实验关闭原生长思考，却收到了非空reasoning_content')
        return msg.get('content') or '', {'label': label, 'seconds': record['seconds'], 'usage': record['response'].get('usage', {}), 'finish_reason': choice.get('finish_reason')}
