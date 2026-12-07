"""中文：执行90题三种规划策略及72轮三种偏好策略，保存真实轨迹并生成中文报告。"""
from concurrent.futures import ThreadPoolExecutor, as_completed
from collections import Counter
from copy import deepcopy
from pathlib import Path
import argparse
import json
import statistics
import time
import numpy as np
from io_client import ROOT, PROJECT, Client, save, load, digest, parse_json, stamp
from world_memory import initial_world, validate_action, execute, Confirmation, PreferenceMemory
from pipeline import generate, extract
from experiment_suite import start_local, stop_local

DATA = ROOT / 'data_v2'
DOCS = PROJECT / 'finally new paper/1129 adahome复现'
MODEL = 'D:/D_program/models/Qwen3-1.7B-GGUF/Qwen3-1.7B-Q8_0.gguf'


def grade(task, action):
    """中文：预期来自冻结题目，比较实际执行后的状态并禁止未授权设备变化。"""
    try:
        execution = execute(task['world'], action)
    except (ValueError, TypeError) as exc:
        return {'passed': False, 'error': str(exc)}
    after = execution['after']
    targets = any(all(after[k]['status'] == v for k, v in alternative.items()) for alternative in task['alternatives'])
    violations = {name: after[name] for name in execution['changed']
                  if name not in task['allowed_changes'] or after[name]['status'] not in task['allowed_changes'][name]}
    if task['category'] == 'DIRECT':
        expected = deepcopy(task['world'])
        expected.update({k: {'status': v} for k, v in task['alternatives'][0].items()})
        targets = after == expected
    return {'passed': targets and not violations, 'targets_met': targets, 'unrelated_changes': violations, 'execution': execution}


def single_one(task, strategy, client, output):
    """中文：标准标签与预期仅在生成完成后评分，模拟确认不把正确答案回传模型。"""
    path = output / 'single' / strategy / (task['id'] + '.json')
    if path.exists():
        return load(path)
    record = {'id': task['id'], 'command': task['command'], 'gold_category': task['category'], 'strategy': strategy}
    try:
        result = generate(client, f'{strategy}_{task["id"]}', task['command'], task['world'], strategy)
        record['generation'] = result
        action = result['plan']['action'] if result['plan'] else None
        # 中文：单轮实验只同意模型提议以观测执行，不用标准答案纠正模型。
        if action and result.get('category') == 'AMBIGUOUS':
            gate = Confirmation()
            gate.propose(action)
            action = gate.resolve('approve')
            record['confirmation'] = {'required': True, 'decision': 'scripted_approve_for_execution_observation'}
        else:
            record['confirmation'] = {'required': False}
        record['evaluation'] = grade(task, action)
    except Exception as exc:
        record['error'] = type(exc).__name__ + ': ' + str(exc)
        record['evaluation'] = {'passed': False}
    save(path, record, '模型独立生成后的单轮轨迹；gold_category只用于事后统计。模拟批准仅用于观测提议的实际执行，未提供预期动作或行为错误反馈。')
    return record


def preference_sequence(sequence, mode, client, output):
    """中文：每个序列独立记忆，先预测并评分，再揭示冻结用户反馈、执行与写入。"""
    path = output / 'preferences' / (sequence['id'] + '_' + mode + '.json')
    if path.exists():
        return load(path)
    db_path = output / 'memory' / (sequence['id'] + '_' + mode + '.sqlite')
    if db_path.exists():
        # 中文：未完成序列的数据库保留为历史，避免续跑时重复写入先前反馈。
        db_path.rename(db_path.with_name(db_path.stem + '_incomplete_' + str(time.time_ns()) + '.sqlite'))
    memory = PreferenceMemory(db_path)
    rows = []
    for turn in sequence['turns']:
        label = f'pref_{sequence["id"]}_{mode}_{turn["turn"]:02}'
        record = {'turn': turn['turn'], 'day': turn['day'], 'command': turn['command'], 'mode': mode}
        intent, extraction = (None, None)
        proposal, retrieval = (None, {'hit': False, 'reason': '无记忆对照'})
        if mode != 'none':
            intent, extraction = extract(client, label, turn['command'])
            if intent:
                proposal, retrieval = memory.predict(sequence['id'], intent, turn['day'], mode)
        record.update(core_intent=intent, extraction=extraction, retrieval=retrieval)
        if proposal is None:
            generation = generate(client, label, turn['command'], initial_world(), 'adaptive')
            record['generation'] = generation
            proposal = generation['plan']['action'] if generation['plan'] else None
        record['proposed_action'] = proposal
        preferred = turn['preferred_action']
        proposed_after = execute(initial_world(), proposal)['after'] if proposal else None
        preferred_after = execute(initial_world(), preferred)['after']
        record['proposal_correct_before_feedback'] = proposed_after == preferred_after
        # 中文：本轮标准偏好到此才用于模拟用户的确认／纠正，之前不传给生成或检索。
        gate = Confirmation()
        if proposal:
            gate.propose(proposal)
            decision = 'approve' if record['proposal_correct_before_feedback'] else 'correct'
            confirmed = gate.resolve(decision, preferred if decision == 'correct' else None)
        else:
            decision = 'user_supplied_action_after_generation_failure'
            confirmed = validate_action(preferred)
        execution = execute(initial_world(), confirmed)
        record.update(feedback={'decision': decision, 'preferred_action': preferred, 'preference': turn['preference']}, execution=execution,
                      executed_matches_feedback=execution['after'] == preferred_after)
        if intent and mode != 'none':
            memory.add(sequence['id'], intent, turn['day'], confirmed)
        rows.append(record)
        print(f'PREF {sequence["id"]} {mode} {turn["turn"]}/12', flush=True)
    value = {'sequence': sequence['id'], 'mode': mode, 'pattern': sequence['pattern'], 'turns': rows,
             'proposal_correct': sum(x['proposal_correct_before_feedback'] for x in rows),
             'post_feedback_executed': sum(x['executed_matches_feedback'] for x in rows)}
    save(path, value, '每轮先预测再反馈；提议正确数是自主预测指标，反馈后执行正确数包含用户纠正，不能混作模型准确率。每种方法数据库隔离。')
    db_path.with_suffix('.中文.md').write_text(f'# 偏好反馈数据库\n\n最后修改：{stamp()}（Asia/Shanghai）\n\n本文件对应{sequence["id"]}的{mode}方法，仅保存本序列已确认或纠正的动作。预测只查询day早于当前轮的数据，当前偏好不提前写入。\n', encoding='utf-8')
    return value


def judge_single(client, singles, output):
    """中文：DeepSeek独立评价非直接指令的动作合理性，不改写规格评分和模型输出。"""
    jobs = [r for r in singles if r['gold_category'] != 'DIRECT' and r.get('generation', {}).get('plan')]
    tasks = {x['id']: x for x in load(DATA / 'single_turn.json')}
    judgments = []
    for offset in range(0, len(jobs), 10):
        batch = jobs[offset:offset+10]
        payload = [{'key': r['strategy'] + '_' + r['id'], 'command': r['command'], 'world': tasks[r['id']]['world'], 'action': r['generation']['plan']['action']} for r in batch]
        system = '你是独立智能家居动作评估员。只根据用户指令、当前设备状态和实际动作判断是否合理满足意图。间接与模糊表达允许多个有效方案；不接受明显无关设备操作或未要求解锁。on对门锁表示上锁，对窗帘表示打开。每项输出passed布尔值和一句话reason。不要根据所谓唯一标准计划判分。返回{"judgments":[{"key":"...","passed":true,"reason":"..."}]}。'
        text, _ = client.call(f'judge_{offset//10+1:02}', system, json.dumps(payload, ensure_ascii=False), limit=2200)
        rows = parse_json(text)['judgments']
        assert {x['key'] for x in rows} == {x['key'] for x in payload}
        judgments.extend(rows)
    save(output / 'semantic_judgments.json', judgments, 'DeepSeek在模型输出冻结后独立审查间接／模糊指令，输入不含规格标准答案；此诊断不覆盖结构或执行失败，也不将评价反馈给Qwen修正。')
    return judgments


def summarize(singles, preferences, judgments):
    """中文：按固定分母统计动作、路由、草稿、重试与实际时延，偏好先后指标分开。"""
    out = {'single': {}, 'preferences': {}, 'time': stamp()}
    judge = {x['key']: x for x in judgments}
    for strategy in ['always_direct', 'always_cod', 'adaptive']:
        rows = [x for x in singles if x['strategy'] == strategy]
        values = [x.get('generation', {}) for x in rows]
        stats = {'questions': len(rows), 'spec_passed': sum(x['evaluation']['passed'] for x in rows),
                 'per_category': {c: {'passed': sum(x['evaluation']['passed'] for x in rows if x['gold_category'] == c), 'total': 30} for c in ['DIRECT', 'INDIRECT', 'AMBIGUOUS']},
                 'calls': sum(x.get('calls', 0) for x in values),
                 'planning_constraint_retries': sum(len(x.get('plan_attempts', [])) > 1 for x in values),
                 'planning_final_failures': sum(x.get('plan') is None for x in values),
                 'usage': {key: sum(x.get('usage', {}).get(key, 0) for x in values) for key in ['prompt_tokens', 'completion_tokens', 'total_tokens']},
                 'request_seconds_p50': float(np.median([x.get('seconds', 0) for x in values])),
                 'request_seconds_p95': float(np.percentile([x.get('seconds', 0) for x in values], 95)),
                 'semantic_judge_passed_of_60': sum(judge.get(strategy+'_'+x['id'], {}).get('passed', False) for x in rows if x['gold_category'] != 'DIRECT')}
        draft_attempts = [p for x in values if x.get('cod') for p in x.get('plan_attempts', [])]
        stats['cod_generations'] = len(draft_attempts)
        stats['cod_constraint_passes'] = sum('parsed' in x for x in draft_attempts)
        if strategy == 'adaptive':
            stats['classification_correct'] = sum(x.get('generation', {}).get('category') == x['gold_category'] for x in rows)
            stats['classification_confusion'] = {c: dict(Counter(x.get('generation', {}).get('category') or 'INVALID' for x in rows if x['gold_category'] == c)) for c in ['DIRECT', 'INDIRECT', 'AMBIGUOUS']}
        out['single'][strategy] = stats
    for mode in ['none', 'recent', 'weighted']:
        seqs = [x for x in preferences if x['mode'] == mode]
        out['preferences'][mode] = {'turns': sum(len(x['turns']) for x in seqs), 'proposal_correct_before_feedback': sum(x['proposal_correct'] for x in seqs),
            'post_feedback_execution_correct': sum(x['post_feedback_executed'] for x in seqs),
            'per_pattern': {p: {'passed': sum(x['proposal_correct'] for x in seqs if x['pattern'] == p), 'total': 24} for p in ['stable', 'temporary', 'shift']},
            'memory_hits': sum(t['retrieval']['hit'] for x in seqs for t in x['turns'])}
    return out


def write_report(output, summary, singles, preferences):
    """中文：围绕真实案例生成带模块编号的中文结果文档，保留所有失败和实现差异。"""
    DOCS.mkdir(exist_ok=True)
    text = f'# 3：Qwen1.7B实际运行结果与例子\n\n最后修改：{stamp()}（Asia/Shanghai）\n\n'
    text += '本次完成90题×三种规划策略，以及72轮×三种偏好策略。主模型为Qwen3-1.7B Q8_0，原生thinking关闭；短草稿由提示控制。模型未训练或微调。以下分开统计独立规格与DeepSeek语义审查，正式结果均来自保存的真实回答。\n\n'
    if (output / 'reuse_provenance.json').exists():
        text += '单轮90题在初次试运行与最终版之间字节及哈希完全相同，分类、规划和接口模块也未改；本报告续用全部270条原始单轮回答及对应原始调用，不重新采样挑选答案。偏好说法曾发现意图偏移，已独立审阅修订，并让三种轨迹共享相同说法；偏好部分在最终版重新完整运行，初版偏好结果不进入下表。详情见本轮reuse_provenance。\n\n'
    text += '## 1. 单轮结果：分流是否有效\n\n|策略|DIRECT|INDIRECT|AMBIGUOUS|规格通过／90|语义审查通过／60|总调用|P50／P95秒|\n|---|---:|---:|---:|---:|---:|---:|---|\n'
    for name, s in summary['single'].items():
        c = s['per_category']
        text += f'|{name}|{c["DIRECT"]["passed"]}/30|{c["INDIRECT"]["passed"]}/30|{c["AMBIGUOUS"]["passed"]}/30|{s["spec_passed"]}|{s["semantic_judge_passed_of_60"]}|{s["calls"]}|{s["request_seconds_p50"]:.2f}／{s["request_seconds_p95"]:.2f}|\n'
    text += '\n规格通过数由全体设备最终状态与预先冻结的允许变更判断，语义审查由DeepSeek仅看指令、家庭及提议动作判断。后者允许规格外的合理解释，两者不能混成同一准确率。P50/P95包含对应题的分类、规划及约束修正HTTP时间，含三路共享服务排队；不含人工确认等待，不等于单路纯推理速度。\n\n'
    adaptive = summary['single']['adaptive']
    text += f'真实三分类正确{adaptive["classification_correct"]}/90。混淆如下：\n\n```json\n'+json.dumps(adaptive['classification_confusion'], ensure_ascii=False, indent=2)+'\n```\n\n'
    text += '|策略|约束修正题数|最终规划失败|草稿生成次数|草稿及动作约束通过次数|\n|---|---:|---:|---:|---:|\n'
    for name, s in summary['single'].items():
        text += f'|{name}|{s["planning_constraint_retries"]}|{s["planning_final_failures"]}|{s["cod_generations"]}|{s["cod_constraint_passes"]}|\n'
    text += '\n草稿超长或格式失败保留原文，不截断。约束修正不包含目标动作或执行评分反馈。\n\n## 2. 用真实输出串起M01—M06\n\n'
    for category in ['DIRECT', 'INDIRECT', 'AMBIGUOUS']:
        row = next(x for x in singles if x['strategy'] == 'adaptive' and x['gold_category'] == category and x.get('generation', {}).get('plan'))
        result = row['generation']; plan = result['plan']
        text += f'### {row["id"]}：{row["command"]}\n\nM01将它分为{result["category"]}；M02选择'+('短草稿' if result['cod'] else '直接JSON')+'。以下为实际最后一轮输出：\n\n```text\n'+result['plan_attempts'][-1]['text']+'\n```\n\n'
        text += f'M03格式与设备约束通过；M04'+('先进入待确认，再由模拟用户同意提议' if row['confirmation']['required'] else '按本次预测类别不要求额外确认')+f'；M05在独立模拟家庭实际执行；M06规格判定为{"通过" if row["evaluation"]["passed"] else "失败"}。完整[本题轨迹](../../adahome_lite_demo/outputs/{output.name}/single/adaptive/{row["id"]}.中文.md)。\n\n'
    text += '## 3. 偏好适应：先看提议，再看用户纠正后执行\n\n|策略|自主提议正确／72|稳定／24|临时偏离／24|持续改变／24|记忆命中|反馈后执行正确／72|\n|---|---:|---:|---:|---:|---:|---:|\n'
    for name, s in summary['preferences'].items():
        p = s['per_pattern']
        text += f'|{name}|{s["proposal_correct_before_feedback"]}|{p["stable"]["passed"]}|{p["temporary"]["passed"]}|{p["shift"]["passed"]}|{s["memory_hits"]}|{s["post_feedback_execution_correct"]}|\n'
    text += '\n用户偏好在预测之后才揭示；第二列才衡量自主适应，最后一列包含用户明确纠正，不能当作模型准确率。不同方法、意图、偏好模式各用独立SQLite。记忆只保留已确认动作，不接触未来反馈。\n\n'
    for pattern in ['temporary', 'shift']:
        seq = next(x for x in preferences if x['mode'] == 'weighted' and x['sequence'] == 'movie_night_' + pattern)
        text += f'### movie night：{pattern}\n\n|轮次|核心意图|来源|提议客厅灯|反馈要求客厅灯|预测正确|\n|---|---|---|---|---|---|\n'
        for t in seq['turns']:
            a = (t['proposed_action'] or {}).get('living_room_light', {}).get('status', '未指定')
            want = t['feedback']['preferred_action']['living_room_light']['status']
            text += f'|{t["turn"]}|{t["core_intent"]}|'+('记忆' if t['retrieval']['hit'] else '模型规划')+f'|{a}|{want}|{t["proposal_correct_before_feedback"]}|\n'
        text += '\nM07先检索并预测，M04确认或纠正，M05执行，M08最后写入本轮反馈。灯状态只是表中重点，整轮正确性按完整设备状态比较。\n\n'
    text += '## 4. 可行性、限制与材料\n\n本次贯通了真实模型分类、两类规划、受限动作验证、确认门、模拟执行及反馈记忆。加权记忆对偏好改变存在适应滞后；临时偏离与持续改变没有显式标签输入模型或检索器。实际效果按上表判断，不用“端到端跑通”替代性能收益。\n\n'
    text += '本次替换了原论文模型、硬件与设备属性；向量检索使用哈希表示，非论文神经嵌入；用户反馈由冻结时间线模拟，未开展真人研究；规则式独立规格和DeepSeek裁判各有偏差。此处不声称复制原论文的准确率与CPU时延，也未部署到真实HA。\n\n'
    text += f'原始材料：[汇总](../../adahome_lite_demo/outputs/{output.name}/summary.中文.md)、[数据冻结清单](../../adahome_lite_demo/data_v2/manifest.中文.md)、[服务配置](../../adahome_lite_demo/outputs/{output.name}/server_configuration.中文.md)、[语义审查](../../adahome_lite_demo/outputs/{output.name}/semantic_judgments.中文.md)、[终审核验](../../adahome_lite_demo/outputs/{output.name}/audit.中文.md)。\n'
    # 中文：机器报告写回实验目录，避免重建拆分的第3文档或覆盖人工合并正文。
    text = text.replace('../../adahome_lite_demo/', '../../')
    (output / '01_自动生成统计报告.md').write_text(text, encoding='utf-8')


def audit(output, singles, preferences):
    """中文：重放原始动作、检查草稿与反馈隔离，并核对所有JSON中文说明及数据哈希。"""
    tasks = {x['id']: x for x in load(DATA / 'single_turn.json')}
    for row in singles:
        if row.get('generation', {}).get('plan'):
            assert grade(tasks[row['id']], row['generation']['plan']['action']) == row['evaluation']
    for seq in preferences:
        for row in seq['turns']:
            selected = row['retrieval'].get('selected', [])
            assert all(x['day'] < row['day'] for x in selected)
            assert row['execution']['after'] == execute(initial_world(), row['feedback']['preferred_action'])['after']
    manifest = load(DATA / 'manifest.json')
    assert all(digest(DATA / name) == want for name, want in manifest['data_hashes'].items())
    snapshot = load(output / 'execution_snapshot.json')
    assert all(digest(ROOT / name) == want for name, want in snapshot['source_hashes'].items())
    raw = [load(p) for p in (output / 'raw_calls').glob('*.json')]
    record = {'time': stamp(), 'single_instances': len(singles), 'preference_instances': sum(len(s['turns']) for s in preferences),
              'all_single_replays_match': True, 'frozen_data_unchanged': True, 'feedback_written_after_prediction': True,
              'execution_sources_unchanged_during_final_run': True,
              'local_raw_calls': len(raw), 'http_errors': sum(x.get('http_status') != 200 for x in raw),
              'length_limited': sum(x.get('response', {}).get('choices', [{}])[0].get('finish_reason') == 'length' for x in raw),
              'missing_json_companions': [str(p) for p in ROOT.rglob('*.json') if not p.with_suffix('.中文.md').exists()]}
    assert len(singles) == 270 and record['preference_instances'] == 216
    assert not record['missing_json_companions']
    save(output / 'audit.json', record, '终审覆盖270个单轮方法实例、216个偏好方法—轮次；重放动作与评分一致，冻结数据未改，检查了历史时间限制与中文说明。')
    return record


def main():
    """中文：启动本轮独占模型服务，完成实验和终审后在finally回收，不影响其他服务。"""
    parser = argparse.ArgumentParser()
    parser.add_argument('--run', default='run_20261129_v2')
    args = parser.parse_args()
    output = ROOT / 'outputs' / args.run
    output.mkdir(parents=True, exist_ok=True)
    manifest = load(DATA / 'manifest.json')
    assert all(digest(DATA / name) == want for name, want in manifest['data_hashes'].items())
    save(output / 'execution_snapshot.json', {'time': stamp(), 'source_hashes': {p.name: digest(p) for p in ROOT.glob('*.py')}, 'data_manifest_sha256': digest(DATA / 'manifest.json')}, '正式运行前的代码和冻结数据身份，不包含凭据。')
    process = handle = None
    try:
        process, handle, base, workers = start_local(output, False, 3, 18089, MODEL, 'adahome-qwen3-1.7b-q8_0')
        client = Client(output, 'local', base)
        smoke, _ = client.call('smoke', 'Return only {"ok":true}.', 'Respond now.', limit=40)
        assert parse_json(smoke) == {'ok': True}
        cases = load(DATA / 'single_turn.json')
        started = time.perf_counter()
        singles = []
        with ThreadPoolExecutor(max_workers=workers) as pool:
            jobs = [pool.submit(single_one, task, strategy, client, output) for strategy in ['always_direct', 'always_cod', 'adaptive'] for task in cases]
            for f in as_completed(jobs):
                singles.append(f.result())
                if len(singles) % 15 == 0:
                    print(f'SINGLE {len(singles)}/270', flush=True)
        preferences = []
        if (output / 'STOP_REQUESTED').exists():
            save(output / 'pilot_status.json', {'reason': '偏好数据语义检查发现意图偏移，本目录保留为单轮试运行，不继续原偏好实验。', 'single_instances': len(singles)}, '不删除试运行记录，不把不适合的偏好说法纳入正式结论。')
            raise RuntimeError('Pilot stopped before preference phase; use validated data_v2.')
        with ThreadPoolExecutor(max_workers=workers) as pool:
            jobs = [pool.submit(preference_sequence, seq, mode, client, output) for seq in load(DATA / 'preference_sequences.json') for mode in ['none', 'recent', 'weighted']]
            for f in as_completed(jobs):
                preferences.append(f.result())
        judgments = judge_single(Client(output / 'judge', 'deepseek'), sorted(singles, key=lambda x: (x['strategy'], x['id'])), output)
        summary = summarize(singles, preferences, judgments)
        summary['wall_seconds'] = round(time.perf_counter() - started, 3)
        save(output / 'summary.json', summary, '分开统计规格通过、独立语义审查、路由、草稿约束与偏好反馈前后结果；所有题和失败都计入固定分母。')
        audit(output, singles, preferences)
        write_report(output, summary, singles, preferences)
        print(json.dumps(summary, ensure_ascii=True), flush=True)
    finally:
        if process:
            stop_local(process, handle)
            save(output / 'server_shutdown.json', {'time': stamp(), 'pid': process.pid, 'stopped': process.poll() is not None}, '只回收本轮启动的本地模型进程。')


if __name__ == '__main__':
    # 中文：默认完整跑一次，续跑只重用相同输入与请求的已存在结果。
    main()
