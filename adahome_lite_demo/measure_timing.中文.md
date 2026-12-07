最后修改：2026-12-06 22:29（Asia/Shanghai）

# measure_timing：本机分项计时复测

输入：2026年11月29日CLI电影例题的三份冻结请求和server_configuration；使用原Qwen3-1.7B Q8_0、llama.cpp Vulkan1与关闭thinking参数。只读原记录，不运行整批评测，也不执行设备。

处理：启动本脚本专属端口的两槽本地服务，预热一次；单路依次发送意图提取、分类、草稿与动作三份请求，重复5轮。每次增加cache_prompt=false及id_slot=0，检查实际cache_n；各阶段取服务prefill、decode速度与耗时的中位数，逐轮另加总三次HTTP墙钟。

输出：outputs/timing_时间/中的配置、预热、逐次完整请求与响应、统计汇总、服务退出证据及对应中文说明；1_本机prefill与decode实测.md可直接阅读结果。服务日志为server.log。所有输入文件、旧结果与模型文件不修改，结束时仅回收自己启动的服务。

运行：python adahome_lite_demo/measure_timing.py --trials 5 --port 18193。若端口被占用直接退出；模型加载或请求错误保留日志并回收新服务。每个模块与函数均有中文说明。

边界：这是模型请求分项计时，不包括模型加载、检索、文件写入及人工确认；五轮样本不足以代表长期设备性能。手机现有1.7B记录使用Q4_K_M与另一套任务，比较时应同时注明量化、后端和缓存条件。
