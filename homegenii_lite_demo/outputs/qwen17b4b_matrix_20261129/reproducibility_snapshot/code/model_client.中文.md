# 真实模型调用与离线fixture提供者

最后修改：2026-11-28 18:16（Asia/Shanghai）

职责：真实模型调用与离线fixture提供者。

输入：优先读取本Demo目录.env；缺失时兼容../ha_mcp_server/.env。也可传env_file显式指定文件；进程DEEPSEEK_API_KEY/BASE_URL/MODEL环境变量覆盖文件值。默认模型为deepseek-flash。

输出：真实LLM JSON输出、usage与耗时；或明确标记fixture的规则回放。

读取／写入：代码中只读配置、公开资料或自身输入；运行产物写在本目录outputs，具体例外见下述边界。

边界：不输出或复制凭据。不在请求失败时偷偷回退fixture。生成及意图摘要合并在一次请求；反馈验证错误时再请求完整候选。仅向已配置模型发送独立模拟家庭上下文。

对应文件：`model_client.py`。

| 函数 | 作用 |
|---|---|
| `load_settings` | 优先读取Demo专用.env，兼容旧MCP配置；凭据不写入日志、提示词或产物。 |
| `__init__` | 初始化模型与请求地址，缺少凭据时明确报错。 |
| `generate` | 发送真实生成/纠错请求，只返回安全的模型元信息与JSON候选。 |
| `generate` | 返回显式指定的测试规则；任意自然语言请求不会被伪装成理解成功。 |
