# 本地Demo界面

最后修改：2026-11-27 21:49（Asia/Shanghai）

职责：选择八个预设，展示检索与生成的真实记录，审阅意图、触发器及脚本，批准后重放事件。输入为本地app.py接口返回的JSON；输出为本地生成、批准和重放请求。

页面不包含API密钥、不直接访问模型服务、不自动部署HA。默认fixture模式明确标注不代表LLM；用户可选择真实LLM。脚本、错误与日志通过textContent呈现，避免把生成代码当HTML执行。界面截图保存在outputs/screenshots。
