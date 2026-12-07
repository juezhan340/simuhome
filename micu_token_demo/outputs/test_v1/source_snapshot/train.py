"""中文：在本地0.6B上训练规格token与LoRA，保留三个阶段的损失和检查点。"""
from pathlib import Path
import argparse
import math
import os
import random
import time
import hashlib
import json
import torch
import torch.nn.functional as F
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import LoraConfig, get_peft_model, PeftModel
from common import BASE, DATA, OUT, SEED, load, save, chat, token_list, compact, digest, stamp


def setup():
    """中文：固定随机种子，使用本机CUDA，不覆盖既有模型文件。"""
    random.seed(SEED)
    torch.manual_seed(SEED)
    torch.cuda.manual_seed_all(SEED)
    torch.set_num_threads(6)
    torch.backends.cuda.matmul.allow_tf32 = True
    if not torch.cuda.is_available():
        raise RuntimeError('需要支持CUDA的本机训练环境')


def base_model(tokenizer=None):
    """中文：所有组以同样方式增加token和初始化，已有静态规格从不在推理时展开。"""
    setup()
    specs = load(DATA / 'specs.json')
    if tokenizer is None:
        tokenizer = AutoTokenizer.from_pretrained(BASE, local_files_only=True)
        tokenizer.add_special_tokens({'additional_special_tokens': token_list(specs)})
    tokenizer.pad_token = tokenizer.eos_token
    model = AutoModelForCausalLM.from_pretrained(BASE, torch_dtype=torch.bfloat16,
                                                attn_implementation='sdpa', local_files_only=True)
    model.resize_token_embeddings(len(tokenizer), mean_resizing=False)
    ids = [tokenizer.convert_tokens_to_ids(s['token']) for s in specs]
    with torch.no_grad():
        # 中文：新增token从无规格语义的随机向量开始，确保对照不能提前获得定义。
        generator = torch.Generator().manual_seed(SEED)
        values = torch.randn((len(ids), model.config.hidden_size), generator=generator) * 0.02
        model.get_input_embeddings().weight[ids] = values.to(model.dtype)
    model.to('cuda')
    model.config.use_cache = False
    return tokenizer, model, ids


def load_trained(checkpoint):
    """中文：加载相同初始基座、训练后的LoRA和规格token向量。"""
    tokenizer = AutoTokenizer.from_pretrained(checkpoint, local_files_only=True)
    tokenizer, model, ids = base_model(tokenizer)
    model = PeftModel.from_pretrained(model, checkpoint)
    model.eval()
    model.config.use_cache = True
    return tokenizer, model, ids


def encode_rows(tokenizer, rows, max_length):
    """中文：只对助手答案计算损失，超过长度则报错，禁止静默截掉设备规格。"""
    result = []
    for row in rows:
        prompt = chat(tokenizer, row['system'], row['user'])
        prompt_ids = tokenizer.encode(prompt, add_special_tokens=False)
        response_ids = tokenizer.encode(row['assistant'] + tokenizer.eos_token, add_special_tokens=False)
        ids = prompt_ids + response_ids
        if len(ids) > max_length:
            raise ValueError(f'训练文本长度{len(ids)}超过上限{max_length}')
        result.append({'ids': ids, 'labels': [-100] * len(prompt_ids) + response_ids, 'kind': row['kind']})
    return result


def make_batch(rows, tokenizer):
    """中文：动态右侧补齐训练批次，补齐位置和提示位置不计入损失。"""
    longest = max(len(row['ids']) for row in rows)
    ids, masks, labels = [], [], []
    for row in rows:
        padding = longest - len(row['ids'])
        ids.append(row['ids'] + [tokenizer.pad_token_id] * padding)
        masks.append([1] * len(row['ids']) + [0] * padding)
        labels.append(row['labels'] + [-100] * padding)
    return {k: torch.tensor(v, device='cuda') for k, v in [('input_ids', ids), ('attention_mask', masks), ('labels', labels)]}


def embedding_fingerprint(model, ids):
    """中文：记录新增token向量的变化，验证训练确实写入模型参数。"""
    tensor = model.get_input_embeddings()(torch.tensor(ids, device='cuda')).detach().float().cpu().contiguous()
    return hashlib.sha256(tensor.numpy().tobytes()).hexdigest()


def checkpoint_save(model, tokenizer, destination, evidence):
    """中文：保存轻量适配器和新增token，不改写原始权重。"""
    destination.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(destination, save_embedding_layers=False)
    tokenizer.save_pretrained(destination)
    save(destination / 'training_evidence.json', evidence, '检查点训练来源、token与参数证据。适配器必须配合同目录tokenizer和原始基座加载。')
    # 中文：库生成的JSON也配备中文说明，避免只有机器配置没有解释。
    for path in destination.glob('*.json'):
        note = path.with_suffix('.中文.md')
        if not note.exists():
            save(path, load(path), '模型库生成的'+path.name+'配置；完整内容供重新加载检查点使用。')


def main():
    """中文：按冻结超参数完成映射、问答和任务训练，测试集不参与训练或选参。"""
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', default=str(OUT / 'run_v1'))
    parser.add_argument('--smoke', action='store_true')
    args = parser.parse_args()
    output = Path(args.output)
    if (output / 'completed.json').exists():
        print('TRAINING ALREADY COMPLETE', flush=True)
        return
    if (output / 'training_steps.jsonl').exists():
        raise ValueError('已有未完成轨迹，请指定新output，不覆盖历史训练')
    output.mkdir(parents=True, exist_ok=True)
    config = load(DATA / 'manifest.json')['training']
    tokenizer, model, ids = base_model()
    before = embedding_fingerprint(model, ids)
    lora = LoraConfig(task_type='CAUSAL_LM', r=16, lora_alpha=32, lora_dropout=0,
                      target_modules=['q_proj', 'k_proj', 'v_proj', 'o_proj', 'gate_proj', 'up_proj', 'down_proj'],
                      trainable_token_indices=ids, ensure_weight_tying=True)
    model = get_peft_model(model, lora)
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={'use_reentrant': False})
    model.enable_input_require_grads()
    trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
    evidence = {'started': stamp(), 'base': BASE, 'base_sha256': digest(Path(BASE) / 'model.safetensors'),
                'data_hashes': {p.name: digest(p) for p in DATA.glob('*.json')},
                'code_hashes': {p.name: digest(p) for p in Path(__file__).parent.glob('*.py')},
                'torch': torch.__version__, 'gpu': torch.cuda.get_device_name(0), 'trainable_parameters': trainable,
                'token_ids': dict(zip(token_list(load(DATA / 'specs.json')), ids)), 'initial_embedding_sha256': before,
                'config': config, 'smoke_only': args.smoke, 'stages': []}
    save(output / 'configuration.json', evidence, '训练开始前冻结的环境、源代码、数据和新增token ID；不包含测试集反馈。')
    all_steps = []
    started = time.perf_counter()
    for stage_index, stage in enumerate(['mapping', 'qa', 'task_train']):
        rows = load(DATA / (stage + '.json'))
        if args.smoke:
            rows = rows[:4]
        encoded = encode_rows(tokenizer, rows, config['max_length'])
        optimizer = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=config['learning_rates'][stage_index], weight_decay=0.01)
        epochs = 1 if args.smoke else config['epochs'][stage_index]
        batch_size = config['batch_size']
        accumulation = config['gradient_accumulation']
        updates_total = epochs * math.ceil(math.ceil(len(encoded) / batch_size) / accumulation)
        step = 0
        stage_losses = []
        model.train()
        for epoch in range(epochs):
            indices = list(range(len(encoded)))
            random.Random(SEED + 100 * stage_index + epoch).shuffle(indices)
            optimizer.zero_grad(set_to_none=True)
            minibatches = [indices[i:i+batch_size] for i in range(0, len(indices), batch_size)]
            accumulated = []
            for batch_index, indices_batch in enumerate(minibatches):
                batch = make_batch([encoded[i] for i in indices_batch], tokenizer)
                labels = batch.pop('labels')
                logits = model(**batch, use_cache=False).logits
                targets = labels[:, 1:]
                active = targets != -100
                # 中文：只将答案位置转换为FP32计算交叉熵，避免整段大词表logits的FP32副本。
                loss = F.cross_entropy(logits[:, :-1][active].float(), targets[active])
                group_start = batch_index // accumulation * accumulation
                group_size = min(accumulation, len(minibatches) - group_start)
                (loss / group_size).backward()
                accumulated.append(float(loss.detach()))
                del logits, loss, batch, labels
                if (batch_index + 1) % accumulation == 0 or batch_index + 1 == len(minibatches):
                    torch.nn.utils.clip_grad_norm_([p for p in model.parameters() if p.requires_grad], 1.0)
                    step += 1
                    warmup = max(1, int(updates_total * 0.05))
                    scale = min(step / warmup, 1.0) * max(0.2, 1 - step / updates_total)
                    for group in optimizer.param_groups:
                        group['lr'] = config['learning_rates'][stage_index] * scale
                    optimizer.step()
                    optimizer.zero_grad(set_to_none=True)
                    value = sum(accumulated) / len(accumulated)
                    stage_losses.append(value)
                    row = {'stage': stage, 'epoch': epoch + 1, 'step': step, 'total_steps': updates_total,
                           'loss': value, 'lr': optimizer.param_groups[0]['lr'], 'seconds': round(time.perf_counter()-started, 2),
                           'max_memory_mib': round(torch.cuda.max_memory_allocated()/2**20, 1)}
                    all_steps.append(row)
                    with (output / 'training_steps.jsonl').open('a', encoding='utf-8') as stream:
                        stream.write(compact(row) + '\n')
                    if step == 1 or step % 5 == 0 or step == updates_total:
                        print(compact(row), flush=True)
                    accumulated = []
        stage_evidence = {'stage': stage, 'rows': len(rows), 'epochs': epochs, 'updates': step,
                          'initial_loss': stage_losses[0], 'final_loss': stage_losses[-1],
                          'embedding_sha256': embedding_fingerprint(model, ids)}
        evidence['stages'].append(stage_evidence)
        checkpoint_save(model, tokenizer, output / stage, evidence)
        del optimizer
        torch.cuda.empty_cache()
    evidence.update(finished=stamp(), seconds=round(time.perf_counter()-started, 2),
                    final_embedding_sha256=embedding_fingerprint(model, ids),
                    embeddings_changed=embedding_fingerprint(model, ids) != before,
                    peak_memory_mib=round(torch.cuda.max_memory_allocated()/2**20, 1))
    save(output / 'completed.json', evidence, '训练结束证据；成功仅表示三阶段训练完成，不等同于测试通过。')
    save(output / 'training_steps.json', all_steps, '每次优化器更新的真实损失、学习率、耗时及CUDA峰值分配。')
    (output / 'training_steps.中文.md').write_text('最后修改：'+stamp()+'（Asia/Shanghai）\n\n# 训练逐步日志\n\n同名JSONL为每次优化器更新的增量记录，JSON为训练完成后的完整列表。字段包含阶段、轮次、损失、学习率、时间与显存峰值。\n', encoding='utf-8')
    print('TRAINING COMPLETE ' + compact(evidence['stages']), flush=True)


if __name__ == '__main__':
    main()
