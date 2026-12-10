最后修改：2026-12-09 22:56（Asia/Shanghai）

# server_evidence

CPU服务的真实启动参数、包含模型加载与生成阶段的进程树RSS峰值；不是整机总内存。关闭设备卸载且GPU层数为0，日志可核对CPU模型缓冲。

```json
{
  "command": [
    "D:\\D_program\\llama.cpp\\vulkan-b10991\\llama-server.exe",
    "-m",
    "D:\\D_coderesource\\simuhome\\ondevice_llm_lite_demo\\outputs\\run_v1\\gguf\\sft_q4.gguf",
    "--host",
    "127.0.0.1",
    "--port",
    "18129",
    "--device",
    "none",
    "-ngl",
    "0",
    "-t",
    "2",
    "-tb",
    "2",
    "-c",
    "1024",
    "-np",
    "1",
    "--cache-ram",
    "0",
    "-b",
    "256",
    "-ub",
    "128",
    "--reasoning",
    "off",
    "--reasoning-budget",
    "0",
    "--no-webui"
  ],
  "load_seconds": 2.6805421999888495,
  "peak_rss_mib": 835.46484375,
  "peak_wset_sum_mib": 835.46484375,
  "cpu_only": true,
  "gpu_layers": 0,
  "device": "none",
  "prompt_cache": false
}
```
