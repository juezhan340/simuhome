# local_qwen_provider

最后修改：2026-11-28 19:37（Asia/Shanghai）

职责：适配本机llama.cpp聊天接口，保持原50题的提示与静态反馈；关闭thinking，不调用DeepSeek兜底。输入：system/user、可选上一版与静态错误；输出：JSON候选及token、耗时、finish_reason等元数据。

每个请求用chat_template_kwargs.enable_thinking=false；温度0，max_tokens=2200，与原基线一致。若reasoning_content非空或content出现think标签，拒绝把它算作非thinking响应。按题号和轮次写raw_calls，解析失败和截断也保留完整响应。线程只在更新并发计数时加锁，推理请求本身不串行化。
