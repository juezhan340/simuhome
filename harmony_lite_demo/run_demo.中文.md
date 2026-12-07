最后修改：2026-12-05 21:47（Asia/Shanghai）

# run_demo：当前实现说明

职责：执行契约检查、独占端口服务、三组对照和结果归档。
输入：冻结16段24轮与模型文件。
输出：每组逐轮result、完整raw_calls、plan、summary、completed、server_stopped与当时源码快照。
并发：两段独立对话并行，段内顺序执行；每组24轮、共72轮。每轮错误不反馈修正。
方案：temperature=0、seed=42、关闭thinking、公共JSON结构约束，独立预期不进入模型请求。
最终验证是run_v4；run_v1到run_v3完整保存为开发记录，不能混合统计。计时包含并发排队。
复跑：python harmony_lite_demo/run_demo.py --run run_new。脚本拒绝覆盖已存在目录；finally只停止自己启动的服务。
