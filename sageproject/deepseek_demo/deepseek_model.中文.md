最后修改：2026-12-04 15:36（Asia/Shanghai）

# deepseek_model：中文说明

输入原版LangChain消息与stop边界；通过现有DeepSeek API返回真实模型回答。主Agent、子Agent、Profiler和评分器统一接入，保存无凭据的原始请求响应。网络故障最多重试一次，任务错误不由适配器纠正。

每题最多40次真实模型生成，超过限制使该题明确失败，避免子Agent循环；此限制与max_tokens=1800在正式运行前固定。

预检发现原提示“始终输出Action”与任务完成后的Final Answer冲突，导致设备已控制成功仍反复调用。本适配器统一将这两句改为：未完成才输出Action，完成则Final Answer终止；不注入题目答案。smoke_control_v2的40次调用完整保留，正式运行前已固定此澄清。
