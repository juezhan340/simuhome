最后修改：2026-12-05 21:47（Asia/Shanghai）

# build_data：当前实现说明

职责：程序先固定独立预期，再请DeepSeek改写和审阅中文。
输入：12道独立任务及4段三轮对话的人工规格，共16段24轮。
输出：data/episodes.json、manifest.json与两次DeepSeek原始调用。
独立预期包含决定类型、精确动作和记忆写入；event给模型，expected只供作答后的评分器。patch只负责每轮开始前的外部状态设置。
现有数据冻结后禁止覆盖。调用命令：python harmony_lite_demo/build_data.py。DeepSeek不替在线Qwen作答，也不评分。
