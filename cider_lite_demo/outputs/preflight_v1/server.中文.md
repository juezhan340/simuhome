最后修改：2026-12-04 17:07（Asia/Shanghai）

本轮拥有的本机模型服务；仅回收该PID进程树。使用NVIDIA Vulkan1与Qwen3-4B Q4_K_M，关闭思考。

```json
{
  "time": "2026-12-04 17:07",
  "pid": 43336,
  "command": [
    "D:\\D_program\\llama.cpp\\vulkan-b10991\\llama-server.exe",
    "-m",
    "D:\\D_program\\models\\Qwen3-4B-GGUF\\Qwen3-4B-Q4_K_M.gguf",
    "--alias",
    "cider-qwen3-4b-q4_k_m",
    "--host",
    "127.0.0.1",
    "--port",
    "18114",
    "--device",
    "Vulkan1",
    "--gpu-layers",
    "99",
    "--ctx-size",
    "8192",
    "--parallel",
    "1",
    "--batch-size",
    "1024",
    "--ubatch-size",
    "256",
    "--flash-attn",
    "on",
    "--threads",
    "8",
    "--cache-type-k",
    "f16",
    "--cache-type-v",
    "f16",
    "--jinja",
    "--reasoning",
    "off",
    "--reasoning-budget",
    "0",
    "--reasoning-format",
    "deepseek",
    "--chat-template-kwargs",
    "{\"enable_thinking\":false}",
    "--no-context-shift"
  ],
  "model_bytes": 2497280256,
  "gpu_before": "NVIDIA GeForce RTX 5060 Laptop GPU, 8151 MiB, 811 MiB\n"
}
```
