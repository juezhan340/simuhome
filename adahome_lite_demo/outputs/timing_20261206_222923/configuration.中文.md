最后修改：2026-12-06 22:29（Asia/Shanghai）

# configuration

本次新服务配置，原提示不变。只对测时请求增加禁用提示缓存及固定槽位。

```json
{
  "command": [
    "D:\\D_program\\llama.cpp\\vulkan-b10991\\llama-server.exe",
    "-m",
    "D:\\D_program\\models\\Qwen3-1.7B-GGUF\\Qwen3-1.7B-Q8_0.gguf",
    "--alias",
    "adahome-qwen3-1.7b-q8_0",
    "--host",
    "127.0.0.1",
    "--port",
    "18193",
    "--device",
    "Vulkan1",
    "--gpu-layers",
    "99",
    "--ctx-size",
    "16384",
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
    "--cont-batching",
    "--jinja",
    "--cache-type-k",
    "f16",
    "--cache-type-v",
    "f16",
    "--reasoning",
    "off",
    "--reasoning-budget",
    "0",
    "--reasoning-format",
    "deepseek",
    "--chat-template-kwargs",
    "{\"enable_thinking\": false}",
    "--no-context-shift",
    "--slots"
  ],
  "source": "D:\\D_coderesource\\simuhome\\adahome_lite_demo\\outputs\\interactive_demo\\demo_1795960700618524200",
  "trials": 5,
  "timing_policy": "cache_prompt=false; id_slot=0; same messages; one sequential caller"
}
```
