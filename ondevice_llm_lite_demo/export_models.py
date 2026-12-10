"""中文：把原始基座与本轮微调模型转换为同一CPU后端格式，再量化。"""
from pathlib import Path
import subprocess
import time
from common import OUT, BASE, PYTHON, CONVERTER, LLAMA, save, load, digest


def run(command, log_path):
    """中文：保存完整转换日志；错误立即停止，不把部分文件当成成功产物。"""
    started = time.perf_counter()
    with log_path.open('w', encoding='utf-8') as f:
        result = subprocess.run([str(x) for x in command], stdout=f, stderr=subprocess.STDOUT)
    if result.returncode:
        raise RuntimeError('导出失败，见' + str(log_path))
    return {'command': [str(x) for x in command], 'seconds': round(time.perf_counter() - started, 2)}


def main():
    """中文：只导出训练完成的固定模型，F16→Q8_0／Q4_0确保共享来源。"""
    assert (OUT / 'training_complete.json').exists(), '正式训练未完成'
    directory = OUT / 'gguf'
    directory.mkdir(exist_ok=True)
    canonical = OUT / 'base_canonical'
    if not (canonical / 'model.safetensors').exists():
        # 中文：原始文件重复存了共享输出头；先按HF同一加载逻辑重存基座，使两组权重布局一致。
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
        original = directory / 'base_f16.gguf'
        if original.exists():
            backup = directory / 'base_f16_initial_duplicate_head.gguf'
            assert not backup.exists()
            original.rename(backup)
        tokenizer = AutoTokenizer.from_pretrained(BASE, local_files_only=True)
        model = AutoModelForCausalLM.from_pretrained(BASE, torch_dtype=torch.bfloat16,
                                                    attn_implementation='sdpa', local_files_only=True)
        assert model.get_input_embeddings().weight.data_ptr() == model.get_output_embeddings().weight.data_ptr()
        model.save_pretrained(canonical, safe_serialization=True)
        tokenizer.save_pretrained(canonical)
        for p in canonical.glob('*.json'):
            save(p, load(p), '未训练基座经同一HF加载逻辑重存后的配置，消除重复保存的共享输出头；没有梯度更新。')
        del model
        import gc
        gc.collect()
    jobs = [('base_f16', canonical, 'f16'), ('sft_f16', OUT / 'merged', 'f16'),
            ('sft_q8', None, 'Q8_0'), ('sft_q4', None, 'Q4_0')]
    records = []
    for name, source, mode in jobs:
        output = directory / (name + '.gguf')
        entry = {'group': name, 'format': mode, 'path': str(output)}
        if not output.exists():
            if source is not None:
                command = [PYTHON, CONVERTER, source, '--outfile', output, '--outtype', 'f16']
            else:
                command = [LLAMA / 'llama-quantize.exe', directory / 'sft_f16.gguf', output, mode, '4']
            entry.update(run(command, directory / (name + '_export.log')))
        else:
            entry['already_exists'] = True
        with output.open('rb') as f:
            assert f.read(4) == b'GGUF'
        entry.update(bytes=output.stat().st_size, sha256=digest(output))
        records.append(entry)
        print(name, 'EXPORTED', entry['bytes'], flush=True)
    save(OUT / 'export_manifest.json', {'models': records,
         'merged_model_sha256': digest(OUT / 'merged/model.safetensors'),
         'base_canonical_sha256': digest(canonical / 'model.safetensors'),
         'note': 'llama.cpp GGUF F16/Q8_0/Q4_0；不同于原文bitsandbytes NF8/NF4，不能按数字直接复现其量化结论。'},
         '同一末轮微调权重的三种CPU部署格式及未微调基座对照，完整转换命令和日志可追溯。')


if __name__ == '__main__':
    main()
