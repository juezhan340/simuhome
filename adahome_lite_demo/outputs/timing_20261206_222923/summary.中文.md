最后修改：2026-12-06 22:29（Asia/Shanghai）

# summary

同原电影例题的三份模型请求，单路顺序运行，关闭KV提示缓存。分项速度直接采用服务timings，不含模型加载和人工确认。

```json
{
  "time": "2026-12-06T22:29:36.442490+08:00",
  "model": "D:\\D_program\\models\\Qwen3-1.7B-GGUF\\Qwen3-1.7B-Q8_0.gguf",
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
  "cache_prompt": false,
  "trials": 5,
  "stages": [
    {
      "stage": "extract",
      "title": "意图提取",
      "samples": 5,
      "prompt_n": [
        130,
        130,
        130,
        130,
        130
      ],
      "cache_n": [
        0,
        0,
        0,
        0,
        0
      ],
      "predicted_n": [
        8,
        8,
        8,
        8,
        8
      ],
      "prefill_tps_median": 3456.0680579556024,
      "decode_tps_median": 115.03886670282175,
      "prefill_ms_median": 37.615,
      "decode_ms_median": 60.849,
      "wall_seconds_median": 0.17932620001374744,
      "answers": [
        "{\"core_intent\":\"movie night\"}",
        "{\"core_intent\":\"movie night\"}",
        "{\"core_intent\":\"movie night\"}",
        "{\"core_intent\":\"movie night\"}",
        "{\"core_intent\":\"movie night\"}"
      ]
    },
    {
      "stage": "classify1",
      "title": "分类",
      "samples": 5,
      "prompt_n": [
        147,
        147,
        147,
        147,
        147
      ],
      "cache_n": [
        0,
        0,
        0,
        0,
        0
      ],
      "predicted_n": [
        9,
        9,
        9,
        9,
        9
      ],
      "prefill_tps_median": 3718.7887373826807,
      "decode_tps_median": 119.45647304763327,
      "prefill_ms_median": 39.529,
      "decode_ms_median": 66.97,
      "wall_seconds_median": 0.15810959998634644,
      "answers": [
        "{\"category\":\"AMBIGUOUS\"}",
        "{\"category\":\"AMBIGUOUS\"}",
        "{\"category\":\"AMBIGUOUS\"}",
        "{\"category\":\"AMBIGUOUS\"}",
        "{\"category\":\"AMBIGUOUS\"}"
      ]
    },
    {
      "stage": "plan1",
      "title": "草稿与动作",
      "samples": 5,
      "prompt_n": [
        408,
        408,
        408,
        408,
        408
      ],
      "cache_n": [
        0,
        0,
        0,
        0,
        0
      ],
      "predicted_n": [
        22,
        22,
        22,
        22,
        22
      ],
      "prefill_tps_median": 6144.208180230107,
      "decode_tps_median": 119.3351328313681,
      "prefill_ms_median": 66.404,
      "decode_ms_median": 175.975,
      "wall_seconds_median": 0.3004683000035584,
      "answers": [
        "Draft: Turn on living_room_light\nAction: {\"living_room_light\": {\"status\": \"on\"}}",
        "Draft: Turn on living_room_light\nAction: {\"living_room_light\": {\"status\": \"on\"}}",
        "Draft: Turn on living_room_light\nAction: {\"living_room_light\": {\"status\": \"on\"}}",
        "Draft: Turn on living_room_light\nAction: {\"living_room_light\": {\"status\": \"on\"}}",
        "Draft: Turn on living_room_light\nAction: {\"living_room_light\": {\"status\": \"on\"}}"
      ]
    }
  ],
  "round_request_seconds": [
    0.6156043000228237,
    0.6769150999607518,
    0.6312991000304464,
    0.6303070000139996,
    0.6433891000051517
  ],
  "round_request_seconds_median": 0.6312991000304464,
  "all_cache_n_zero": true
}
```
