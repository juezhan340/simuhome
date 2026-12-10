"""中文：统一论文复现路径、数据证据、聊天模板和严格评分。"""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parent
DATA = ROOT / 'data'
OUT = ROOT / 'outputs' / 'run_v1'
BASE = Path('D:/D_program/models/Qwen3-0.6B')
PYTHON = Path('D:/D_program/venvs/minimind/Scripts/python.exe')
LLAMA = Path('D:/D_program/llama.cpp/vulkan-b10991')
CONVERTER = Path('D:/D_program/llama.cpp/src-b10991/llama.cpp-b10991/convert_hf_to_gguf.py')
SEED = 1209
SYSTEM = ('You are a home assistant. Convert the request into one JSON object with exactly '
          'service, device, assistant. service is the Home Assistant service and device is its entity ID. '
          'assistant is one short, natural English acknowledgement describing the same action. '
          'Do not repeat any information. No explanations, status reports, markdown, or emoji.')


def stamp():
    """中文：使用上海时间标记实验和文档。"""
    return datetime.now(ZoneInfo('Asia/Shanghai')).strftime('%Y-%m-%d %H:%M')


def compact(value):
    """中文：保持训练、推理与审计使用一致的JSON序列化。"""
    return json.dumps(value, ensure_ascii=False, separators=(',', ':'))


def save(path, value, explanation):
    """中文：保存机器数据，同时生成同名中文说明；短数据完整展示。"""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    body = json.dumps(value, ensure_ascii=False, indent=2, default=str)
    path.write_text(body, encoding='utf-8')
    detail = '\n\n```json\n' + body + '\n```\n' if len(body) < 5500 else '\n\n完整长数据见同名JSON。\n'
    path.with_suffix('.中文.md').write_text('最后修改：' + stamp() + '（Asia/Shanghai）\n\n# ' + path.stem + '\n\n' + explanation + detail, encoding='utf-8')


def load(path):
    """中文：读取冻结数据，不在读入过程中修改标签。"""
    return json.loads(Path(path).read_text(encoding='utf-8'))


def digest(path):
    """中文：分块计算大文件哈希。"""
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda: f.read(1024 * 1024), b''):
            h.update(b)
    return h.hexdigest()


def prompt(tokenizer, command):
    """中文：基座、微调及量化组共用提示；明确关闭Qwen原生思考。"""
    return tokenizer.apply_chat_template([{'role': 'system', 'content': SYSTEM},
                                          {'role': 'user', 'content': command}],
                                         tokenize=False, add_generation_prompt=True, enable_thinking=False)


def normalize_command(text):
    """中文：用规范化用户原句做跨集合去重，不能只按带随机家庭的完整记录去重。"""
    return re.sub(r'[^a-z0-9]+', ' ', text.lower()).strip()


def grade(text, expected):
    """中文：动作只比较预先冻结标签，回复单列；禁止从参考答案修补模型输出。"""
    result = {'valid_json': False, 'schema_ok': False, 'action_correct': False, 'reply_nonempty': False}
    try:
        value = json.loads(text.strip())
    except (json.JSONDecodeError, TypeError):
        return result
    result['valid_json'] = True
    if not isinstance(value, dict):
        return result
    result['parsed'] = value
    result['schema_ok'] = set(value) == {'service', 'device', 'assistant'} and all(isinstance(x, str) for x in value.values())
    result['reply_nonempty'] = isinstance(value.get('assistant'), str) and bool(value['assistant'].strip())
    result['action_correct'] = result['schema_ok'] and all(value[k] == expected[k] for k in ['service', 'device'])
    return result
