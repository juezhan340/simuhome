"""中文：纯CPU顺序生成，严格评分并记录原始提示、回答、耗时及进程内存。"""
from pathlib import Path
from collections import Counter
import argparse
import json
import random
import statistics
import subprocess
import threading
import time
import platform
import psutil
import requests
from transformers import AutoTokenizer
from common import DATA, OUT, BASE, SEED, LLAMA, SYSTEM, load, save, compact, prompt, grade, digest, stamp


def rouge_l(prediction, reference):
    """中文：回复词序重叠只作辅助指标，不冒充语义正确性或论文BERTScore。"""
    if not isinstance(prediction, str) or not isinstance(reference, str):
        return 0.0
    a, b = prediction.lower().split(), reference.lower().split()
    if not a or not b:
        return 0.0
    dp = [0] * (len(b) + 1)
    for word in a:
        last = 0
        for j, target in enumerate(b, 1):
            previous = dp[j]
            dp[j] = last + 1 if word == target else max(dp[j], dp[j - 1])
            last = previous
    return 2 * dp[-1] / (len(a) + len(b))


def summarize(rows):
    """中文：按题型独立统计，相关变体不合并宣称为独立意图样本。"""
    result = {}
    for family in ['all', 'synthetic', 'noisy', 'paraphrase']:
        subset = rows if family == 'all' else [r for r in rows if r['family'] == family]
        if not subset:
            continue
        seconds = sorted(r['seconds'] for r in subset)
        replies = [r['grade'].get('parsed', {}).get('assistant', '') for r in subset]
        result[family] = {'n': len(subset), 'action_correct': sum(r['grade']['action_correct'] for r in subset),
                          'valid_json': sum(r['grade']['valid_json'] for r in subset),
                          'schema_ok': sum(r['grade']['schema_ok'] for r in subset),
                          'reply_nonempty': sum(r['grade']['reply_nonempty'] for r in subset),
                          'rouge_l_mean': sum(r['rouge_l'] for r in subset) / len(subset),
                          'distinct_replies': len(set(replies)), 'p50_seconds': statistics.median(seconds),
                          'p95_seconds': seconds[max(0, int(.95 * len(seconds) + .999) - 1)],
                          'mean_seconds': sum(seconds) / len(seconds),
                          'mean_output_tokens': sum(r.get('output_tokens', 0) for r in subset) / len(subset)}
    return result


class CpuServer:
    """中文：只启动本实验自己的服务器，退出时只结束所属进程树。"""

    def __init__(self, model, folder, threads):
        """中文：固定禁用设备卸载与提示缓存，使用单并发保证计时含义明确。"""
        self.folder = folder
        folder.mkdir(parents=True, exist_ok=True)
        self.url = 'http://127.0.0.1:18129'
        self.command = [str(LLAMA / 'llama-server.exe'), '-m', str(model), '--host', '127.0.0.1', '--port', '18129',
                        '--device', 'none', '-ngl', '0', '-t', str(threads), '-tb', str(threads),
                        '-c', '1024', '-np', '1', '--cache-ram', '0', '-b', '256', '-ub', '128',
                        '--reasoning', 'off', '--reasoning-budget', '0', '--no-webui']
        self.peak_rss = 0
        self.peak_process_wset = 0
        self.stop = threading.Event()

    def monitor(self):
        """中文：连续采样服务进程及子进程RSS，避免只看到Windows启动包装进程。"""
        while not self.stop.is_set():
            try:
                root = psutil.Process(self.process.pid)
                memories = []
                for child in [root] + root.children(recursive=True):
                    try:
                        memories.append(child.memory_info())
                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        pass
                self.peak_rss = max(self.peak_rss, sum(x.rss for x in memories))
                self.peak_process_wset = max(self.peak_process_wset, sum(getattr(x, 'peak_wset', x.rss) for x in memories))
            except psutil.NoSuchProcess:
                pass
            self.stop.wait(.1)

    def __enter__(self):
        """中文：等待本实验服务健康，启动耗时与单次生成耗时分开记录。"""
        # 中文：端口已占用时停止，避免误连接或终止用户的现有服务。
        import socket
        with socket.socket() as s:
            if s.connect_ex(('127.0.0.1', 18129)) == 0:
                raise RuntimeError('18129端口已有服务，拒绝复用未知进程')
        self.log = (self.folder / 'server.log').open('w', encoding='utf-8')
        start = time.perf_counter()
        self.process = subprocess.Popen(self.command, stdout=self.log, stderr=subprocess.STDOUT,
                                        creationflags=subprocess.CREATE_NO_WINDOW)
        self.thread = threading.Thread(target=self.monitor, daemon=True)
        self.thread.start()
        while time.perf_counter() - start < 120:
            if self.process.poll() is not None:
                self.__exit__(None, None, None)
                raise RuntimeError('CPU服务启动失败，见' + str(self.folder / 'server.log'))
            try:
                if requests.get(self.url + '/health', timeout=1).ok:
                    self.load_seconds = time.perf_counter() - start
                    return self
            except requests.RequestException:
                pass
            time.sleep(.3)
        self.__exit__(None, None, None)
        raise TimeoutError('CPU服务未就绪')

    def __exit__(self, *args):
        """中文：只清理自己创建的进程；保存CPU参数与内存测量证据。"""
        try:
            root = psutil.Process(self.process.pid)
            children = root.children(recursive=True)
            for child in reversed(children):
                try:
                    child.terminate()
                except psutil.NoSuchProcess:
                    pass
            root.terminate()
            psutil.wait_procs(children + [root], timeout=8)
            for child in children + [root]:
                if child.is_running():
                    child.kill()
        except psutil.NoSuchProcess:
            pass
        self.stop.set()
        self.thread.join(timeout=2)
        self.log.close()
        save(self.folder / 'server_evidence.json', {'command': self.command, 'load_seconds': getattr(self, 'load_seconds', None),
             'peak_rss_mib': self.peak_rss / 2**20, 'peak_wset_sum_mib': self.peak_process_wset / 2**20,
             'cpu_only': True, 'gpu_layers': 0, 'device': 'none', 'prompt_cache': False},
             'CPU服务的真实启动参数、包含模型加载与生成阶段的进程树RSS峰值；不是整机总内存。关闭设备卸载且GPU层数为0，日志可核对CPU模型缓冲。')


def completion(server, text):
    """中文：发送同一原始聊天模板，不使用JSON约束解码，也不自动重试错误答案。"""
    request = {'prompt': text, 'n_predict': 128, 'temperature': 0, 'top_k': 1, 'top_p': 1,
               'seed': SEED, 'cache_prompt': False, 'stream': False, 'stop': ['<|im_end|>']}
    start = time.perf_counter()
    response = requests.post(server.url + '/completion', json=request, timeout=(10, 180))
    response.raise_for_status()
    return request, response.json(), time.perf_counter() - start


def evaluate_model(group, model, rows, tokenizer, threads=4, suffix=''):
    """中文：每题保留原始请求回答、严格动作与回复指标；行为失败不回传修正。"""
    folder = OUT / 'cpu' / (group + suffix)
    folder.mkdir(parents=True, exist_ok=True)
    output = folder / 'results.jsonl'
    completed = {}
    if output.exists():
        for line in output.read_text('utf-8').splitlines():
            if line.strip():
                row = json.loads(line)
                completed[row['id']] = row
    results = []
    with CpuServer(model, folder, threads) as server:
        completion(server, prompt(tokenizer, 'Turn on the kitchen light.'))
        for i, case in enumerate(rows):
            if case['id'] in completed:
                record = completed[case['id']]
                assert record['command'] == case['command']
            else:
                request, response, seconds = completion(server, prompt(tokenizer, case['command']))
                answer = response['content']
                score = grade(answer, case['expected'])
                reply = score.get('parsed', {}).get('assistant', '')
                record = {'id': case['id'], 'family': case['family'], 'command': case['command'], 'expected': case['expected'],
                          'request': request, 'response': response, 'seconds': seconds, 'grade': score,
                          'output_tokens': response.get('tokens_predicted', 0),
                          'rouge_l': rouge_l(reply, case['expected']['assistant'])}
                with output.open('a', encoding='utf-8') as f:
                    f.write(compact(record) + '\n')
            results.append(record)
            if (i + 1) % 20 == 0 or i + 1 == len(rows):
                print(group + suffix, i + 1, '/', len(rows), 'correct', sum(r['grade']['action_correct'] for r in results), flush=True)
    summary = {'group': group, 'threads': threads, 'model_sha256': digest(model), 'model_bytes': model.stat().st_size,
               'data_sha256': digest(DATA / 'test.json'), 'metrics': summarize(results)}
    save(folder / 'summary.json', summary, '固定模型在纯CPU上的题型分组结果；合成变体有关联，all只供运行汇总。RSS另见server_evidence。')
    output.with_suffix('.中文.md').write_text('最后修改：' + stamp() + '（Asia/Shanghai）\n\n# 完整逐题生成轨迹\n\n每行保存题号、原句、独立预期、实际完整提示、原始回答、API计时、严格动作评分和回复ROUGE-L。没有修复重答；不使用JSON grammar约束解码。预期字段只供评分，不在request中。\n', encoding='utf-8')
    return summary


def baseline(rows):
    """中文：只用训练题拟合TF-IDF＋两个LinearSVC，分别预测服务和设备，回复为固定模板。"""
    from sklearn.pipeline import make_pipeline
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.svm import LinearSVC
    train = load(DATA / 'train.json')
    x = [r['command'] for r in train]
    start = time.perf_counter()
    service = make_pipeline(TfidfVectorizer(ngram_range=(1, 2)), LinearSVC(random_state=SEED))
    device = make_pipeline(TfidfVectorizer(analyzer='char_wb', ngram_range=(3, 5)), LinearSVC(random_state=SEED))
    service.fit(x, [r['expected']['service'] for r in train])
    device.fit(x, [r['expected']['device'] for r in train])
    fit_seconds = time.perf_counter() - start
    results = []
    for case in rows:
        start = time.perf_counter()
        text = compact({'service': service.predict([case['command']])[0], 'device': device.predict([case['command']])[0], 'assistant': 'Done.'})
        seconds = time.perf_counter() - start
        results.append({'id': case['id'], 'family': case['family'], 'command': case['command'], 'expected': case['expected'],
                        'text': text, 'seconds': seconds, 'grade': grade(text, case['expected']),
                        'rouge_l': rouge_l('Done.', case['expected']['assistant'])})
    save(OUT / 'cpu/svc/results.json', results, '传统分类对照逐题输出，设备和服务分别预测，Done为模板，不具备自然语言生成能力。')
    save(OUT / 'cpu/svc/summary.json', {'metrics': summarize(results), 'fit_seconds': fit_seconds}, '同一训练题与测试题上的简版SVC基线；不同于原文分类划分与单项准确率。')


def main():
    """中文：主实验4线程顺序评测四组，另用固定12题测2线程，不混入准确率主表。"""
    parser = argparse.ArgumentParser()
    parser.add_argument('--group', choices=['all', 'base_f16', 'sft_f16', 'sft_q8', 'sft_q4'], default='all')
    parser.add_argument('--limit', type=int, default=0)
    parser.add_argument('--threads', type=int, default=4)
    parser.add_argument('--timing-only', action='store_true')
    args = parser.parse_args()
    rows = load(DATA / 'test.json')
    if args.timing_only:
        rows = rows[:12]
    if args.limit:
        rows = rows[:args.limit]
    tokenizer = AutoTokenizer.from_pretrained(BASE, local_files_only=True)
    groups = ['base_f16', 'sft_f16', 'sft_q8', 'sft_q4'] if args.group == 'all' else [args.group]
    if args.group == 'all' and not args.timing_only and not args.limit:
        baseline(rows)
    environment = {'time': stamp(), 'platform': platform.platform(), 'processor': platform.processor(),
                   'cpu_count_logical': psutil.cpu_count(), 'memory_total_gib': psutil.virtual_memory().total / 2**30,
                   'threads': args.threads, 'concurrency': 1, 'native_thinking': False,
                   'generation': 'greedy / max128 / no grammar / no cache / no retry'}
    env_name = f'environment_threads{args.threads}_timing.json' if args.timing_only else 'environment.json'
    save(OUT / 'cpu' / env_name, environment, '本机CPU实验环境，线程数是计算线程配置，不是物理核心绑定；未限制整机内存为8GB。')
    for group in groups:
        suffix = f'_threads{args.threads}_timing' if args.timing_only else (f'_limit{args.limit}' if args.limit else '')
        evaluate_model(group, OUT / 'gguf' / (group + '.gguf'), rows, tokenizer, args.threads, suffix)


if __name__ == '__main__':
    main()
