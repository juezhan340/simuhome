最后修改：2026-12-09 22:56（Asia/Shanghai）

# paraphrase_08：数据说明

真实API请求与响应；没有Authorization、密钥或隐藏标准答案反馈。耗时为实际HTTP请求墙钟时间。

[完整JSON](paraphrase_08.json)

```json
{
  "backend": "deepseek",
  "label": "paraphrase_08",
  "request": {
    "model": "deepseek-flash",
    "messages": [
      {
        "role": "system",
        "content": "不重复：同一个结论只说一次。不向用户反复汇报步骤，不输出emoji或无关总结。\nReturn JSON {\"rewrites\":[{\"id\":\"...\",\"command\":\"...\"}]}. Rewrite each English home command in a fresh natural style, preserving exactly the device and operation. Do not add conditions, locations, intensity, devices or parameters. No repetition, reports or emoji. Do not include entity IDs or answers."
      },
      {
        "role": "user",
        "content": "[{\"id\":\"T045\",\"command\":\"we don't need front yard lights switch on anymore.\"},{\"id\":\"T070\",\"command\":\"master bedroom lights switch needs to be on.\"},{\"id\":\"T095\",\"command\":\"hey, get master bedroom vacuum going, would you?\"},{\"id\":\"T024\",\"command\":\"stop hallway path cleaner from cleaning.\"},{\"id\":\"T097\",\"command\":\"close the motorcycle garage\"},{\"id\":\"T062\",\"command\":\"lift the carport door\"},{\"id\":\"T015\",\"command\":\"turn off the nursery fan\"},{\"id\":\"T040\",\"command\":\"turn on the honeywell turbo fan\"}]"
      }
    ],
    "temperature": 0,
    "max_tokens": 1800,
    "stream": false,
    "response_format": {
      "type": "json_object"
    },
    "thinking": {
      "type": "disabled"
    }
  },
  "time": "2026-12-09 22:17",
  "http_status": 200,
  "response": {
    "id": "d8233b87-09c2-4003-829a-e8a95e2a6f34",
    "object": "chat.completion",
    "created": 1796825843,
    "model": "deepseek-flash",
    "choices": [
      {
        "index": 0,
        "message": {
          "role": "assistant",
          "content": "{\"rewrites\":[{\"id\":\"T045\",\"command\":\"Front yard lights can stay off now.\"},{\"id\":\"T070\",\"command\":\"Switch the master bedroom lights on.\"},{\"id\":\"T095\",\"command\":\"Start the master bedroom vacuum, please.\"},{\"id\":\"T024\",\"command\":\"Halt the hallway path cleaner.\"},{\"id\":\"T097\",\"command\":\"Shut the motorcycle garage.\"},{\"id\":\"T062\",\"command\":\"Raise the carport door.\"},{\"id\":\"T015\",\"command\":\"Shut off the nursery fan.\"},{\"id\":\"T040\",\"command\":\"Power up the honeywell turbo fan.\"}]}"
        },
        "logprobs": null,
        "finish_reason": "stop"
      }
    ],
    "usage": {
      "prompt_tokens": 243,
      "completion_tokens": 128,
      "total_tokens": 371,
      "prompt_tokens_details": {
        "cached_tokens": 0
      },
      "prompt_cache_hit_tokens": 0,
      "prompt_cache_miss_tokens": 243
    },
    "system_fingerprint": "bc19ba97cbe016479903222bb1578db6"
  },
  "seconds": 1.1709
}
```
