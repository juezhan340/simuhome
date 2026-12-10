"""中文：下载论文引用的公开原始数据，固定版本，保留来源和完整性证据。"""
import json
from collections import Counter
import requests
from common import ROOT, DATA, save, digest

REVISION = '75f5abe4a3fc4f30b6ccfeb239f4da30d22b3619'


def main():
    """中文：流式下载两份原始数据，核对JSONL可解析并输出单动作分布。"""
    raw = ROOT / 'data_raw'
    raw.mkdir(exist_ok=True)
    records = []
    for filename in ['home_assistant_train.jsonl', 'home_assistant_test.jsonl']:
        p = raw / filename
        url = f'https://huggingface.co/datasets/acon96/Home-Assistant-Requests/resolve/{REVISION}/{filename}'
        if not p.exists():
            with requests.get(url, stream=True, timeout=(20, 120)) as response:
                response.raise_for_status()
                with p.with_suffix('.part').open('wb') as f:
                    for chunk in response.iter_content(1024 * 1024):
                        f.write(chunk)
            p.with_suffix('.part').replace(p)
        rows = [json.loads(line) for line in p.read_text(encoding='utf-8').splitlines() if line.strip()]
        record = {'filename': filename, 'url': url, 'revision': REVISION, 'rows': len(rows), 'bytes': p.stat().st_size, 'sha256': digest(p)}
        records.append(record)
        p.with_suffix('.中文.md').write_text('最后修改：' + __import__('common').stamp() + '（Asia/Shanghai）\n\n# 原始公开数据\n\n' + str(record) + '\n\n每行一个conversations，包含家庭system、用户原句和带homeassistant动作块的助手回复。原始文件不改写；实验另存筛选与规范化后的冻结数据。\n', encoding='utf-8')
        print(record, flush=True)
        if filename.startswith('home_assistant_train'):
            counts = Counter()
            commands = set()
            for row in rows:
                conv = row['conversations']
                user = next((x['value'] for x in conv if x['from'] == 'user'), '')
                answer = next((x['value'] for x in conv if x['from'] == 'assistant'), '')
                import re
                match = re.search(r'```homeassistant\s*(.*?)\s*```', answer, re.S)
                if not match:
                    continue
                try:
                    action = json.loads(match[1])
                except ValueError:
                    continue
                if isinstance(action, dict) and set(action) == {'service', 'target_device'}:
                    key = (user.lower(), action['service'], action['target_device'])
                    if key not in commands:
                        counts[(action['service'], action['target_device'])] += 1
                        commands.add(key)
            print('UNIQUE', len(commands), 'TOP', counts.most_common(28), flush=True)
    save(DATA / 'source.json', records, '论文引用的数据源，MIT许可；当前冻结版本与下载哈希。作者论文仓库Run396/P9本轮核查返回404，未复用其训练代码。')


if __name__ == '__main__':
    main()
