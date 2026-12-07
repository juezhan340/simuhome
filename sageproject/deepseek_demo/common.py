"""中文：统一证据保存、时间、路径和DeepSeek配置读取，不把凭据写入日志。"""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import os
import re
import json
import hashlib

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[1]
UPSTREAM = ROOT.parent / 'SAGE-main'
OUT = Path(os.getenv('SAGE_OUTPUT', str(ROOT / 'outputs/preflight_v1'))).resolve()


def stamp():
    """中文：所有文档与运行时间使用上海时区。"""
    return datetime.now(ZoneInfo('Asia/Shanghai')).strftime('%Y-%m-%d %H:%M')


def load(path):
    """中文：读取已有UTF8 JSON，不自动补写实验数据。"""
    return json.loads(Path(path).read_text(encoding='utf-8'))


def save(path, value, explanation):
    """中文：每份JSON附同名中文说明，小数据完整展示。"""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    body = json.dumps(value, ensure_ascii=False, indent=2, default=str)
    path.write_text(body, encoding='utf-8')
    detail = '\n\n```json\n'+body+'\n```\n' if len(body)<6500 else '\n\n长数据完整保存在同名JSON；字段包含原始输入输出或逐题状态，不在说明中重复展开。\n'
    path.with_suffix('.中文.md').write_text('最后修改：'+stamp()+'（Asia/Shanghai）\n\n# '+path.stem+'：中文说明\n\n'+explanation+detail, encoding='utf-8')


def digest(path):
    """中文：分块计算文件哈希，用于核对原版源码和冻结题目。"""
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda:stream.read(1024*1024), b''):
            h.update(chunk)
    return h.hexdigest()


def settings():
    """中文：读取现有DeepSeek配置，允许进程环境覆盖，绝不打印密钥。"""
    values = {}
    for path in [PROJECT/'homegenii_lite_demo/.env', PROJECT/'ha_mcp_server/.env']:
        if path.exists():
            for line in path.read_text(encoding='utf-8-sig').splitlines():
                match = re.match(r'([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)', line)
                if match:
                    values[match[1]] = match[2].strip().strip('"').strip("'")
            break
    for key in ['DEEPSEEK_API_KEY','DEEPSEEK_BASE_URL','DEEPSEEK_MODEL']:
        if os.getenv(key):
            values[key] = os.environ[key]
    if not values.get('DEEPSEEK_API_KEY'):
        raise ValueError('现有DeepSeek配置缺少凭据')
    return values
