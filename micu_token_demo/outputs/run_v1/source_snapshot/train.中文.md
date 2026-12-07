最后修改：2026-11-30 17:05（Asia/Shanghai）

# train：训练说明

输入为本地Qwen3-0.6B完整权重与data中的冻结训练集。输出为mapping、qa、task_train三个阶段的LoRA、特殊token向量和tokenizer，以及配置哈希与损失日志。用LoRA r16和选择性token嵌入训练适配8GB显存；与原论文全参数训练有明确差异。

运行环境：D:/D_program/venvs/minimind/Scripts/python.exe。执行python micu_token_demo/train.py；--smoke只检查真实前向、反向和保存加载，应指定独立output。每阶段独立AdamW，助手答案位置计算损失，输入不截断。当前状态由文本提供，静态规格在compressed模式仅一个token。
