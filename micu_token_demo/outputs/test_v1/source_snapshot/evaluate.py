"""中文：用冻结问题比较完整与压缩输入，记录真实生成、严格评分及延迟。"""
from pathlib import Path
from collections import Counter
from copy import deepcopy
import argparse
import gc
import json
import statistics
import time
import torch
from transformers import GenerationConfig
from common import DATA, OUT, SYSTEM, LEARN_SYSTEM, load, save, compact, chat, render, answer, digest, stamp
from train import base_model, load_trained, embedding_fingerprint


def grade(text, expected):
    """中文：严格检查三个字段、类型和数值，不纠正模型输出，也不接受布尔冒充数字。"""
    try:
        value = json.loads(text.strip())
    except (json.JSONDecodeError, TypeError):
        return {'passed': False, 'valid_json': False, 'reason': '非JSON'}
    structure = isinstance(value, dict) and set(value) == {'device', 'action', 'value'}
    passed = structure and all(type(value[key]) is type(expected[key]) and value[key] == expected[key] for key in expected)
    return {'passed': passed, 'valid_json': True, 'valid_fields': structure, 'parsed': value,
            'reason': '完全匹配' if passed else '字段、设备、动作或参数不匹配'}


def generate_batch(model, tokenizer, prompts, max_new_tokens=64):
    """中文：同组左填充批量贪心生成；CUDA同步后计时，保存真实输入长度与输出。"""
    tokenizer.padding_side = 'left'
    encoded = tokenizer(prompts, padding=True, return_tensors='pt', add_special_tokens=False).to('cuda')
    config = GenerationConfig(do_sample=False, max_new_tokens=max_new_tokens,
                              eos_token_id=tokenizer.eos_token_id, pad_token_id=tokenizer.pad_token_id,
                              use_cache=True)
    # 中文：4.57会用模型默认采样覆盖全局默认False；关闭默认继承并用显式kwargs锁定贪心。
    resolved, _ = model._prepare_generation_config(config, use_model_defaults=False, do_sample=False)
    assert resolved.do_sample is False
    torch.cuda.synchronize()
    start = time.perf_counter()
    with torch.inference_mode():
        sequences = model.generate(**encoded, generation_config=resolved, use_model_defaults=False, do_sample=False)
    torch.cuda.synchronize()
    elapsed = time.perf_counter() - start
    completions = sequences[:, encoded['input_ids'].shape[1]:]
    rows = []
    for index, completion in enumerate(completions):
        tokens = completion.tolist()
        if tokenizer.eos_token_id in tokens:
            used = tokens.index(tokenizer.eos_token_id) + 1
        else:
            used = len(tokens)
        rows.append({'text': tokenizer.decode(tokens, skip_special_tokens=True),
                     'input_tokens': int(encoded['attention_mask'][index].sum()), 'output_tokens': used,
                     'hit_length_cap': used == max_new_tokens and tokenizer.eos_token_id not in tokens,
                     'resolved_do_sample': resolved.do_sample,
                     'batch_seconds': elapsed, 'batch_size': len(prompts)})
    return rows


def swapped_expected(case, specs):
    """中文：独立计算交换规格后应有的答案，用于检查模型是否随token改变参数。"""
    changed = deepcopy(case)
    lookup = {s['id']: s for s in specs}
    for device in changed['devices']:
        current = lookup[device['spec_id']]
        device['spec_id'] = next(s['id'] for s in specs if s['family'] == current['family'] and s['id'] != current['id'])
    return answer(changed, specs)


def evaluate_group(model, tokenizer, cases, specs, group, output, batch_size):
    """中文：按单一输入条件生成整组答案，任何失败都原样记录，不提供重试反馈。"""
    mode = group.split('_', 1)[1]
    rows = []
    for offset in range(0, len(cases), batch_size):
        batch = cases[offset:offset+batch_size]
        users = [render(case, specs, mode) for case in batch]
        prompts = [chat(tokenizer, SYSTEM, user) for user in users]
        generations = generate_batch(model, tokenizer, prompts)
        for case, user, generation in zip(batch, users, generations):
            record = {'id': case['id'], 'group': group, 'family': case['family'], 'intent': case['intent'],
                      'command': case['command'], 'messages': [{'role': 'system', 'content': SYSTEM}, {'role': 'user', 'content': user}],
                      'expected': case['expected'], 'generation': generation, 'evaluation': grade(generation['text'], case['expected'])}
            if mode == 'swapped':
                counterfactual = swapped_expected(case, specs)
                record.update(swapped_expected=counterfactual,
                              swapped_evaluation=grade(generation['text'], counterfactual),
                              answer_should_change=counterfactual != case['expected'])
            rows.append(record)
        # 中文：分批写入进度，发生中断时原始输出仍可核查；正式重跑必须另取输出目录。
        save(output / (group + '.json'), rows, '真实模型输入、原始输出与独立答案对比；不执行隐藏规格展开，不进行答案反馈或纠错重试。batch_seconds为整批耗时，不能冒充单请求延迟。')
        print(f'EVAL {group} {min(offset+batch_size,len(cases))}/{len(cases)} passed={sum(r["evaluation"]["passed"] for r in rows)}', flush=True)
    return rows


def knowledge_probe(model, tokenizer, specs, output):
    """中文：用未用于问答训练的措辞，直接核对token对应的上下限和动作。"""
    prompts, expected = [], []
    for spec in specs:
        question = f'给定规格标记{spec["token"]}，请列出主要数值动作以及合法区间两端。只返回含action、min、max的JSON。'
        prompts.append(chat(tokenizer, LEARN_SYSTEM, question))
        expected.append({'action': spec['action'], 'min': spec['low'], 'max': spec['high']})
    rows = []
    for spec, gold, generation in zip(specs, expected, generate_batch(model, tokenizer, prompts)):
        try:
            parsed = json.loads(generation['text'])
            passed = parsed == gold
        except json.JSONDecodeError:
            passed = False
        rows.append({'spec_id': spec['id'], 'token': spec['token'], 'expected': gold, 'generation': generation, 'passed': passed})
    save(output / 'knowledge_probe.json', rows, '额外规格探针，使用新问法；仅诊断，不用于训练或选参。严格匹配三字段JSON。')
    return rows


def latency_probe(model, tokenizer, cases, specs, output):
    """中文：同一模型交替测完整和压缩输入，分别测prefill与完整生成；先预热。"""
    rows = []
    subset = cases[:16]
    for mode in ['full', 'compressed']:
        prompt = chat(tokenizer, SYSTEM, render(subset[0], specs, mode))
        generate_batch(model, tokenizer, [prompt])
    for index, case in enumerate(subset):
        for mode in (['full', 'compressed'] if index % 2 == 0 else ['compressed', 'full']):
            prompt = chat(tokenizer, SYSTEM, render(case, specs, mode))
            encoded = tokenizer(prompt, return_tensors='pt', add_special_tokens=False).to('cuda')
            measurements = []
            for repeat in range(3):
                torch.cuda.synchronize()
                start = time.perf_counter()
                with torch.inference_mode():
                    # 中文：只需最后位置logits，避免把整个输入的大词表投影开销算进纯prefill。
                    result = model(**encoded, use_cache=True, logits_to_keep=1)
                torch.cuda.synchronize()
                measurements.append((time.perf_counter()-start)*1000)
                del result
            generation = generate_batch(model, tokenizer, [prompt])[0]
            rows.append({'id': case['id'], 'mode': mode, 'input_tokens': generation['input_tokens'],
                         'prefill_ms_repeats': measurements, 'prefill_ms_median': statistics.median(measurements),
                         'generation_ms': generation['batch_seconds']*1000, 'output_tokens': generation['output_tokens'],
                         'text': generation['text']})
        print(f'LATENCY {index+1}/{len(subset)}', flush=True)
    save(output / 'latency.json', rows, '本机单请求、同模型、交替输入、预热后测量；prefill为GPU同步的模型前向时间，generation含prefill和自回归生成，不含加载、tokenize或设备物理执行。')
    return rows


def summarize(groups):
    """中文：按组汇总严格准确率、输入长度与失败，不用教师做主观判分。"""
    result = {}
    for group, rows in groups.items():
        by_family = {}
        for family in sorted({r['family'] for r in rows}):
            subset = [r for r in rows if r['family'] == family]
            by_family[family] = {'passed': sum(r['evaluation']['passed'] for r in subset), 'total': len(subset)}
        entry = {'passed': sum(r['evaluation']['passed'] for r in rows), 'total': len(rows),
                 'accuracy': sum(r['evaluation']['passed'] for r in rows)/len(rows),
                 'mean_input_tokens': statistics.mean(r['generation']['input_tokens'] for r in rows),
                 'mean_output_tokens': statistics.mean(r['generation']['output_tokens'] for r in rows),
                 'length_caps': sum(r['generation']['hit_length_cap'] for r in rows), 'by_family': by_family}
        if group.endswith('swapped'):
            changed = [r for r in rows if r['answer_should_change']]
            entry.update(counterfactual_passed=sum(r['swapped_evaluation']['passed'] for r in rows),
                         changed_answer_count=len(changed), changed_answer_followed=sum(r['swapped_evaluation']['passed'] for r in changed))
        result[group] = entry
    return result


def main():
    """中文：先验证后测试，使用固定组和同一批题，不根据测试结果修改配置。"""
    parser = argparse.ArgumentParser()
    parser.add_argument('--checkpoint', default=str(OUT / 'run_v1/task_train'))
    parser.add_argument('--output', default=str(OUT / 'test_v1'))
    parser.add_argument('--split', choices=['validation', 'test'], default='test')
    parser.add_argument('--groups', default='base_full,base_compressed,trained_full,trained_compressed,trained_masked,trained_swapped')
    parser.add_argument('--batch-size', type=int, default=8)
    parser.add_argument('--limit', type=int, default=0)
    parser.add_argument('--latency', action='store_true')
    args = parser.parse_args()
    output = Path(args.output)
    if (output / 'summary.json').exists():
        print('EVALUATION ALREADY COMPLETE', flush=True)
        return
    if output.exists() and list(output.glob('*_full.json')):
        raise ValueError('已有部分评测，换output保留历史')
    specs = load(DATA / 'specs.json')
    cases = load(DATA / (args.split + '.json'))
    if args.limit:
        cases = cases[:args.limit]
    config = {'split': args.split, 'case_count': len(cases), 'groups': args.groups.split(','),
              'checkpoint': str(Path(args.checkpoint).resolve()), 'checkpoint_sha256': digest(Path(args.checkpoint)/'adapter_model.safetensors'),
              'data_hashes': {p.name: digest(p) for p in DATA.glob('*.json')}, 'seed': 1130,
              'batch_size': args.batch_size, 'do_sample': False, 'max_new_tokens': 64, 'started': stamp(),
              'code_hashes': {p.name: digest(p) for p in Path(__file__).parent.glob('*.py')}}
    save(output / 'configuration.json', config, '正式生成前冻结的评测配置和文件哈希；测试结果不用于回调修改模型。')
    groups = {}
    probes = []
    current = None
    model = tokenizer = None
    for group in config['groups']:
        backend = group.split('_', 1)[0]
        if backend != current:
            if model is not None:
                del model, tokenizer
                gc.collect()
                torch.cuda.empty_cache()
            tokenizer, model, ids = base_model() if backend == 'base' else load_trained(args.checkpoint)
            model.eval()
            model.config.use_cache = True
            current = backend
            assert all(len(tokenizer.encode(s['token'], add_special_tokens=False)) == 1 for s in specs)
            save(output / (backend+'_token_verification.json'),
                 {'tokens': {s['token']: tokenizer.encode(s['token'], add_special_tokens=False) for s in specs},
                  'embedding_sha256': embedding_fingerprint(model, ids)}, '确认每个规格标记实际只占一个token，并记录该组模型中的向量哈希。')
        groups[group] = evaluate_group(model, tokenizer, cases, specs, group, output, args.batch_size)
    if current == 'trained':
        probes = knowledge_probe(model, tokenizer, specs, output)
        if args.latency:
            latency_probe(model, tokenizer, cases, specs, output)
    summary = {'configuration': config, 'groups': summarize(groups), 'knowledge_probe_passed': sum(p['passed'] for p in probes),
               'knowledge_probe_total': len(probes), 'finished': stamp()}
    save(output / 'summary.json', summary, '冻结测试的最终汇总。所有主指标来自程序独立标准答案；移除和交换token组用于诊断模型对规格的依赖。')
    print(compact(summary['groups']), flush=True)


if __name__ == '__main__':
    main()
