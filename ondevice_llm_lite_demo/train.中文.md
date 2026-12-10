最后修改：2026-12-09 22:56（Asia/Shanghai）

# train.py：联合命令与回复的领域微调

输入为data/train.json和validation.json，读取D盘既有Qwen3-0.6B原始权重。训练时关闭思考，答案是带service、device、assistant三字段的完整JSON，仅答案位置计交叉熵。采用全七种投影LoRA r16，固定两轮、学习率2e-4、批量8、累积2，不依照正式测试分数选检查点。首次8条预检使用批量4、累积4与梯度检查点，峰值约1.6GB；据显存余量在正式训练前改为批量8、累积2并关闭重计算，有效批量仍为16，数据与学习率不变。

输出为outputs/run_v1下的adapter、merged、训练配置、每步损失与完成证据；每个JSON均配中文说明。训练使用RTX5060 Laptop GPU，推理实验另在纯CPU执行。LoRA与原文常规微调的差别在总复现说明中标明。运行加--smoke仅用8条训练和4条验证输出到smoke_v1，不混入正式成绩。
