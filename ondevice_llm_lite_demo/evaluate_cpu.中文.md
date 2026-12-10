最后修改：2026-12-09 22:56（Asia/Shanghai）

# evaluate_cpu.py：纯CPU准确率、回复与延迟评测

输入为冻结测试题和四份GGUF。固定4线程、单并发，关闭GPU卸载、思考、提示缓存与JSON约束解码，保存每题实际提示及原始回答；错题不重答。服务仅绑定本机18129，发现未知服务占用即停止，不清理用户其他进程。

输出为cpu各组results.jsonl、summary.json、server_evidence.json及同名中文说明。动作正确要求合法三字段JSON和service/device完全匹配；回复非空、不同说法数量及ROUGE-L分别统计，词序重叠不能代替语义正确。错误类型的回复字符串计ROUGE-L为0。逐题墙钟包含本机HTTP开销，模型加载耗时另列。持续采样服务进程树RSS，记录进程内存而非整机占用；额外2线程探针使用独立环境记录，不覆盖主实验环境。

--timing-only --threads 2使用前12题额外测2线程，仅作速度探针。默认完整实验还拟合传统TF-IDF＋两个LinearSVC对照；分类器回复为模板Done。原文DistilBERT与BERTScore未在该脚本复现；不把本实验数值与原表直接比较。
