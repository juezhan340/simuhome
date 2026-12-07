# 批量端到端运行入口

最后修改：2026-11-27 21:49（Asia/Shanghai）

职责：批量端到端运行入口。

输入：--provider fixture/llm、--case、--approve、--inject-error、可选--verify-ha。

输出：每个case完整JSON与中文说明、生成脚本与中文说明、summary.json。

读取／写入：代码中只读配置、公开资料或自身输入；运行产物写在本目录outputs，具体例外见下述边界。

边界：只有行为测试通过且显式--approve才记录批准。故障注入只在第一轮添加非法服务并保留标记。--verify-ha只允许air场景的一个白名单净化器动作，最终恢复。输出目录必须为新目录，避免覆盖既有证据。

对应文件：`run_demo.py`。

| 函数 | 作用 |
|---|---|
| `save_rule` | 导出可审阅脚本与同名中文说明；导出文件不被自动导入执行。 |
| `execute` | 显式区分fixture回放与真实LLM生成，并记录批准及后端验证范围。 |
| `main` | 提供单命令运行入口；默认离线模式明确标记为fixture。 |
