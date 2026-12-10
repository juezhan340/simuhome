最后修改：2026-12-09 22:56（Asia/Shanghai）

# export_models.py：导出CPU部署模型

输入为原始基座、正式训练完成证据及merged权重。输出为GGUF基座F16、微调F16、微调Q8_0、微调Q4_0四个文件与export_manifest。原始HF文件重复保存了共享嵌入／输出头，先用与训练相同的AutoModel加载逻辑无训练重存为base_canonical，再导出基座；保证基座与微调F16的布局一致。初次含重复输出头的GGUF保留为initial_duplicate_head，不参与评测。

两种量化均来自同一微调F16。执行既有llama.cpp转换程序，不修改外部源码。GGUF量化方法与论文bitsandbytes NF8/NF4不同，因此只比较本实验的准确率、体积与CPU耗时。
