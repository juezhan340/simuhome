# run_qwen06b_benchmark

最后修改：2026-11-28 19:37（Asia/Shanghai）

职责：只读已冻结的50题和50参考，启动本机GGUF推理服务，五槽并发复测，不修改DeepSeek数据和评分代码。

输入：--source原数据目录、--output新目录、--workers固定5、模型路径、llama-server路径及本机端口。默认模型D:/_cache_staging/qwen3-06b-gguf/Qwen3-0.6B-Q4_0.gguf，后端D:/D_program/llama.cpp/vulkan-b10991/llama-server.exe，Vulkan1为RTX5060 Laptop GPU。

输出：服务配置及模型哈希、thinking关闭验证、50题answers、逐调用raw_calls、首轮/静态修正后成绩、额外诊断与服务回收记录。默认总上下文40960，五槽各8192，输出上限2200；不允许静默上下文位移。

流程：校验原数据与评分代码哈希 → 只启动本脚本拥有的新服务 → 官方模板关闭thinking、reasoning off及budget0 → 检查模板与最小JSON调用 → 构建相同五簇检索器 → 五路复用原evaluate_one → 逐题确认首轮提示相同 → 评分与追加诊断 → 回收自建服务。现有HA、SimuHome和其他进程不操作。

服务进程用CREATE_NO_WINDOW后台创建；仅127.0.0.1访问。若端口已被占用即停止，不接管现有服务。报告明确Q4量化与笔记本GPU环境，不作为手机或Jetson成绩。
