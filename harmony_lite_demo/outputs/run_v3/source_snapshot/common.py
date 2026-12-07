"""中文：Harmony简版的本地模型、离线DeepSeek、时间和证据保存工具。"""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import hashlib
import json
import os
import re
import time
import requests

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parent
DATA = ROOT / 'data'
PORT = 18117
MODEL = Path('D:/D_program/models/Qwen3-1.7B-GGUF/Qwen3-1.7B-Q8_0.gguf')
SERVER = Path('D:/D_program/llama.cpp/vulkan-b10991/llama-server.exe')
STYLE = '只给请求的信息。同一结论只说一次，不汇报进度，不加emoji、寒暄或额外列表。只输出一个JSON对象。'


def stamp():
    """中文：统一使用上海时区标记文档和证据。"""
    return datetime.now(ZoneInfo('Asia/Shanghai')).strftime('%Y-%m-%d %H:%M')


def load(path):
    """中文：读取UTF8冻结数据或运行结果。"""
    return json.loads(Path(path).read_text(encoding='utf-8'))


def save(path, value, description):
    """中文：JSON与同名中文说明同时落盘，较短数据完整展示。"""
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    body = json.dumps(value, ensure_ascii=False, indent=2)
    p.write_text(body, encoding='utf-8')
    detail = '\n\n```json\n' + body + '\n```\n' if len(body) < 6500 else '\n\n完整字段及逐条内容见同名JSON；本文仅说明用途。\n'
    p.with_suffix('.中文.md').write_text('最后修改：' + stamp() + '（Asia/Shanghai）\n\n' + description + detail, encoding='utf-8')


def digest(path):
    """中文：分块哈希，避免一次读入大模型文件。"""
    h = hashlib.sha256()
    with Path(path).open('rb') as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def cloud_settings():
    """中文：复用已有配置，仅在内存读取密钥，不把认证头写到证据。"""
    cfg = {}
    for p in [PROJECT / 'homegenii_lite_demo/.env', PROJECT / 'ha_mcp_server/.env']:
        if p.exists():
            for line in p.read_text(encoding='utf-8-sig').splitlines():
                match = re.match(r'(DEEPSEEK_[A-Z_]+)\s*=\s*(.*)', line)
                if match:
                    cfg[match[1]] = match[2].strip().strip('"').strip("'")
            if cfg.get('DEEPSEEK_API_KEY'):
                break
    for name in ['DEEPSEEK_API_KEY', 'DEEPSEEK_BASE_URL', 'DEEPSEEK_MODEL']:
        if os.getenv(name):
            cfg[name] = os.environ[name]
    if not cfg.get('DEEPSEEK_API_KEY'):
        raise RuntimeError('没有找到既有DeepSeek密钥配置')
    return cfg


def parse_json(content):
    """中文：只剥除围栏，严格解析JSON；不猜补模型遗漏的字段或答案。"""
    content = content.strip()
    if content.startswith('```'):
        content = re.sub(r'^```(?:json)?\s*', '', content)
        content = re.sub(r'\s*```$', '', content)
    return json.loads(content)


def chat(folder, label, system, user, cloud=False, max_tokens=420, schema=None):
    """中文：每次调用保存原请求响应；只有网络故障可重试，测试错误不回传修正。"""
    if cloud:
        cfg = cloud_settings()
        base = cfg.get('DEEPSEEK_BASE_URL', 'https://api.deepseek.com').rstrip('/')
        url = base + ('/chat/completions' if base.endswith('/v1') else '/v1/chat/completions')
        model = cfg.get('DEEPSEEK_MODEL', 'deepseek-flash')
        headers = {'Authorization': 'Bearer ' + cfg['DEEPSEEK_API_KEY']}
    else:
        url = f'http://127.0.0.1:{PORT}/v1/chat/completions'
        model = 'harmony-qwen3-1.7b-q8_0'
        headers = {}
    request = {'model': model, 'temperature': 0, 'max_tokens': max_tokens, 'stream': False,
               'messages': [{'role': 'system', 'content': STYLE + '\n' + system},
                            {'role': 'user', 'content': json.dumps(user, ensure_ascii=False)}]}
    request.update({'thinking': {'type': 'disabled'}} if cloud else
                   {'chat_template_kwargs': {'enable_thinking': False}, 'seed': 42})
    if schema is not None and not cloud:
        # 中文：只约束公共结构与接口类型，不包含题目答案、目标实体或预期参数。
        request['response_format'] = {'type': 'json_object', 'schema': schema}
    p = Path(folder) / 'raw_calls' / (label + '.json')
    if p.exists():
        raise FileExistsError('禁止覆盖原始调用：' + str(p))
    start = time.perf_counter()
    for attempt in range(2):
        try:
            r = requests.post(url, headers=headers, json=request, timeout=(15, 180))
            r.raise_for_status()
            response = r.json()
            save(p, {'time': stamp(), 'provider': 'deepseek' if cloud else 'local_qwen17b',
                     'request': request, 'response': response, 'seconds': round(time.perf_counter() - start, 4),
                     'transport_retry': attempt}, '真实模型请求与响应；不含密钥或认证头，包含完整messages、usage及耗时。')
            return parse_json(response['choices'][0]['message']['content'])
        except requests.RequestException as exc:
            save(p.with_name(p.stem + f'_transport_{attempt}.json'),
                 {'time': stamp(), 'request': request, 'error_type': type(exc).__name__}, '网络故障记录；未进行语义纠错。')
    raise RuntimeError('两次网络请求均失败')
