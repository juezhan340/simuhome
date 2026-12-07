最后修改：2026-12-05 21:38（Asia/Shanghai）

本次专用Qwen3-1.7B Q8_0本地服务，Vulkan1，两个并发槽，关闭原生思考；只停止本PID。

```json
{
  "time": "2026-12-05 21:38",
  "pid": 27080,
  "command": [
    "D:\\D_program\\llama.cpp\\vulkan-b10991\\llama-server.exe",
    "-m",
    "D:\\D_program\\models\\Qwen3-1.7B-GGUF\\Qwen3-1.7B-Q8_0.gguf",
    "--alias",
    "harmony-qwen3-1.7b-q8_0",
    "--host",
    "127.0.0.1",
    "--port",
    "18117",
    "--device",
    "Vulkan1",
    "--gpu-layers",
    "99",
    "--ctx-size",
    "12288",
    "--parallel",
    "2",
    "--batch-size",
    "1024",
    "--ubatch-size",
    "256",
    "--flash-attn",
    "on",
    "--threads",
    "8",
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
  "model_bytes": 2165039200,
  "gpu": "NVIDIA GeForce RTX 5060 Laptop GPU, 8151 MiB, 924 MiB\n"
}
```
