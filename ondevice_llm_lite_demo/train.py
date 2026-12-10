"""中文：在GPU上做简版领域LoRA微调，保存损失、资源证据与合并模型。"""
from pathlib import Path
import argparse
import math
import random
import time
import json
import torch
import torch.nn.functional as F
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import LoraConfig, get_peft_model
from common import ROOT, DATA, OUT, BASE, SEED, load, save, digest, compact, prompt, stamp


def encode(tokenizer, rows, max_length):
    """中文：只对助手三字段答案计算损失；超过长度报错，禁止静默截断。"""
    values = []
    for row in rows:
        question = tokenizer.encode(prompt(tokenizer, row['command']), add_special_tokens=False)
        answer = tokenizer.encode(compact(row['expected']) + tokenizer.eos_token, add_special_tokens=False)
        if len(question + answer) > max_length:
            raise ValueError('样本超长：' + row['id'])
        values.append({'ids': question + answer, 'labels': [-100] * len(question) + answer})
    return values


def batch(rows, pad):
    """中文：动态右侧填充，提示和填充位置均不参与监督。"""
    length = max(len(r['ids']) for r in rows)
    return {k: torch.tensor(v, device='cuda') for k, v in {
        'input_ids': [r['ids'] + [pad] * (length - len(r['ids'])) for r in rows],
        'attention_mask': [[1] * len(r['ids']) + [0] * (length - len(r['ids'])) for r in rows],
        'labels': [r['labels'] + [-100] * (length - len(r['ids'])) for r in rows]}.items()}


def answer_loss(model, tensors):
    """中文：仅答案位置转FP32，减少大词表logits的额外显存占用。"""
    labels = tensors.pop('labels')[:, 1:]
    logits = model(**tensors, use_cache=False).logits[:, :-1]
    active = labels != -100
    return F.cross_entropy(logits[active].float(), labels[active])


def config_notes(directory):
    """中文：库生成的配置也补上同名中文说明，不改写其机器字段。"""
    for p in Path(directory).glob('*.json'):
        save(p, load(p), 'Transformers／PEFT生成的模型或分词器配置，用于重新加载；较长分词表不在说明中重复展开。')


def main():
    """中文：固定两轮训练，不按正式测试成绩挑选检查点。"""
    parser = argparse.ArgumentParser()
    parser.add_argument('--smoke', action='store_true')
    args = parser.parse_args()
    target = OUT if not args.smoke else OUT.parent / 'smoke_v1'
    if (target / 'training_complete.json').exists():
        raise RuntimeError('训练已完成，拒绝覆盖')
    random.seed(SEED)
    torch.manual_seed(SEED)
    torch.cuda.manual_seed_all(SEED)
    torch.set_num_threads(4)
    torch.backends.cuda.matmul.allow_tf32 = True
    cfg = load(DATA / 'manifest.json')['training']
    tokenizer = AutoTokenizer.from_pretrained(BASE, local_files_only=True)
    tokenizer.pad_token = tokenizer.eos_token
    train_rows = load(DATA / 'train.json')
    validation_rows = load(DATA / 'validation.json')
    if args.smoke:
        train_rows, validation_rows = train_rows[:8], validation_rows[:4]
        cfg = dict(cfg, epochs=1)
    encoded = encode(tokenizer, train_rows, cfg['max_length'])
    validation = encode(tokenizer, validation_rows, cfg['max_length'])
    model = AutoModelForCausalLM.from_pretrained(BASE, torch_dtype=torch.bfloat16,
                                                attn_implementation='sdpa', local_files_only=True).to('cuda')
    model.config.use_cache = False
    model = get_peft_model(model, LoraConfig(task_type='CAUSAL_LM', r=cfg['lora_r'], lora_alpha=cfg['lora_alpha'],
                          lora_dropout=0, target_modules=['q_proj', 'k_proj', 'v_proj', 'o_proj', 'gate_proj', 'up_proj', 'down_proj']))
    if cfg.get('gradient_checkpointing', False):
        model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={'use_reentrant': False})
        model.enable_input_require_grads()
    params = [p for p in model.parameters() if p.requires_grad]
    evidence = {'started': stamp(), 'base': str(BASE), 'base_sha256': digest(BASE / 'model.safetensors'),
                'training_data_sha256': digest(DATA / 'train.json'), 'validation_sha256': digest(DATA / 'validation.json'),
                'config': cfg, 'trainable_parameters': sum(p.numel() for p in params), 'total_parameters': sum(p.numel() for p in model.parameters()),
                'gpu': torch.cuda.get_device_name(0), 'torch': torch.__version__, 'smoke_only': args.smoke,
                'code_hashes': {p.name: digest(p) for p in ROOT.glob('*.py')}, 'gradient_checkpointing': cfg.get('gradient_checkpointing', False),
                'max_train_tokens': max(len(x['ids']) for x in encoded)}
    save(target / 'training_config.json', evidence, '训练开始冻结的配置、输入哈希与环境；未读取正式测试题。LoRA简化替代原文常规微调，之后合并为独立权重。')
    optimizer = torch.optim.AdamW(params, lr=cfg['learning_rate'], weight_decay=.01)
    minibatches = math.ceil(len(encoded) / cfg['batch_size'])
    updates_per_epoch = math.ceil(minibatches / cfg['gradient_accumulation'])
    total_updates = cfg['epochs'] * updates_per_epoch
    started = time.perf_counter()
    steps = []
    epoch_records = []
    for epoch in range(cfg['epochs']):
        model.train()
        indices = list(range(len(encoded)))
        random.Random(SEED + epoch).shuffle(indices)
        optimizer.zero_grad(set_to_none=True)
        losses = []
        for bi, offset in enumerate(range(0, len(indices), cfg['batch_size'])):
            rows = [encoded[i] for i in indices[offset:offset + cfg['batch_size']]]
            loss = answer_loss(model, batch(rows, tokenizer.pad_token_id))
            group_start = bi // cfg['gradient_accumulation'] * cfg['gradient_accumulation']
            group_size = min(cfg['gradient_accumulation'], minibatches - group_start)
            (loss / group_size).backward()
            losses.append(float(loss.detach()))
            del loss
            if (bi + 1) % cfg['gradient_accumulation'] == 0 or bi + 1 == minibatches:
                step = len(steps) + 1
                scale = min(step / max(1, total_updates * .05), 1) * (.2 + .8 * .5 * (1 + math.cos(math.pi * step / total_updates)))
                for group in optimizer.param_groups:
                    group['lr'] = cfg['learning_rate'] * scale
                torch.nn.utils.clip_grad_norm_(params, 1)
                optimizer.step()
                optimizer.zero_grad(set_to_none=True)
                record = {'epoch': epoch + 1, 'step': step, 'total_steps': total_updates,
                          'loss': sum(losses[-group_size:]) / group_size, 'lr': cfg['learning_rate'] * scale,
                          'seconds': round(time.perf_counter() - started, 2),
                          'peak_cuda_mib': round(torch.cuda.max_memory_allocated() / 2**20, 1)}
                steps.append(record)
                with (target / 'training_steps.jsonl').open('a', encoding='utf-8') as f:
                    f.write(compact(record) + '\n')
                if step == 1 or step % 10 == 0 or step == total_updates:
                    print(compact(record), flush=True)
        model.eval()
        vl = []
        with torch.inference_mode():
            for start in range(0, len(validation), cfg['batch_size']):
                vl.append(float(answer_loss(model, batch(validation[start:start + cfg['batch_size']], tokenizer.pad_token_id))))
        epoch_records.append({'epoch': epoch + 1, 'train_loss': sum(losses) / len(losses), 'validation_loss': sum(vl) / len(vl)})
        print('EPOCH', compact(epoch_records[-1]), flush=True)
    model.save_pretrained(target / 'adapter')
    tokenizer.save_pretrained(target / 'adapter')
    config_notes(target / 'adapter')
    # 中文：先在GPU合并再保存CPU可部署权重；原始基座始终不改写。
    model = model.merge_and_unload()
    model.config.use_cache = True
    model.save_pretrained(target / 'merged', safe_serialization=True)
    tokenizer.save_pretrained(target / 'merged')
    config_notes(target / 'merged')
    evidence.update(finished=stamp(), seconds=round(time.perf_counter() - started, 2),
                    peak_cuda_mib=round(torch.cuda.max_memory_allocated() / 2**20, 1), epochs=epoch_records,
                    merged_sha256=digest(target / 'merged/model.safetensors'))
    save(target / 'training_steps.json', steps, '逐步损失、学习率、实际耗时和CUDA分配峰值，JSONL保存逐步追加轨迹。')
    save(target / 'training_complete.json', evidence, '固定末轮检查点与合并权重的完整训练证据；训练完成不代表行为评测通过。')
    print('TRAINING_COMPLETE', compact(evidence['epochs']), flush=True)


if __name__ == '__main__':
    main()
