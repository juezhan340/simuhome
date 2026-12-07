最后修改：2026-12-04 15:36（Asia/Shanghai）

# serve_conditions：中文说明

启动原版条件监控HTTP服务及spawn轮询进程，保持10秒轮询。每个子进程先加载同一SQLite适配。清空测试时同时重启空轮询进程，修复原版reset后旧条件进程残留。
